# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

from pyparsing import col

import frappe
from frappe.desk.query_report import add_custom_column_data
from frappe.model.document import Document
from frappe import _
import json
from functools import cmp_to_key
from operator import itemgetter
from frappe.utils import getdate
from datetime import datetime
from hns_common_report.utils.dynamic_field import add_dynamic_fields as add_custom_field
import pandas as pd

class HnsReportChoiceDetails(Document):
	def before_save(self):
		self.report_id = f"{self.report_name} - {self.report_choice} - {self.variant}"
  

@frappe.whitelist()
def save_report(report,base_report,report_mode,item,group_page_eject,formatting_parameters,report_parameters,allowed_user_list,allowed_role_list,sort_order,report_list_separator,additional_fields,preset_filters,remove_zero_row_total,remove_zero_col_total,hide_report_total,join_table):

	item = json.loads(item)
	
	docname = frappe.db.exists(
		"Hns Report Choice Details",
		{
			"report_name": report,
			"variant": base_report
		},
	)	

	if docname:
		report = frappe.get_doc("Hns Report Choice Details", docname)
		report.items = []				
		report.report_mode = report_mode
		report.group_page_eject = group_page_eject
		report.formatting_parameters = formatting_parameters
		report.additional_fields = additional_fields
		report.preset_filters = preset_filters
		report.report_parameters = report_parameters
		report.report_list_separator = report_list_separator
		report.allowed_user_list = allowed_user_list
		report.allowed_role_list = allowed_role_list
		report.join_table = join_table
		report.sort_order = sort_order
		report.remove_zero_row_total = remove_zero_row_total  
		report.remove_zero_col_total = remove_zero_col_total
		report.hide_report_total = hide_report_total
		add_user_list(report,allowed_user_list)
		add_role_list(report,allowed_role_list)
		add_column_list(report,item)		
		report.save()
		frappe.msgprint(_("Report Choice updated successfully"))

		return docname
	else:
		new_report = frappe.get_doc(
			{
				"doctype": "Hns Report Choice Details",
				"report_name": report,
				"report_choice": base_report,
				"variant": base_report,
				"report_mode" : report_mode,
				"group_page_eject" : group_page_eject,
				"formatting_parameters" : formatting_parameters,
				"additional_fields":additional_fields,
				"report_parameters" : report_parameters,
				"preset_filters":preset_filters,
				"report_list_separator" : report_list_separator,
				"allowed_user_list" : allowed_user_list,
				"allowed_role_list" : allowed_role_list,
				"sort_order" : sort_order,
    			"remove_zero_row_total" : remove_zero_row_total,
				"remove_zero_col_total" : remove_zero_col_total,
				"join_table" : join_table
			}
		)
		add_user_list(new_report,allowed_user_list)
		add_role_list(new_report,allowed_role_list)
		add_column_list(new_report,item)
		new_report.insert(ignore_permissions=True)

		frappe.msgprint(_("{0} saved successfully").format(new_report.variant))
		return new_report.name

def add_user_list(report,allowed_user_list):
	report.select_allowed_user = []

	if allowed_user_list:
		if frappe.db.exists("User Rule",{"parent": report.name}):
			frappe.db.delete("User Rule",{"parent": report.name})
	
		ar = allowed_user_list.split(",")	
		sr = 1		
		for i in ar:					
			if i:
				report.append("select_allowed_user",{
					"doctype": "User Rule",
					"docstatus":0,
					"idx":sr,
					"parent":report.name,
					"parentfield":"select_allowed_user",
					"parenttype":"Hns Report Choice Details",
					"user_name":i
				})
				sr += 1
    
def add_role_list(report,allowed_role_list):
	report.select_allowed_role = []

	if allowed_role_list:
		if frappe.db.exists("User Role",{"parent": report.name}):
			frappe.db.delete("User Role",{"parent": report.name})
	
		ar = allowed_role_list.split(",")	
		sr = 1		
		for i in ar:					
			if i:
				report.append("select_allowed_role",{
					"doctype": "User Role",
					"docstatus":0,
					"idx":sr,
					"parent":report.name,
					"parentfield":"select_allowed_role",
					"parenttype":"Hns Report Choice Details",
					"role":i
				})
				sr += 1

