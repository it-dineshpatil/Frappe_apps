import frappe

def validate_batch(self,method):    
    
    # if self.get("__islocal"):
    if self._action == "submit":
        for i in self.items:
            _tot_qty = 0
            if i.taka_details:
                _mts = i.taka_details.split("+")
                print("Line 15",_mts)
                for m in _mts:                
                    if not m.isnumeric():
                        frappe.throw("Row : {0},Numeric Value Require in Details Field".format(i.idx))    
                    else:    
                        _tot_qty = _tot_qty + float(m)
            batch_series= frappe.db.get_value("Item",i.item_code,"batch_number_series")
            print("Line 22")
            if batch_series and i.has_batch_no and i.taka_details:
                # tot_qty = sum(_tot_qty)            
                # print("Line 24",_tot_qty)
                if i.qty != _tot_qty:
                    frappe.throw("Row : {0},Detail not match with Qty".format(i.idx))



def set_batch(self,method):
    
    if self._action == "submit":
        for i in self.items:
            batch_series= frappe.db.get_value("Item",i.item_code,"batch_number_series")

            if batch_series and i.has_batch_no and i.taka_details:          
                _mts = i.taka_details.split("+")            
                for m in _mts:                
                    next_batch_number = get_next_batch_number(i.item_code, batch_series)                
                    if next_batch_number:
                        doc=frappe.new_doc("Batch")                
                        doc.batch_id = next_batch_number
                        doc.stock_uom = i.uom
                        doc.item = i.item_code
                        doc.item_name = i.item_name
                        doc.batch_qty = m      
                        doc.reference_doctype = "Purchase Receipt"
                        doc.reference_name = self.name
                        doc.insert(ignore_links=True)
        frappe.msgprint("Batch Created")

def get_next_batch_number(item_code, batch_series):

    remove_has_series = batch_series.replace("####","")
    remove_has_series = remove_has_series.replace(".","")    

    last_batch = frappe.db.sql(
        """
        SELECT batch_id FROM `tabBatch`
        WHERE item=%s AND batch_id LIKE %s
        ORDER BY batch_id DESC
        LIMIT 1
        """,
        (item_code, f"{remove_has_series}%")        
        ,as_dict=1
    )    
    
    _cnt = batch_series.count("#")    
    last_batch = last_batch[0]    
    last_batch = last_batch.batch_id 
    

    if last_batch:        
        last_batch_number = last_batch.replace(remove_has_series,"")
        # last_batch_number = last_batch[0][0].split(f"{remove_has_series}-")[1]        
        next_number = str(int(last_batch_number) + 1).zfill(_cnt)
    else:
        next_number = str(1).zfill(_cnt)

    next_batch_number = f"{remove_has_series}{next_number}"
    return next_batch_number
