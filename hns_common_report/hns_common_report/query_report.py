import os
import frappe
from frappe import _
from frappe.modules import get_module_path, scrub
from frappe.utils import  get_html_format
from frappe.boot import get_bootinfo
from frappe.model.naming import parse_naming_series
import json
from datetime import date,datetime
from hns_common.hns_common.doctype.hns_system_performance_log.hns_system_performance_log import make_sys_performance_log

@frappe.whitelist()
def get_script(report_name):

    from frappe.desk.query_report import (
        get_script,
    )


    module_path = get_module_path("hns_common_reports")
    reference_documents = get_script(report_name)
    print_path = os.path.join(module_path, "html", scrub("custom_hns_report.html"))
    html_format = get_html_format(print_path)

    custom_html_template = "0"
    custom_html = ""
    if frappe.db.exists("Hns Report Setting", {"name":report_name,"disable":0}):
        # print("Line 28 ",custom_html)        
        doc = frappe.get_doc("Hns Report Setting",report_name)
        bootinfo = get_bootinfo()
        if doc:                            
            bootinfo["hns_report_rundate"] = doc.print_run_date_time
            bootinfo["hns_report_print_user"] = doc.print_user_in_footer
            bootinfo["hns_report_print_std_filters"] = doc.print_standard_filters_in_footer
            bootinfo["hns_report_print_filters_accept_checkbox"] = doc.print_filters_in_header_except_checkbox  
            bootinfo["hns_report_zero_value_hide"] = doc.zero_value_hide
            bootinfo["hns_report_print_header"] = doc.print_report_header
            # bootinfo["hns_group_wise_page_break"] = doc.group_wise_page_break
            # bootinfo["hns_group_name"] = doc.group_name
            custom_html_template = doc.custom_html_template
            custom_html = doc.report_html
            
        # print("Line 39 ",custom_html_template)    
        if custom_html_template == 1:
            if custom_html:
                # print("Line 40 ",custom_html)
                html_format = custom_html

        reference_documents["html_format"] = html_format 
    

    return reference_documents


@frappe.whitelist()
def run(
	report_name,
	filters=None,
	user=None,
	ignore_prepared_report=False,
	custom_columns=None,
	is_tree=False,
	parent_field=None,
	are_default_filters=True,
):
    # pass

    from frappe.desk.query_report import (
        run,
    )

    
    reference_documents = run(report_name,filters,user,ignore_prepared_report,custom_columns,is_tree,parent_field,are_default_filters)
    # print("line 74",reference_documents)
    result = reference_documents.get("result")
    total_entries = len(result) if result else 0
    # print("line 76", total_entries)
    if frappe.db.exists("Hns Report Setting", {"name":report_name,"disable":0}):
        # print("Line 76",type(filters),filters)
        if isinstance(filters,str):
            flt = json.loads(filters)
        else:
            flt = filters

        doc = frappe.get_doc("Hns Report Setting",report_name)
        hdr = get_prefix(flt,doc.header)
        ftr = get_prefix(flt,doc.footer)
       
        if doc:
            bootinfo = get_bootinfo()
            reference_documents["hns_report_header"] = hdr
            reference_documents["hns_report_footer"] = ftr
            reference_documents["hns_report_rundate"] = doc.print_run_date_time
            reference_documents["hns_report_print_user"] = doc.print_user_in_footer
            reference_documents["hns_report_print_std_filters"] = doc.print_standard_filters_in_footer
            reference_documents["hns_report_print_filters_except_checkbox"] = doc.print_filters_in_header_except_checkbox
            reference_documents["hns_report_zero_value_hide"] = doc.zero_value_hide
            reference_documents["hns_report_print_header"] = doc.print_report_header
            # reference_documents["hns_group_wise_page_break"] = doc.group_wise_page_break
            # reference_documents["hns_group_name"] = doc.group_name
            
            bootinfo["hns_report_header"] =  hdr
            bootinfo["hns_report_footer"] = ftr
            bootinfo["hns_report_rundate"] = doc.print_run_date_time
            bootinfo["hns_report_print_user"] = doc.print_user_in_footer
            bootinfo["hns_report_print_std_filters"] = doc.print_standard_filters_in_footer
            bootinfo["hns_report_print_filters_except_checkbox"] = doc.print_filters_in_header_except_checkbox   
            bootinfo["hns_report_zero_value_hide"] = doc.zero_value_hide
            bootinfo["hns_report_print_header"] = doc.print_report_header
            frappe.cache.hset("bootinfo", frappe.session.user, bootinfo)
            # bootinfo["hns_group_wise_page_break"] = doc.group_wise_page_break
            # bootinfo["hns_group_name"] = doc.group_name
    exe_time = frappe.cache.hget("report_execution_time", report_name)
    make_sys_performance_log(report_name=report_name,filters=filters,time_in_secs=exe_time,total_entries=total_entries)
    return reference_documents

def is_valid_date_string(date_str, date_format='%Y-%m-%d'):
    try:
        # print("Line 108 ",date_str)
        datetime.strptime(date_str, date_format)        
        return True
    except TypeError:        
        return False
    except ValueError:
        return False
    