def add_column_list(report,item):

	
	mgrp_field = ""

	for i in item:
		if i.get("show_column") and (i.get("group") is None or i.get("group") == ""):
			if i.get("fieldtype") not in ["Float","Int","Currency"]:
				mgrp_field = i.get("fieldname")
			break
				

	for i in item:

		if not i.get("label"):
			continue

		report.append("items",{
			"label":i.get("label"),
			"fieldname":i.get("fieldname"),
			"fieldtype":i.get("fieldtype"),
			"show_column":i.get("show_column"),
			"total":i.get("total"),
			"width":i.get("width"),
			"align":i.get("align"),
			"group":i.get("group"),
			"decimal":i.get("precision"),
			"options":i.get("options"),
			"group_show_on":mgrp_field or i.get("group_show_on") if i.get("group") is not None and len(i.get("group"))>0 else "",
			"sort":i.get("sort"),
			"sort_by":i.get("sort_by") or "ascending",
			"ref_doctype":i.get("doctype") or "",
			"link_field": json.dumps(i.get("link_field")) if isinstance(i.get("link_field"),dict) else i.get("link_field") or "", #i.get("link_field") or "",
   			"pivot_area":i.get("pivot_area"),
      		"summary_type":i.get("summary_type"),
      		"date_format":i.get("date_format"),
        	"is_unique_pivot_col":i.get("pivot_unique_col"),
			"color":i.get("color"),
   			"expression_editor":i.get("expression_editor"),
		})


		
