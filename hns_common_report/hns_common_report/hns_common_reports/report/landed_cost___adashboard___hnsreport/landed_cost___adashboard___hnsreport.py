# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# ver 09 jan 25
# fields updated for null value bug
#==========================================
global mfilt_repo_type,mcolor1,mfilt_fdat,mfilt_tdat,create_cols,col,vgrp_main_data,vgrpsub_main_data,vgrpsubsub_main_data,add_column1,col_string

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

	mreport_name= 'Landed Cost - aDashboard - HnsReport'
	report_name= mreport_name

	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None

	mfilt_doc_type ='Purchase Order' if filters.filt_doc_type == None else filters.filt_doc_type
	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat
	mfilt_company = ''  if filters.company == None else filters.company

	mfilt_repo_choice = "Date Wise Purchase Receipt"

	mfilt_supplier = '' if filters.filt_supplier == None else filters.filt_supplier
	mfilt_supplier = ", ".join([f"'{code}'" for code in mfilt_supplier])
	where_supplier =  f" and  a.supplier IN ({mfilt_supplier})" if mfilt_supplier else ""

	where_other = where_supplier

	###rappe.msgprint(msg=f"data-16 = {where_other}",title='debug' )
					
	where_date =  f" and a.company = '{mfilt_company}' and  a.posting_Date >= '{mfilt_fdat}' and a.posting_Date <='{mfilt_tdat}' " if mfilt_fdat else ""



	# ... (previous code remains unchanged)

	#========================== START PERFORMANCE LOG 
	# log_report_header = report_name
	# mfilt_user = '' if filters.filt_user == None else filters.filt_user
	# msession_id = frappe.utils.nowtime()[0:5]
	# muser_name = frappe.session.user
	# #where_cond = user_cond+except_cond
	# mstart_time = frappe.utils.now()
	# log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mfilt_repo_choice,\
	# 										"session_milestone":"00-Start","remark":"period dates thru api","filter_condition":"",\
	# 										"session_id":msession_id,"user_name":muser_name})
	# log_data.insert()
	# frappe.db.commit() 
	#========================== END  PERFORMANCE LOG 


	sql_report_data = None


	sql_report_data =f" select distinct a.name grn_no,a.supplier_name,a.rounded_total grn_amt_usd,a.base_rounded_total grn_amt_inr,\
					a.supplier_delivery_note,b.purchase_invoice_no,b.prninv_amt_usd,b.prninv_amt_inr,b.bill_no,date_format(b.bill_date,'%d-%b-%Y') bill_date\
					,boe_no,boe_amt,c.assessable_value,c.customs_duty,c.total_taxable_value,c.total_taxes,e.account,c.boe_doc_no,c.boe_doc_dt\
					from `tabPurchase Receipt` a\
					left join (select bb.name purchase_invoice_no,bb.rounded_total prninv_amt_usd,\
								bb.base_rounded_total prninv_amt_inr, bb.bill_no, bb.bill_date, \
								aa.purchase_receipt \
								from `tabPurchase Invoice Item` aa \
								left join `tabPurchase Invoice` bb on aa.parent = bb.name \
								where bb.docstatus != 2  and bb.is_return = 0 and bb.custom_is_credit_note = 0 ) b on a.name=b.purchase_receipt \
					left join (select aa.name boe_no,aa.purchase_invoice,aa.total_taxable_value boe_amt ,\
								bb.assessable_value,bb.customs_duty,aa.total_taxable_value , aa.total_taxes, \
								bill_of_entry_no boe_doc_no, date_format(bill_of_entry_date,'%d-%b-%Y') boe_doc_dt \
								from `tabBill of Entry` aa \
								left join (select parent,sum(assessable_value)  assessable_value,sum(customs_duty) customs_duty \
								from `tabBill of Entry Item` group by parent) bb on aa.name=bb.parent \
								where docstatus != 2 ) c on b.purchase_invoice_no = c.purchase_invoice \
					left join `tabPurchase Receipt Item` d on a.name=d.parent \
					left join `tabWarehouse` e on d.warehouse = e.name \
					where a.docstatus != 2 and a.is_return = 0 \
					"+ where_date+ where_other


	sql_data = sql_report_data+ ' order by grn_no'

	# frappe.throw(msg=f"data-104 = {sql_data}",title='debug' )

	det_report_data = frappe.db.sql(sql_data, as_dict=True);

	###frappe.msgprint(msg=f"data-104 = {det_report_data}",title='debug' )



	###================================================================================================================
	###Referance Data Dictionery Creation and linking =================================================================
	###================================================================================================================
	data1 =[]
	column_dict=[]
	create_cols=[]
	col_string=[]

	report_sql2=  f"select b.name lcv_no,\
					receipt_document,expense_account,sum(base_amount) as exp_amount\
					from `tabLanded Cost Taxes and Charges`a\
					left join `tabLanded Cost Voucher` b on a.parent=b.name\
					left join `tabLanded Cost Purchase Receipt` c on b.name=c.parent\
					where b.docstatus != 2 and b.posting_date>='{mfilt_fdat}' and b.posting_date<='{mfilt_tdat}' \
					group by b.name,receipt_document,expense_account"


	report_sql_data = report_sql2

	report_data2  = frappe.db.sql(report_sql_data,as_dict=1)

	main_report_data = report_data2

	def create_cols(fld_name,fld_label,fld_type,align,width,precision=2,fld_opt='') : 
		tmp_columns = [
			{
				'fieldname': fld_name,
				'label': (fld_label),
				'fieldtype': fld_type,
				'align': align,
				'width': width,
				'precision': precision,
				'options':fld_opt
			},
		]
		return tmp_columns
		
	def get_add_column(report_column,column_dict):
		###frappe.msgprint(msg=f"report_column line 57 :  {report_column}      ",title='Debug !!! ' )
		for col in report_column:
			#column_dict = column_dict + create_cols(col,col,'Float','right',150,2)
			column_dict = column_dict + hns.set_df_column(col,col,'Float','right',150,2)
			
		return column_dict
		
		
	col_string = create_cols("receipt_document","Doc no","Data",'left',100)
	col_string = col_string+create_cols("lcv_no","LCV No.","Data",'left',100)
	col_string = col_string+create_cols("exp_amount","Amount","Float",'left',150)

	report_column1 = list(set([d['expense_account'] for d in main_report_data]))
	report_column1 =  sorted(report_column1 , key=lambda item: item[0])

	add_column1 = get_add_column(report_column1,column_dict)


	grp_main = list(set([d.receipt_document for d in main_report_data]))
	for i in sorted(grp_main):
		vgrpsubsub_main_data=i
		reportdetdata = [row for row in main_report_data if row['receipt_document']==vgrpsubsub_main_data]
		
		output = {}
		item_pcs_tot = 0
		for row in reportdetdata:
			output.update({row["expense_account"]: row["exp_amount"]});
			item_pcs_tot = item_pcs_tot + row["exp_amount"]
			
		output.update({"receipt_document":vgrpsubsub_main_data,"exp_amount":item_pcs_tot,"lcv_no":row.lcv_no});
		data1.append(output)

	
	###================================================================================================================
			
	for row in det_report_data :
		for row1 in data1 :
			if row.get('grn_no') == row1.get('receipt_document') :
				row.update(row1)


	det_report_data1 = []
	for row in det_report_data :
		if row.get('lcv_no'):
			det_report_data1.append(row)   

	det_report_data = det_report_data1     
		
	#frappe.msgprint(msg=f"data-104 = {det_report_data}",title='debug' )        
			

			
			

	report_data = det_report_data
	col_string = []
	#col_string = col_string+add_column1
	col_string = col_string+hns.set_df_column("supplier_name","Supplier Name","Data",'left',250)
	col_string = col_string+hns.set_df_column("account","Account","Data",'left',250)
	col_string = col_string+hns.set_df_column("grn_no","Purchase Receipt No.","Data",'left',175)
	col_string = col_string+hns.set_df_column("grn_amt_usd","Purchase Rec.Amt(USD)","Float",'right',150)
	col_string = col_string+hns.set_df_column("grn_amt_inr","Purchase Rec.Amt(INR)","Float",'right',150)

	col_string = col_string+hns.set_df_column("purchase_invoice_no","Purchase Invoice No.","Data",'left',175)
	col_string = col_string+hns.set_df_column("prninv_amt_usd","Purchase Inv Amt(USD)","Float",'right',150)
	col_string = col_string+hns.set_df_column("prninv_amt_inr","Purchase Inv Amt(INR)","Float",'right',150)
	col_string = col_string+hns.set_df_column("bill_no","Supplier Bill No.","Data",'left',175)
	col_string = col_string+hns.set_df_column("bill_date","Supplier Bill Dt.","Data",'left',175)

	col_string = col_string+hns.set_df_column("boe_no","BOE No.","Data",'left',175)
	col_string = col_string+hns.set_df_column("boe_doc_no","BOE Doc.No.","Data",'left',175)
	col_string = col_string+hns.set_df_column("boe_doc_dt","BOE Doc.Dt.","Data",'left',175)
	col_string = col_string+hns.set_df_column("assessable_value","BOE Ass.Value","Float",'right',150)
	col_string = col_string+hns.set_df_column("customs_duty","BOE Custom Duty","Float",'right',150)
	col_string = col_string+hns.set_df_column("total_taxable_value","BOE Taxable Value","Float",'right',150)
	col_string = col_string+hns.set_df_column("total_taxes","BOE Total Taxes","Float",'right',150)

	col_string = col_string+hns.set_df_column("lcv_no","LCV No.","Data",'left',175)
	#col_string = col_string+hns.set_df_column("boe_amt","BOE Amount","Float",'right',150)

	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1

	### Adding Pivote columns to regular colimns=======================================
	col_string= col_string+add_column1

	#hns.gen_default_report_choice(col_string,mreport_name,"Date Wise Purchase Receipt")

	#para = hns.get_report_col_list(report_data,mreport_name,filters.filt_repo_choice)
	#para = hns.get_report_col_list(report_data,mreport_name,mfilt_repo_choice)

	          
	#**************************
	#Report Choice Flow control
	#**************************
	if mfilt_repo_choice :
		#report_data = hns.hns_report_grp_subgrp(para[0],para[1],"","",True)
		#data = para[2],report_data  
		data = col_string,report_data  
	else :
		frappe.msgprint(msg=f" <b>****</b> = Default Report Choice Generation...<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...",title='Alert...!!! ' ) 
			
	#------------ START PERFORMANCE LOG : at Bottom

	# mfilt_period = mfilt_fdat + ' to ' + mfilt_tdat
	# mend_time = frappe.utils.now()
	# mtime_in_seconds = frappe.utils.time_diff_in_seconds(mend_time,mstart_time)
	# log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mfilt_repo_choice,\
	# 													"session_milestone":"99-End","remark":"period dates thru api","filter_condition":mfilt_period,\
	# 													"session_id":msession_id,"user_name":muser_name,"time_secs":mtime_in_seconds})
	# log_data.insert()
	# frappe.db.commit() 
	#------------    	
			
			
			
			
			
			
			

			
			


	return  data
