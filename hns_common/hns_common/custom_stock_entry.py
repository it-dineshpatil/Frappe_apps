import frappe
from frappe.utils import flt
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter

@frappe.whitelist()
def get_items(work_order, bom, fg_qty):
    def_precision = frappe.get_precision("Stock Entry Detail", "qty")
    wo_details = frappe.db.get_value("Work Order", {'name': work_order},[
        "name", "source_warehouse", "wip_warehouse"
    ], as_dict=1)

    if wo_details.source_warehouse:
        source_warehouse = wo_details.source_warehouse
    else:
        source_warehouse = ""

    items =[]
    stock_entry_qty = 0
    bom_doc = frappe.get_doc("BOM", {'name': bom})
    for item in bom_doc.items:
        woi_details = frappe.db.get_value("Work Order Item", {
            'parent' : work_order,
            'item_code' : item.item_code
        }, ["source_warehouse"], as_dict=1)

        if woi_details.source_warehouse:
            source_warehouse = woi_details.source_warehouse

        stock_entry_qty = flt(item.qty, def_precision) * flt(fg_qty, def_precision)
        items.append({
            'item_code' : item.item_code,
            's_warehouse' : wo_details.wip_warehouse,
            't_warehouse' : source_warehouse,
            'qty' : stock_entry_qty,
            'uom' : item.uom,
            'conversion_factor' : item.conversion_factor,
            'stock_uom' : item.stock_uom,
            'transfer_qty' : flt(stock_entry_qty * item.conversion_factor, def_precision)
        })
    if len(items) > 0:
        return items

def validate(self,method):
	
    mBOM_Quantity_Validate = read_parameter("Stock Entry","BOM_Quantity_Validate")   

    if mBOM_Quantity_Validate.lower() == "true":
        msg = ""
        if not self.is_return:
            for i in self.items:        
                name = i.sco_rm_detail
                qty = i.qty
                if name:
                    r_qty, s_qty  = frappe.get_value("Subcontracting Order Supplied Item", name, ["required_qty","supplied_qty"])
                    bal_qty = flt((r_qty - s_qty),2)
                    
                    if bal_qty < qty:
                        msg += f"Row #{i.idx}: Qty not more then balance qty, Balance Qty = {bal_qty},\n"            

            if msg:
                frappe.throw(msg)

def before_save(self,method):
    # before_submit(self, method)
    if self.work_order and self.purpose == "Material Transfer" and self.fg_completed_qty > 0:
        self.fg_completed_qty = 0
        # self.is_return = 0
    # elif self.work_order and self.purpose == "Material Transfer" and self.is_return != 1:
    #     self.is_return = 1

    if self.subcontracting_order:
        doc = frappe.get_doc("Subcontracting Order", self.subcontracting_order)
        if doc:
            for i in doc.supplied_items:
                main_item_code = i.main_item_code
                rm_item_code = i.rm_item_code
                id_name = doc.name
                ref_name = i.name

                alternative_item_code= ""
                allow_alternative_item = frappe.get_value("Item", rm_item_code,"allow_alternative_item")
                
                if allow_alternative_item:
                        alternative_item_code = frappe.get_value("Item Alternative", {"item_code":rm_item_code},"alternative_item_code")

                for s in self.items:
                    if main_item_code == s.subcontracted_item and (rm_item_code == s.item_code or alternative_item_code == s.item_code ) and id_name == self.subcontracting_order:                        
                        if not s.sco_rm_detail:
                            s.sco_rm_detail = ref_name