def get_col_list(report_data,report,base_report_name,df_column=[]):
	
	tot_list = ""
	grp1 = ""
	grp2 = ""
	merge = "merged"
	tmp_columns = []
	group_show_on = ""
	mshow_col_tot = 0
	mshow_col_fld = ""
	mshow_field_list = []
	mreport_mode = ""
	mcustom_field = []
	hide_report_total = 0

	aReport_Data = frappe.db.sql(f"""
        select h.report_mode,h.additional_fields,h.join_table,h.preset_filters,h.group_page_eject,
        h.remove_zero_row_total,h.remove_zero_col_total,h.enable_aging,
        h.aging_range,h.value_field_for_aging,h.date_field_for_aging,h.reference_date,h.aging_days_field,
        h.aging_column_prefix,h.insert_after_aging,h.hide_report_total,d.*
		from `tabHns Report Choice Details` h
		inner join `tabHns Report Choice Details Items` d on h.name=d.parent
		where h.variant ='{base_report_name}'
		and h.report_name = '{report}'
		order by d.idx""",as_dict=1 
	)
		
	report_custom_columns = []
	pivot_data = []
	pivot_row = []
	pivot_unique_data = []
	pivot_column = []
	pivot_calcu = {}
	pivot_args = []
	pivot_total = False
	remove_zero_row_total = True
	remove_zero_col_total = True
	mdate_formate = {}
	rep_grp_list = [] 
	rep_grp_total = []
	rep_col_calc_list = {}
	txt_totals_list = {}
	rep_field_color = {}
	def_color = ["green","blue","maroon","purple","cyan","magenta","bold","orange"]
	running_field = ""
	#Cross Tab specific
	cross_group_field = ""
	cross_row_fields = []
	cross_column_fields = []
	cross_value_field = ""
	cross_add_row_total = False
	cross_add_col_total = False
	cross_decimal = 2
 
	aging_details = {}
	aging_col = []
	
	if aReport_Data:
		grp_sort = sorted(aReport_Data, key=lambda x: x["group"])
		rep_grp_list = [i.fieldname for i in grp_sort if i.group]
		# frappe.log_error(f"234 {type(aReport_Data)}",aReport_Data)
		if aReport_Data[0]["enable_aging"] and aReport_Data[0]["aging_range"] and aReport_Data[0]["value_field_for_aging"] and (aReport_Data[0]["aging_days_field"] or aReport_Data[0]["date_field_for_aging"]):
			aging_details.update(
				{
					"aging_range":aReport_Data[0]["aging_range"],
					"value_field_for_aging":aReport_Data[0]["value_field_for_aging"],
					"date_field_for_aging":aReport_Data[0]["date_field_for_aging"],
					"aging_days_field":aReport_Data[0]["aging_days_field"],
					"reference_date":aReport_Data[0]["reference_date"],
					"aging_column_prefix":aReport_Data[0]["aging_column_prefix"],
					"insert_after_aging":aReport_Data[0]["insert_after_aging"]
				}
			)   	
			


		for i in aReport_Data:
			field_asc_desc = ""
			mreport_mode = i.report_mode
    
			if i.sort_by:
				if i.sort_by == "descending":
					field_asc_desc = "-"
			
			if i.report_mode and i.idx == 1:
				if i.report_mode == "Details+Summary":
					merge = merge + "~show_report_summary"
				if i.report_mode == "Only Summary":
					merge = merge + "~only_report_summary"
					

			if i.group_page_eject and i.idx == 1:
				merge = merge + "~group_page_eject"
    
			if i.hide_report_total:
				hide_report_total = i.hide_report_total
			
			if i.group == "1":
			
				grp1 = i.fieldname
				# group_show_on = i.group_show_on
				if mreport_mode == "Only Summary":
					group_show_on = i.fieldname
					mshow_col_fld = i.fieldname
     
				if not i.total:
					merge = merge + "~no_totals"
			

			if i.group == "2":
				grp2 = i.fieldname								
				if not i.total:
					merge = merge + "~no_sub_totals"
     
			if i.group:     
				rep_grp_total.append(i.fieldname) if i.total else ""
				rep_field_color[i.fieldname] = i.color if i.color else def_color[len(rep_field_color)]
    
			if i.color:
				rep_field_color[i.fieldname] = i.color
    
			a_dict = {
				'fieldname': i.fieldname,
				'id': i.fieldname,
				'label': i.label,
				'fieldtype': i.fieldtype,
				'align': i.align,
				'width': i.width,
				'ar_index':1
			}

			if i.show_column and i.group == "":
				mshow_col_tot += 1
				if mshow_col_tot == 1 and mreport_mode != "Only Summary":
					mshow_col_fld = i.fieldname
					if not group_show_on:
						group_show_on = i.fieldname
			# if not (i.show_column or i.group == "1"  or i.group == "2"):
			# 	mshow_field_list.append(i.fieldname)
				# del report_data[i.fieldname]
			if not i.show_column or i.group:
				a_dict["hidden"] = 1
				if mreport_mode == "Only Summary" and i.group:
					if i.group==  "1":
						a_dict["hidden"] = 0
				
					
			if i.fieldtype in ["Float","Int","Currency"]:
				a_dict["precision"] = i.decimal
				if i.total:
					tot_list = tot_list + i.fieldname +','
					rep_col_calc_list[i.fieldname] = i.summary_type or "sum"
			if i.total and i.fieldtype not in ["Float","Int","Currency"] and i.summary_type and i.summary_type not in ["sum","avg"]:
				txt_totals_list[i.fieldname] = i.summary_type

			if i.fieldtype in ["Link","Dynamic Link","Currency"]:
				a_dict["options"] = i.options
			if i.link_field:
				a_dict["doctype"] = i.ref_doctype
				a_dict["link_field"] = frappe.parse_json(i.link_field) if isinstance(i.link_field, str) else i.link_field
				report_custom_columns.append(a_dict)
    
			if mreport_mode == "Cross Tab":
				if i.pivot_area == "Row" and i.show_column:
					if i.group and i.group == "1":
						cross_group_field = i.fieldname
						cross_add_col_total = True if i.total else False
					else:
						cross_row_fields.append(i.fieldname)
				elif i.pivot_area == "Column":
					a_dict["hidden"] = 1
					cross_column_fields.append(i.fieldname)
				elif i.pivot_area == "Value":
					a_dict["hidden"] = 1
					cross_value_field = i.fieldname
					cross_add_row_total = True if i.total else False
					cross_decimal = i.decimal if i.fieldtype in ["Float","Int","Currency"] else 2
				else:
					a_dict["hidden"] = 1
			if mreport_mode == "Pivot":
       
				remove_zero_row_total = True if i.remove_zero_row_total else False
				remove_zero_col_total = True if i.remove_zero_col_total else False
        
				if i.pivot_area == "Value":
					a_dict["hidden"] = 1
					pivot_data.append(i.fieldname)
					pivot_calcu[i.fieldname] = i.summary_type or "sum"
				elif i.pivot_area == "Column":
					if i.total:
						pivot_total = True
					a_dict["hidden"] = 1
					pivot_column.append(i.fieldname)
				elif i.pivot_area == "Row" and i.show_column:
					pivot_row.append(i.fieldname)
					if i.fieldtype not in ["Float","Int","Currency","Percent","Check","Duration","HTML"] and i.is_unique_pivot_col:
						pivot_unique_data.append(i.fieldname)
				else:
					a_dict["hidden"] = 1
			if i.fieldtype in ["Data","Date","Datetime"]:
				if i.date_format and (i.pivot_area or i.show_column or i.group):
					a_dict["fieldtype"] = "Data"
					mdate_formate[i.fieldname] = i.date_format
     				
			if i.expression_editor:
				mcustom_field.append({
					"fieldname":i.fieldname,
					"expression_editor":i.expression_editor
				})
    
			if i.running_balance_based_on and i.fieldname:
					running_field = f"{i.running_balance_based_on},{i.fieldname}"
     
			tmp_columns.append(a_dict)

			if aging_details and aging_details.get("insert_after_aging") == i.fieldname:
				label,bins= get_aging_col(aging_details.get("aging_range"),aging_details.get("aging_column_prefix"))
				ag_col = gen_aging_col(label,i.width,i.fieldtype,i.align,i.decimal)
				for a in ag_col:
					tmp_columns.append(a)
					rep_col_calc_list[a.get("fieldname")] = i.summary_type or "sum"
		
		report_data = add_custom_column_data(report_custom_columns,report_data)	

		if mreport_mode == "Only Summary":
			if not group_show_on and (grp2 or grp1):
				group_show_on = grp2 if grp2 else grp1
				mshow_col_fld = grp2 if grp2 else grp1
				midx_flag = False

				for tc in tmp_columns:
					if tc.get("fieldname") == group_show_on:
						tc["hidden"] = 0
						tc["ar_index"] = 0
						midx_flag = True
						break
				if midx_flag:
					tmp_columns = multikeysort(tmp_columns, ["ar_index"])					
					# del tmp_columns["ar_index"]
		# print("Line 302 ",mshow_col_fld)
		if mshow_col_tot:
			merge = merge + f"~formatter_col:{mshow_col_tot}~formatter_fld:{mshow_col_fld}"			

		ord_data_fld = []
		# print("Line 216",grp1)
		mno_grp_tot = "~no_sub_totals"
		if grp1:
			# ord_data_fld = ord_data_fld + f"'{grp1}'," #sorted(report_data , key=lambda item: (item[grp1],item[grp2]))
			ord_data_fld.append(field_asc_desc+grp1)
			mno_grp_tot = ""
		# print("Line 222",grp1)	
		if grp2:
			#ord_data_fld =  ord_data_fld + f"'{grp2}'," #sorted(report_data , key=lambda item: item[grp1])		
			ord_data_fld.append(field_asc_desc+grp2)
			mno_grp_tot = ""

		merge = merge + mno_grp_tot
		# print("Line 228",grp1)
		field_ord_list = frappe.db.get_all("Hns Report Choice Details Items",filters={"parent":i.parent,"sort":["is", "set"]},fields=["fieldname","sort","sort_by"],order_by="sort")
		
		if field_ord_list:
			for f in field_ord_list:
				field_asc_desc = ""
				if f.sort_by:
					if f.sort_by == "descending":
						field_asc_desc = "-"
				ord_data_fld.append(field_asc_desc+f.fieldname)

		rep_data = report_data
  
		if mreport_mode == "Pivot":
			pivot_args.append(
				{
					"values":pivot_data,
					"row":pivot_row,
					"columns":pivot_column,
					"aggfunc":pivot_calcu,
     				"sort":ord_data_fld,
					"margin":pivot_total,
					"remove_zero_row_total":remove_zero_row_total,
					"remove_zero_col_total":remove_zero_col_total,
					"date_formate_change":mdate_formate,
					"pivot_unique_data":pivot_unique_data
				}
			)
		elif mreport_mode == "Cross Tab":
			pivot_args.append(
				{
					"group_field":cross_group_field,
					"row_fields":cross_row_fields,
					"column_fields":cross_column_fields,
					"value_field":cross_value_field,
					"add_row_total":cross_add_row_total,
					"add_col_total":cross_add_col_total,
     				"decimal":cross_decimal
				}
			)
		else:
			if df_column:
				if isinstance(df_column,str):
					df_column = json.loads(df_column)
     
				for i in df_column:
					if 	i.get("ar_index") == 0:
         
						if i.get("fieldtype") in ["Float","Int","Currency"]:
							i['precision'] = i.pop('decimal')
               
						rep_col_calc_list[i.get("fieldname")] = i.get("summary_type") or "sum"
						if i.get("color"):
							rep_field_color[i.get("fieldname")] = i.get("color")
						tmp_columns.append(i)
						tot_list = tot_list + i.get("fieldname") +','      
      
			pivot_args.append(
				{
					"group_show_on":group_show_on,
					"rep_grp_list":rep_grp_list,
					"rep_grp_total":rep_grp_total,
					"rep_col_calc_list":rep_col_calc_list,
					"rep_field_color":rep_field_color,
					"date_formate_change":mdate_formate,
					"report_mode":mreport_mode,
					"txt_totals_list":txt_totals_list,
					"running_field":running_field,
					"aging_details":aging_details,
     				"hide_report_total": hide_report_total
				}
			)

		pivot_args[0]["custom_field"] = mcustom_field

		if mcustom_field:
			if rep_data:
				r_data = [dict(d) for d in rep_data]
				ar_df = pd.DataFrame(r_data).fillna("")  	
				df = add_custom_field(ar_df,mcustom_field)
				rep_data = df.to_dict(orient="records")
			else:
				rep_data = []
    
		if ord_data_fld:
			rep_data = multikeysort(rep_data, ord_data_fld)
		
		# frappe.log_error("Report Data Before Date Formate Change:",f"{rep_data}\n {ord_data_fld}")
		# if mreport_mode != "Pivot":
		# 	report_data = date_formate_change(mdate_formate,report_data)		

		return rep_data,f"{merge},{grp1},{grp2},{group_show_on},{tot_list[0:-1]}",tmp_columns,pivot_args
	else:
		return report_data,"",tmp_columns,pivot_args

