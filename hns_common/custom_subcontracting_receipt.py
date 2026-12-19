import frappe
from frappe import get_list
from frappe.model.document import Document
from frappe.utils import cint, cstr, flt
from frappe.utils import fmt_money


@frappe.whitelist()
def bom_detail_html_set(name):

    doc = frappe.get_doc("Subcontracting Receipt",name)
    data = ""
    if doc.items and doc.supplied_items:
        
        data += """<table style='padding:5px; border:1px solid #cfcfcf; font-size:{}px; color:{}; background-color:{};'>""".format(13, "#000", "#fff")
        
        data += """<thead>"""
        data += """<tr>"""            
        data += """<th style="padding:5px; border:1px solid #cfcfcf;">""" + "Finish Item" + """</th>"""
        data += """<th style="padding:5px; border:1px solid #cfcfcf;">""" + "Raw Material Item" + """</th>"""
        data += """<th style="padding:5px; border:1px solid #cfcfcf;">""" + "BOM Per Qty" + """</th>"""
        data += """<th style="padding:5px; border:1px solid #cfcfcf;">""" + "Qty" + """</th>"""
        data += """</tr>"""
        data += """</thead>"""

        data += """<tbody>"""    
       

        for i in doc.items:

            bom_doc = frappe.get_doc("BOM",i.bom)            
            # print("Line 32 ",bom_doc)
            if bom_doc:
                for b in bom_doc.items:
                    
                    # qt  = (b.qty*i.qty)                    
                    # print("Line 37 ",fmt_money(qt, precision=4))
                    qty_1 = (b.qty*i.qty)
                    x,y = map(str,str(qty_1).split("."))
                    mqty = x+"."+(y[:4])
                    data += """<tr>"""
                    data += """<td style="padding:5px; border:1px solid #cfcfcf;">""" + i.item_code + "-" + i.item_name + """</td>"""
                    data += """<td style="padding:5px; border:1px solid #cfcfcf;">""" + b.item_code + "-" + b.item_name + """</td>"""                
                    data += """<td style="padding:5px; border:1px solid #cfcfcf;text-align:right">""" + str(b.qty) + """</td>"""       
                    data += """<td style="padding:5px; border:1px solid #cfcfcf;text-align:right">""" + mqty + """</td>"""
                    data += """</tr>"""              
            

        data += """</tbody>"""
        data += """</table>"""        

        return data

def on_submit(self,method):
    # print("Line 6 Ar ")
    sr = []
    for i in self.supplied_items:

        for i1 in self.items:
            if i1.name == i.reference_name:
                i.main_item_code = i1.item_code
                break

        # print("Line 8",i.idx)
        main_item_code = i.main_item_code
        rm_item_code = i.rm_item_code        
           
        # item_code = frappe.get_value("Item Alternative", {"alternative_item_code":rm_item_code},"item_code")
       

        if i.subcontracting_order:
            doc = frappe.get_doc("Subcontracting Order", i.subcontracting_order)
        
        if doc:
            for s in doc.supplied_items:
                # if main_item_code == s.main_item_code:
                #     if main_item_code == s.main_item_code and rm_item_code!=s.rm_item_code and item_code == s.rm_item_code:                    
                #         update_consumed_qty(i.subcontracting_order,main_item_code,item_code,s.name)
                #     else:
                #         update_consumed_qty(i.subcontracting_order,main_item_code,rm_item_code,s.name)
                update_consumed_qty(doc.name,s.main_item_code,s.rm_item_code,s.name)



def update_consumed_qty(subcontracting_order,main_item_code,item_code,name):

    itm_alt_str = get_alternative_item(item_code)

    # itm_alt = frappe.db.sql(
    #     f"""
    #     select alternative_item_code
    #     from `tabItem Alternative`
    #     where item_code = '{item_code}'
    #     """,
    #     as_dict=1
    # )
    # # print("Line 43",itm_alt)
    # # print("Line 44",item_code)

    # itm_alt_str = "'" + item_code + "',"

    # if itm_alt:
    #     for al in itm_alt:
    #         itm_alt_str += "'" + al.alternative_item_code + "',"

    # itm_alt_str = itm_alt_str[0:-1]
                    
    consume_dt = frappe.db.sql(
        f"""
        select main_item_code,rm_item_code,sum(round(consumed_qty,2)) as consumed_qty  
        from `tabSubcontracting Receipt Supplied Item`
        where subcontracting_order = '{subcontracting_order}'                        
        and docstatus='1'
        and main_item_code = '{main_item_code}'
        and rm_item_code in ({itm_alt_str})
        group by main_item_code,rm_item_code
        """,
        as_dict=1
    )
    # and parent <> '{self.name}'
    consume_qty = 0
    if consume_dt:
        for a in consume_dt:                            
            consume_qty += a.consumed_qty

    # sr.append(s.idx)
    item = {"consumed_qty": (consume_qty)} #(consume_qty + s.consumed_qty + i.consumed_qty)}
    # print("Line 36",consume_qty)
    # print("Line 37",main_item_code)
    # print("Line 38",itm_alt_str)
    # print("Line 39",name)
    # print("Line 40",item)
    # print("Line 41",subcontracting_order)
    frappe.db.set_value("Subcontracting Order Supplied Item", name, item)

def before_save(self,method):

    self.backflush_based_on = frappe.db.get_single_value(
        "Buying Settings", "backflush_raw_materials_of_subcontract_based_on"
    )

    for i in self.items:
        name = i.name
        main_item_code = i.item_code    

        for s in self.supplied_items:
            if main_item_code != s.main_item_code and  name == s.reference_name: 
                s.main_item_code = main_item_code

def get_alternative_item(item_code):
    itm_alt = frappe.db.sql(
        f"""
        select alternative_item_code
        from `tabItem Alternative`
        where item_code = '{item_code}'
        """,
        as_dict=1
    )

    itm_alt_str = "'" + item_code + "',"

    if itm_alt:
        for al in itm_alt:
            itm_alt_str += "'" + al.alternative_item_code + "',"

    itm_alt_str = itm_alt_str[0:-1]

    return itm_alt_str


# def Get_Bom_Qty(bom,main_item_code,item_code):

    # itm_alt_str = get_alternative_item(item_code)   
                    
    # consume_dt = frappe.db.sql(
    #     f"""
    #     select b.item,i.item_code,sum(round(qty,2)) as consumed_qty  
    #     from `tabBOM` as b
    #     left join `tabBOM Item` as i on b.name=i.parent                
    #     where b.item = '{main_item_code}'                        
    #     and b.docstatus='1'        
    #     and i.item_code in ({itm_alt_str})
    #     and b.name = '{bom}'
    #     group by b.item,i.item_code
    #     """,
    #     as_dict=1
    # )

    # consume_qty = 0
    # if consume_dt:
    #     for a in consume_dt:                            
    #         consume_qty += a.consumed_qty       
    
    # return consume_qty            

