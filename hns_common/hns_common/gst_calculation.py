import frappe
from frappe.utils import nowdate

@frappe.whitelist()
def Fetch_Item_Tax_Temp(company,item_code,tax_category,rate=0,valid_from=nowdate):
    if item_code and company and tax_category:
        sql = """
            SELECT 
                item_tax_template, 
                minimum_net_rate, 
                maximum_net_rate
            FROM `tabItem Tax`
            WHERE
                parent = %s
                AND tax_category = %s
                AND (valid_from <= %s OR valid_from IS NULL)
            ORDER BY valid_from DESC
        """
        res = frappe.db.sql(sql, (item_code, tax_category, valid_from), as_dict=1)
        # print("Line no 21 : ", res)
        if res:
            for template in res:
                temp_company = frappe.db.get_value("Item Tax Template",template.item_tax_template,"company")
                if temp_company == company:
                    if template.minimum_net_rate and template.maximum_net_rate and template.minimum_net_rate <= frappe.utils.flt(rate) <= template.maximum_net_rate:
                        item_tax_template = template.item_tax_template
                    elif template.minimum_net_rate and template.minimum_net_rate <= frappe.utils.flt(rate):
                        item_tax_template = template.item_tax_template
                    elif template.maximum_net_rate and frappe.utils.flt(rate) <= template.maximum_net_rate:
                        item_tax_template = template.item_tax_template
                    else:
                        item_tax_template = template.item_tax_template
            print("Line no 33 : ", item_tax_template)
            return item_tax_template
        else:
            return None
        # filter = {
        #     "parent":item_code,
        #     "tax_category":tax_category,
        #     "valid_from":['<=',valid_from]
        # }
        # tax_template_list = frappe.get_all("Item Tax",filter,["item_tax_template","minimum_net_rate","maximum_net_rate"])
        # print("Line no 13 : ", tax_template_list)
        # if tax_template_list:
        #     for template in tax_template_list:
        #         temp_company = frappe.db.get_value("Item Tax Template",template.item_tax_template,"company")
        #         if temp_company == company:
        #             if template.minimum_net_rate and template.maximum_net_rate and template.minimum_net_rate <= rate <= template.maximum_net_rate:
        #                 item_tax_template = template.item_tax_template
        #             elif template.minimum_net_rate and template.minimum_net_rate <= rate:
        #                 item_tax_template = template.item_tax_template
        #             elif template.maximum_net_rate and rate <= template.maximum_net_rate:
        #                 item_tax_template = template.item_tax_template
        #             else:
        #                 item_tax_template = template.item_tax_template                        
        #     print("Line no 26 : ", item_tax_template)
        #     return item_tax_template

@frappe.whitelist()
def Get_Item_Tax_Temp(company,tax_category,item_code,item_total_amount):
    if company and tax_category and item_code:
        temp_data = {
            "item_tax_template":'',
            "cgst_tax_rate":0,
            "cgst_tax_amount":0,
            "sgst_tax_rate":0,
            "sgst_tax_amount":0,
            "igst_tax_rate":0,
            "igst_tax_amount":0,
            "responce_message":''
            }
        inter_state = frappe.db.get_value("Tax Category",tax_category,"is_inter_state")
        tax_list = frappe.get_all("Item Tax",{"parent":item_code,"tax_category":tax_category})
        # print("Line No 75 : ", tax_list)
        if tax_list:
            for tax in tax_list:
                tax_temp = frappe.db.get_value("Item Tax",tax.name,"item_tax_template")
                # print("Line No 46 : ", tax_temp)
                if frappe.db.exists("Item Tax Template",{"name":tax_temp}):
                    tax_rate = frappe.db.get_value("Item Tax Template",{"name":tax_temp,"company":company},["gst_rate"])
                    if tax_rate:
                        if not inter_state:
                            tax_rate = tax_rate/2
                            
                            tax_amount = (float(item_total_amount)*tax_rate)/100
                            
                            temp_data.update(
                                {
                                    "item_tax_template":tax_temp,
                                    "cgst_tax_rate":tax_rate,
                                    "cgst_tax_amount":tax_amount,
                                    "sgst_tax_rate":tax_rate,
                                    "sgst_tax_amount":tax_amount
                                }
                            )
                            return temp_data
                        else:
                            tax_amount = (float(item_total_amount)*tax_rate)/100
                            temp_data.update(
                                {
                                    "item_tax_template":tax_temp,
                                    "igst_tax_rate":tax_rate,
                                    "igst_tax_amount":tax_amount
                                }
                            )
                            return temp_data
                else:
                    temp_data.update(
                        {
                            "responce_message":f"<b>Item : {item_code}</b><br><b>{tax_category}</b> Item Tax Template Does Exists."
                        }
                    )
                    return temp_data
        else:
            temp_data.update(
                {
                    "responce_message":f"<b>Item : {item_code}</b><br>Item Tax Template Does Exists for <b>Tax Category : {tax_category}</b>"
                }
            )
            return temp_data