@frappe.whitelist()
def get_detail(report,base_report,is_filter=False):		
	add_filter = ""
	if is_filter:
		add_filter = " and ifnull(d.add_filter,0) = 1 "

	aReport_Detail = frappe.db.sql(f"""select h.name,d.total,d.fieldname,d.label,d.group,d.sort,d.sort_by,d.ref_doctype,d.link_field,d.fieldtype,d.options,d.ref_doctype,
		h.report_mode,h.group_page_eject,h.allowed_user_list,h.allowed_role_list,h.sort_order,h.report_parameters,h.formatting_parameters,h.additional_fields,
  		h.preset_filters,h.report_list_separator,h.remove_zero_row_total,h.remove_zero_col_total,
		d.pivot_area,d.summary_type,d.date_format,d.is_unique_pivot_col,d.color,d.expression_editor,h.join_table,h.hide_report_total
		from `tabHns Report Choice Details` h
		inner join `tabHns Report Choice Details Items` d on h.name=d.parent
		where h.variant ='{base_report}'
		and h.report_name = '{report}'		
		{add_filter}
		order by d.idx""",as_dict=1 )
	if aReport_Detail:
		return aReport_Detail	
	else:
		return {}

def default_report_choice(report_column,report,base_report_name):
	if not frappe.db.exists("Hns Report Choice Details",{"report_name":report,"variant":base_report_name}):
		doc = frappe.get_doc(
			{
				"doctype": "Hns Report Choice Details",
				"report_name": report,
				"report_choice": base_report_name,
				"variant": base_report_name,
				"report_mode" : "Details",
				"enabled":1
			}
		)
		doc.insert(ignore_permissions=True)
		frappe.db.commit()
		add_default_column(doc,report_column)
	else:
		rep_id = frappe.db.get_all("Hns Report Choice Details",{"report_name":report},["name"])		
		if rep_id:
			for i in rep_id:
				doc = frappe.get_doc("Hns Report Choice Details",i.name)
				add_default_column(doc,report_column)