def before_submit(self,method):
    WO_Transfer_Qty_Flag = read_parameter("Stock Entry","WO_Transfer_Qty_Validation")
    if self.work_order and self.purpose == "Material Transfer for Manufacture" and WO_Transfer_Qty_Flag == "True":
        msg_label = "Quantity Validation"
        def_precision = frappe.db.get_single_value('System Settings', 'float_precision')

        for item in self.items:
            allowance_per = frappe.db.get_single_value('Stock Settings', 'mr_qty_allowance')
            item_details = frappe.db.get_value("Item", {'name': item.item_code}, [
                "item_name", "custom_over_transfer_allowance"], as_dict=1
            )
            if frappe.db.exists("Work Order Item", {
                'parent' : self.work_order,
                'item_code' : item.item_code
            }):
                woi_details = frappe.db.get_value("Work Order Item",{
                    'parent' : self.work_order,
                    'item_code' : item.item_code
                }, ["required_qty", "transferred_qty"], as_dict=1)

                valid_qty = flt(woi_details.required_qty, def_precision)
                max_valid_qty = valid_qty
                already_transferred_qty = flt(woi_details.transferred_qty, def_precision)

                qty_tobe_validate = flt(item.qty, def_precision) + already_transferred_qty

                if item_details.custom_over_transfer_allowance and item_details.custom_over_transfer_allowance > 0:
                    allowance_per = item_details.custom_over_transfer_allowance

                if allowance_per and allowance_per > 0:
                    max_valid_qty = valid_qty + ((valid_qty*flt(allowance_per, def_precision))/100)

                if qty_tobe_validate > max_valid_qty:
                    msg = f"\
                            <b>Row {item.idx} -</b> For Item : <b>{item.item_code}</b> <br>\
                            Required Qty : <b>{valid_qty}</b> <br>\
                            Already Transferred Qty : <b>{already_transferred_qty}</b>\
                        "
                    
                    if valid_qty != max_valid_qty:
                        msg += f"\
                                <hr><font style='font-size: 12px'>\
                                Maximum Qty Allowed to Transfer based on Over Transfer Allowance (%)\
                                <b>{allowance_per}</b> : <b>{max_valid_qty}</b></font>\
                            "
                    
                    frappe.throw(msg, msg_label)

def on_submit(self,method):
    # if self.is_return and self.work_order and self.purpose == "Material Transfer":
    if self.work_order and self.purpose == "Material Transfer":
        query = f"""SELECT name, fg_completed_qty
                    ,custom_fg_returned_qty
                    ,(fg_completed_qty - custom_fg_returned_qty) as remaining_qty
                    FROM `tabStock Entry`
                    WHERE docstatus=1
                    AND work_order='{self.work_order}'
                    AND purpose='Material Transfer for Manufacture'
                    AND (fg_completed_qty - custom_fg_returned_qty) > 0
                    ORDER BY posting_date asc, posting_time asc
                """
        transferred_entries = frappe.db.sql(query, as_dict=1)

        if transferred_entries and self.from_bom and self.custom_fg_returned_qty:
            qty_to_update = flt(self.custom_fg_returned_qty, 4)
            for record in transferred_entries:
                if flt(record.remaining_qty, 4) >= qty_to_update:
                    frappe.db.set_value("Stock Entry", {
                        'name': record.name
                    },"custom_fg_returned_qty", qty_to_update, update_modified=False)
                    break

                elif flt(record.remaining_qty, 4) < qty_to_update:
                    frappe.db.set_value("Stock Entry", {
                        'name': record.name
                    },"custom_fg_returned_qty", flt(record.remaining_qty, 4), update_modified=False)
                    qty_to_update = qty_to_update - flt(record.remaining_qty, 4)

        work_order = frappe.get_doc("Work Order",{'name':self.work_order})

        def_precision = work_order.precision("material_transferred_for_manufacturing")
        validate_error = "Quantity Validation"
        if self.from_bom and self.custom_fg_returned_qty:
            wo_transfer_qty = flt(work_order.material_transferred_for_manufacturing, def_precision)
            wo_produced_qty = flt(work_order.produced_qty, def_precision)
            current_header_return_qty = flt(self.custom_fg_returned_qty, def_precision)
            updated_header_return_qty = flt((wo_transfer_qty - current_header_return_qty), def_precision)

            if updated_header_return_qty < wo_produced_qty:
                validate_msg = f"Cannot Return <b>{current_header_return_qty}</b> Quantity as\
                                    <b>{wo_produced_qty}</b> Quantity is Already Consumed against <br>\
                                    Total Transferred Quantity <b>{wo_transfer_qty}</b> for \
                                    Work Order : <b>{work_order.name}</b>"
                frappe.throw(validate_msg, title=validate_error)
            else:
                work_order.db_set(
                    "material_transferred_for_manufacturing", (updated_header_return_qty or 0.0), update_modified=False
                )

        return_items = frappe._dict({d.original_item or d.item_code: d.qty for d in self.items})
        # print("Line no 191 : ", return_items)
        for row in work_order.required_items:
            if row.item_code == next(iter(return_items)):
                def_precision = row.precision("transferred_qty")
                # print("Line no 194 : ", def_precision)
                current_return_qty = flt(return_items.get(row.item_code), def_precision)
                # print("Line no 196 : ", current_return_qty)
                woi_transfer_qty = flt(row.transferred_qty, def_precision) + current_return_qty
                # print("Line no 198 : ", woi_transfer_qty)
                woi_consumed_qty = flt(row.consumed_qty, def_precision)
                # print("Line no 200 : ", woi_consumed_qty)

                updated_return_qty = flt((woi_transfer_qty - current_return_qty), def_precision)
                # print("Line no 203 : ", updated_return_qty)

                if updated_return_qty < woi_consumed_qty:
                    validate_msg = f"Cannot Return <b>{current_return_qty}</b> Quantity as\
                                    <b>{woi_consumed_qty}</b> Quantity is Already Consumed against <br>\
                                    Total Transferred Quantity <b>{woi_transfer_qty}</b> for \
                                    Item : <b>{row.item_code}</b>"
                    frappe.throw(validate_msg, title=validate_error)
                else:
                    row.db_set(
                        "transferred_qty", (updated_return_qty or 0.0), update_modified=False
                    )

