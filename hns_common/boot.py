import frappe
import frappe.defaults
from hns_common.custom_file import get_google_drive_storage
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
from frappe.core.doctype.session_default_settings.session_default_settings import set_session_default_values


def gen_parameter_value(bootinfo):
    
    # ,t.global_system_name
    mshow_company_abbr = read_parameter("global","show_company_abbr").lower()
    company = frappe.defaults.get_user_default("company")
    parameter = frappe.db.sql(
            f"""
            SELECT t.mode,t.report_name,t.doctype_name,d.parameter_name,d.parameter_value,t.global_system_name,d.allow_company
            FROM `tabHns Parameters` t
            INNER JOIN `tabHns Parameters Item` d ON t.name=d.parent
            WHERE (d.allow_company LIKE '%{company}%' OR d.allow_company = '' OR d.allow_company IS NULL)       
            """,
            as_dict=1
        )

    # flag = True
    if parameter:
        for i in parameter:            
            mPara = i.mode + "~"
            flag = True            
            if i.mode == "Report":
                if i.report_name:
                    mPara += i.report_name + "~"
                else:
                    flag = False
            elif i.mode == "Doctype":
                if i.doctype_name:
                    mPara += i.doctype_name + "~"                    
                else:
                    flag = False                    
            elif i.mode == "Global":
                # print("Line 18 ",i.global_system_name)
                if i.global_system_name:
                    mPara += i.global_system_name + "~"
                else:
                    flag = False
                   
            if flag:
                mPara += i.parameter_name

                # if i.allow_company:
                #     mPara += "~" + i.allow_company
                # print("Line 35",mPara)
                if mPara == "Doctype~Fiscal Year~from_to_date_validate_check":
                    bootinfo["Default~from_to_date_validate_check"] = i.parameter_value
                bootinfo[mPara] = i.parameter_value
    
    mshort_name= None
    if frappe.db.has_table("Company"):
        # print("Line 47 ",frappe.defaults.get_user_default("company"))
        sht_comp_name_exists = False
        comp_meta = frappe.get_meta("Company")
        if comp_meta.has_field("custom_short_name"):
            sht_comp_name_exists = True
        
        if frappe.defaults.get_user_default("company"):
            if sht_comp_name_exists:
                mabbr,mshort_name,name =  frappe.db.get_value("Company",frappe.defaults.get_user_default("company"),["abbr","custom_short_name","name"])
                if mshort_name is None:
                    mshort_name = name
            else:
                mabbr,name =  frappe.db.get_value("Company",frappe.defaults.get_user_default("company"),["abbr","name"])
                mshort_name = name
        else:
            comp = frappe.get_all('Company', order_by="creation desc", limit=1)
            # print("Line 54 ",comp)
            if comp:
                if sht_comp_name_exists:
                    mabbr,mshort_name,name =  frappe.db.get_value("Company",comp[0].name,["abbr","custom_short_name","name"])
                    if mshort_name is None:
                        mshort_name = name
                else:
                    mabbr,name =  frappe.db.get_value("Company",comp[0].name,["abbr","name"])
                    mshort_name = name
    
                    
    if mshow_company_abbr == "true":
        # print("Line 59 ",mabbr)
        bootinfo["page_company_info"] = mabbr
    else:
        if mshort_name:
            # print("Line 63 ",mshort_name)
            bootinfo["page_company_info"] = mshort_name
        else:
            # print("Line 66 ",frappe.defaults.get_user_default("company"))
            bootinfo["page_company_info"] = frappe.defaults.get_user_default("company")
    

    df_value = {}
    if frappe.db.has_table("Hns Domain Master"):
        dm_count = frappe.db.count("Hns Domain Master")
        if dm_count>0:
            if frappe.defaults.get_user_default("Hns Domain Master"):
                bootinfo["hns_domain_master"] = frappe.defaults.get_user_default("Hns Domain Master")
                df_value["hns_domain_master"] = frappe.defaults.get_user_default("Hns Domain Master")
            else:
                dmaster = frappe.get_all('Hns Domain Master', order_by="creation desc", limit=1)
                if dmaster:
                    bootinfo["hns_domain_master"] = dmaster[0].name
                    df_value["hns_domain_master"] = dmaster[0].name

    # print("Line 106 ",frappe.defaults.get_user_default("Fiscal Year"))
    if frappe.db.has_table("Fiscal Year"):
        fy_count = frappe.db.count("Fiscal Year")
        if fy_count>0:
            if frappe.defaults.get_user_default("Fiscal Year") and frappe.db.exists("Fiscal Year",{'name':frappe.defaults.get_user_default("Fiscal Year")}):
                custom_hns_fiscal,name,df_fy_start_date,df_fy_end_date = frappe.db.get_value("Fiscal Year",frappe.defaults.get_user_default("Fiscal Year"),["custom_hns_fiscal","name","year_start_date","year_end_date"])                
                # print("Line no 112 : ", custom_hns_fiscal)
                if name:
                    df_value["fiscal_year"] = name
                    
                    bootinfo["df_fy_start_date"] = df_fy_start_date
                    bootinfo["df_fy_end_date"] = df_fy_end_date
                    if custom_hns_fiscal:
                        bootinfo["df_fiscal_year"] = custom_hns_fiscal
                    else:
                         bootinfo["df_fiscal_year"] = name              
            else:
                dfyear = frappe.get_all("Fiscal Year", order_by="year_start_date desc", limit=1)
                # print("Line no 124 : ", dfyear)
                if dfyear:
                    custom_hns_fiscal,name,df_fy_start_date,df_fy_end_date = frappe.db.get_value("Fiscal Year",dfyear[0].name,["custom_hns_fiscal","name","year_start_date","year_end_date"])
                    # print("Line no 126 : ", custom_hns_fiscal)
                    df_value["fiscal_year"] = name
                    
                    bootinfo["df_fy_start_date"] = df_fy_start_date
                    bootinfo["df_fy_end_date"] = df_fy_end_date
                    if custom_hns_fiscal:
                        bootinfo["df_fiscal_year"] = custom_hns_fiscal
                    else:
                        bootinfo["df_fiscal_year"] = name
                        
    hns_ui_template_list = []                
    if frappe.db.exists("DocType","Hns UI Template Masters"):
        hns_ui_template = frappe.db.get_all("Hns UI Template Masters",{"disable":0},pluck = "reference_doctype")
        
        if hns_ui_template:
            hns_ui_template = list(set(hns_ui_template))
            for i in hns_ui_template:
                hns_ui_template_list.append(i)
    bootinfo["hns_ui_template_list"] = hns_ui_template_list
    
    hns_info_popup_list = []
    if frappe.db.exists("DocType","Hns Info Popup"):
        info_popup = frappe.db.get_all("Hns Info Popup",{"enable":1},pluck="name")        
        hns_info_popup_list = info_popup
    bootinfo["hns_info_popup_list"] = hns_info_popup_list
        
    
    if frappe.db.exists("DocType","Hns Layout Choice"):
        hns_layout_choices = frappe.db.get_all("Hns Layout Choice",{"disable":0},pluck = "reference_doctype")        
        hns_layout_choice = []
        if hns_layout_choices:
            hns_layout_choices = list(set(hns_layout_choices))
            for i in hns_layout_choices:
                hns_layout_choice.append(i)
        bootinfo["hns_layout_list"] = hns_layout_choice
        
    bootinfo["ext_field_list"] = {}
    if frappe.db.exists("DocType", "Hns Table Extension Master"):
        if frappe.db.exists("DocField",{"parent":"Hns Table Extension Master","fieldname":"disabled"}): 
            ext_mst = frappe.get_all("Hns Table Extension Master",filters={"disabled":0})
            if ext_mst:
                ext_field_list = {}
                for i in ext_mst:
                    doc = frappe.get_doc("Hns Table Extension Master",i.name)
                    doc_field = []
                    if doc.fields:
                        for f in doc.fields:
                            doc_field.append(f.field_name)
                        if doc_field:
                            ext_field_list[i.name] = doc_field
                bootinfo["ext_field_list"] = ext_field_list
            
    
    ext_table_list = []
    if frappe.db.exists("DocType", "Hns Table Extension Master"):
        ext_table_list.append("Hns Table Extension Master")
        
    if frappe.db.exists("DocField",{"parent":"Hns Table Extension Master","fieldname":"disabled"}):        
        ext_table = frappe.get_all("Hns Table Extension Master",filters={"disabled":0},pluck="name")
        if ext_table:
            ext_table_list += ext_table
        
    bootinfo["ext_table_list"] = ext_table_list
    if frappe.db.exists("Custom Field",{"dt":"Item","fieldname":"custom_is_freight"}):                
        bootinfo["freight_items"] = frappe.db.get_all("Item",{"custom_is_freight":"1"},pluck="name")
    else:
        bootinfo["freight_items"] = []
        
    if not (frappe.flags.in_migrate or frappe.local.flags.in_install or frappe.flags.in_setup_wizard):
        storage = get_google_drive_storage()
        if(storage):
            # remaining = (
            #     f"{storage['remaining_gb']} GB"
            # )
            
            bootinfo["google_drive_storage"] = storage
    
    # print("Line 197 ",df_value)    
    set_session_default_values(df_value)