def add_default_column(doc,report_column):
    
	mgrp_field = ""
 
	for i in report_column:
		if i.get("show_column") and (i.get("group") is None and i.get("group") == ""):
			mgrp_field = i.get("fieldname")
			break

	flag = False

	for i in report_column:
		if i.get("ar_index") == 0: continue
		if not frappe.db.exists("Hns Report Choice Details Items",{"fieldname":i.get("fieldname"),"parent":doc.name}):

			flag = True
			doc.append("items",{
				"label":i.get("label"),
				"fieldname":i.get("fieldname"),
				"fieldtype":i.get("fieldtype"),
				"show_column":i.get("show_column"),
				"total":i.get("total") if i.get("group") is not None and len(i.get("group"))>0 or i.get("fieldtype") in ["Float","Int","Currency"] else 0,
				"width":i.get("width"),
				"align":i.get("align"),
				"group":i.get("group"),
				"decimal":i.get("decimal"),
				"options":i.get("options"),
				"ref_doctype":i.get("ref_doctype"),
				"link_field":i.get("link_field"),
				"group_show_on":mgrp_field or i.get("group_show_on") if i.get("group") is not None and len(i.get("group"))>0 else ""				
			})

	if flag:
		doc.save()	
		frappe.db.commit()


def df_column(fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1,ar_index=1,ref_doctype="",link_field=""): 
	tmp_columns = [
		{
			'fieldname': fieldname,
			'label': _(label),
			'fieldtype': fieldtype,
			'align': align,
			'width': width,
			'options':options,
			'decimal': precision,
			'show_column':show_column,
			"total":total if len(group)>0 or fieldtype in ["Float","Int","Currency"] else 0,
			'group':group,
			'ar_index':ar_index,
			'ref_doctype':ref_doctype,
			'link_field':link_field
		},
	]
	return tmp_columns

