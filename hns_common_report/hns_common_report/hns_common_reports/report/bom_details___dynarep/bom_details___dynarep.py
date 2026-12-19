# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 10 Jun 26
# View base implemented
# 09 Dec 25
# external doctype join function added
# ver 07 dec 24
# fields updated for null value bug
# ver 15 nov 24 akb
#==========================================
import frappe
import frappe.utils
from frappe.core.doctype.report import report 
report_columns = None
report_data  = None
report_header = 'Ledger '
chart = None
report_card_summary = None
from hns_common_report.utils.report import hns_common_report as hns


def execute(filters=None):

	mreport_name ='BOM Details - DynaRep'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None


	mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice
	mfilt_doc_status = "" if filters.filt_doc_status == None else filters.filt_doc_status
	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice


	mfilt_mode = '' if filters.filt_mode == None else filters.filt_mode
	mfilt_mode =  ", ".join([f"'{code}'" for code in mfilt_mode])
	where_item_group = f" and x.item_group in ({mfilt_mode}) "  if mfilt_mode else ""


	###mfilt_account = ", ".join([f"'{code}'" for code in mfilt_account])
	if mfilt_doc_status == "Active+Default" :
		where_doc_status = f" and x.is_active = 1 and x.is_default = 1 "  if mfilt_doc_status else ""
	elif mfilt_doc_status == "Active" :
		where_doc_status = f" and x.is_active = 1  "  if mfilt_doc_status else ""
	elif mfilt_doc_status == "Default" :
		where_doc_status = f" and x.is_default = 1 "  if mfilt_doc_status else ""
	elif mfilt_doc_status == "Non Active and Non Default" :
		where_doc_status = f" and x.is_active = 0 and x.is_default = 0 "  if mfilt_doc_status else ""
	elif mfilt_doc_status == "Non Active but Default" :
		where_doc_status = f" and x.is_active = 0 and x.is_default = 1 "  if mfilt_doc_status else ""
	else : 
		where_doc_status = ""

	mfilt_item = '' if filters.filt_item == None else filters.filt_item
	mfilt_item =  ", ".join([f"'{code}'" for code in mfilt_item])
	where_item = f" and x.item in ({mfilt_item}) "  if mfilt_item else ""

	mfilt_ingradient_item = '' if filters.filt_ingradient_item == None else filters.filt_ingradient_item
	mfilt_ingradient_item =  ", ".join([f"'{code}'" for code in mfilt_ingradient_item])
	where_ingradient_item = f" and x.item_code in ({mfilt_ingradient_item}) "  if mfilt_ingradient_item else ""


	mfilt_ingradient_group = '' if filters.filt_ingradient_group == None else filters.filt_ingradient_group
	mfilt_ingradient_group =  ", ".join([f"'{code}'" for code in mfilt_ingradient_group])
	where_ingradient_group = f" and x.item_group in ({mfilt_ingradient_group}) "  if mfilt_ingradient_group else ""

	mcompany = '' if filters.company == None else filters.company
	where_company = f" and company = '{mcompany}' " if mcompany else ""

	where_date =  f" and  creation >= '{mfilt_fdat}' and creation <='{mfilt_tdat}' " if mfilt_fdat else ""
	where_other = where_doc_status + where_item_group + where_item + where_ingradient_item + where_ingradient_group + where_company



	# ... (previous code remains unchanged) date_format(x.transaction_date,'%d-%b-%y')


	sql_report_data = None

	sql_report_data =f" select * "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
     						f"from HnsView_bom_item_BOM_Details_DynaRep as x" \
						+hns.add_join_table(filters.filt_repo_choice)+ f" \
						where 1=1 "+ where_date+ where_other \
						+ hns.set_preset_filters(filters.filt_repo_choice) + hns.add_custom_filters(report_name,filters)
							
	sql_report_data=sql_report_data
		
	if mfilt_repo_choice == "BOM Ingradient Details" :
		sql_report_data = sql_report_data + f" order by x.name,x.item,x.idx " 


	sql_data = sql_report_data
	#frappe.msgprint(msg=f"data-11 = {sql_report_data}",title='debug' )
	det_report_data = frappe.db.sql(sql_data, as_dict=True);

	hns.show_report_query(report_name,sql_data) 

	for row in det_report_data :
		if row.get('is_active')== 1:
			row.update({'is_active':'Yes'})
		else:
			row.update({'is_active':'No'})
		
		if row.get('is_default')== 1:
			row.update({'is_default':'Yes'})
		else:
			row.update({'is_default':'No'})        

			
			
	report_data = det_report_data
	col_string = []
	col_string = col_string+hns.set_df_column("item_group","Item Group","Data",'left',100,0,"",0)

	col_string = col_string+hns.set_df_column("item_name","Group <br> To Produce Item Name <br> Qty","Link",'left',100,0,"Item",1)

	col_string = col_string+hns.set_df_column("is_active","Active BOM","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("is_default","Default BOM","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("allow_alternative_item","Allow Alt Item","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("project","Project","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("currency","Currency","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("idx","Idx","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("ingradients","Ingradients Name","Data",'left',150,0,"",1)

	col_string = col_string+hns.set_df_column("ingradient_bom_no","Ingradient BOM Code","Link",'left',75,0,"BOM",0)
	col_string = col_string+hns.set_df_column("description","Description","Data",'left',150,0,"",0)
	###col_string = col_string+hns.set_df_column("image","Image","Image",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("ingradient_qty","To Consume Qty","Float",'right',110,2,"",1)
	col_string = col_string+hns.set_df_column("ingradient_uom","UOM","Data",'left',150,0,"",1)
	col_string = col_string+hns.set_df_column("rate_company_currency","Comp.Currency","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("has_variants","Consume Item Variants","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("name","BOM Code","Link",'left',200,0,"BOM",1)

	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1
			
	result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
	return result			
			
			