def get_prefix(flt,text_str):
    hdr = ""
    if text_str:
        parts = text_str.split(".")
        for e in parts:
            if e.startswith("{"):
                e = e.replace("{", "").replace("}", "")
                if flt.get(e) is not None or e.startswith("["):
                    if e.startswith("["):
                        e = e.replace("[", "").replace("]", "").replace('"',"")
                        a = list(e.split(","))
                        if flt.get(a[1]) is not None:
                            a_doctype = flt.get(a[0]) if flt.get(a[0]) else a[0]
                            a_docid = flt.get(a[1])

                            if a_doctype in ("hns_cust_name","hns_supp_name","hns_emp_name","hns_account_name","hns_comp_name","hns_item_name","hns_name","hns_pty_address"):
                                if a_doctype == "hns_cust_name":
                                    a_value = frappe.get_value("Customer",a_docid,"customer_name")
                                elif a_doctype == "hns_supp_name":
                                    a_value = frappe.get_value("Supplier",a_docid,"supplier_name")
                                elif a_doctype == "hns_emp_name":
                                    a_value = frappe.get_value("Employee",a_docid,"employee_name")
                                elif a_doctype == "hns_account_name":
                                    a_value = frappe.get_value("Account",a_docid,"account_name")
                                elif a_doctype == "hns_comp_name":
                                    a_value = frappe.get_value("Company",a_docid,"company_name")
                                elif a_doctype == "hns_item_name":
                                    a_value = frappe.get_value("Item",a_docid,"item_name")
                                elif a_doctype == "hns_name":
                                    a_value = get_name(a_docid)
                                elif a_doctype == "hns_pty_address":
                                    a_value = Get_Address(a_docid)
                            else:
                                a_docfield = a[2]
                                try:
                                    if frappe.db.field_exists(a_doctype,a_docfield):
                                        a_value = frappe.get_value(a_doctype,a_docid,[a_docfield])
                                except Exception as e:
                                    frappe.log_error("HNS Report Get Header/Footer Value Error",frappe.get_traceback())
                                    a_value = ""
                                # a_value = frappe.get_value(a_doctype,a_docid,[a_docfield])

                            if a_value:
                                hdr = hdr + a_value
                    else:
                        if flt.get(e):
                            if is_valid_date_string(flt.get(e)):
                                hdr = hdr + (str(datetime.strptime(flt.get(e), "%Y-%m-%d").strftime("%d/%m/%Y")))
                            else:
                                if isinstance(flt.get(e), list):
                                    hdr = hdr + flt.get(e)[0]
                                else:
                                    hdr = hdr + flt.get(e)
            else:
                hdr = hdr + e

    return hdr


@frappe.whitelist()
def get_fiscal_year(
	date=None, fiscal_year=None, label="Date", verbose=1, company=None, as_dict=False, boolean=False
):

    from erpnext.accounts.utils import (
        get_fiscal_year,
    )

    fy_doc = get_fiscal_year(date,fiscal_year,label,verbose,company,as_dict,boolean)
    # print("Line 13333")
    if frappe.db.has_column("Fiscal Year", "custom_fiscal"):
        fiscal,year_start_date,year_end_date = frappe.db.get_value("Fiscal Year", fy_doc[0], ['custom_fiscal','year_start_date','year_end_date'])

        if fiscal:
            fy_doc["fiscal_years"] = ((fiscal, year_start_date, year_end_date),)

    return fy_doc

def get_name(name):
    if frappe.db.exists("Customer",name):
        return frappe.get_value("Customer",name,"customer_name")
    elif frappe.db.exists("Supplier",name):
        return frappe.get_value("Supplier",name,"supplier_name")
    elif frappe.db.exists("Employee",name):
        return frappe.get_value("Employee",name,"employee_name")
    elif frappe.db.exists("Account",name):
        return frappe.get_value("Account",name,"account_name")
    elif frappe.db.exists("Company",name):
        return frappe.get_value("Company",name,"company_name")
    elif frappe.db.exists("Item",name):
        return frappe.get_value("Item",name,"item_name")


def Get_Address(name):
		
    vC_Address = frappe.db.get_value("Dynamic Link",{"link_name":name,"parenttype":'Address'},["parent"])
    if frappe.db.exists("Employee",name):
        v_Address_D = frappe.db.get_value('Employee', {"name":name}, ['current_address'], as_dict=1)
        v_Address = v_Address_D.current_address
    else:
        v_Address_D = frappe.db.get_value('Address', {"name":vC_Address}, ['address_line1','address_line2','city','pincode','state','country'], as_dict=1)
    
        v_Address=""
        if v_Address_D:
            vline1=""
            if str(v_Address_D.address_line1)!="None":
                vline1=v_Address_D.address_line1
            
            vline2=""
            if str(v_Address_D.address_line2)!="None":
                vline2=v_Address_D.address_line2

            vcountry=""
            if str(v_Address_D.country)!="None":
                vcountry=v_Address_D.country

            vstate=""
            if str(v_Address_D.state)!="None":
                vstate=v_Address_D.state

            vcity=""
            if str(v_Address_D.city)!="None":
                vcity=v_Address_D.city

            vpincode=""
            if str(v_Address_D.pincode)!="None":
                vpincode=v_Address_D.pincode
                            
            v_Address = str(vline1) + str(vline2) + '\n' + str(vcity) + '-' + str(vpincode) + '\n' + str(vstate) + ',' + str(vcountry)	

    # self.db_set("address",v_Address)

    return v_Address