def cmp(a, b):
    try:
        return (a > b) - (a < b)
    except TypeError:
        return -1

def multikeysort(data, columns, functions={}, getter=itemgetter):
    """Sort a list of dictionary objects or objects by multiple keys bidirectionally.

    Keyword Arguments:
    data -- A list of dictionary objects or objects
    columns -- A list of column names to sort by. Use -column to sort in descending order
    functions -- A Dictionary of Column Name -> Functions to normalize or process each column value
    getter -- Default "getter" if column function does not exist
              operator.itemgetter for Dictionaries
              operator.attrgetter for Objects		  
    
	
	Example:
		# Sort by class and grade descending, case sensitive
		'-grade' is descending order
		'grade' is ascending order
		ex1 = multikeysort(students, ['class', '-grade'])

		# Sort by class and grade descending, case insensitive
		get_class = compose(itemgetter('class'), methodcaller('lower'))
		get_grade = compose(itemgetter('grade'), methodcaller('lower'))

		ex1 = multikeysort(students, ['class', '-grade'],{'class':get_class,'grade':get_grade})

	"""

    comparers = []
    for col in columns:
        column = col[1:] if col.startswith('-') else col
        if not column in functions:
            functions[column] = getter(column)
        comparers.append((functions[column], 1 if column == col else -1))

    def comparer(left, right):
        for func, polarity in comparers:
            result = cmp(func(left), func(right))
            if result:
                return polarity * result
        else:
            return 0
    return sorted(data, key=cmp_to_key(comparer))