def on_cancel(self,method):
    # if self.is_return and self.work_order and self.purpose == "Material Transfer" and self.custom_fg_returned_qty:
    if self.work_order and self.purpose == "Material Transfer" and self.custom_fg_returned_qty:
        stock_entry_item_query = f"""SELECT t1.name
                                    ,t2.item_code
                                    ,sum(t2.transfer_qty) as qty
                                    FROM `tabStock Entry` as t1
                                    LEFT JOIN `tabStock Entry Detail` as t2 ON t1.name=t2.parent
                                    WHERE t1.work_order='{self.work_order}'
                                    AND t1.docstatus=1
                                    AND t1.purpose = 'Material Transfer for Manufacture'
                                    GROUP BY t2.item_code
                                """
        return_items = frappe.db.sql(stock_entry_item_query, as_dict=1)

        stock_entry_query = f"""SELECT name, fg_completed_qty
                    ,custom_fg_returned_qty
                    FROM `tabStock Entry`
                    WHERE docstatus=1
                    AND work_order='{self.work_order}'
                    AND purpose='Material Transfer for Manufacture'
                    AND custom_fg_returned_qty > 0
                    ORDER BY posting_date asc, posting_time asc
                """
        transferred_entries = frappe.db.sql(stock_entry_query, as_dict=1)

        if transferred_entries:
            qty_to_update = flt(self.custom_fg_returned_qty, 4)
            for record in transferred_entries:
                if flt(record.custom_fg_returned_qty, 4) >= qty_to_update:
                    qty_to_update = flt(record.custom_fg_returned_qty, 4) - qty_to_update
                    frappe.db.set_value("Stock Entry", {
                        'name': record.name
                    },"custom_fg_returned_qty", qty_to_update, update_modified=False)
                    break
                elif flt(record.custom_fg_returned_qty, 4) < qty_to_update:
                    frappe.db.set_value("Stock Entry", {
                        'name': record.name
                    },"custom_fg_returned_qty", 0, update_modified=False)
                    qty_to_update = qty_to_update - flt(record.custom_fg_returned_qty, 4)

        work_order = frappe.get_doc("Work Order",{'name':self.work_order})
        def_precision = work_order.precision("material_transferred_for_manufacturing")

        wo_transfer_qty = flt(work_order.material_transferred_for_manufacturing, def_precision)
        current_header_return_qty = flt(self.custom_fg_returned_qty, def_precision)
        updated_header_return_qty = flt((wo_transfer_qty + current_header_return_qty), def_precision)
        work_order.db_set(
            "material_transferred_for_manufacturing", (updated_header_return_qty or 0.0), update_modified=False
        )

        if return_items:
            for row in work_order.required_items:
                def_precision = row.precision("transferred_qty")
                for item in return_items:
                    if item.get("item_code") == row.item_code:
                        updated_return_qty = flt(item.get("qty"), def_precision)
                        row.db_set(
                            "transferred_qty", (updated_return_qty or 0.0), update_modified=False
                        )
                        break