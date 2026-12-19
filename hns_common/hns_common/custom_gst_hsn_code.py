import frappe
import json

@frappe.whitelist()
def get_tax_template(child):
    taxes = json.loads(child)
    if taxes:
        meta_temp = []
        final_taxes = []
        company_list = frappe.get_all("Company")
        existing_temp = []
        for i, t in enumerate(taxes):
            if len(taxes) == i+1:
                def_company, template_rate = frappe.db.get_value("Item Tax Template",t.get("item_tax_template"),["company","gst_rate"])
                existing_temp.append(t.get("item_tax_template"))
                for company in company_list:
                    if frappe.db.exists("Item Tax Template",{"company":company.name,"gst_rate":template_rate}):
                        temp_list = frappe.get_all("Item Tax Template",filters={"company":company.name,"gst_rate":template_rate,"disabled":0},order_by='company')

                        if len(temp_list) == 1 and temp_list[0].name not in existing_temp:
                            meta_temp.append({
                                "item_tax_template":temp_list[0].name
                            })
                            existing_temp.append(temp_list[0].name)
                        else:
                            for tax in temp_list:
                                cate_list = {}
                                if t.get("item_tax_template") != tax.name:
                                    doc_list = frappe.get_all("Item Tax Template Detail",{"parent":tax.name})

                                    for d in doc_list:
                                        doc = frappe.db.get_value("Item Tax Template Detail",d.name,["tax_type"])
                                        pur_doc_list = frappe.get_all("Purchase Taxes and Charges",{"account_head":doc,"parenttype":'Purchase Taxes and Charges Template'})
                                        if pur_doc_list:
                                            for pur_d in pur_doc_list:
                                                pur_temp = frappe.db.get_value("Purchase Taxes and Charges",pur_d.name,["parent"])
                                                if pur_temp in cate_list:
                                                    cate_list[pur_temp] = cate_list[pur_temp] + 1
                                                else:
                                                    cate_list[pur_temp] =  1

                                    max_key = max(cate_list.values())

                                    result = [key for key,value in cate_list.items() if value == max_key]

                                    if len(result) > 1:
                                        for r in result:
                                            temp_category = frappe.db.get_value("Purchase Taxes and Charges Template",r,["tax_category"])
                                            if temp_category:
                                                tax_category_flag = frappe.db.get_value("Tax Category",temp_category,["is_reverse_charge"])
                                                if tax_category_flag == 0:
                                                    item_tax_template = r
                                                    tax_category = temp_category
                                            else:
                                                meta_temp.append({
                                                    "item_tax_template":'',
                                                    "tax_category":''
                                                })
                                                final_taxes = taxes + meta_temp
                                                return final_taxes

                                    else:
                                        item_tax_template = result[0]
                                        tax_category = frappe.db.get_value("Purchase Taxes and Charges Template",item_tax_template,["tax_category"])


                                    meta_temp.append({
                                        "item_tax_template":tax.name,
                                        "tax_category":tax_category
                                    })
                                    existing_temp.append(tax.name)

        final_taxes = taxes + meta_temp

        return final_taxes
    
@frappe.whitelist()
def get_item_tax_template(company,item_code,tax_category,taxes):
    if item_code and frappe.db.exists("Item", item_code):
        items = json.loads(taxes)
        # print("Line no 81 : ", items)
        height_gst_rate = 0
        height_tax_temp = ''
        flag = False

        if items:
            for i in items:
                if i:
                    item_tax_temp_rate = frappe.db.get_value("Item Tax Template",{"name":i},"gst_rate")
                    if item_tax_temp_rate >= height_gst_rate:
                        height_gst_rate = item_tax_temp_rate
                        height_tax_temp = i

        # print("Line no 94 : ", height_gst_rate)
        # print("Line no 95 : ", height_tax_temp)
        
        if tax_category:
            template_list = frappe.get_all("Item Tax",{"parent":item_code,"tax_category":tax_category})

            for t in template_list:
                tax_temp = frappe.db.get_value("Item Tax",t.name,"item_tax_template")
                temp = frappe.db.get_value("Item Tax Template",{"name":tax_temp},["name","company","gst_rate"], as_dict=1)

                if temp.gst_rate == height_gst_rate and temp.company == company:
                    height_tax_temp = temp.name
                    flag = True
                    break
            
                elif temp.gst_rate >= height_gst_rate and temp.company == company:
                    height_tax_temp = temp.name
                    flag = False
                
                
            if flag == True:
                return height_tax_temp
            elif flag == False:
                frappe.msgprint(f"Item Tax Template with <b>{height_gst_rate}% Rate</b> not Avaliable for <b>{item_code}</b>")
                return ''

@frappe.whitelist()
def fetch_item_tax_template(company,gst_hsn_code,tax_category):
    template_list = frappe.get_all("Item Tax",filters={"parent":gst_hsn_code,"tax_category":tax_category},order_by="creation desc")

    for t in template_list:
        tax_temp = frappe.db.get_value("Item Tax",t.name,"item_tax_template")
        temp = frappe.db.get_value("Item Tax Template",{"name":tax_temp,"company":company},["name","company","gst_rate"], as_dict=1)
        if temp:
            gst_hsn_tax_temp = temp.name
            return gst_hsn_tax_temp

@frappe.whitelist()
def get_item_income_account(company,item_code):
    if frappe.db.exists("Item", {"name":item_code}):
        income_account = None
        item_group = frappe.db.get_value("Item",{"name":item_code},["item_group"])

        if not income_account:
            income_account = frappe.db.get_value("Item Default",{"parent":item_code,"company":company},["income_account"])
        elif not income_account:
            income_account = frappe.db.get_value("Item Default",{"parent":item_group,"company":company},["income_account"])
        elif not income_account:
            income_account = frappe.db.get_value("Company",{"name":company},["default_income_account"])

        return income_account

@frappe.whitelist()
def set_item_price(item_code, rate, doctype):
    # print("Line no 144 : ", doctype)
    if frappe.db.exists("Item", {"name":item_code, "item_code":item_code, "custom_is_freight":1}):
        if any(keyword in doctype for keyword in ["Sales", "Delivery"]):
            if frappe.db.exists("Item Price", {"item_code":item_code, "price_list":"Standard Selling", "selling":1}):
                frappe.db.set_value("Item Price", {"item_code":item_code, "price_list":"Standard Selling", "selling":1}, "price_list_rate", rate, update_modified=False)
        elif "Purchase" in doctype:    
            if frappe.db.exists("Item Price", {"item_code":item_code, "price_list":"Standard Buying", "buying":1}):
                frappe.db.set_value("Item Price", {"item_code":item_code, "price_list":"Standard Buying", "buying":1}, "price_list_rate", rate, update_modified=False)
        return True
    