def compose(inner_func, *outer_funcs):
     """Compose multiple unary functions together into a single unary function"""
     if not outer_funcs:
         return inner_func
     outer_func = compose(*outer_funcs)
     return lambda *args, **kwargs: outer_func(inner_func(*args, **kwargs))

@frappe.whitelist()
def get_tot_col(report,base_report):

	cnt = frappe.db.sql(f"""select count(d.name) cnt from `tabHns Report Choice Details Items` d
		inner join `tabHns Report Choice Details` h on d.parent=h.name
		where h.report_name = '{report}'
		and h.variant = '{base_report}'
		and d.show_column = 1
	""",pluck=True)	

	fld = frappe.db.sql(f"""select d.fieldname cnt from `tabHns Report Choice Details Items` d
		inner join `tabHns Report Choice Details` h on d.parent=h.name
		where h.report_name = '{report}'
		and h.variant = '{base_report}'
		and d.show_column = 1
		order by d.idx
		limit 1
	""",pluck=True)

	cnt = cnt if cnt else 0
	fld = fld if fld else ""

	return cnt[0],fld[0]
	
def date_formate_change(mdate_formate,report_data,mMonth_Col={}):
	try:    
		if mdate_formate:
			entity_periodic_data =  frappe._dict()
			for r in report_data:
				for k,v in mdate_formate.items():					
					# print("Line 503",r.get(k))
					dt = getdate(r.get(k))
					# print("Line 504",dt)
					match v:
						case "Day":							
							r[k] = dt.day						
						case "Week":
							year, week, _ = dt.isocalendar()
							r[k] = f'W{week:02d}'
						case "Month":
							r[k] = dt.month
						case "Quarter":
							shifted_month = (dt.month - 4) % 12 + 1
							quarter = (shifted_month - 1) // 3 + 1
							r[k] = f'Q{quarter}'
						case "Year":
							r[k] = dt.year       
						case "Month of Year":
							r[k] = dt.strftime("%Y-%m") #dt.strftime(date_formate_strftime("Month of Year"))
							entity_periodic_data.setdefault(k,r[k])
							mMonth_Col[dt.strftime("%Y-%m")] = dt.strftime(date_formate_strftime("Month of Year"))
						case "Month(Short Name) of Year":
							# print("Line 526",dt.strftime(date_formate_strftime("Month(Short Name) of Year")))
							r[k] = dt.strftime("%Y-%m") #dt.strftime(date_formate_strftime("Month(Short Name) of Year"))
							entity_periodic_data.setdefault(k,r[k])
							mMonth_Col[dt.strftime("%Y-%m")] = dt.strftime(date_formate_strftime("Month(Short Name) of Year"))
						case "Month(Full Name) of Year":
							r[k] = dt.strftime("%Y-%m") #dt.strftime(date_formate_strftime("Month(Full Name) of Year"))
							entity_periodic_data.setdefault(k,r[k])
							mMonth_Col[dt.strftime("%Y-%m")] = dt.strftime(date_formate_strftime("Month(Full Name) of Year"))
						case "Quarter of Year":
							shifted_month = (dt.month - 4) % 12 + 1
							quarter = (shifted_month - 1) // 3 + 1
							fiscal_year = dt.year if dt.month >= 4 else dt.year - 1
							r[k] = f'{fiscal_year}-Q{quarter}'
						case "Week of Year":
							year, week, _ = dt.isocalendar()
							r[k] = f"{year}-W{week:02d}"
						case "Day-Month-Year":
							r[k] = dt.strftime(date_formate_strftime("Day-Month-Year"))
							entity_periodic_data.setdefault(k,r[k])
	except Exception as e:	
		pass
		# frappe.msgprint(("Date Formate Change failed") + f": {e!s}")
		
	return report_data,mMonth_Col


def pivot_date_formate_change(df,mdate_formate):
	import pandas as pd
	fmt = ""
	month_ord_fmt = {}
	try:    
		if mdate_formate:
			
			for k,v in mdate_formate.items():
				# dt = getdate(r.get(k))	
				dt = pd.to_datetime(df[k], dayfirst=True, errors="raise")	
				match v:
					case "Day":
						df[k] = dt.dt.day
					case "Week":
						df[k] = dt.dt.strftime("W%V")
					case "Month":
						df[k] = dt.dt.month
					case "Quarter":
						df[k] = fiscal_quarter(dt)
					case "Year":
						df[k] = dt.dt.year
					case "Month of Year":
						df[k] = dt.dt.strftime("%m-%Y")
					case "Month(Short Name) of Year":
						df[k] = dt.dt.strftime("%b-%Y")
					case "Month(Full Name) of Year":
						df[k] = dt.dt.strftime("%B-%Y")
					case "Quarter of Year":
						df[k] = fiscal_quarter(dt,"FQ")
					case "Week of Year":
						df[k] = dt.dt.strftime("%Y-W%V")
					case "Day-Month-Year":
						df[k] = dt.dt.strftime("%d-%b-%Y")

	except Exception as e:	
		pass
		# frappe.msgprint(("Date Formate Change failed") + f": {e!s}")
		
	return df

def fiscal_quarter(dt,mode="Q", start_month=4):
	shifted = (dt.dt.month - start_month) % 12 + 1
	fq = ((shifted - 1)//3) + 1
	if mode == "FQ":
		fy = dt.dt.year.where(dt.dt.month >= start_month, dt.dt.year - 1)
		return fy.astype(str) + '-Q' + fq.astype(str)
	else:
		return 'Q' + fq.astype(str)


def date_formate_strftime(formate):
	match formate:
		case "Month of Year":
			return '%m-%Y'
		case "Month(Short Name) of Year":
			return '%b-%Y'
		case "Month(Full Name) of Year":
			return '%B-%Y'
		case "Day-Month-Year":
			return '%d-%b-%Y'
		case _:
			return ''
		

def get_aging_col(aging_range,prefix=""):

		clean_bins = tuple(int(b) for b in aging_range.split(",") if b != 0)
				
		bins = [-1] + list(clean_bins) + [float("inf")]
			
		labels = []
		prev = 0
		for b in clean_bins:
			if prefix:       
				labels.append(f"{prefix}_{prev}_{b}")
			else:
				labels.append(f"{prev}_{b}")
			prev = int(b) + 1

		if prefix:
			labels.append(f"{prefix}_{clean_bins[-1]}_above")
		else:
			labels.append(f"{clean_bins[-1]}_above")

		return labels,bins


def gen_aging_col(aging_ccolumn,width,fieldtype,align,precision):
	aging_col = []
	for field in aging_ccolumn:
		
		aging_col.append(
			{
				'fieldname': field.lower(),
				'id': field.lower(),
				'label': field.replace("_", "-").title(),
				'fieldtype': fieldtype,
				'align': align,
				'width': width,
				'precision':precision,
				'ar_index':0	
			}
		)
	return aging_col