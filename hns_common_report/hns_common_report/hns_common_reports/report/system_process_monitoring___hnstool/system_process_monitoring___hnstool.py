# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#--------------------------------------
# 15 Jun 26
# Missing Doctype error removed for all reports.
# 04 Jun 26
# Series doctype user wise report added
# 03 Jun 26
# Report options chenged for ease of work 
# 27 may 26
# Process House added
# Solar added
# Jacquard added
# Yarn Domain added
# Trading added
# Combined report development start date
# 16 May 26
# Doctype Wise Data Entry Monitoring - HnsTools
# Data Table Log iDashboard - DynaRep
#======================================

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
    
	#--- filter Variable Processing center:
	mfilt_report_mode = '' if filters.filt_report_mode == None else filters.filt_report_mode
	mfilt_domain = 'Common' if filters.filt_domain == None else filters.filt_domain
	#===

 
 
	#---START Domain App sence
	apps = frappe.db.sql(
		"SELECT app_name FROM `tabInstalled Application`",
		as_dict=True
	)
	app_names = [a["app_name"] for a in apps]

	#frappe.msgprint(msg=f"data-63 = {app_names}",title='debug' )
 
	#=== END Domain App sence
 
 
 
 
	#===================================================================================================
	#--- Report [1]  upto ln-1150
	#===================================================================================================

	if mfilt_report_mode == "System process wise summary" :
		
		report_columns = None
		report_data  = None
		report_header = 'System process wise summary'
		mreport_name = 'System Process Monitoring - HnsTool'
		report_name = mreport_name
		chart = None
		report_card_summary = None
		
		#---START Prepared report removal
		# frappe.db.set_value("Report","System Process Monitoring - HnsTool","prepared_report",0)
		doc = frappe.get_doc("Report",report_name)
		doc.prepared_report = 0
		doc.db_update()
		frappe.db.commit()   
		#===END Prepared report removal
		
  
  
  
		#---23/05/2026
		murl= frappe.utils.get_url()
		report_header = '<b>'+report_name+'</b> <br>' + murl
		#===
		
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice    
		mcompany = '' if filters.company == None else filters.company
		
		earlier_7days = frappe.utils.add_to_date(frappe.utils.now(), days=-7)
		earlier_15days=frappe.utils.add_to_date(frappe.utils.now(), days=-15)
		earlier_7days = frappe.utils.formatdate(earlier_7days, "yyyy-mm-dd")
		earlier_15days = frappe.utils.formatdate(earlier_15days, "yyyy-mm-dd")
		
		###frappe.msgprint(msg=f"data-63 = {earlier_7days}|{earlier_15days}",title='debug' )
		
		
		
		""" #===================================================================================================
		mfilt_account = '' if filters.filt_account == None else filters.filt_account
		mfilt_account = ", ".join([f"'{code}'" for code in mfilt_account])
		where_account =  f" and account IN ({mfilt_account})" if mfilt_account else ""
		
		where_date =  f" and  posting_date >= '{mfilt_fdat}' and posting_date <='{mfilt_tdat}' " if mfilt_fdat else ""
		where_fdat_ob = f" and  posting_date < '{mfilt_fdat}' " if mfilt_fdat else ""
		""" #===================================================================================================
		
		
		
		#--
		mreport_choice_details = ''
		mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
		if mrep_choi :
			mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
		else :
			#=============================================================
			#repo_choices = 'Creation Date,Journal Entry Analysis,Trading - Creation Date,Yarn - Creation Date,Solar - Creation Date,Process House - Creation Date,Jacquard - Creation Date, User Wise,Series User Wise,Texurizing - Creation Date'            
			repo_choices = 'Creation Date,Journal Entry Analysis,User Wise'            
			#-------          
			mreport_choice_details = hns.hns_update_report_choice(mreport_name,repo_choices)    
		#== 
		
		
		report_header =  '<b>'+report_header+'</b> <br>'+ mfilt_repo_choice
		mfilt_repo_choice = mfilt_repo_choice.lower()
		
		
		
		sql_report_data = None
		sql_report_data_a =''
		sql_report_data_b =''
		sql_report_data_c =''
		sql_report_data_d =''
		
		det_report_data_a = []
		det_report_data_b = []
		det_report_data_c = []
		det_report_data_d = []
			
		###frappe.msgprint(msg=f"chk-000 = {report_name}",title='debug' )
		
  
  
		# if mfilt_repo_choice == 'journal entry analysis' and mfilt_domain != 'Common' :
		# 	frappe.msgprint(msg=f"Warning Always select Domain=Common and Report mode=System process wise summary in case you need <b>Journal Entry Analysis</b>  ",title='ALERT...!!!' )

  
  
  
		if mfilt_repo_choice == 'creation date' :
			sql_report_data_a =f" with base_data as \
								( \
									Select row_number() over(partition by rep_grp,doctyp order by dat desc) id ,t0.* \
									from (select 'C-1.PURCHASE' rep_grp,'Purchase Order' doctyp,date(creation) dat,count(name) cnt,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(rounded_total) amount \
										from `tabPurchase Order` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										\
										union all \
										select 'C-2.PURCHASE' rep_grp,'Purchase Receipt' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(rounded_total) amount \
										from `tabPurchase Receipt` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										\
										union all \
										select 'C-3.PURCHASE' rep_grp,'Purchase Invoice' doctyp,date(creation) dat, \
										sum(  case when is_opening != 'Yes' then 1 else 0 end  ) cnt, \
										sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
										,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(rounded_total) amount \
										from `tabPurchase Invoice` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										\
										union all \
										select 'A-1.SALES' rep_grp,'Sales Order' doctyp,date(creation) dat, \
										count(name) cnt,0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(rounded_total) amount \
										from `tabSales Order` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										\
										union all \
										select 'A-2.SALES' rep_grp,'Delivery Note' doctyp,date(creation) dat,\
										count(name) cnt,0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(rounded_total) amount    \
										from `tabDelivery Note` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										\
										union all \
										select 'A-3.SALES' rep_grp,'Sales Invoice' doctyp,date(creation) dat, \
										sum(  case when is_opening != 'Yes' then 1 else 0 end  ) cnt, \
										sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
										,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(rounded_total) amount    \
										from `tabSales Invoice` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
											\
										union all \
										select 'A-3.SALES' rep_grp,'Live Sales Invoice' doctyp,date(creation) dat, \
										sum(  case when is_opening != 'Yes' then 1 else 0 end  ) cnt, \
										sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
										,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(rounded_total) amount    \
										from `tabSales Invoice` \
										where docstatus<2 and date(creation) = date(posting_date) \
										group by doctyp,date(creation) \
											\
										union all \
										select 'A-4.SALES' rep_grp,'e-Invoice' doctyp,date(creation) dat, \
										sum(  case when is_opening != 'Yes' then 1 else 0 end  ) cnt, \
										sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
										,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(rounded_total) amount   \
										from `tabSales Invoice` \
										where docstatus<2 and irn is not null and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all \
										\
										select 'A-4.SALES' rep_grp,'e-Invoice (Qty)' doctyp,date(a.creation) dat, \
										sum(  case when a.is_opening != 'Yes' then b.qty else 0 end  ) cnt, \
										sum(  case when ifnull(a.is_opening,'') = 'Yes' then b.qty else 0 end) is_opening_cnt \
										,sum(case when a.docstatus=0 then b.qty else 0 end) draft_cnt,sum(rounded_total) amount \
										from `tabSales Invoice` a \
										left join `tabSales Invoice Item` b on a.name=b.parent \
										where a.docstatus<2 and a.irn is not null and date(a.creation) <= curdate() \
										group by doctyp,date(a.creation)    \
										\
										union all \
										select 'D-1.ACCOUNTS' rep_grp,'Payment : Pay' doctyp,date(creation) dat,  \
										sum(  case when is_opening != 'Yes' then 1 else 0 end   ) cnt, \
										sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
										,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(paid_amount) amount \
										from `tabPayment Entry` \
										where docstatus<2 and date(creation) <= curdate() and payment_type = 'Pay' \
										group by doctyp,date(creation) \
										\
										union all \
										select 'D-2.ACCOUNTS' rep_grp,'Payment : Receive' doctyp,date(creation) dat, \
										sum(  case when is_opening != 'Yes' then 1 else 0 end  ) cnt, \
										sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
										,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(paid_amount) amount \
										from `tabPayment Entry` \
										where docstatus<2 and date(creation) <= curdate() and payment_type = 'Receive' \
										group by doctyp,date(creation) \
										\
										union all \
										select 'D-3.ACCOUNTS' rep_grp,'Journal Entry' doctyp,date(creation) dat, \
										sum( case when is_opening != 'Yes' then 1 else 0 end ) cnt, \
										sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
										,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(total_amount) amount    \
										from `tabJournal Entry` \
										where docstatus<2 and date(creation) <= curdate() and is_system_generated = 0 \
										group by doctyp,date(creation) \
											\
										union all \
										select 'D-4.ACCOUNTS' rep_grp,'Purchase Invoice Reconcilliation' doctyp,date(creation) dat, \
										sum(  case when is_opening != 'Yes' then 1 else 0 end  ) cnt, \
										sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
										,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(rounded_total) amount   \
										from `tabPurchase Invoice` \
										where docstatus<2 and date(creation) <= curdate() and status = 'Paid' \
										group by doctyp,date(creation) \
										\
										union all \
											select 'D-4.ACCOUNTS' rep_grp,'Sales Invoice Reconcilliation' doctyp,date(creation) dat, \
										sum(  case when is_opening != 'Yes' then 1 else 0 end  ) cnt, \
										sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
										,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(rounded_total) amount   \
										from `tabSales Invoice` \
										where docstatus<2 and date(creation) <= curdate() and status = 'Paid' \
										group by doctyp,date(creation) \
										\
										union all \
										select 'B-1.MANUFACTURING' rep_grp,'Stock Entry - Manufacture' doctyp,date(creation) dat,\
										sum( case when is_opening != 'Yes' then 1 else 0 end ) cnt, \
										sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
										,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(total_amount) amount    \
										from `tabStock Entry` \
										where docstatus<2 and date(creation) <= curdate() and stock_entry_type='Manufacture' \
											and DATEDIFF(date(creation),posting_date)=0 \
										group by doctyp,date(creation) \
										\
										union all \
										select 'B-0.MANUFACTURING' rep_grp,'Stock Entry - Manufacture: Detail (Qty)' doctyp,date(b.creation) dat,\
										sum( case when is_opening != 'Yes' then qty else 0 end ) cnt, \
										sum(  case when ifnull(is_opening,'') = 'Yes' then qty else 0 end) is_opening_cnt \
										,sum(case when b.docstatus=0 then a.qty else 0 end) draft_cnt,sum(amount) amount    \
										from `tabStock Entry Detail` a\
										left join `tabStock Entry` b on a.parent=b.name \
										where b.docstatus<2 and date(b.creation) <= curdate() and stock_entry_type='Manufacture' \
											and DATEDIFF(date(b.creation),posting_date)=0 and t_warehouse is not null\
										group by doctyp,date(b.creation) \
										\
										union all \
										select 'B-0.MANUFACTURING' rep_grp, \
										concat('Stock Entry - Repack',' - ',c.purpose,' (Qty)' ) doctyp, \
										date(b.creation) dat, \
										sum( case when b.is_opening != 'Yes' then Qty else 0 end ) cnt, \
										sum(  case when ifnull(b.is_opening,'') = 'Yes' then a.Qty else 0 end) is_opening_cnt \
										,sum(case when b.docstatus=0 then 1 else 0 end) draft_cnt ,sum(amount) amount   \
										from `tabStock Entry Detail` a \
										left join `tabStock Entry` b on a.parent=b.name \
										left join `tabStock Entry Type` c on b.stock_entry_type = c.name \
										where b.docstatus<2 and date(b.creation) <= curdate() and c.purpose='Repack' \
											and DATEDIFF(date(b.creation),b.posting_date)=0  and a.t_warehouse is not null \
										group by doctyp,date(b.creation) \
										\
										union all \
										select 'B-2.MANUFACTURING' rep_grp,'Stock Entry - Material Issue' doctyp,date(creation) dat,\
										sum( case when is_opening != 'Yes' then 1 else 0 end ) cnt, \
										sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
										,sum(case when docstatus=0 then 1 else 0 end) draft_cnt ,sum(total_amount) amount   \
										from `tabStock Entry` \
										where docstatus<2 and date(creation) <= curdate() and stock_entry_type='Material Issue' \
											and DATEDIFF(date(creation),posting_date)=0 \
										group by doctyp,date(creation) \
										\
										union all \
										select 'B-3.MANUFACTURING' rep_grp,'Stock Entry - Material Receipt' doctyp,date(creation) dat,\
										sum( case when is_opening != 'Yes' then 1 else 0 end ) cnt, \
										sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
										,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(total_amount) amount    \
										from `tabStock Entry` \
										where docstatus<2 and date(creation) <= curdate() and stock_entry_type='Material Receipt' \
											and DATEDIFF(date(creation),posting_date)=0 \
										group by doctyp,date(creation) \
										\
										union all \
										select 'B-0.MANUFACTURING' rep_grp,'Stock Entry - Material Receipt: Detail (Qty)' doctyp,date(b.creation) dat,\
										sum( case when is_opening != 'Yes' then qty else 0 end ) cnt, \
										sum(  case when ifnull(is_opening,'') = 'Yes' then qty else 0 end) is_opening_cnt \
										,sum(case when b.docstatus=0 then a.qty else 0 end) draft_cnt,sum(amount) amount    \
										from `tabStock Entry Detail` a\
										left join `tabStock Entry` b on a.parent=b.name \
										where b.docstatus<2 and date(b.creation) <= curdate() and stock_entry_type='Material Receipt' \
											and DATEDIFF(date(b.creation),posting_date)=0 and t_warehouse is not null\
										group by doctyp,date(b.creation) \
										\
										union all \
										select 'B-4.MANUFACTURING' rep_grp,'Stock Entry - Material Transfer' doctyp,date(creation) dat,\
										sum( case when is_opening != 'Yes' then 1 else 0 end ) cnt, \
										sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
										,sum(case when docstatus=0 then 1 else 0 end) draft_cnt ,sum(total_amount) amount \
										from `tabStock Entry` \
										where docstatus<2 and date(creation) <= curdate() and stock_entry_type='Material Transfer' \
											and DATEDIFF(date(creation),posting_date)=0 \
										group by doctyp,date(creation) \
										\
										union all \
										select 'B-5.MANUFACTURING' rep_grp,concat('Stock Entry - Repack',' - ',b.purpose ) doctyp,date(a.creation) dat,\
										sum( case when a.is_opening != 'Yes' then 1 else 0 end ) cnt, \
										sum(  case when ifnull(a.is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
										,sum(case when a.docstatus=0 then 1 else 0 end) draft_cnt,sum(total_amount) amount  \
										from `tabStock Entry` a left join `tabStock Entry Type` b on a.stock_entry_type = b.name \
										where a.docstatus<2 and date(a.creation) <= curdate() and b.purpose='Repack' \
											and DATEDIFF(date(a.creation),a.posting_date)=0 \
										group by doctyp,date(creation) \
										\
									union all \
									select 'E-1.QUOTATION' rep_grp,concat('Quotation') doctyp,date(a.creation) dat,\
									sum(1) cnt, \
									sum(0) is_opening_cnt \
									,sum(case when a.docstatus=0 then 1 else 0 end) draft_cnt,sum(rounded_total) amount \
									from `tabQuotation` a \
									where a.docstatus<2 and date(a.creation) <= curdate()  \
										and DATEDIFF(date(a.creation),a.transaction_date)=0 \
									group by doctyp,date(creation) \
															) t0 ) \
															\
															\
								select rep_grp,doctyp,sum(case when grp = 'Last 7 days' then cnt else 0 end ) last_7_days, \
									sum(case when grp = 'Last 15 days' then cnt else 0 end ) last_15_days, \
									sum(case when grp = 'Till Date' then cnt else 0 end) till_date \
									, sum(case when grp = 'OPN Entry' then cnt else 0 end) opn_entry \
									,sum(case when grp = 'Draft Entry' then cnt else 0 end) draft_cnt \
								from \
									(select rep_grp,doctyp,'Last 7 days' grp,sum(cnt) cnt,sum(is_opening_cnt) opn_entry,sum(draft_cnt) draft_cnt \
									from base_data \
									where dat >= '{earlier_7days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Last 15 days' grp,sum(cnt) cnt,0,0 \
									from base_data  \
									where dat >= '{earlier_15days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Till Date' grp,sum(cnt) cnt,0,0 \
									from base_data group by doctyp \
									union all \
									select rep_grp,doctyp,'OPN Entry' grp,sum(is_opening_cnt) cnt,0,0 from base_data group by doctyp \
									union all \
										select rep_grp,doctyp,'Draft Entry' grp,sum(draft_cnt) cnt,0,0 \
										from base_data \
										group by doctyp \
									) xyz \
								group by rep_grp,doctyp order by rep_grp"
		
			

			sql_report_data_b =f" with base_data as \
								( \
									Select row_number() over(partition by doctyp order by dat desc) id ,t0.* \
									from (select 'Purchase Order' doctyp,date(transaction_date) dat,count(name) cnt,sum(rounded_total) amount \
										from `tabPurchase Order` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date) \
										\
										union all \
										select 'Purchase Receipt' doctyp,date(posting_date) dat,count(name) cnt,sum(rounded_total) amount \
										from `tabPurchase Receipt` \
										where docstatus<2 and date(posting_date) <= curdate() \
										group by doctyp,date(posting_date)  \
										\
										union all \
										select 'Purchase Invoice' doctyp,date(posting_date) dat,count(name) cnt,sum(rounded_total) amount \
										from `tabPurchase Invoice` \
										where docstatus<2 and date(posting_date) <= curdate() \
										group by doctyp,date(posting_date) \
										\
										union all \
										select 'Sales Order' doctyp,date(transaction_date) dat,count(name) cnt,sum(rounded_total) amount \
										from `tabSales Order` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date) \
										\
										union all \
										select 'Delivery Note' doctyp,date(posting_date) dat,count(name) cnt,sum(rounded_total) amount \
										from `tabDelivery Note` \
										where docstatus<2 and date(posting_date) <= curdate() \
										group by doctyp,date(posting_date) \
										\
										union all \
										select 'Sales Invoice' doctyp,date(posting_date) dat,count(name) cnt,sum(rounded_total) amount \
										from `tabSales Invoice` \
										where docstatus<2 and date(posting_date) <= curdate() \
										group by doctyp,date(posting_date) \
										\
										union all \
										select 'Live Sales Invoice' doctyp,date(posting_date) dat,count(name) cnt,sum(rounded_total) amount \
										from `tabSales Invoice` \
										where docstatus<2 and date(creation) = date(posting_date) \
										group by doctyp,date(posting_date) \
										\
										union all \
										select 'e-Invoice' doctyp,date(posting_date) dat,count(name) cnt ,sum(rounded_total) amount \
										from `tabSales Invoice` \
										where docstatus<2 and date(posting_date) <= curdate() and irn is not null  \
										group by doctyp,date(posting_date) \
											\
										union all \
										select 'e-Invoice (Qty)' doctyp,date(a.posting_date) dat,sum(b.qty) cnt,sum(b.amount) amount \
										from `tabSales Invoice` a \
										left join `tabSales Invoice Item` b on a.name=b.parent \
										where a.docstatus<2 and date(a.posting_date) <= curdate() and a.irn is not null  \
										group by doctyp,date(a.posting_date) \
										\
										union all \
										select 'Payment : Pay' doctyp,date(posting_date) dat,count(name) cnt,sum(paid_amount) amount \
										from `tabPayment Entry` \
										where docstatus<2 and date(posting_date) <= curdate() and payment_type = 'Pay' \
										group by doctyp,date(posting_date) \
										\
										union all \
										select 'Payment : Receive' doctyp,date(posting_date) dat,count(name) cnt,sum(paid_amount) amount \
										from `tabPayment Entry` \
										where docstatus<2 and date(posting_date) <= curdate() and payment_type = 'Receive' \
										group by doctyp,date(posting_date) \
										\
										union all \
										select 'Journal Entry' doctyp,date(posting_date) dat,count(name) cnt,sum(total_amount) amount \
										from `tabJournal Entry` \
										where docstatus<2 and date(posting_date) <= curdate()  \
										group by doctyp,date(posting_date) \
										\
										union all \
										select 'Stock Entry - Manufacture' doctyp,date(posting_date) dat,count(name) cnt,sum(total_amount) amount \
										from `tabStock Entry` \
										where docstatus<2 and date(posting_date) <= curdate() and stock_entry_type='Manufacture' \
										group by doctyp,date(posting_date) \
												\
										union all \
										select 'Stock Entry - Manufacture: Detail (Qty)' doctyp,date(b.posting_date) dat,sum(a.qty) cnt,sum(amount) amount \
										from `tabStock Entry Detail` a left join `tabStock Entry` b on a.parent=b.name \
										where b.docstatus<2 and date(b.posting_date) <= curdate() and stock_entry_type='Manufacture' \
											and t_warehouse is not null \
										group by doctyp,date(b.posting_date) \
												\
										union all \
										select 'Stock Entry - Material Issue' doctyp,date(posting_date) dat,count(name) cnt,sum(total_amount) amount \
										from `tabStock Entry` \
										where docstatus<2 and date(posting_date) <= curdate() and stock_entry_type='Material Issue' \
											and DATEDIFF(date(creation),posting_date)=0 \
										group by doctyp,date(posting_date) \
										\
										union all \
										select 'Stock Entry - Material Transfer' doctyp,date(posting_date) dat,count(name) cnt,sum(total_amount) amount \
										from `tabStock Entry` \
										where docstatus<2 and date(posting_date) <= curdate() and stock_entry_type='Material Transfer' \
											and DATEDIFF(date(creation),posting_date)=0 \
										group by doctyp,date(posting_date) \
										\
										union all \
										select 'Stock Entry - Material Receipt' doctyp,date(posting_date) dat,count(name) cnt,sum(total_amount) amount \
										from `tabStock Entry` \
										where docstatus<2 and date(posting_date) <= curdate() and stock_entry_type='Material Receipt' \
										group by doctyp,date(posting_date)  \
										\
										union all \
										select 'Stock Entry - Material Receipt: Detail (Qty)' doctyp,date(b.posting_date) dat,sum(a.qty) cnt,sum(amount) amount \
										from `tabStock Entry Detail` a left join `tabStock Entry` b on a.parent=b.name \
										where b.docstatus<2 and date(b.posting_date) <= curdate() and stock_entry_type='Material Receipt' \
											and t_warehouse is not null \
										group by doctyp,date(b.posting_date) \
												\
										union all    \
										select concat('Stock Entry - Repack',' - ',b.purpose ) doctyp,date(a.posting_date) dat, \
											count(a.name) cnt ,sum(total_amount) amount \
										from `tabStock Entry` a left join `tabStock Entry Type` b on a.stock_entry_type = b.name  \
										where a.docstatus<2 and date(a.posting_date) <= curdate()  \
											and DATEDIFF(date(a.creation),a.posting_date)=0 and b.purpose='Repack' \
										group by doctyp,date(a.posting_date) \
										\
										union all    \
										select concat('Stock Entry - Repack',' - ',b.purpose,' (Qty)' ) doctyp,date(a.posting_date) dat,\
												sum(c.qty) cnt ,sum(total_amount) amount \
										from `tabStock Entry` a left join `tabStock Entry Type` b on a.stock_entry_type = b.name  \
										left join `tabStock Entry Detail` c on a.name=c.parent \
										where a.docstatus<2 and date(a.posting_date) <= curdate()  \
											and DATEDIFF(date(a.creation),a.posting_date)=0 and b.purpose='Repack' \
											and t_warehouse is not null \
										group by doctyp,date(a.posting_date) \
										\
										union all \
										select 'Stock Entry - Material Receipt' doctyp,date(posting_date) dat,count(name) cnt ,sum(total_amount) amount \
										from `tabStock Entry` \
										where docstatus<2 and date(posting_date) <= curdate() and stock_entry_type='Repack' \
										group by doctyp,date(posting_date) \
										\
										union all \
										select 'Purchase Invoice Reconcilliation' doctyp,date(posting_date) dat,count(name) cnt ,sum(rounded_total) amount \
										from `tabPurchase Invoice` \
										where docstatus<2 and date(posting_date) <= curdate() and status = 'Paid' \
										group by doctyp,date(posting_date) \
											\
										union all \
										select 'Sales Invoice Reconcilliation' doctyp,date(posting_date) dat,count(name) cnt ,sum(rounded_total) amount  \
										from `tabSales Invoice` \
										where docstatus<2 and date(posting_date) <= curdate()  and status = 'Paid'  \
										group by doctyp,date(posting_date) \
											\
										union all \
										select 'Quotation' doctyp,date(creation) dat,count(name) cnt ,sum(rounded_total) amount  \
										from `tabQuotation` \
										where docstatus=1 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
																) t0 order by doctyp,dat desc) \
										\
								select doctyp,group_concat(date_format(dat,'%d-%b-%y,%a'),' : ',cast(cnt as int),' : ',FORMAT(amount, 0, 'en_IN')  order by dat desc separator ' <br> ') dates\
								from base_data where id<=5 group by doctyp \
								order by doctyp,dat desc     "
								
								#select doctyp,dat last_date ,cnt last_day_count \
								#from base_data \
								#where id=1  "

	#=============================================================================================================
	#---Start Domain Wise ---------------------------------------------------------------------------------------- 
		trading_qry = ''
		trading_01 = ''
		if frappe.db.exists("DocType", "Hns Customer Jobwork Inward") :
			trading_01 = f"select 'Trading : B-1.JOB-Inward' rep_grp,'Hns Customer Jobwork Inward' doctyp,date(creation) dat,count(name) cnt,\
											0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
											from `tabHns Customer Jobwork Inward` \
											where docstatus<2 and date(creation) <= curdate() \
											group by doctyp,date(creation) union all "
		trading_02 = ''
		if frappe.db.exists("DocType", "Hns Cutting") :
			trading_02 = f" select 'Trading : B-2.Cutting' rep_grp,'Hns Cutting' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Cutting` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  union all "    
		trading_03 = ''
		if frappe.db.exists("DocType", "Grey Godown Inward") :
			trading_03 = f" select 'Trading : B-3.Godown Inward' rep_grp,'Grey Godown Inward' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,amt amount \
										from `tabGrey Godown Inward` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  union all "      
		trading_04 = ''
		if frappe.db.exists("DocType", "Hns Item Conversion") :
			trading_04 = f" select 'Trading : B-4.Item Conversion' rep_grp,'Hns Item Conversion' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Item Conversion` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  union all "                                      
		trading_05 = ''
		if frappe.db.exists("DocType", "HNS Jobwork Issue") :
			trading_05 = f" select 'Trading : B-5.Jobwork Issue' rep_grp,'HNS Jobwork Issue' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,total_amount amount \
										from `tabHNS Jobwork Issue` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  union all "                                      
		trading_06 = ''
		if frappe.db.exists("DocType", "HNS Jobwork Order") :
			trading_06 = f" select 'Trading : B-6.Jobwork Order' rep_grp,'HNS Jobwork Order' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHNS Jobwork Order` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  union all "  
		trading_07 = ''
		if frappe.db.exists("DocType", "HNS Jobwork Receive") :
			trading_07 = f" select 'Trading : B-7.Jobwork Receive' rep_grp,'HNS Jobwork Receive' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,total_amt amount \
										from `tabHNS Jobwork Receive` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  union all "  
		trading_08 = ''
		if frappe.db.exists("DocType", "Hns Mill Program") :
			trading_08 = f" select 'Trading : B-9.Mill Program' rep_grp,'Hns Mill Program' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Mill Program` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  union all "  
		trading_09 = ''
		if frappe.db.exists("DocType", "Hns Reprocess Issue") :
			trading_09 = f" select 'Trading : B-10.Reprocess Issue' rep_grp,'Hns Reprocess Issue' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,total_amount amount \
										from `tabHns Reprocess Issue` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)   union all "  
		trading_10 = ''
		if frappe.db.exists("DocType", "Hns Reprocess Receive") :
			trading_10 = f" select 'Trading : B-11.Reprocess Receive' rep_grp,'Hns Reprocess Receive' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,total_amt amount \
										from `tabHns Reprocess Receive` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  union all "  
		trading_11 = ''
		if frappe.db.exists("DocType", "Hns Taka Split") :
			trading_11 = f" select 'Trading : B-12.Taka Split' rep_grp,'Hns Taka Split' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Taka Split` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)   union all "  
		trading_12 = ''
		if frappe.db.exists("DocType", "Hns Textile Qc") :
			trading_12 = f" select 'Trading : B-13.Textile Qc' rep_grp,'Hns Textile Qc' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Textile Qc` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  union all "                                      
		trading_13 = ''
		if frappe.db.exists("DocType", "Hns Va Issue") :
			trading_13 = f" select 'Trading : B-14.Va Issue' rep_grp,'Hns Va Issue' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,total_amount amount \
										from `tabHns Va Issue` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  union all "                                      
		trading_14 = ''
		if frappe.db.exists("DocType", "Hns Va Receive") :
			trading_14 = f" select 'Trading : B-15.Va Receive' rep_grp,'Hns Va Receive' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,total_amount amount \
										from `tabHns Va Receive` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  union all "                                      
		trading_15 = ''
		if frappe.db.exists("DocType", "Hns Warehouse Transfer") :
			trading_15 = f" select 'Trading : B-16.Warehouse Transfer' rep_grp,'Hns Warehouse Transfer' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Warehouse Transfer` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)   union all "                                      
		trading_16 = ''
		if frappe.db.exists("DocType", "HNS Pre Purchase Order") :
			trading_16 = f" select 'Trading : C-1.Pre Purhase Order' rep_grp,'HNS Pre Purhase Order' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHNS Pre Purchase Order` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  union all "   
		trading_17 = ''
		if frappe.db.exists("DocType", "...") :
			trading_17 = f" select 'Trading : A-1.Dispatch Cutting Planning' rep_grp,'Hns Dispatch Cutting Planning' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Dispatch Cutting Planning` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  union all "          
		trading_18 = ''
		if frappe.db.exists("DocType", "Hns Item Replacement") :
			trading_18 = f" select 'Trading : A-2.Item Replacement' rep_grp,'Hns Item Replacement' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Item Replacement` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  union all "  
		trading_19 = ''
		if frappe.db.exists("DocType", "Hns Sales Brokerage Calculation") :
			trading_19 = f" select 'Trading : A-3.Sales Brokarage Calculation' rep_grp,'Hns Sales Brokerage Calculation' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Sales Brokerage Calculation` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  union all "   
		trading_20 = ''
		if frappe.db.exists("DocType", "Multi Shade Order") :
			trading_20 = f" select 'Trading : A-5.Multi Shade Order' rep_grp,'Multi Shade Order' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabMulti Shade Order` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  "                                      
			trading_qry = trading_01+trading_02+trading_03+trading_04+trading_05+trading_06+trading_07+trading_08+trading_09+trading_10+trading_11+trading_12+trading_13+trading_14+trading_15+trading_16+trading_17+trading_18+trading_19+trading_20
		
		# referance site: https://kthree-live.frappe.cloud/#login
		if (mfilt_domain == "Trading" or 'textile_trade' in app_names) and trading_qry:
			sql_report_data_c =f" with base_data as \
								( \
									Select row_number() over(partition by rep_grp,doctyp order by dat desc) id ,t0.* \
									from ( {trading_qry} ) t0 ) \
															\
															\
								select rep_grp,doctyp,sum(case when grp = 'Last 7 days' then cnt else 0 end ) last_7_days, \
									sum(case when grp = 'Last 15 days' then cnt else 0 end ) last_15_days, \
									sum(case when grp = 'Till Date' then cnt else 0 end) till_date \
									, sum(case when grp = 'OPN Entry' then cnt else 0 end) opn_entry \
									,sum(case when grp = 'Draft Entry' then cnt else 0 end) draft_cnt \
								from \
									(select rep_grp,doctyp,'Last 7 days' grp,sum(cnt) cnt,sum(is_opening_cnt) opn_entry,sum(draft_cnt) draft_cnt \
									from base_data \
									where dat >= '{earlier_7days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Last 15 days' grp,sum(cnt) cnt,0,0 \
									from base_data  \
									where dat >= '{earlier_15days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Till Date' grp,sum(cnt) cnt,0,0 \
									from base_data group by doctyp \
									union all \
									select rep_grp,doctyp,'OPN Entry' grp,sum(is_opening_cnt) cnt,0,0 from base_data group by doctyp \
									union all \
										select rep_grp,doctyp,'Draft Entry' grp,sum(draft_cnt) cnt,0,0 \
										from base_data \
										group by doctyp \
									) xyz \
								group by rep_grp,doctyp order by rep_grp"
			
									
			#frappe.throw(msg=f" tmp : {sql_report_data_c} ",title='debug ' ) 
			
			sql_report_data_d =f" with base_data as \
								( \
									Select row_number() over(partition by doctyp order by dat desc) id ,t0.* \
									from (select 'Hns Customer Jobwork Inward' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns Customer Jobwork Inward` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date) \
										\
										union all \
										select 'Hns Cutting' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns Cutting` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Grey Godown Inward' doctyp,date(transaction_date) dat,count(name) cnt,amt amount \
										from `tabGrey Godown Inward` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Hns Item Conversion' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns Item Conversion` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'HNS Jobwork Issue' doctyp,date(transaction_date) dat,count(name) cnt,total_amount amount \
										from `tabHNS Jobwork Issue` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'HNS Jobwork Order' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHNS Jobwork Order` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'HNS Jobwork Receive' doctyp,date(transaction_date) dat,count(name) cnt,total_amt amount \
										from `tabHNS Jobwork Receive` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Hns Mill Program' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns Mill Program` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Hns Reprocess Issue' doctyp,date(transaction_date) dat,count(name) cnt,total_amount amount \
										from `tabHns Reprocess Issue` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Hns Reprocess Receive' doctyp,date(transaction_date) dat,count(name) cnt,total_amt amount \
										from `tabHns Reprocess Receive` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Hns Taka Split' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns Taka Split` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Hns Textile Qc' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns Textile Qc` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Hns Va Issue' doctyp,date(transaction_date) dat,count(name) cnt,total_amount amount \
										from `tabHns Va Issue` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Hns Va Receive' doctyp,date(transaction_date) dat,count(name) cnt,total_amount amount \
										from `tabHns Va Receive` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Hns Warehouse Transfer' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns Warehouse Transfer` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'HNS Pre Purchase Order' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHNS Pre Purchase Order` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Hns Dispatch Cutting Planning' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns Dispatch Cutting Planning` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Hns Item Replacement' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns Item Replacement` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Hns Sales Brokerage Calculation' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns Sales Brokerage Calculation` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Multi Shade Order' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabMulti Shade Order` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
											) t0 order by doctyp,dat desc) \
										\
										\
								select doctyp,group_concat(date_format(dat,'%d-%b-%y,%a'),' : ',cast(cnt as int),' : ',FORMAT(amount, 0, 'en_IN')  order by dat desc separator ' <br> ') dates\
								from base_data where id<=5 group by doctyp \
								order by doctyp,dat desc     "
								
								#select doctyp,dat last_date ,cnt last_day_count \
								#from base_data \
								#where id=1  "
		
	#---  
		
		#if mfilt_repo_choice == 'yarn - creation date' :
		yarn_qry =''
		yarn_01 = ''
		if frappe.db.exists("DocType", "Hns Beam Tran") :
			yarn_01 = f" select 'Yarn : B-1.Beam Tran' rep_grp,'Hns Beam Tran' doctyp,date(creation) dat,count(name) cnt,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Beam Tran` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all  "  
		yarn_02 = ''
		if frappe.db.exists("DocType", "Hns Live Beam Production") :
			yarn_02 = f" select 'Yarn : B-2.Live Beam Production' rep_grp,'Hns Live Beam Production' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Live Beam Production` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "    
		yarn_03 = ''
		if frappe.db.exists("DocType", "Hns Multi Live Beam Production") :
			yarn_03 = f" select 'Yarn : B-3.Multi Live Beam Production' rep_grp,'Hns Multi Live Beam Production' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Multi Live Beam Production` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		yarn_04 = ''
		if frappe.db.exists("DocType", "Hns Lot Master") :
			yarn_04 = f" select 'Yarn : C-1.Lot Master' rep_grp,'Hns Lot Master' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Lot Master` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "                                  
		yarn_05 = ''
		if frappe.db.exists("DocType", "...") :
			yarn_05 = f" select 'Yarn : C-2.Production' rep_grp,'Hns Production' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Production` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "                                      
		yarn_06 = ''
		if frappe.db.exists("DocType", "...") :
			yarn_06 = f" select 'Yarn : C-3.Carton Packing Entry' rep_grp,'Hns Carton Packing Entry' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Carton Packing Entry` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all " 
		yarn_07 = ''
		if frappe.db.exists("DocType", "Hns Carton Pick List") :
			yarn_07 = f" select 'Yarn : J-1.Carton Pick List' rep_grp,'Hns Carton Pick List' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Carton Pick List` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "  
		yarn_08 = ''
		if frappe.db.exists("DocType", "Hns Delivery Order") :
			yarn_08 = f" select 'Yarn : J-2.Delivery Order' rep_grp,'Hns Delivery Order' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Delivery Order` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "                                      
		yarn_09 = ''
		if frappe.db.exists("DocType", "Hns Live Production") :
			yarn_09 = f" select 'Yarn : J-3.Live Production' rep_grp,'Hns Live Production' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Live Production` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "  
		yarn_10 = ''
		if frappe.db.exists("DocType", "Hns Stock In") :
			yarn_10 = f" select 'Yarn : J-4.Stock In' rep_grp,'Hns Stock In' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Stock In` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) "  
		yarn_11 = ''
		if frappe.db.exists("DocType", "Hns Stock Out") :
			yarn_11 = f" union all \
										select 'Yarn : J-5.Stock Out' rep_grp,'Hns Stock Out' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Stock Out` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) "  
										
		yarn_qry = yarn_01+yarn_02+yarn_03+yarn_04+yarn_05+yarn_06+yarn_07+yarn_08+yarn_09+yarn_10+yarn_11
		
		# if mfilt_domain == 'Yarn' and yarn_qry :
		if (mfilt_domain == 'Yarn' or 'yarn' in app_names) and yarn_qry :  
			sql_report_data_c =f" with base_data as \
								( \
									Select row_number() over(partition by rep_grp,doctyp order by dat desc) id ,t0.* \
									from (  {yarn_qry}  ) t0 ) \
															\
															\
								select rep_grp,doctyp,sum(case when grp = 'Last 7 days' then cnt else 0 end ) last_7_days, \
									sum(case when grp = 'Last 15 days' then cnt else 0 end ) last_15_days, \
									sum(case when grp = 'Till Date' then cnt else 0 end) till_date \
									, sum(case when grp = 'OPN Entry' then cnt else 0 end) opn_entry \
									,sum(case when grp = 'Draft Entry' then cnt else 0 end) draft_cnt \
								from \
									(select rep_grp,doctyp,'Last 7 days' grp,sum(cnt) cnt,sum(is_opening_cnt) opn_entry,sum(draft_cnt) draft_cnt \
									from base_data \
									where dat >= '{earlier_7days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Last 15 days' grp,sum(cnt) cnt,0,0 \
									from base_data  \
									where dat >= '{earlier_15days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Till Date' grp,sum(cnt) cnt,0,0 \
									from base_data group by doctyp \
									union all \
									select rep_grp,doctyp,'OPN Entry' grp,sum(is_opening_cnt) cnt,0,0 from base_data group by doctyp \
									union all \
										select rep_grp,doctyp,'Draft Entry' grp,sum(draft_cnt) cnt,0,0 \
										from base_data \
										group by doctyp \
									) xyz \
								group by rep_grp,doctyp order by rep_grp"
								
		
		
			sql_report_data_d =f" with base_data as \
								( \
									Select row_number() over(partition by doctyp order by dat desc) id ,t0.* \
									from (select 'Hns Beam Tran' doctyp,date(receive_date) dat,count(name) cnt,0 amount \
										from `tabHns Beam Tran` \
										where docstatus<2 and date(receive_date) <= curdate() \
										group by doctyp,date(receive_date) \
										\
										union all \
										select 'Hns Live Beam Production' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabHns Live Beam Production` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date)  \
										\
										union all \
										select 'Hns Multi Live Beam Production' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns Multi Live Beam Production` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Hns Lot Master' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns Lot Master` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Hns Production' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabHns Production` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date)  \
										\
										union all \
										select 'Hns Carton Packing Entry' doctyp,date(packing_date) dat,count(name) cnt,0 amount \
										from `tabHns Carton Packing Entry` \
										where docstatus<2 and date(packing_date) <= curdate() \
										group by doctyp,date(packing_date)  \
										\
										union all \
										select 'Hns Carton Pick List' doctyp,date(creation) dat,count(name) cnt,0 amount \
										from `tabHns Carton Pick List` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  \
										\
										union all \
										select 'Hns Delivery Order' doctyp,date(posting_date) dat,count(name) cnt,0 amount \
										from `tabHns Delivery Order` \
										where docstatus<2 and date(posting_date) <= curdate() \
										group by doctyp,date(posting_date)  \
										\
										union all \
										select 'Hns Live Production' doctyp,date(manufacturing_date) dat,count(name) cnt,0 amount \
										from `tabHns Live Production` \
										where docstatus<2 and date(manufacturing_date) <= curdate() \
										group by doctyp,date(manufacturing_date)  \
										\
										union all \
										select 'Hns Stock In' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabHns Stock In` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date)  \
										\
										union all \
										select 'Hns Stock Out' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabHns Stock Out` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date)  \
										\
											) t0 order by doctyp,dat desc) \
										\
										\
								select doctyp,group_concat(date_format(dat,'%d-%b-%y,%a'),' : ',cast(cnt as int),' : ',FORMAT(amount, 0, 'en_IN')  order by dat desc separator ' <br> ') dates\
								from base_data where id<=5 group by doctyp \
								order by doctyp,dat desc     "
								
								#select doctyp,dat last_date ,cnt last_day_count \
								#from base_data \
								#where id=1  "
								
								
		###frappe.msgprint(msg=f" tmp : {sql_report_data_b} ",title='debug ' )                              
								
								
	#---  
		jacquard_qry =''
		jacquard_01 = ''
		if frappe.db.exists("DocType", "Hns Order Closing") :
			jacquard_01 = f" Select row_number() over(partition by rep_grp,doctyp order by dat desc) id ,t0.* \
									from (select 'Jacquard : A-1.Weaving Jacquard' rep_grp,'Hns Order Closing' doctyp,date(creation) dat,count(name) cnt,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Order Closing` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all  "  
		
		jacquard_02 = ''
		# if frappe.db.exists("DocType", "Hns Taka Receive"):
		# 	jacquard_02 = f" select 'Jacquard : A-3.Weaving Jacquard' rep_grp,'Hns Taka Receive' doctyp,date(creation) dat,count(name) cnt ,\
		# 								0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
		# 								from `tabHns Taka Receive` \
		# 								where docstatus<2 and date(creation) <= curdate() \
		# 								group by doctyp,date(creation) \
		# 								\
		# 								union all "
		
		jacquard_03 = ''
		if frappe.db.exists("DocType", "Hns Jobcard"):
			jacquard_03 = f" select 'Jacquard : A-4.Weaving Jacquard' rep_grp,'Hns Jobcard' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Jobcard` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		jacquard_04 = ''
		if frappe.db.exists("DocType", "Hns Master Jobcard"):
			jacquard_04 = f" select 'Jacquard : A-5.Weaving Jacquard' rep_grp,'Hns Master Jobcard' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Master Jobcard` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										\
										union all "
		
		jacquard_05 = ''
		if frappe.db.exists("DocType", "Hns BeamTrn"):
			jacquard_05 = f" select 'Jacquard : A-6.Weaving Jacquard' rep_grp,'Hns BeamTrn' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns BeamTrn` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		jacquard_06 = ''
		if frappe.db.exists("DocType", "Hns Sample Creation"):
			jacquard_06 = f" select 'Jacquard : A-7.Weaving Jacquard' rep_grp,'Hns Sample Creation' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Sample Creation` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all  "
		
		jacquard_07 = ''
		if frappe.db.exists("DocType", "Hns Jobwork"):
			jacquard_07 = f" select 'Jacquard : A-8.Weaving Jacquard' rep_grp,'Hns Jobwork' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Jobwork` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		jacquard_08 = ''
		if frappe.db.exists("DocType", "Hns Design Request"):
			jacquard_08 = f" select 'Jacquard : B-1.Design' rep_grp,'Hns Design Request' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,cost amount \
										from `tabHns Design Request` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		jacquard_09 = ''
		if frappe.db.exists("DocType", "Hns Design Received"):
			jacquard_09 = f" select 'Jacquard : B-2.Design' rep_grp,'Hns Design Received' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Design Received` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all  "
		
		jacquard_10 = ''
		if frappe.db.exists("DocType", "Hns Order Closing"):
			jacquard_10 = f" select 'Jacquard : C-1.Weaving' rep_grp,'Hns Order Closing' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Order Closing` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) "    
		
		jacquard_qry = jacquard_01 + jacquard_02 + jacquard_03 + jacquard_04 + jacquard_05 + jacquard_06 + jacquard_07 + jacquard_08 + jacquard_09 + jacquard_10
		
		# if mfilt_domain == 'Jacquard' and jacquard_qry :
		if (mfilt_domain == 'Jacquard' or 'weaving_jakart' in app_names) and jacquard_qry :
			sql_report_data_c =f" with base_data as \
								( {jacquard_qry}  ) t0 ) \
															\
															\
								select rep_grp,doctyp,sum(case when grp = 'Last 7 days' then cnt else 0 end ) last_7_days, \
									sum(case when grp = 'Last 15 days' then cnt else 0 end ) last_15_days, \
									sum(case when grp = 'Till Date' then cnt else 0 end) till_date \
									, sum(case when grp = 'OPN Entry' then cnt else 0 end) opn_entry \
									,sum(case when grp = 'Draft Entry' then cnt else 0 end) draft_cnt \
								from \
									(select rep_grp,doctyp,'Last 7 days' grp,sum(cnt) cnt,sum(is_opening_cnt) opn_entry,sum(draft_cnt) draft_cnt \
									from base_data \
									where dat >= '{earlier_7days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Last 15 days' grp,sum(cnt) cnt,0,0 \
									from base_data  \
									where dat >= '{earlier_15days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Till Date' grp,sum(cnt) cnt,0,0 \
									from base_data group by doctyp \
									union all \
									select rep_grp,doctyp,'OPN Entry' grp,sum(is_opening_cnt) cnt,0,0 from base_data group by doctyp \
									union all \
										select rep_grp,doctyp,'Draft Entry' grp,sum(draft_cnt) cnt,0,0 \
										from base_data \
										group by doctyp \
									) xyz \
								group by rep_grp,doctyp order by rep_grp"
		
			###frappe.msgprint(msg=f" tmp : {sql_report_data_c} ",title='debug ' )    
		
			sql_report_data_d =f" with base_data as \
								( \
									Select row_number() over(partition by doctyp order by dat desc) id ,t0.* \
									from (select 'Hns Order Closing' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns Order Closing` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date) \
										\
											\
										union all \
										select 'Hns Taka Receive' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabHns Taka Receive` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date)  \
										\
										union all \
										select 'Hns Jobcard' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabHns Jobcard` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date)  \
										\
										union all \
										select 'Hns Master Jobcard' doctyp,date(creation) dat,count(name) cnt,0 amount \
										from `tabHns Master Jobcard` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  \
										\
										union all \
										select 'Hns BeamTrn' doctyp,date(inward_date) dat,count(name) cnt,0 amount \
										from `tabHns BeamTrn` \
										where docstatus<2 and date(inward_date) <= curdate() \
										group by doctyp,date(inward_date)  \
										\
										union all \
										select 'Hns Sample Creation' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabHns Sample Creation` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date)  \
										\
										union all \
										select 'Hns Jobwork' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabHns Jobwork` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date)  \
										\
										union all \
										select 'Hns Design Request' doctyp,date(requested_date) dat,count(name) cnt,cost amount \
										from `tabHns Design Request` \
										where docstatus<2 and date(requested_date) <= curdate() \
										group by doctyp,date(requested_date)  \
										\
										union all \
										select 'Hns Design Received' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns Design Received` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Hns Order Closing' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns Order Closing` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
											) t0 order by doctyp,dat desc) \
										\
								select doctyp,group_concat(date_format(dat,'%d-%b-%y,%a'),' : ',cast(cnt as int),' : ',FORMAT(amount, 0, 'en_IN')  order by dat desc separator ' <br> ') dates\
								from base_data where id<=5 group by doctyp \
								order by doctyp,dat desc     "
								
								#select doctyp,dat last_date ,cnt last_day_count \
								#from base_data \
								#where id=1  "


	#---      
		solar_qry =''
		solar_01 = ''
		if frappe.db.exists("DocType", "Delivery Loading"):
			solar_01 = f" select 'Solar : A-1.Sales' rep_grp,'Delivery Loading' doctyp,date(creation) dat,count(name) cnt,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabDelivery Loading` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all  "
		
		solar_02 = ''
		if frappe.db.exists("DocType", "HNS Dealer Order"):
			solar_02 = f" select 'Solar : A-2.Sales' rep_grp,'HNS Dealer Order' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHNS Dealer Order` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		solar_03 = ''
		if frappe.db.exists("DocType", "HNS Warranty Certificate"):
			solar_03 = f" select 'Solar : A-3.Sales' rep_grp,'HNS Warranty Certificate' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHNS Warranty Certificate` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all  "
		
		solar_04 = ''
		if frappe.db.exists("DocType", "Carton packing"):
			solar_04 = f" select 'Solar : B-1.MANUFACTURING' rep_grp,'Carton packing' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabCarton packing` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		solar_05 = ''
		if frappe.db.exists("DocType", "HNS Auto Production Entry"):
			solar_05 = f" select 'Solar : B-2.MANUFACTURING' rep_grp,'HNS Auto Production Entry' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHNS Auto Production Entry` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		solar_06 = ''
		if frappe.db.exists("DocType", "HNS Auto Serial Generation"):
			solar_06 = f" select 'Solar : B-3.MANUFACTURING' rep_grp,'HNS Auto Serial Generation' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHNS Auto Serial Generation` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		solar_07 = ''
		if frappe.db.exists("DocType", "HNS Daily Production Summary"):
			solar_07 = f" select 'Solar : B-4.MANUFACTURING' rep_grp,'HNS Daily Production Summary' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHNS Daily Production Summary` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		solar_08 = ''
		if frappe.db.exists("DocType", "Hns Inprocess QC"):
			solar_08 = f" select 'Solar : B-5.MANUFACTURING' rep_grp,'Hns Inprocess QC' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Inprocess QC` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		solar_09 = ''
		if frappe.db.exists("DocType", "Hns Job Material Receipt"):
			solar_09 = f" select 'Solar : B-6.MANUFACTURING' rep_grp,'Hns Job Material Receipt' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Job Material Receipt` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		solar_10 = ''
		if frappe.db.exists("DocType", "Hns Live Consumption"):
			solar_10 = f" select 'Solar : B-7.MANUFACTURING' rep_grp,'Hns Live Consumption' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Live Consumption` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		solar_11 = ''
		if frappe.db.exists("DocType", "Hns Live Production"):
			solar_11 = f" select 'Solar : B-8.MANUFACTURING' rep_grp,'Hns Live Production' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Live Production` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		solar_12 = ''
		if frappe.db.exists("DocType", "Hns Module Defects"):
			solar_12 = f" select 'Solar : B-9.MANUFACTURING' rep_grp,'Hns Module Defects' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Module Defects` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all  "
		
		solar_13 = ''
		if frappe.db.exists("DocType", "Hns Module QC"):
			solar_13 = f" select 'Solar : B-10.MANUFACTURING' rep_grp,'Hns Module QC' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Module QC` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		solar_14 = ''
		if frappe.db.exists("DocType", "Hns Multi Live Production"):
			solar_14 = f" select 'Solar : B-11.MANUFACTURING' rep_grp,'Hns Multi Live Production' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Multi Live Production` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		solar_15 = ''
		if frappe.db.exists("DocType", "Hns Qc Packing"):
			solar_15 = f" select 'Solar : B-12.MANUFACTURING' rep_grp,'Hns Qc Packing' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Qc Packing` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		solar_16 = ''
		if frappe.db.exists("DocType", "HNS Quality Check"):
			solar_16 = f" select 'Solar : B-13.MANUFACTURING' rep_grp,'HNS Quality Check' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHNS Quality Check` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		solar_17 = ''
		if frappe.db.exists("DocType", "HNS Test Certificate"):
			solar_17 = f" select 'Solar : B-14.MANUFACTURING' rep_grp,'HNS Test Certificate' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHNS Test Certificate` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		solar_18 = ''
		if frappe.db.exists("DocType", "HNS Test Report Entry"):
			solar_18 = f" select 'Solar : B-15.MANUFACTURING' rep_grp,'HNS Test Report Entry' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHNS Test Report Entry` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		solar_19 = ''
		if frappe.db.exists("DocType", "Pre Challan"):
			solar_19 = f" select 'Solar : B-16.MANUFACTURING' rep_grp,'Pre Challan' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabPre Challan` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		solar_20 = ''
		if frappe.db.exists("DocType", "Rejected Carton Packing"):
			solar_20 = f" select 'Solar : B-17.MANUFACTURING' rep_grp,'Rejected Carton Packing' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabRejected Carton Packing` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) "
		
		solar_qry = solar_01 + solar_02 + solar_03 + solar_04 + solar_05 + solar_06 + solar_07 + solar_08 + solar_09 + solar_10 + solar_11 + solar_12 + solar_13 + solar_14 + solar_15 + solar_16 + solar_17 + solar_18 + solar_19 + solar_20
		
		# if mfilt_domain == 'Solar' and solar_qry:
		if (mfilt_domain == 'Solar' or 'solar_management' in app_names) and solar_qry:  
			sql_report_data_c =f" with base_data as \
								( \
									Select row_number() over(partition by rep_grp,doctyp order by dat desc) id ,t0.* \
									from ( {solar_qry} ) t0 ) \
															\
															\
								select rep_grp,doctyp,sum(case when grp = 'Last 7 days' then cnt else 0 end ) last_7_days, \
									sum(case when grp = 'Last 15 days' then cnt else 0 end ) last_15_days, \
									sum(case when grp = 'Till Date' then cnt else 0 end) till_date \
									, sum(case when grp = 'OPN Entry' then cnt else 0 end) opn_entry \
									,sum(case when grp = 'Draft Entry' then cnt else 0 end) draft_cnt \
								from \
									(select rep_grp,doctyp,'Last 7 days' grp,sum(cnt) cnt,sum(is_opening_cnt) opn_entry,sum(draft_cnt) draft_cnt \
									from base_data \
									where dat >= '{earlier_7days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Last 15 days' grp,sum(cnt) cnt,0,0 \
									from base_data  \
									where dat >= '{earlier_15days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Till Date' grp,sum(cnt) cnt,0,0 \
									from base_data group by doctyp \
									union all \
									select rep_grp,doctyp,'OPN Entry' grp,sum(is_opening_cnt) cnt,0,0 from base_data group by doctyp \
									union all \
										select rep_grp,doctyp,'Draft Entry' grp,sum(draft_cnt) cnt,0,0 \
										from base_data \
										group by doctyp \
									) xyz \
								group by rep_grp,doctyp order by rep_grp"
		
			sql_report_data_d =f" with base_data as \
								( \
									Select row_number() over(partition by doctyp order by dat desc) id ,t0.* \
									from (select 'Delivery Loading' doctyp,date(loading_date) dat,count(name) cnt,0 amount \
										from `tabDelivery Loading` \
										where docstatus<2 and date(loading_date) <= curdate() \
										group by doctyp,date(loading_date) \
										\
										union all \
										select 'HNS Dealer Order' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabHNS Dealer Order` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date)  \
										\
										union all \
										select 'HNS Warranty Certificate' doctyp,date(invoice_date) dat,count(name) cnt,0 amount \
										from `tabHNS Warranty Certificate` \
										where docstatus<2 and date(invoice_date) <= curdate() \
										group by doctyp,date(invoice_date)  \
										\
										union all \
										select 'Carton packing' doctyp,date(pack_date) dat,count(name) cnt,0 amount \
										from `tabCarton packing` \
										where docstatus<2 and date(pack_date) <= curdate() \
										group by doctyp,date(pack_date)  \
										\
										union all \
										select 'HNS Auto Production Entry' doctyp,date(production_date) dat,count(name) cnt,0 amount \
										from `tabHNS Auto Production Entry` \
										where docstatus<2 and date(production_date) <= curdate() \
										group by doctyp,date(production_date)  \
										\
										union all \
										select 'HNS Auto Serial Generation' doctyp,date(creation) dat,count(name) cnt,0 amount \
										from `tabHNS Auto Serial Generation` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  \
										\
										union all \
										select 'HNS Daily Production Summary' doctyp,date(issue_date) dat,count(name) cnt,0 amount \
										from `tabHNS Daily Production Summary` \
										where docstatus<2 and date(issue_date) <= curdate() \
										group by doctyp,date(issue_date)  \
										\
										union all \
										select 'Hns Inprocess QC' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabHns Inprocess QC` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date)  \
										\
										union all \
										select 'Hns Job Material Receipt' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns Job Material Receipt` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Hns Live Consumption' doctyp,date(consumption_date) dat,count(name) cnt,0 amount \
										from `tabHns Live Consumption` \
										where docstatus<2 and date(consumption_date) <= curdate() \
										group by doctyp,date(consumption_date)  \
										\
										union all \
										select 'Hns Live Production' doctyp,date(production_date) dat,count(name) cnt,0 amount \
										from `tabHns Live Production` \
										where docstatus<2 and date(production_date) <= curdate() \
										group by doctyp,date(production_date)  \
										\
										union all \
										select 'Hns Module Defects' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabHns Module Defects` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date)  \
										\
										union all \
										select 'Hns Module QC' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabHns Module QC` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date)  \
										\
										union all \
										select 'Hns Multi Live Production' doctyp,date(production_date) dat,count(name) cnt,0 amount \
										from `tabHns Multi Live Production` \
										where docstatus<2 and date(production_date) <= curdate() \
										group by doctyp,date(production_date)  \
										\
										union all \
										select 'Hns Qc Packing' doctyp,date(creation) dat,count(name) cnt,0 amount \
										from `tabHns Qc Packing` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  \
										\
										union all \
										select 'HNS Quality Check' doctyp,date(qc_date) dat,count(name) cnt,0 amount \
										from `tabHNS Quality Check` \
										where docstatus<2 and date(qc_date) <= curdate() \
										group by doctyp,date(qc_date)  \
										\
										union all \
										select 'HNS Test Certificate' doctyp,date(creation) dat,count(name) cnt,0 amount \
										from `tabHNS Test Certificate` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  \
										\
										union all \
										select 'HNS Test Report Entry' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabHNS Test Report Entry` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date)  \
										\
										union all \
										select 'Pre Challan' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabPre Challan` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date)  \
										\
										union all \
										select 'Rejected Carton Packing' doctyp,date(pack_date) dat,count(name) cnt,0 amount \
										from `tabRejected Carton Packing` \
										where docstatus<2 and date(pack_date) <= curdate() \
										group by doctyp,date(pack_date)  \
											) t0 order by doctyp,dat desc) \
										\
										\
								select doctyp,group_concat(date_format(dat,'%d-%b-%y,%a'),' : ',cast(cnt as int),' : ',FORMAT(amount, 0, 'en_IN')  order by dat desc separator ' <br> ') dates\
								from base_data where id<=5 group by doctyp \
								order by doctyp,dat desc     "
								
								#select doctyp,dat last_date ,cnt last_day_count \
								#from base_data \
								#where id=1  "
	
	
								
	#--- 
		#if mfilt_repo_choice == 'process house - creation date' :
		process_house_qry =''
		process_house_01 = ''
		if frappe.db.exists("DocType", "Grey Inward"):
			process_house_01 = f" select 'Process House : A-1.SALES' rep_grp,'Grey Inward' doctyp,date(creation) dat,count(name) cnt,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(amt) amount \
										from `tabGrey Inward` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all  "
		
		process_house_02 = ''
		if frappe.db.exists("DocType", "Sale Challan"):
			process_house_02 = f" select 'Process House : A-2.SALES' rep_grp,'Sale Challan' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(total_amt) amount \
										from `tabSale Challan` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		process_house_03 = ''
		if frappe.db.exists("DocType", "Grey Return"):
			process_house_03 = f" select 'Process House : A-3.SALES' rep_grp,'Grey Return' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(0) amount \
										from `tabGrey Return` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		process_house_04 = ''
		if frappe.db.exists("DocType", "Physical Stock"):
			process_house_04 = f" select 'Process House : B-1.MANUFACTURING' rep_grp,'Physical Stock' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(total_amount) amount \
										from `tabPhysical Stock` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		process_house_05 = ''
		if frappe.db.exists("DocType", "Production"):
			process_house_05 = f" select 'Process House : B-2.MANUFACTURING' rep_grp,'Production' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(dispatch_amount) amount \
										from `tabProduction` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all  "
		
		process_house_06 = ''
		if frappe.db.exists("DocType", "Process Batch"):
			process_house_06 = f" select 'Process House : B-3.MANUFACTURING' rep_grp,'Process Batch' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(0) amount \
										from `tabProcess Batch` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		process_house_07 = ''
		if frappe.db.exists("DocType", "Slip Wise Issue"):
			process_house_07 = f" select 'Process House : B-5.MANUFACTURING' rep_grp,'Slip Wise Issue' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(total_amount) amount \
										from `tabSlip Wise Issue` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all  "
		
		process_house_08 = ''
		if frappe.db.exists("DocType", "Gate Pass InOut"):
			process_house_08 = f" select 'Process House : B-6.MANUFACTURING' rep_grp,'Gate Pass InOut' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(total_amount) amount \
										from `tabGate Pass InOut` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		process_house_09 = ''
		if frappe.db.exists("DocType", "Lot Movement"):
			process_house_09 = f" select 'Process House : B-7.MANUFACTURING' rep_grp,'Lot Movement' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(0) amount \
										from `tabLot Movement` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		process_house_10 = ''
		if frappe.db.exists("DocType", "Job Issue"):
			process_house_10 = f" select 'Process House : C-1.Job Work' rep_grp,'Job Issue' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(total_amount) amount \
										from `tabJob Issue` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		process_house_11 = ''
		if frappe.db.exists("DocType", "Job Receive"):
			process_house_11 = f" select 'Process House : C-2.Job Work' rep_grp,'Job Receive' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(total_net_amount) amount \
										from `tabJob Receive` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) "

			process_house_qry = process_house_01 + process_house_02 + process_house_03 + process_house_04 + process_house_05 + process_house_06 + process_house_07 + process_house_08 + process_house_09 + process_house_10 + process_house_11
			
		# if mfilt_domain == 'Process House' and process_house_qry :
		if (mfilt_domain == 'Process House' or 'textile_process' in app_names) and process_house_qry :  
			sql_report_data_c =f" with base_data as \
								( \
									Select row_number() over(partition by rep_grp,doctyp order by dat desc) id ,t0.* \
									from ( {process_house_qry} ) t0 ) \
															\
															\
								select rep_grp,doctyp,sum(case when grp = 'Last 7 days' then cnt else 0 end ) last_7_days, \
									sum(case when grp = 'Last 15 days' then cnt else 0 end ) last_15_days, \
									sum(case when grp = 'Till Date' then cnt else 0 end) till_date \
									, sum(case when grp = 'OPN Entry' then cnt else 0 end) opn_entry \
									,sum(case when grp = 'Draft Entry' then cnt else 0 end) draft_cnt \
								from \
									(select rep_grp,doctyp,'Last 7 days' grp,sum(cnt) cnt,sum(is_opening_cnt) opn_entry,sum(draft_cnt) draft_cnt \
									from base_data \
									where dat >= '{earlier_7days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Last 15 days' grp,sum(cnt) cnt,0,0 \
									from base_data  \
									where dat >= '{earlier_15days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Till Date' grp,sum(cnt) cnt,0,0 \
									from base_data group by doctyp \
									union all \
									select rep_grp,doctyp,'OPN Entry' grp,sum(is_opening_cnt) cnt,0,0 from base_data group by doctyp \
									union all \
										select rep_grp,doctyp,'Draft Entry' grp,sum(draft_cnt) cnt,0,0 \
										from base_data \
										group by doctyp \
									) xyz \
								group by rep_grp,doctyp order by rep_grp"
		
			sql_report_data_d =f" with base_data as \
								( \
									Select row_number() over(partition by doctyp order by dat desc) id ,t0.* \
									from (select 'Grey Inward' doctyp,date(transaction_date) dat,count(name) cnt,sum(amt) amount \
										from `tabGrey Inward` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date) \
										\
										union all \
										select 'Sale Challan' doctyp,date(transaction_date) dat,count(name) cnt,sum(total_amt) amount \
										from `tabSale Challan` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
											\
										union all \
										select 'Grey Return' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabGrey Return` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Physical Stock' doctyp,date(transaction_date) dat,count(name) cnt,sum(total_amount) amount \
										from `tabPhysical Stock` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Production' doctyp,date(transaction_date) dat,count(name) cnt,sum(dispatch_amount) amount \
										from `tabProduction` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Process Batch' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabProcess Batch` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Slip Wise Issue' doctyp,date(transaction_date) dat,count(name) cnt,sum(total_amount) amount \
										from `tabSlip Wise Issue` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Gate Pass InOut' doctyp,date(transaction_date) dat,count(name) cnt,sum(total_amount) amount \
										from `tabGate Pass InOut` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Lot Movement' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabLot Movement` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Job Issue' doctyp,date(transaction_date) dat,count(name) cnt,sum(total_amount) amount \
										from `tabJob Issue` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
										\
										union all \
										select 'Job Receive' doctyp,date(transaction_date) dat,count(name) cnt,sum(total_net_amount) amount \
										from `tabJob Receive` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
											) t0 order by doctyp,dat desc) \
										\
								select doctyp,group_concat(date_format(dat,'%d-%b-%y,%a'),' : ',cast(cnt as int),' : ',FORMAT(amount, 0, 'en_IN')  order by dat desc separator ' <br> ') dates\
								from base_data where id<=5 group by doctyp \
								order by doctyp,dat desc     "
								
								#select doctyp,dat last_date ,cnt last_day_count \
								#from base_data \
								#where id=1  "
	#---  

	#--- 
		#if mfilt_repo_choice == 'texurizing - creation date' :
		texurizing_qry =''
		texurizing_01 = ''
		if frappe.db.exists("DocType", "Advance License"):
			texurizing_01 = f" select 'Texurizing : A-1.License' rep_grp,'Advance License' doctyp,date(creation) dat,count(name) cnt,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabAdvance License` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		texurizing_02 = ''
		if frappe.db.exists("DocType", "Hns Beam Tran"):
			texurizing_02 = f" select 'Texurizing : B-2.Beam' rep_grp,'Hns Beam Tran' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Beam Tran` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all  "
		
		texurizing_03 = ''
		if frappe.db.exists("DocType", "Hns Live Beam Production"):
			texurizing_03 = f" select 'Texurizing : B-3.Beam' rep_grp,'Hns Live Beam Production' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Live Beam Production` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		texurizing_04 = ''
		if frappe.db.exists("DocType", "Hns Carton Packing Entry"):
			texurizing_04 = f" select 'Texurizing : C-1.Packing' rep_grp,'Hns Carton Packing Entry' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Carton Packing Entry` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		texurizing_05 = ''
		if frappe.db.exists("DocType", "Hns Carton Pick List"):
			texurizing_05 = f" select 'Texurizing : C-2.Packing' rep_grp,'Hns Carton Pick List' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Carton Pick List` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		texurizing_06 = ''
		if frappe.db.exists("DocType", "Hns Packing Slip print"):
			texurizing_06 = f" select 'Texurizing : C-3.Packing' rep_grp,'Hns Packing Slip print' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Packing Slip print` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		texurizing_07 = ''
		if frappe.db.exists("DocType", "Hns Delivery Order"):
			texurizing_07 = f" select 'Texurizing : D-1.Delivery' rep_grp,'Hns Delivery Order' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Delivery Order` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all  "
		
		texurizing_08 = ''
		if frappe.db.exists("DocType", "Hns GatePass Entry"):
			texurizing_08 = f" select 'Texurizing : D-2.Delivery' rep_grp,'Hns GatePass Entry' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns GatePass Entry` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		texurizing_09 = ''
		if frappe.db.exists("DocType", "Hns Live Production"):
			texurizing_09 = f" select 'Texurizing : E-1.Manufacturing' rep_grp,'Hns Live Production' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Live Production` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		texurizing_10 = ''
		if frappe.db.exists("DocType", "Hns Production"):
			texurizing_10 = f" select 'Texurizing : E-3.Manufacturing' rep_grp,'Hns Production' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Production` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all  "
		
		texurizing_11 = ''
		if frappe.db.exists("DocType", "Hns Support Activities"):
			texurizing_11 = f" select 'Texurizing : E-5.Manufacturing' rep_grp,'Hns Support Activities' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Support Activities` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										\
										union all  "
		
		texurizing_12 = ''
		if frappe.db.exists("DocType", "Hns Performa Invoice"):
			texurizing_12 = f" select 'Texurizing : F-1.Sales' rep_grp,'Hns Performa Invoice' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,sum(total_doc_amount) amount \
										from `tabHns Performa Invoice` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		texurizing_13 = ''
		if frappe.db.exists("DocType", "Hns Product Complaints"):
			texurizing_13 = f" select 'Texurizing : F-2.Sales' rep_grp,'Hns Product Complaints' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Product Complaints` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all  "
		
		texurizing_14 = ''
		if frappe.db.exists("DocType", "Hns Pre Series Printing"):
			texurizing_14 = f" select 'Texurizing : E-6.Manufacturing' rep_grp,'Hns Pre Series Printing' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Pre Series Printing` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  "    
		
		texurizing_qry = texurizing_01 + texurizing_02 + texurizing_03 + texurizing_04 + texurizing_05 + texurizing_06 + texurizing_07 + texurizing_08 + texurizing_09 + texurizing_10 + texurizing_11 + texurizing_12 + texurizing_13 + texurizing_14
		
		# if mfilt_domain == 'Texurizing' and texurizing_qry :
		if (mfilt_domain == 'Texurizing' or 'yarn_texturizer' in app_names) and texurizing_qry :  
			sql_report_data_c =f" with base_data as \
								( \
									Select row_number() over(partition by rep_grp,doctyp order by dat desc) id ,t0.* \
									from ( {texurizing_qry} ) t0 ) \
															\
															\
								select rep_grp,doctyp,sum(case when grp = 'Last 7 days' then cnt else 0 end ) last_7_days, \
									sum(case when grp = 'Last 15 days' then cnt else 0 end ) last_15_days, \
									sum(case when grp = 'Till Date' then cnt else 0 end) till_date \
									, sum(case when grp = 'OPN Entry' then cnt else 0 end) opn_entry \
									,sum(case when grp = 'Draft Entry' then cnt else 0 end) draft_cnt \
								from \
									(select rep_grp,doctyp,'Last 7 days' grp,sum(cnt) cnt,sum(is_opening_cnt) opn_entry,sum(draft_cnt) draft_cnt \
									from base_data \
									where dat >= '{earlier_7days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Last 15 days' grp,sum(cnt) cnt,0,0 \
									from base_data  \
									where dat >= '{earlier_15days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Till Date' grp,sum(cnt) cnt,0,0 \
									from base_data group by doctyp \
									union all \
									select rep_grp,doctyp,'OPN Entry' grp,sum(is_opening_cnt) cnt,0,0 from base_data group by doctyp \
									union all \
										select rep_grp,doctyp,'Draft Entry' grp,sum(draft_cnt) cnt,0,0 \
										from base_data \
										group by doctyp \
									) xyz \
								group by rep_grp,doctyp order by rep_grp"
		
			sql_report_data_d =f" with base_data as \
								( \
									Select row_number() over(partition by doctyp order by dat desc) id ,t0.* \
									from (select 'Advance License' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabAdvance License` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date) \
										\
										union all \
										select 'Hns Beam Tran' doctyp,date(receive_date) dat,count(name) cnt,0 amount \
										from `tabHns Beam Tran` \
										where docstatus<2 and date(receive_date) <= curdate() \
										group by doctyp,date(receive_date)  \
											\
										union all \
										select 'Hns Live Beam Production' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabHns Live Beam Production` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date)  \
											\
										union all \
										select 'Hns Carton Packing Entry' doctyp,date(packing_date) dat,count(name) cnt,0 amount \
										from `tabHns Carton Packing Entry` \
										where docstatus<2 and date(packing_date) <= curdate() \
										group by doctyp,date(packing_date)  \
											\
										union all \
										select 'Hns Carton Pick List' doctyp,date(creation) dat,count(name) cnt,0 amount \
										from `tabHns Carton Pick List` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  \
											\
										union all \
										select 'Hns Packing Slip print' doctyp,date(creation) dat,count(name) cnt,0 amount \
										from `tabHns Packing Slip print` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  \
											\
										union all \
										select 'Hns Delivery Order' doctyp,date(posting_date) dat,count(name) cnt,0 amount \
										from `tabHns Delivery Order` \
										where docstatus<2 and date(posting_date) <= curdate() \
										group by doctyp,date(posting_date)  \
											\
										union all \
										select 'Hns GatePass Entry' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns GatePass Entry` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
											\
										union all \
										select 'Hns Live Production' doctyp,date(manufacturing_date) dat,count(name) cnt,0 amount \
										from `tabHns Live Production` \
										where docstatus<2 and date(manufacturing_date) <= curdate() \
										group by doctyp,date(manufacturing_date)  \
											\
										union all \
										select 'Hns Production' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabHns Production` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date)  \
											\
										union all \
										select 'Hns Support Activities' doctyp,date(date) dat,count(name) cnt,0 amount \
										from `tabHns Support Activities` \
										where docstatus<2 and date(date) <= curdate() \
										group by doctyp,date(date)  \
											\
										union all \
										select 'Hns Performa Invoice' doctyp,date(order_date) dat,count(name) cnt,sum(total_doc_amount) amount \
										from `tabHns Performa Invoice` \
										where docstatus<2 and date(order_date) <= curdate() \
										group by doctyp,date(order_date)  \
											\
										union all \
										select 'Hns Product Complaints' doctyp,date(complaint_date) dat,count(name) cnt,0 amount \
										from `tabHns Product Complaints` \
										where docstatus<2 and date(complaint_date) <= curdate() \
										group by doctyp,date(complaint_date)  \
											\
										union all \
										select 'Hns Pre Series Printing' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHns Pre Series Printing` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
											\
											\
											) t0 order by doctyp,dat desc) \
										\
								select doctyp,group_concat(date_format(dat,'%d-%b-%y,%a'),' : ',cast(cnt as int),' : ',FORMAT(amount, 0, 'en_IN')  order by dat desc separator ' <br> ') dates\
								from base_data where id<=5 group by doctyp \
								order by doctyp,dat desc     "
								
								#select doctyp,dat last_date ,cnt last_day_count \
								#from base_data \
								#where id=1  "
	#---  
 
 
 
 
	#--- 
		#if mfilt_repo_choice == 'garmenting' :
		garmenting_qry =''
		garmenting_01 = ''
		if frappe.db.exists("DocType", "Hns FG Style Master"):
			garmenting_01 = f" select 'Garmenting : M-1.Master' rep_grp,'Hns FG Style Master' doctyp,date(creation) dat,count(name) cnt,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,mrp amount \
										from `tabHns FG Style Master` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		garmenting_02 = ''
		if frappe.db.exists("DocType", "HNS Jobwork Order"):
			garmenting_02 = f" select 'Garmenting : J-1. Jobwork' rep_grp,'HNS Jobwork Order' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHNS Jobwork Order` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all  "
		
		garmenting_03 = ''
		if frappe.db.exists("DocType", "Hns Jobwork Issue Without Batch List"):
			garmenting_03 = f" select 'Garmenting : J-2. Jobwork' rep_grp,'Hns Jobwork Issue Without Batch List' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,total_amount amount \
										from `tabHns Jobwork Issue Without Batch List` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		garmenting_04 = ''
		if frappe.db.exists("DocType", "Hns Jobwork Issue Without Batch"):
			garmenting_04 = f" select 'Garmenting : J-3. Jobwork' rep_grp,'Hns Jobwork Issue Without Batch' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,total_amount amount \
										from `tabHns Jobwork Issue Without Batch` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		garmenting_05 = ''
		if frappe.db.exists("DocType", "Hns Production Issue"):
			garmenting_05 = f" select 'Garmenting : M-1.Manufacturing' rep_grp,'Hns Production Issue' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,total_amount amount \
										from `tabHns Production Issue` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		garmenting_06 = ''
		if frappe.db.exists("DocType", "Hns Production Receive"):
			garmenting_06 = f" select 'Garmenting : M-2.Manufacturing' rep_grp,'Hns Production Receive' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,total_amount amount \
										from `tabHns Production Receive` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										union all "
		
		garmenting_07 = ''
		if frappe.db.exists("DocType", "Hns Manufacturing Plan Sheet"):
			garmenting_07 = f" select 'Garmenting : M-3.Manufacturing' rep_grp,'Hns Manufacturing Plan Sheet' doctyp,date(creation) dat,count(name) cnt ,\
										0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt,0 amount \
										from `tabHns Manufacturing Plan Sheet` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  "
		
 
		
		garmenting_qry = garmenting_01 + garmenting_02 + garmenting_03 + garmenting_04 + garmenting_05 + garmenting_06 + garmenting_07
		
		# if mfilt_domain == 'Garmenting' and garmenting_qry :
		if (mfilt_domain == 'Garmenting' or 'garmenting' in app_names) and garmenting_qry :  
			sql_report_data_c =f" with base_data as \
								( \
									Select row_number() over(partition by rep_grp,doctyp order by dat desc) id ,t0.* \
									from ( {garmenting_qry} ) t0 ) \
															\
															\
								select rep_grp,doctyp,sum(case when grp = 'Last 7 days' then cnt else 0 end ) last_7_days, \
									sum(case when grp = 'Last 15 days' then cnt else 0 end ) last_15_days, \
									sum(case when grp = 'Till Date' then cnt else 0 end) till_date \
									, sum(case when grp = 'OPN Entry' then cnt else 0 end) opn_entry \
									,sum(case when grp = 'Draft Entry' then cnt else 0 end) draft_cnt \
								from \
									(select rep_grp,doctyp,'Last 7 days' grp,sum(cnt) cnt,sum(is_opening_cnt) opn_entry,sum(draft_cnt) draft_cnt \
									from base_data \
									where dat >= '{earlier_7days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Last 15 days' grp,sum(cnt) cnt,0,0 \
									from base_data  \
									where dat >= '{earlier_15days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Till Date' grp,sum(cnt) cnt,0,0 \
									from base_data group by doctyp \
									union all \
									select rep_grp,doctyp,'OPN Entry' grp,sum(is_opening_cnt) cnt,0,0 from base_data group by doctyp \
									union all \
										select rep_grp,doctyp,'Draft Entry' grp,sum(draft_cnt) cnt,0,0 \
										from base_data \
										group by doctyp \
									) xyz \
								group by rep_grp,doctyp order by rep_grp"
		
			sql_report_data_d =f" with base_data as \
								( \
									Select row_number() over(partition by doctyp order by dat desc) id ,t0.* \
									from (select 'Hns FG Style Master' doctyp,date(creation) dat,count(name) cnt,mrp amount \
										from `tabHns FG Style Master` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation) \
										\
										union all \
										select 'HNS Jobwork Order' doctyp,date(transaction_date) dat,count(name) cnt,0 amount \
										from `tabHNS Jobwork Order` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
											\
										union all \
										select 'Hns Jobwork Issue Without Batch' doctyp,date(transaction_date) dat,count(name) cnt,total_amount amount \
										from `tabHns Jobwork Issue Without Batch` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
											\
										union all \
										select 'Hns Jobwork Receive Without Batch' doctyp,date(transaction_date) dat,count(name) cnt,total_amt amount \
										from `tabHns Jobwork Receive Without Batch` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
											\
										union all \
										select 'Hns Production Issue' doctyp,date(transaction_date) dat,count(name) cnt,total_amount amount \
										from `tabHns Production Issue` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
											\
										union all \
										select 'Hns Production Receive' doctyp,date(transaction_date) dat,count(name) cnt,total_amount amount \
										from `tabHns Production Receive` \
										where docstatus<2 and date(transaction_date) <= curdate() \
										group by doctyp,date(transaction_date)  \
											\
										union all \
										select 'Hns Manufacturing Plan Sheet' doctyp,date(creation) dat,count(name) cnt,0 amount \
										from `tabHns Manufacturing Plan Sheet` \
										where docstatus<2 and date(creation) <= curdate() \
										group by doctyp,date(creation)  \
											\
											\
											) t0 order by doctyp,dat desc) \
										\
								select doctyp,group_concat(date_format(dat,'%d-%b-%y,%a'),' : ',cast(cnt as int),' : ',FORMAT(amount, 0, 'en_IN')  order by dat desc separator ' <br> ') dates\
								from base_data where id<=5 group by doctyp \
								order by doctyp,dat desc     "
								
								#select doctyp,dat last_date ,cnt last_day_count \
								#from base_data \
								#where id=1  "
	#---  
		###    frappe.msgprint(msg=f" tmp : {sql_report_data_b} ",title='debug ' )    
	#== End Domain Wise ===================================================================================





		if mfilt_repo_choice == 'journal entry analysis' :
			sql_report_data =f" with base_data as \
								( \
									Select row_number() over(partition by rep_grp,doctyp order by dat desc) id ,t0.* \
									from (select 'D-3.ACCOUNTS' rep_grp,voucher_type doctyp,date(creation) dat, \
										sum( case when is_opening != 'Yes' then 1 else 0 end ) cnt, \
										sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
										from `tabJournal Entry` \
										where docstatus<2 and date(creation) <= curdate() and is_system_generated = 0 \
										group by doctyp,date(creation) \
										\
										) t0 ) \
								select rep_grp,doctyp,sum(case when grp = 'Last 7 days' then cnt else 0 end ) last_7_days, \
									sum(case when grp = 'Last 15 days' then cnt else 0 end ) last_15_days, \
									sum(case when grp = 'Till Date' then cnt when grp = 'OPN Entry' then cnt \
									else 0 end) till_date  \
								from \
									(select rep_grp,doctyp,'Last 7 days' grp,sum(cnt) cnt,sum(is_opening_cnt) opn_entry \
									from base_data \
									where dat >= '{earlier_7days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Last 15 days' grp,sum(cnt) cnt,0 \
									from base_data  \
									where dat >= '{earlier_15days}' group by doctyp  \
									union all \
									select rep_grp,doctyp,'Till Date' grp,sum(cnt) cnt,0 \
									from base_data group by doctyp \
									union all \
									select 'OPN Entry','OPN Entry','OPN Entry' grp,sum(is_opening_cnt) cnt, \
										0 from base_data group by doctyp \
									) xyz \
								group by rep_grp,doctyp order by rep_grp"
		
		
		###frappe.msgprint(msg=f" tmp : {sql_report_data_a} ",title='debug ' ) 
		#if mfilt_repo_choice == 'creation date':                        
		if 'creation date'in mfilt_repo_choice :                             
			det_report_data_a = frappe.db.sql(sql_report_data_a, as_dict=True);
			det_report_data_b = frappe.db.sql(sql_report_data_b, as_dict=True);
		
		if sql_report_data_c :
			det_report_data_c = frappe.db.sql(sql_report_data_c, as_dict=True);
			det_report_data_d = frappe.db.sql(sql_report_data_d, as_dict=True);     
		
		det_report_data = ''    
		if mfilt_repo_choice == 'journal entry analysis' : 
			det_report_data = frappe.db.sql(sql_report_data, as_dict=True);
			
		
		if mfilt_repo_choice == 'creation date': 
			report_data = det_report_data_a
			if mfilt_domain != 'Common' :
				report_data = report_data + det_report_data_c

		else :
			report_data = det_report_data  
			
			
		col_string = []
		#if mfilt_repo_choice == 'creation date' :
		if 'creation date' in mfilt_repo_choice :
			col_string = col_string+hns.create_cols("doctyp","Document Type","Data",'left',200,0,"")
			#col_string = col_string+hns.create_cols("last_7_days","Last 7 Days","Int",'right',100,0)
			#col_string = col_string+hns.create_cols("last_15_days","Last 15 Days","Int",'right',100,0)
			
			col_string = col_string+hns.create_cols("dynamic_info","7days(%)/15days(%)/Total [Draft]","Data",'left',250,0,"")
			col_string = col_string+hns.create_cols("opn_entry","Opening Entries","Int",'right',100,0)
			col_string = col_string+hns.create_cols("dates","Last 5 dates of Entry(Count/Amt)","Data",'left',150,0,"")
			col_string = col_string+hns.create_cols("rep_grp","Group","Data",'left',150,0,"")
			
		if mfilt_repo_choice == 'journal entry analysis' :
			col_string = col_string+hns.create_cols("doctyp","Document Type","Data",'left',200,0,"")
			col_string = col_string+hns.create_cols("till_date","Total Entry","Data",'left',100,0,"")
		
		report_data = report_data_grid = hns.hns_report_grp_subgrp(report_data,f'separate~no_sub_totals,,,,debit,drprod,credit,crprod,interest') 
		
		#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
		#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1
		
		
		#---
		if mfilt_repo_choice == 'creation date' :
			m7d = 0
			m15d = 0
			mtot = 0
			m7d_p = 0
			m15d_p = 0
			mdyna_info = ''
			mdraft = 0
			for row in report_data :
				if  '000008fzz' in row.get('sort_order') :
					mdyna_info = ''
				else  :
					m7d =int(row.get('last_7_days')) if row.get('last_7_days') else 0
					m15d = int(row.get('last_15_days')) if row.get('last_15_days') else 0
					mtot = int(row.get('till_date')) if row.get('till_date') else 0
					mdraft = int(row.get('draft_cnt')) if row.get('draft_cnt') else 0
					if mtot :
						m7d_p = int(m7d*100/mtot)
						m15d_p = int(m15d*100/mtot)
					mdyna_info = str(m7d) + '(' +str(m7d_p) +'% ) / ' + str(m15d) + '(' + str(m15d_p) +'% ) / ' +str(mtot) +' ['+str(mdraft)+'] '
					
				if row.get('doctyp') :
					row.update({'dynamic_info':mdyna_info})
				
		#---
		
		
		
		#---
		if mfilt_repo_choice == 'journal entry analysis' :
			mdyna_info = ''
			for row in report_data :
				if  '000008fzz' in row.get('sort_order') :
					mdyna_info = ''
				else  :
					mtot = int(row.get('till_date')) if row.get('till_date') else 0
					if mtot :
						mdyna_info = str(mtot)
				if row.get('doctyp') :
					row.update({'dynamic_info':mdyna_info})
					
		#---
		#--
		if mfilt_repo_choice == 'creation date' :
			sales_order = 'n' 
			delivery_note = 'n'
			sales_invoice = 'n'
			e_invoice = 'n'
			live_sales_invoice = 'n'
			
			stock_entry_manufacture = 'n'
			stock_entry_material_issue = 'n' 
			stock_entry_material_receipt = 'n' 
			stock_entry_material_transfer = 'n' 
			###stock_entry_repack = 'n'     #As repoack is with purpose which is dynamically used so with concent of SK sir its blank is removed.
			
			purchase_order = 'n'
			purchase_receipt = 'n'
			purchase_invoice = 'n'
			
			payment_Pay = 'n'
			payment_receive = 'n'
			journal_entry = 'n'
			bank_recon_sale = 'n'
			bank_recon_purchase = 'n'
			payment_recon = 'n'
			
			quotation = 'n'
			
			#-
			for row in report_data:
				if row.get('doctyp') == 'Sales Order' :
					sales_order = 'y'        
				if row.get('doctyp') == 'Delivery Note' :
					delivery_note = 'y'   
				if row.get('doctyp') == 'Sales Invoice' :
					sales_invoice = 'y' 
				if row.get('doctyp') == 'e-Invoice' :
					e_invoice = 'y' 
				if row.get('doctyp') == 'Live Sales Invoice' :
					live_sales_invoice = 'y'    
					
				if row.get('doctyp') == 'Stock Entry - Manufacture' :
					stock_entry_manufacture = 'y' 
				if row.get('doctyp') == 'Stock Entry - Material Issue' :
					stock_entry_material_issue = 'y'         
				if row.get('doctyp') == 'Stock Entry - Material Receipt' :
					stock_entry_material_receipt = 'y' 
				if row.get('doctyp') == 'Stock Entry - Material Transfer' :
					stock_entry_material_transfer = 'y'         
				###if row.get('doctyp') == 'Stock Entry - Repack' :     #As repoack is with purpose which is dynamically used so with concent of SK sir its blank is removed.
				###    stock_entry_repack = 'y' 
					
				if row.get('doctyp') == 'Purchase Order' :
					purchase_order = 'y'    
				if row.get('doctyp') == 'Purchase Receipt' :
					purchase_receipt = 'y'   
				if row.get('doctyp') == 'Purchase Invoice' :
					purchase_invoice = 'y'  
					
				if row.get('doctyp') == 'Payment : Pay' :
					payment_Pay = 'y'         
				if row.get('doctyp') == 'Payment : Receive' :
					payment_receive = 'y'   
				if row.get('doctyp') == 'Journal Entry' :
					journal_entry = 'y' 
				if row.get('doctyp') == 'Purchase Invoice Reconcilliation' :
					bank_recon_purchase = 'y' 
				if row.get('doctyp') == 'Sales Invoice Reconcilliation' :
					bank_recon_sale = 'y' 
				if row.get('doctyp') == 'Quotation' :
					quotation = 'y'             
			#-
			
			if sales_order == 'n' :
				report_data.append({'doctyp':'Sales Order','rep_grp':'A-1.SALES'})    
			if delivery_note == 'n' :
				report_data.append({'doctyp':'Delivery Note','rep_grp':'A-2.SALES'})  
			if sales_invoice == 'n' :
				report_data.append({'doctyp':'Sales Invoice','rep_grp':'A-3.SALES'})
			if e_invoice == 'n' :
				report_data.append({'doctyp':'e-Invoice','rep_grp':'A-4.SALES'})
			if live_sales_invoice == 'n' :
				report_data.append({'doctyp':'Live Sales Invoice'}  )   
			
			if stock_entry_manufacture == 'n' :
				report_data.append({'doctyp':'Stock Entry - Manufacture','rep_grp':'B-1.MANUFACTURING'}) 
			if stock_entry_material_issue == 'n'  :
				report_data.append({'doctyp':'Stock Entry - Material Issue','rep_grp':'B-2.MANUFACTURING'}) 
			if stock_entry_material_receipt == 'n'  :
				report_data.append({'doctyp':'Stock Entry - Material Receipt','rep_grp':'B-3.MANUFACTURING'}) 
			if stock_entry_material_transfer == 'n'  :
				report_data.append({'doctyp':'Stock Entry - Material Transfer','rep_grp':'B-4.MANUFACTURING'}) 
			
			###if stock_entry_repack == 'n'  :     #As repoack is with purpose which is dynamically used so with concent of SK sir its blank is removed.
			###   report_data.append({'doctyp':'Stock Entry - Repack','rep_grp':'B-5.MANUFACTURING'}) 
			
			if purchase_order == 'n' :
				report_data.append({'doctyp':'Purchase Order','rep_grp':'C-1.PURCHASE'}) 
			if purchase_receipt == 'n' :
				report_data.append({'doctyp':'Purchase Receipt','rep_grp':'C-2.PURCHASE'}) 
			if purchase_invoice == 'n' :
				report_data.append({'doctyp':'Purchase Invoice','rep_grp':'C-3.PURCHASE'}) 
			
			if payment_Pay == 'n' :
				report_data.append({'doctyp':'Payment : Pay','rep_grp':'D-1.ACCOUNTS'})   
			if payment_receive == 'n' :
				report_data.append({'doctyp':'Payment : Receive','rep_grp':'D-2.ACCOUNTS'})   
			if journal_entry == 'n' :
				report_data.append({'doctyp':'Journal Entry','rep_grp':'D-3.ACCOUNTS'})
		
			if bank_recon_purchase == 'n' :
				report_data.append({'doctyp':'Purchase Invoice Reconcilliation','rep_grp':'D-4.ACCOUNTS'})   
			if bank_recon_sale == 'n' :
				report_data.append({'doctyp':'Sales Invoice Reconcilliation','rep_grp':'D-4.ACCOUNTS'})  
		#   if payment_recon == 'n' :
		#       report_data.append({'doctyp':'Payment Reconcilliation','rep_grp':'D-5.ACCOUNTS'})
		
			if quotation == 'n' :
				report_data.append({'doctyp':'Quotation','rep_grp':'E-1.QUOTATION'})
			
			#-
			
			#--
			report_data_new = []
			for row in report_data :
				if row.get('doctyp') :
					report_data_new.append(row)
			for row in report_data_new :        
				if row.get('rep_grp')==None :
					row.update({'rep_grp':'N/A'})    
			###report_data =  sorted(report_data_new, key=lambda x: (x['doctyp']), reverse=False)

			report_data =  sorted(report_data_new, key=lambda x: (x['rep_grp']), reverse=False)

		#-
			for row in det_report_data_b :
				mdoctype = row.get('doctyp')
				mdates = row.get('dates')
				for row_a in report_data :
					if row_a.get('doctyp') == mdoctype:
						row_a.update({'dates':mdates})
		

				
		


	#--- Start Domain wise ------------------------------------------------------------------------------------------
		#if mfilt_repo_choice == 'trading - creation date' :
		if mfilt_domain == "Trading" or 'textile_trade' in app_names:
			hns_customer_jobwork_inward = 'n' 
			hns_cutting = 'n'
			grey_godown_inward = 'n'
			hns_item_conversion = 'n'
			hns_jobwork_issue = 'n'
			
			hns_jobwork_order = 'n'
			hns_jobwork_receive = 'n' 
			hns_mill_program = 'n' 
			hns_reprocess_issue = 'n' 
			
			
			hns_reprocess_receive = 'n'
			hns_taka_split = 'n'
			hns_textile_qc = 'n'
			
			hns_va_issue = 'n'
			hns_va_receive = 'n'
			hns_warehouse_transfer = 'n'
			hns_pre_purchase_order = 'n'
			hns_dispatch_cutting_planning = 'n'
			hns_item_replacement = 'n'
			
			hns_sales_brokerage_calculation = 'n'
			multi_shade_order = 'n'
			
			
			
			#-
			for row in report_data:
				if row.get('doctyp') == 'Grey Godown Inward' :
					grey_godown_inward = 'y'        
				if row.get('doctyp') == 'Hns Customer Jobwork Inward' :
					hns_customer_jobwork_inward = 'y'   
				if row.get('doctyp') == 'Hns Cutting' :
					hns_cutting = 'y' 
				if row.get('doctyp') == 'Hns Dispatch Cutting Planning' :
					hns_dispatch_cutting_planning = 'y' 
				if row.get('doctyp') == 'Hns Item Conversion' :
					hns_item_conversion = 'y'    
					
				if row.get('doctyp') == 'Hns Item Replacement' :
					hns_item_replacement = 'y' 
				
				if row.get('doctyp') == 'HNS Jobwork Issue' :
					hns_jobwork_issue = 'y'  
					#frappe.msgprint(msg=f" ln-1317 : {row.get('doctyp')} ",title='debug ' ) 
					
				if row.get('doctyp') == 'HNS Jobwork Order' :
					hns_jobwork_order = 'y' 
				if row.get('doctyp') == 'HNS Jobwork Receive' :
					hns_jobwork_receive = 'y'    
					
				if row.get('doctyp') == 'Hns Mill Program' :
					hns_mill_program = 'y'    
				if row.get('doctyp') == 'HNS Pre Purchase Order' :
					hns_pre_purchase_order = 'y'   
				if row.get('doctyp') == 'Hns Reprocess Issue' :
					hns_reprocess_issue = 'y'  
					
				if row.get('doctyp') == 'Hns Reprocess Receive' :
					hns_reprocess_receive = 'y'         
				if row.get('doctyp') == 'Hns Sales Brokerage Calculation' :
					hns_sales_brokerage_calculation = 'y'   
				if row.get('doctyp') == 'Hns Taka Split' :
					hns_taka_split = 'y' 
				if row.get('doctyp') == 'Hns Textile Qc' :
					hns_textile_qc = 'y' 
				if row.get('doctyp') == 'Hns Va Issue' :
					hns_va_issue = 'y' 
				if row.get('doctyp') == 'Hns Va Receive' :
					hns_va_receive = 'y' 

				if row.get('doctyp') == 'Hns Warehouse Transfer' :
					hns_warehouse_transfer = 'y' 
				if row.get('doctyp') == 'Multi Shade Order' :
					multi_shade_order = 'y'                 
			#-
			
			if grey_godown_inward == 'n' :
				report_data.append({'doctyp':'Grey Godown Inward','rep_grp':'B-3.Godown Inward'})    
			if hns_customer_jobwork_inward == 'n' :
				report_data.append({'doctyp':'Hns Customer Jobwork Inward','rep_grp':'B-1.JOB-Inward'})  
			if hns_cutting == 'n' :
				report_data.append({'doctyp':'Hns Cutting','rep_grp':'B-2.Cutting'})
			if hns_dispatch_cutting_planning == 'n' :
				report_data.append({'doctyp':'Hns Dispatch Cutting Planning','rep_grp':'A-1.Dispatch Cutting Planning'})
			if hns_item_conversion == 'n' :
				report_data.append({'doctyp':'Hns Item Conversion','rep_grp':'B-4.Item Conversion'}) 
			
			if hns_item_replacement == 'n' :
				report_data.append({'doctyp':'Hns Item Replacement','rep_grp':'A-2.Item Replacement'}) 
			if hns_jobwork_issue == 'n'  :
				report_data.append({'doctyp':'HNS Jobwork Issue','rep_grp':'B-5.Jobwork Issue'}) 
			if hns_jobwork_order == 'n'  :
				report_data.append({'doctyp':'HNS Jobwork Order','rep_grp':'B-6.Jobwork Order'}) 
			if hns_jobwork_receive == 'n'  :
				report_data.append({'doctyp':'HNS Jobwork Receive','rep_grp':'B-7.Jobwork Receive'}) 
			

			if hns_mill_program == 'n' :
				report_data.append({'doctyp':'Hns Mill Program','rep_grp':'B-9.Mill Program'}) 
			if hns_pre_purchase_order == 'n' :
				report_data.append({'doctyp':'HNS Pre Purhase Order','rep_grp':'C-1.Pre Purhase Order'}) 
			if hns_reprocess_issue == 'n' :
				report_data.append({'doctyp':'Hns Reprocess Issue','rep_grp':'B-10.Reprocess Issue'}) 
			
			if hns_reprocess_receive == 'n' :
				report_data.append({'doctyp':'Hns Reprocess Receive','rep_grp':'B-11.Reprocess Receive'})   
			if hns_sales_brokerage_calculation == 'n' :
				report_data.append({'doctyp':'Hns Sales Brokerage Calculation','rep_grp':'A-3.Sales Brokarage Calculation'})   
			if hns_taka_split == 'n' :
				report_data.append({'doctyp':'Hns Taka Split','rep_grp':'B-12.Taka Split'})
		
			if hns_textile_qc == 'n' :
				report_data.append({'doctyp':'Hns Textile Qc','rep_grp':'B-13.Textile Qc'})   
			if hns_va_issue == 'n' :
				report_data.append({'doctyp':'Hns Va Issue','rep_grp':'B-14.Va Issue'})  

			if hns_va_receive == 'n' :
				report_data.append({'doctyp':'Hns Va Receive','rep_grp':'B-15.Va Receive'})   
			if hns_warehouse_transfer == 'n' :
				report_data.append({'doctyp':'Hns Warehouse Transfer','rep_grp':'B-16.Warehouse Transfer'}) 
			if multi_shade_order == 'n' :
				report_data.append({'doctyp':'Multi Shade Order','rep_grp':'A-5.Multi Shade Order'})        
			#-
			
			#--
			report_data_new = []
			for row in report_data :
				if row.get('doctyp') :
					report_data_new.append(row)
			for row in report_data_new :        
				if row.get('rep_grp')==None :
					row.update({'rep_grp':'N/A'})    
			###report_data =  sorted(report_data_new, key=lambda x: (x['doctyp']), reverse=False)
			report_data =  sorted(report_data_new, key=lambda x: (x['rep_grp']), reverse=False)
		
		#-
			for row in det_report_data_d :
				mdoctype = row.get('doctyp')
				mdates = row.get('dates')
				for row_a in report_data :
					if row_a.get('doctyp') == mdoctype:
						row_a.update({'dates':mdates})
	#----------------------------------------------------
		#if mfilt_repo_choice == 'yarn - creation date' :
		if mfilt_domain == 'Yarn' or 'yarn' in app_names:
			hns_beam_tran = 'n' 
			hns_live_beam_production = 'n'
			hns_multi_live_beam_production = 'n'
			hns_lot_master = 'n'
			hns_production = 'n'
			
			hns_carton_packing_entry = 'n'
			hns_carton_pick_list = 'n' 
			hns_delivery_order = 'n' 
			hns_live_production = 'n' 
			
			
			hns_stock_in = 'n'
			hns_stock_out = 'n'
			
			
			
			#-
			for row in report_data:
				if row.get('doctyp') == 'Hns Beam Tran' :
					hns_beam_tran = 'y'        
				if row.get('doctyp') == 'Hns Live Beam Production' :
					hns_live_beam_production = 'y'   
				if row.get('doctyp') == 'Hns Multi Live Beam Production' :
					hns_multi_live_beam_production = 'y' 
				if row.get('doctyp') == 'Hns Lot Master' :
					hns_lot_master = 'y' 
				if row.get('doctyp') == 'Hns Production' :
					hns_production = 'y'    
					
				if row.get('doctyp') == 'Hns Carton Packing Entry' :
					hns_carton_packing_entry = 'y' 
				
				if row.get('doctyp') == 'Hns Carton Pick List' :
					hns_carton_pick_list = 'y'  
					
				if row.get('doctyp') == 'Hns Delivery Order' :
					hns_delivery_order = 'y' 
				if row.get('doctyp') == 'Hns Live Production' :
					hns_live_production = 'y'    
					
				if row.get('doctyp') == 'Hns Stock In' :
					hns_stock_in = 'y'    
				if row.get('doctyp') == 'Hns Stock Out' :
					hns_stock_out = 'y'   
								
			#-
			
			if hns_beam_tran == 'n' :
				report_data.append({'doctyp':'Hns Beam Tran','rep_grp':'B-1.Beam Tran'})    
			if hns_live_beam_production == 'n' :
				report_data.append({'doctyp':'Hns Live Beam Production','rep_grp':'B-2.Live Beam Production'})  
			if hns_multi_live_beam_production == 'n' :
				report_data.append({'doctyp':'Hns Multi Live Beam Production','rep_grp':'B-3.Multi Live Beam Production'})
			if hns_lot_master == 'n' :
				report_data.append({'doctyp':'Hns Lot Master','rep_grp':'C-1.Lot Master'})
			if hns_production == 'n' :
				report_data.append({'doctyp':'Hns Production','rep_grp':'C-2.Production'}) 
			
			if hns_carton_packing_entry == 'n' :
				report_data.append({'doctyp':'Hns Carton Packing Entry','rep_grp':'C-3.Carton Packing Entry'}) 
			if hns_carton_pick_list == 'n'  :
				report_data.append({'doctyp':'Hns Carton Pick List','rep_grp':'J-1.Carton Pick List'}) 
			if hns_delivery_order == 'n'  :
				report_data.append({'doctyp':'Hns Delivery Order','rep_grp':'J-2.Delivery Order'}) 
			if hns_live_production == 'n'  :
				report_data.append({'doctyp':'Hns Live Production','rep_grp':'J-3.Live Production'}) 
			

			if hns_stock_in == 'n' :
				report_data.append({'doctyp':'Hns Stock In','rep_grp':'J-4.Stock In'}) 
			if hns_stock_out == 'n' :
				report_data.append({'doctyp':'Hns Stock Out','rep_grp':'J-5.Stock Out'}) 
			#if hns_reprocess_issue == 'n' :
			#   report_data.append({'doctyp':'Hns Reprocess Issue','rep_grp':'B-10.Reprocess Issue'}) 
			
					
			#-
			
			#--
			report_data_new = []
			for row in report_data :
				if row.get('doctyp') :
					report_data_new.append(row)
			for row in report_data_new :        
				if row.get('rep_grp')==None :
					row.update({'rep_grp':'N/A'})    
			###report_data =  sorted(report_data_new, key=lambda x: (x['doctyp']), reverse=False)
			report_data =  sorted(report_data_new, key=lambda x: (x['rep_grp']), reverse=False)
		
		#-
			for row in det_report_data_d :
				mdoctype = row.get('doctyp')
				mdates = row.get('dates')
				for row_a in report_data :
					if row_a.get('doctyp') == mdoctype:
						row_a.update({'dates':mdates})


	#----------------------------------------------------
		#if mfilt_repo_choice == 'jacquard - creation date' :
		if mfilt_domain == 'Jacquard' or 'weaving_jakart' in app_names:
			hns_order_closing = 'n'
			hns_taka_receive = 'n'
			hns_jobcard = 'n'
			hns_master_jobcard = 'n'
			hns_beam_trn = 'n'
			hns_sample_creation = 'n'
			hns_jobwork = 'n'
			hns_design_request = 'n'
			hns_design_received = 'n'
			hns_order_closing = 'n'
					
			
			#-
			for row in report_data:
				if row.get('doctyp') == 'Hns Order Closing' :
					hns_order_closing = 'y'        
				if row.get('doctyp') == 'Hns Taka Receive' :
					hns_taka_receive = 'y'   
				if row.get('doctyp') == 'Hns Jobcard' :
					hns_jobcard = 'y' 
				if row.get('doctyp') == 'Hns Master Jobcard' :
					hns_master_jobcard = 'y' 
				if row.get('doctyp') == 'Hns BeamTrn' :
					hns_beam_trn = 'y'    
					
				if row.get('doctyp') == 'Hns Sample Creation' :
					hns_sample_creation = 'y' 
				
				if row.get('doctyp') == 'Hns Jobwork' :
					hns_jobwork = 'y'  
					
				if row.get('doctyp') == 'Hns Design Request' :
					hns_design_request = 'y' 
				if row.get('doctyp') == 'Hns Design Received' :
					hns_design_received = 'y'    
					
				if row.get('doctyp') == 'Hns Order Closing' :
					hns_order_closing = 'y'    
								
			#-
			
			if hns_order_closing == 'n' :
				report_data.append({'doctyp':'Hns Order Closing','rep_grp':'A-1.Weaving Jacquard'})    
			if hns_taka_receive == 'n' :
				report_data.append({'doctyp':'Hns Taka Receive','rep_grp':'A-3.Weaving Jacquard'})  
			if hns_jobcard == 'n' :
				report_data.append({'doctyp':'Hns Jobcard','rep_grp':'A-4.Weaving Jacquard'})
			if hns_master_jobcard == 'n' :
				report_data.append({'doctyp':'Hns Master Jobcard','rep_grp':'A-5.Weaving Jacquard'})
			if hns_sample_creation == 'n' :
				report_data.append({'doctyp':'Hns Sample Creation','rep_grp':'A-7.Weaving Jacquard'}) 
			
			if hns_jobwork == 'n' :
				report_data.append({'doctyp':'Hns Jobwork','rep_grp':'A-8.Weaving Jacquard'}) 
			if hns_design_request == 'n'  :
				report_data.append({'doctyp':'Hns Design Request','rep_grp':'B-1.Design'}) 
			if hns_design_received == 'n'  :
				report_data.append({'doctyp':'Hns Design Received','rep_grp':'B-2.Design'}) 
			if hns_order_closing == 'n'  :
				report_data.append({'doctyp':'Hns Order Closing','rep_grp':'C-1.Weaving'}) 
					
			#-
			
			#--
			report_data_new = []
			for row in report_data :
				if row.get('doctyp') :
					report_data_new.append(row)
			for row in report_data_new :        
				if row.get('rep_grp')==None :
					row.update({'rep_grp':'N/A'})    
			###report_data =  sorted(report_data_new, key=lambda x: (x['doctyp']), reverse=False)
			report_data =  sorted(report_data_new, key=lambda x: (x['rep_grp']), reverse=False)
			
		#-
			for row in det_report_data_d :
				mdoctype = row.get('doctyp')
				mdates = row.get('dates')
				for row_a in report_data :
					if row_a.get('doctyp') == mdoctype:
						row_a.update({'dates':mdates})    
						
						
	#----------------------------------------------------
		#if mfilt_repo_choice == 'solar - creation date' :
		if mfilt_domain == 'Solar' or 'solar_management' in app_names:
			delivery_loading = 'n'
			hns_dealer_order = 'n'
			hns_warranty_certificate = 'n'
			carton_packing = 'n'
			hns_auto_production_entry = 'n'
			hns_auto_serial_generation = 'n'
			hns_daily_production_summary = 'n'
			hns_inprocess_qc = 'n'
			hns_job_material_receipt = 'n'
			hns_live_consumption = 'n'
			hns_live_production = 'n'
			hns_module_defects = 'n'
			hns_module_qc = 'n'
			hns_multi_live_production = 'n'
			hns_qc_packing = 'n'
			hns_quality_check = 'n'
			hns_test_certificate = 'n'
			hns_test_report_entry = 'n'
			pre_challan = 'n'
			rejected_carton_packing = 'n'
					
			
			#-
			for row in report_data:
				if row.get('doctyp') == 'Delivery Loading' :
					delivery_loading = 'y'        
				if row.get('doctyp') == 'HNS Dealer Order' :
					hns_dealer_order = 'y'   
				if row.get('doctyp') == 'HNS Warranty Certificate' :
					hns_warranty_certificate = 'y' 
				if row.get('doctyp') == 'Carton packing' :
					carton_packing = 'y' 
				if row.get('doctyp') == 'HNS Auto Production Entry' :
					hns_auto_production_entry = 'y'   
					
				if row.get('doctyp') == 'HNS Auto Serial Generation' :
					hns_auto_serial_generation = 'y' 
				
				if row.get('doctyp') == 'HNS Daily Production Summary' :
					hns_daily_production_summary = 'y'  
					
				if row.get('doctyp') == 'Hns Inprocess QC' :
					hns_inprocess_qc = 'y' 
				if row.get('doctyp') == 'Hns Job Material Receipt' :
					hns_job_material_receipt = 'y'    
					
				if row.get('doctyp') == 'Hns Live Consumption' :
					hns_live_consumption = 'y'    
					
				if row.get('doctyp') == 'Hns Live Production' :
					hns_live_production = 'y'        
				if row.get('doctyp') == 'Hns Module Defects' :
					hns_module_defects = 'y'   
				if row.get('doctyp') == 'Hns Module QC' :
					hns_module_qc = 'y' 
				if row.get('doctyp') == 'Hns Multi Live Production' :
					hns_multi_live_production = 'y' 
				if row.get('doctyp') == 'Hns Qc Packing' :
					hns_qc_packing = 'y'    
					
				if row.get('doctyp') == 'HNS Quality Check' :
					hns_quality_check = 'y' 
				
				if row.get('doctyp') == 'HNS Test Certificate' :
					hns_test_certificate = 'y'  
					
				if row.get('doctyp') == 'HNS Test Report Entry' :
					hns_test_report_entry = 'y' 
				if row.get('doctyp') == 'Pre Challan' :
					pre_challan = 'y'    
					
				if row.get('doctyp') == 'Rejected Carton Packing' :
					rejected_carton_packing = 'y'                 
								
			#-
			
			if delivery_loading == 'n' :
				report_data.append({'doctyp':'Delivery Loading','rep_grp':'A-1.Sales'})    
			if hns_dealer_order == 'n' :
				report_data.append({'doctyp':'HNS Dealer Order','rep_grp':'A-2.Sales'})  
			if hns_warranty_certificate == 'n' :
				report_data.append({'doctyp':'HNS Warranty Certificate','rep_grp':'A-3.Sales'})
			if carton_packing == 'n' :
				report_data.append({'doctyp':'Carton packing','rep_grp':'B-1.MANUFACTURING'})
			if hns_auto_serial_generation == 'n' :
				report_data.append({'doctyp':'HNS Auto Serial Generation','rep_grp':'B-3.MANUFACTURING'}) 
			
			if hns_auto_serial_generation == 'n' :
				report_data.append({'doctyp':'HNS Auto Serial Generation','rep_grp':'B-3.MANUFACTURING'}) 
			if hns_daily_production_summary == 'n'  :
				report_data.append({'doctyp':'HNS Daily Production Summary','rep_grp':'B-4.MANUFACTURING'}) 
			if hns_inprocess_qc == 'n'  :
				report_data.append({'doctyp':'Hns Inprocess QC','rep_grp':'B-5.MANUFACTURING'}) 
			if hns_job_material_receipt == 'n'  :
				report_data.append({'doctyp':'Hns Job Material Receipt','rep_grp':'B-6.MANUFACTURING'}) 
			if hns_live_consumption == 'n'  :
				report_data.append({'doctyp':'Hns Live Consumption','rep_grp':'B-7.MANUFACTURING'})             

			if hns_live_production == 'n' :
				report_data.append({'doctyp':'Hns Live Production','rep_grp':'B-8.MANUFACTURING'})    
			if hns_module_defects == 'n' :
				report_data.append({'doctyp':'Hns Module Defects','rep_grp':'B-9.MANUFACTURING'})  
			if hns_module_qc == 'n' :
				report_data.append({'doctyp':'Hns Module QC','rep_grp':'B-10.MANUFACTURING'})
			if hns_multi_live_production == 'n' :
				report_data.append({'doctyp':'Hns Multi Live Production','rep_grp':'B-11.MANUFACTURING'})
			if hns_qc_packing == 'n' :
				report_data.append({'doctyp':'Hns Qc Packing','rep_grp':'B-12.MANUFACTURING'}) 
			
			if hns_quality_check == 'n' :
				report_data.append({'doctyp':'HNS Quality Check','rep_grp':'B-13.MANUFACTURING'}) 
			if hns_test_certificate == 'n'  :
				report_data.append({'doctyp':'HNS Test Certificate','rep_grp':'B-14.MANUFACTURING'}) 
			if hns_test_report_entry == 'n'  :
				report_data.append({'doctyp':'HNS Test Report Entry','rep_grp':'B-15.MANUFACTURING'}) 
			if pre_challan == 'n'  :
				report_data.append({'doctyp':'Pre Challan','rep_grp':'B-16.MANUFACTURING'}) 
			if rejected_carton_packing == 'n'  :
				report_data.append({'doctyp':'Rejected Carton Packing','rep_grp':'B-17.MANUFACTURING'})             
									
			#-
			
			#--
			report_data_new = []
			for row in report_data :
				if row.get('doctyp') :
					report_data_new.append(row)
			for row in report_data_new :        
				if row.get('rep_grp')==None :
					row.update({'rep_grp':'N/A'})    
			###report_data =  sorted(report_data_new, key=lambda x: (x['doctyp']), reverse=False)
			report_data =  sorted(report_data_new, key=lambda x: (x['rep_grp']), reverse=False)
			
		#-
			for row in det_report_data_d :
				mdoctype = row.get('doctyp')
				mdates = row.get('dates')
				for row_a in report_data :
					if row_a.get('doctyp') == mdoctype:
						row_a.update({'dates':mdates})              
						

	#----------------------------------------------------
		#if mfilt_repo_choice == 'process house - creation date' :
		if mfilt_domain == 'Process House' or 'textile_process' in app_names:
			grey_inward = 'n'
			sale_challan = 'n'
			grey_return = 'n'
			physical_stock = 'n'
			production = 'n'
			process_batch = 'n'
			slip_wise_issue = 'n'
			gate_pass_inout = 'n'
			lot_movement = 'n'
			job_issue = 'n'
			job_receive = 'n'
					
			
			#-
			for row in report_data:
				if row.get('doctyp') == 'Grey Inward' :
					grey_inward = 'y'        
				if row.get('doctyp') == 'Sale Challan' :
					sale_challan = 'y'   
				if row.get('doctyp') == 'Grey Return' :
					grey_return = 'y' 
				if row.get('doctyp') == 'Physical Stock' :
					physical_stock = 'y' 
				if row.get('doctyp') == 'Production' :
					production = 'y'   
					
				if row.get('doctyp') == 'Process Batch' :
					process_batch = 'y' 
				
				if row.get('doctyp') == 'Slip Wise Issue' :
					slip_wise_issue = 'y'  
					
				if row.get('doctyp') == 'Gate Pass InOut' :
					gate_pass_inout = 'y' 
				if row.get('doctyp') == 'Lot Movement' :
					lot_movement = 'y'    
					
				if row.get('doctyp') == 'Job Issue' :
					job_issue = 'y'    

				if row.get('doctyp') == 'Job Receive' :
					job_receive = 'y'                 
								
			#-
			
			if grey_inward == 'n' :
				report_data.append({'doctyp':'Grey Inward','rep_grp':'A-1.SALES'})    
			if sale_challan == 'n' :
				report_data.append({'doctyp':'Sale Challan','rep_grp':'A-2.SALES'})  
			if grey_return == 'n' :
				report_data.append({'doctyp':'Grey Return','rep_grp':'A-3.SALES'})
			if physical_stock == 'n' :
				report_data.append({'doctyp':'Physical Stock','rep_grp':'B-1.MANUFACTURING'})
			if production == 'n' :
				report_data.append({'doctyp':'Production','rep_grp':'B-2.MANUFACTURING'}) 
			
			if process_batch == 'n' :
				report_data.append({'doctyp':'Process Batch','rep_grp':'B-3.MANUFACTURING'}) 
			if slip_wise_issue == 'n'  :
				report_data.append({'doctyp':'Slip Wise Issue','rep_grp':'B-5.MANUFACTURING'}) 
			if gate_pass_inout == 'n'  :
				report_data.append({'doctyp':'Gate Pass InOut','rep_grp':'B-6.MANUFACTURING'}) 
			if lot_movement == 'n'  :
				report_data.append({'doctyp':'Lot Movement','rep_grp':'B-7.MANUFACTURING'}) 
			if job_issue == 'n'  :
				report_data.append({'doctyp':'Job Issue','rep_grp':'C-1.Job Work'})             

			if job_receive == 'n' :
				report_data.append({'doctyp':'Job Receive','rep_grp':'C-2.Job Work'})  
									
			#-
			
			#--
			report_data_new = []
			for row in report_data :
				if row.get('doctyp') :
					report_data_new.append(row)
			for row in report_data_new :        
				if row.get('rep_grp')==None :
					row.update({'rep_grp':'N/A'})    
			###report_data =  sorted(report_data_new, key=lambda x: (x['doctyp']), reverse=False)
			report_data =  sorted(report_data_new, key=lambda x: (x['rep_grp']), reverse=False)
			
		#-
			for row in det_report_data_d :
				mdoctype = row.get('doctyp')
				mdates = row.get('dates')
				for row_a in report_data :
					if row_a.get('doctyp') == mdoctype:
						row_a.update({'dates':mdates}) 						
						
	#----------------------------------------------------
		#if mfilt_repo_choice == 'texurizing - creation date' :
		if mfilt_domain == 'Texurizing' or 'yarn_texturizer' in app_names :
			advance_license = 'n'
			hns_beam_tran = 'n'
			hns_live_beam_production = 'n'
			hns_carton_packing_entry = 'n'
			hns_carton_pick_list = 'n'
			hns_packing_slip_print = 'n'
			hns_delivery_order = 'n'
			hns_gatepass_entry = 'n'
			hns_live_production = 'n'
			hns_production = 'n'
			hns_support_activities = 'n'
			hns_performa_invoice = 'n'
			hns_product_complaints = 'n'
			hns_pre_series_printing = 'n'
					

			#-
			for row in report_data:
				if row.get('doctyp') == 'Advance License' :
					advance_license = 'y'        
				if row.get('doctyp') == 'Hns Beam Tran' :
					hns_beam_tran = 'y'   
				if row.get('doctyp') == 'Hns Live Beam Production' :
					hns_live_beam_production = 'y' 
				if row.get('doctyp') == 'Hns Carton Packing Entry' :
					hns_carton_packing_entry = 'y' 
				if row.get('doctyp') == 'Hns Carton Pick List' :
					hns_carton_pick_list = 'y'   
				if row.get('doctyp') == 'Hns Packing Slip print' :
					hns_packing_slip_print = 'y' 
				if row.get('doctyp') == 'Hns Delivery Order' :
					hns_delivery_order = 'y'  
				if row.get('doctyp') == 'Hns GatePass Entry' :
					hns_gatepass_entry = 'y' 
				if row.get('doctyp') == 'Hns Live Production' :
					hns_live_production = 'y'    
				if row.get('doctyp') == 'Hns Production' :
					hns_production = 'y'    
				if row.get('doctyp') == 'Hns Support Activities' :
					hns_support_activities = 'y'  
				if row.get('doctyp') == 'Hns Performa Invoice' :
					hns_performa_invoice = 'y'    
				if row.get('doctyp') == 'Hns Product Complaints' :
					hns_product_complaints = 'y'    
				if row.get('doctyp') == 'Hns Pre Series Printing' :
					hns_pre_series_printing = 'y'                    
					

			#-
			
			if advance_license == 'n' :
				report_data.append({'doctyp':'Advance License','rep_grp':'A-1.License'})    
			if hns_beam_tran == 'n' :
				report_data.append({'doctyp':'Hns Beam Tran','rep_grp':'B-2.Beam'})  
			if hns_live_beam_production == 'n' :
				report_data.append({'doctyp':'Hns Live Beam Production','rep_grp':'B-3.Beam'})
			if hns_carton_packing_entry == 'n' :
				report_data.append({'doctyp':'Hns Carton Packing Entry','rep_grp':'C-1.Packing'})
			if hns_carton_pick_list == 'n' :
				report_data.append({'doctyp':'Hns Carton Pick List','rep_grp':'C-2.Packing'}) 
			
			if hns_packing_slip_print == 'n' :
				report_data.append({'doctyp':'Hns Packing Slip print','rep_grp':'C-3.Packing'}) 
			if hns_delivery_order == 'n'  :
				report_data.append({'doctyp':'Hns Delivery Order','rep_grp':'D-1.Delivery'}) 
			if hns_gatepass_entry == 'n'  :
				report_data.append({'doctyp':'Hns GatePass Entry','rep_grp':'D-2.Delivery'}) 
			if hns_live_production == 'n'  :
				report_data.append({'doctyp':'Hns Live Production','rep_grp':'E-1.Manufacturing'}) 
			if hns_production == 'n'  :
				report_data.append({'doctyp':'Hns Production','rep_grp':'E-3.Manufacturing'})    
			if hns_support_activities == 'n' :
				report_data.append({'doctyp':'Hns Support Activities','rep_grp':'E-5.Manufacturing'})  

			if hns_performa_invoice == 'n' :
				report_data.append({'doctyp':'Hns Performa Invoice','rep_grp':'F-1.Sales'})              
			if hns_product_complaints == 'n' :
				report_data.append({'doctyp':'Hns Product Complaints','rep_grp':'F-2.Sales'})  
			if hns_pre_series_printing == 'n' :
				report_data.append({'doctyp':'Hns Pre Series Printing','rep_grp':'E-6.Manufacturing'})             
									
			#-
				
			#--
			report_data_new = []
			for row in report_data :
				if row.get('doctyp') :
					report_data_new.append(row)
			for row in report_data_new :        
				if row.get('rep_grp')==None :
					row.update({'rep_grp':'N/A'})    
			###report_data =  sorted(report_data_new, key=lambda x: (x['doctyp']), reverse=False)
			report_data =  sorted(report_data_new, key=lambda x: (x['rep_grp']), reverse=False)

		#-
			for row in det_report_data_d :
				mdoctype = row.get('doctyp')
				mdates = row.get('dates')
				for row_a in report_data :
					if row_a.get('doctyp') == mdoctype:
						row_a.update({'dates':mdates}) 
		
  
  
  
  
  
  
  
#--------------------------------------------------
		if mfilt_domain == 'Garmenting' or 'garmenting' in app_names :
			hns_fg_style_master = 'n'
			hns_jobwork_order = 'n'
			hns_jobwork_issue_without_batch_list = 'n'
			hns_jobwork_receive_without_batch_list = 'n'
			hns_production_issue = 'n'
			hns_production_receive = 'n'
			hns_manufacturing_plan_sheet = 'n'

							

			#-
			for row in report_data:
				if row.get('doctyp') == 'Hns FG Style Master' :
					hns_fg_style_master = 'y'        
				if row.get('doctyp') == 'HNS Jobwork Order' :
					hns_jobwork_order = 'y'   
				if row.get('doctyp') == 'Hns Jobwork Issue Without Batch List' :
					hns_jobwork_issue_without_batch_list = 'y' 
				if row.get('doctyp') == 'Hns Jobwork Issue Without Batch' :
					hns_jobwork_receive_without_batch_list = 'y' 
				if row.get('doctyp') == 'Hns Production Issue' :
					hns_production_issue = 'y'   
				if row.get('doctyp') == 'Hns Production Receive' :
					hns_production_receive = 'y' 
				if row.get('doctyp') == 'Hns Manufacturing Plan Sheet' :
					hns_manufacturing_plan_sheet = 'y'  
				                  
					

			#-
			
			if hns_fg_style_master == 'n' :
				report_data.append({'doctyp':'Hns FG Style Master','rep_grp':'M-1.Master'})    
			if hns_jobwork_order == 'n' :
				report_data.append({'doctyp':'HNS Jobwork Order','rep_grp':'J-1. Jobwork'})  
			if hns_jobwork_issue_without_batch_list == 'n' :
				report_data.append({'doctyp':'Hns Jobwork Issue Without Batch List','rep_grp':'J-2. Jobwork'})
			if hns_jobwork_receive_without_batch_list == 'n' :
				report_data.append({'doctyp':'Hns Jobwork Issue Without Batch','rep_grp':'J-3. Jobwork'})
			if hns_production_issue == 'n' :
				report_data.append({'doctyp':'Hns Production Issue','rep_grp':'M-1.Manufacturing'}) 
			
			if hns_production_receive == 'n' :
				report_data.append({'doctyp':'Hns Production Receive','rep_grp':'M-2.Manufacturing'}) 
			if hns_manufacturing_plan_sheet == 'n'  :
				report_data.append({'doctyp':'Hns Manufacturing Plan Sheet','rep_grp':'M-3.Manufacturing'}) 
			           
									
			#-
				
			#--
			report_data_new = []
			for row in report_data :
				if row.get('doctyp') :
					report_data_new.append(row)
			for row in report_data_new :        
				if row.get('rep_grp')==None :
					row.update({'rep_grp':'N/A'})    
			###report_data =  sorted(report_data_new, key=lambda x: (x['doctyp']), reverse=False)
			report_data =  sorted(report_data_new, key=lambda x: (x['rep_grp']), reverse=False)

		#-
			for row in det_report_data_d :
				mdoctype = row.get('doctyp')
				mdates = row.get('dates')
				for row_a in report_data :
					if row_a.get('doctyp') == mdoctype:
						row_a.update({'dates':mdates}) 
  										
		#OK #### frappe.msgprint(msg=f" chk-2863 : {report_data} ",title='debug ' ) 
									
	#=== End Domain wise =====================================================================================



		

		
		
		if mfilt_repo_choice == 'xjournal entry analysis' :
			journal_entry = 'n'
			#inter_company_journal_entry = 'n'
			bank_entry = 'n'    
			cash_entry = 'n'       
			credit_card_entry = 'n'  
			debit_note = 'n'  
			credit_note = 'n'  
			contra_entry = 'n'  
			excise_entry = 'n' 
			excise_entry = 'n' 
			write_off_entry = 'n'
			opening_entry = 'n'
			depreciation_entry = 'n'
			exchange_rate_revaluation = 'n'    
			exchange_gain_or_loss = 'n' 
			deferred_revenue = 'n' 
			deferred_expense = 'n'   
			reversal_of_itc = 'n'
			reclaim_of_itc_reversal = 'n'    
			live_sales_invoice = 'n'
			
			for row in report_data:
				if row.get('doctyp') == 'Journal Entry' :
					journal_entry = 'y'     
				#if row.get('doctyp') == 'Inter Company Journal Entry' :
				#    inter_company_journal_entry = 'y'    
				if row.get('doctyp') == 'Bank Entry' :
					bank_entry = 'y'           
				if row.get('doctyp') == 'Cash Entry' :
					cash_entry = 'y' 
				if row.get('doctyp') == 'Credit Card Entry' :
					credit_card_entry = 'y'             
				if row.get('doctyp') == 'Debit Note' :
					debit_note = 'y'              
				if row.get('doctyp') == 'Credit Note' :
					credit_note = 'y'     
				if row.get('doctyp') == 'Contra Entry' :
					contra_entry = 'y'              
				if row.get('doctyp') == 'Excise Entry' :
					excise_entry = 'y'             
				if row.get('doctyp') == 'Write Off Entry' :
					write_off_entry = 'y'               
				if row.get('doctyp') == 'Opening Entry' :
					opening_entry = 'y'   
				if row.get('doctyp') == 'Depreciation Entry' :
					depreciation_entry = 'y'             
				if row.get('doctyp') == 'Exchange Rate Revaluation' :
					exchange_rate_revaluation = 'y'              
				if row.get('doctyp') == 'Exchange Gain Or Loss' :
					exchange_gain_or_loss = 'y'             
				if row.get('doctyp') == 'Deferred Expense' :
					deferred_expense = 'y'              
				if row.get('doctyp') == 'Reversal Of ITC' :
					reversal_of_itc = 'y'    
				if row.get('doctyp') == 'Reclaim of ITC Reversal' :
					reclaim_of_itc_reversal = 'y' 
				if row.get('doctyp') == 'Live Sales Invoice' :
					live_sales_invoice = 'y'             
		
				
					
			if journal_entry == 'n' :
				report_data.append({'doctyp':'Journal Entry'}) 
			#if inter_company_journal_entry == 'n' :
			#   report_data.append({'doctyp':'Inter Company Journal Entry'})
			if bank_entry == 'n' :
				report_data.append({'doctyp':'Bank Entry'}) 
			if cash_entry == 'n' :
				report_data.append({'doctyp':'Cash Entry'})    
			if credit_card_entry == 'n' :
				report_data.append({'doctyp':'Credit Card Entry'})          
			if debit_note == 'n' :
				report_data.append({'doctyp':'Debit Note'})        
			if credit_note == 'n' :
				report_data.append({'doctyp':'Credit Note'})   
			if contra_entry == 'n' :
				report_data.append({'doctyp':'Contra Entry'})       
			if excise_entry == 'n' :
				report_data.append({'doctyp':'Excise Entry'})       
			if write_off_entry == 'n' :
				report_data.append({'doctyp':'Write Off Entry'})       
			if opening_entry == 'n' :
				report_data.append({'doctyp':'Opening Entry'})        
			if depreciation_entry == 'n' :
				report_data.append({'doctyp':'Depreciation Entry'}) 
			if exchange_rate_revaluation == 'n' :
				report_data.append({'doctyp':'Exchange Rate Revaluation'})        
			if exchange_gain_or_loss == 'n' :
				report_data.append({'doctyp':'Exchange Gain Or Loss'}) 
			if deferred_revenue == 'n' :
				report_data.append({'doctyp':'Deferred Revenue'})      
			if deferred_expense == 'n' :
				report_data.append({'doctyp':'Deferred Expense'} )  
			if reversal_of_itc == 'n' :
				report_data.append({'doctyp':'Reversal Of ITC'})   
			if reclaim_of_itc_reversal == 'n' :
				report_data.append({'doctyp':'Reclaim of ITC Reversal'}  ) 
			if live_sales_invoice == 'n' :
				report_data.append({'doctyp':'Live Sales Invoice'}  )        
			
			
		
		if mfilt_repo_choice == 'creation date' :
			for row in report_data :
				if  row.get('dates') :
					row.update({'dates': row['dates'].replace('Mon', '')})
					row.update({'dates': row['dates'].replace('Tue', '')})
					row.update({'dates': row['dates'].replace('Wed', '')})
					row.update({'dates': row['dates'].replace('Thu', '')})
					row.update({'dates': row['dates'].replace('Fri', '')})
					row.update({'dates': row['dates'].replace('Sat', '')})
					
					###frappe.msgprint(msg=f" chk-111 : {row} ",title='debug ' )         
			
		#**************************
		#Report Choice Flow control
		#**************************
		if mfilt_repo_choice  :
			data = col_string,report_data ,report_header 
		else :
			frappe.msgprint(msg=f" <b>****</b> = Default Report Choice Generation...<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...and Party or Account...",title='Alert...!!! ' ) 
				

	#==================================================================================================================================
	#==================================================================================================================================











	#==================================================================================================================================
	#--- Report [2]
	#==================================================================================================================================


	if mfilt_report_mode == "User wise" :       
			
		mreport_name = 'System Process Monitoring - HnsTool'
		report_name = mreport_name
		
		report_columns = None
		report_data  = None
		report_header = 'User wise'
		chart = None
		report_card_summary = None
		
		mfilt_doc_type ='' if filters.filt_doc_type == None else filters.filt_doc_type
		mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
		mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat
		
		mshow_hns_users = 0 if filters.show_hns_users == None else filters.show_hns_users
		where_users = "" if mshow_hns_users else f" and a.owner not like '%hns.%' and a.owner not like '%hardnsoft.%' and a.owner <> 'Administrator'  " 
		
		
		#--
		repo_choices = 'User Wise'            
		#-------          
		mreport_choice_details = hns.hns_update_report_choice(mreport_name,repo_choices)    
		#==    
		
		mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
		if mrep_choi :
			mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
		else :
			mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice
		
	#---
		#--

			
		
	#===
		
		sql_report_data = None
		#=============================================================================================================
		sql_report_data_a =f" select concat(zzz.full_name,' : ',xyz.owner) emp_name,zzz.full_name,xyz.doctype,xyz.owner,sum(case when xyz.count_type='User Total Entry' then xyz.cnt else 0 end) user_total, \
							sum(case when xyz.count_type='Draft Entry' then xyz.cnt else 0 end) draft_entry, \
								sum(case when xyz.count_type='Submitted Entry' then xyz.cnt else 0 end) submitted_entry, \
								sum(case when xyz.count_type='Cacelled Entry' then xyz.cnt else 0 end) cacelled_entry \
								,sum(xyz.7_days_only_submitted) 7_days_only_submitted\
								,sum(xyz.15_days_only_submitted) 15_days_only_submitted \
								,sum(case when xyz.count_type='User Total Entry' then xyz.opn_cnt else 0 end) opn_total \
								"+hns.set_additional_fields(filters.filt_repo_choice)+ f"    \
								from \
								(select a.owner,'Sales Invoice' doctype,'User Total Entry' count_type,\
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Invoice` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f" \
									union all \
									select a.owner,'Sales Invoice' doctype,'Draft Entry' count_type,\
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Invoice` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f" \
									union all \
									select  a.owner,'Sales Invoice' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabSales Invoice` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days_only_submitted \
									,(SELECT ifnull(count(name),0) FROM `tabSales Invoice` aa WHERE  aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner ) 15_days_only_submitted \
									from `tabSales Invoice` a  \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f" group by a.owner \
									union all \
									select a.owner,'Sales Invoice' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Invoice` a  \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									\
									union all \
									select a.owner,'Customer' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabCustomer` a  \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Customer' doctype,'Submitted Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,ifnull((SELECT  ifnull(count(name),0) FROM `tabCustomer` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT  ifnull(count(name),0) FROM `tabCustomer` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabCustomer` a  \
									where 1=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									\
									union all   \
									select a.owner,'Supplier' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSupplier` a  \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select  a.owner,'Supplier' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabSupplier` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabSupplier` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabSupplier` a  \
									where 1=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									group by a.owner \
									\
									union all \
									select a.owner,'Account' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabAccount` a  \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select  a.owner,'Account' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabAccount` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabAccount` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabAccount` a  \
									where 1=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									group by a.owner \
									\
									union all \
									select a.owner,'BOM' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabBOM` a  \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'BOM' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabBOM` a  \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select  a.owner,'BOM' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabBOM` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabBOM` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabBOM` a  \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'BOM' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabBOM` a  \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
									union all \
									select a.owner,'BOM Item' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabBOM Item` a  \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'BOM Item' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabBOM Item` a  \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select   a.owner,'BOM Item' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabBOM Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabBOM Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabBOM Item` a  \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'BOM Item' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabBOM Item` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
									union all \
									select a.owner,'Subcontracting BOM' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting BOM` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Subcontracting BOM' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting BOM` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Subcontracting BOM' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting BOM` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
									union all \
									select a.owner,'Production Plan' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabProduction Plan` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Production Plan' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabProduction Plan` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Production Plan' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabProduction Plan` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabProduction Plan` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabProduction Plan` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Production Plan' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabProduction Plan` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
									union all \
									select a.owner,'Production Plan Item' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabProduction Plan Item` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Production Plan Item' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabProduction Plan Item` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select  a.owner,'Production Plan Item' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabProduction Plan Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabProduction Plan Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabProduction Plan Item` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Production Plan Item' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabProduction Plan Item` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
									union all \
									select a.owner,'Material Request' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabMaterial Request` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Material Request' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabMaterial Request` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Material Request' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabMaterial Request` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabMaterial Request` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabMaterial Request` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}'  " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Material Request' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabMaterial Request` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  "
		
		
		
		sql_report_data_b =f"   union all \
								select a.owner,'Material Request Item' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
								,0 7_days_only_submitted \
								,0 15_days_only_submitted \
								from `tabMaterial Request Item` a   \
								where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								union all \
								select a.owner,'Material Request Item' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
								,0 7_days_only_submitted \
								,0 15_days_only_submitted \
								from `tabMaterial Request Item` a   \
								where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								union all \
								select  a.owner,'Material Request Item' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabMaterial Request Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabMaterial Request Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabMaterial Request Item` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Material Request Item' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabMaterial Request Item` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
									union all \
									select a.owner,'Stock Entry' doctype,'User Total Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Entry` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Stock Entry' doctype,'Draft Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Entry` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select  a.owner,'Stock Entry' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabStock Entry` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabStock Entry` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabStock Entry` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Stock Entry' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Entry` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
									union all \
									select a.owner,'Stock Entry Detail' doctype,'User Total Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Entry Detail` a left join `tabStock Entry` b on a.parent=b.name     \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Stock Entry Detail' doctype,'Draft Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Entry Detail` a left join `tabStock Entry` b on a.parent=b.name     \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select   a.owner,'Stock Entry Detail' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabStock Entry Detail` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabStock Entry Detail` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabStock Entry Detail` a left join `tabStock Entry` b  on a.parent=b.name     \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Stock Entry Detail' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Entry Detail` a left join `tabStock Entry` b on a.parent=b.name   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									\
									union all \
									select a.owner,'Stock Reconciliation' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Reconciliation` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Stock Reconciliation' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Reconciliation` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select  a.owner,'Stock Reconciliation' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabStock Reconciliation` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabStock Reconciliation` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabStock Reconciliation` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Stock Reconciliation' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Reconciliation` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
									union all \
									select a.owner,'Subcontracting Order' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting Order` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Subcontracting Order' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting Order` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Subcontracting Order' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabSubcontracting Order` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabSubcontracting Order` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabSubcontracting Order` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Subcontracting Order' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting Order` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
									union all \
									select a.owner,'Subcontracting Receipt' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting Receipt` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Subcontracting Receipt' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting Receipt` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Subcontracting Receipt' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabSubcontracting Receipt` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabSubcontracting Receipt` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabSubcontracting Receipt` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Subcontracting Receipt' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting Receipt` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
									union all \
									select a.owner,'Work Order' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabWork Order` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Work Order' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabWork Order` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Work Order' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabWork Order` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabWork Order` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabWork Order` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Work Order' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabWork Order` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
									union all \
									select a.owner,'Work Order Item' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabWork Order Item` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Work Order Item' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabWork Order Item` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Work Order Item' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabWork Order Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabWork Order Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabWork Order Item` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Work Order Item' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabWork Order Item` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
									union all \
									select a.owner,'Sales Order'  doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Order` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Sales Order' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Order` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Sales Order' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabSales Order` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabSales Order` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabSales Order` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Sales Order' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Order` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
									union all \
									select a.owner,'Sales Order Item' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Order Item` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Sales Order Item' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Order Item` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Sales Order Item' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabSales Order Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabSales Order Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabSales Order Item` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Sales Order Item' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Order Item` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
									union all \
									select a.owner,'Sales Invoice Item' doctype,'User Total Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Invoice Item` a left join `tabSales Invoice` b on a.parent=b.name \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Sales Invoice Item' doctype,'Draft Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Invoice Item` a left join `tabSales Invoice` b on a.parent=b.name  \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select  a.owner,'Sales Invoice Item' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabSales Invoice Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabSales Invoice Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabSales Invoice Item` a left join `tabSales Invoice` b on a.parent=b.name  \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Sales Invoice Item' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Invoice Item` a left join `tabSales Invoice` b on a.parent=b.name  \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"    "
		
		sql_report_data_c =f"   union all \
									select a.owner,'Delivery Note' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabDelivery Note` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Delivery Note' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabDelivery Note` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select  a.owner,'Delivery Note' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabDelivery Note` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabDelivery Note` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabDelivery Note` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Delivery Note' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabDelivery Note` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
									union all \
									select a.owner,'Delivery Note Item' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabDelivery Note Item` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Delivery Note Item' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabDelivery Note Item` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select  a.owner,'Delivery Note Item' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabDelivery Note Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabDelivery Note Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabDelivery Note Item` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Delivery Note Item' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabDelivery Note Item` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f" \
								\
									union all \
									select a.owner,'Packing Slip' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPacking Slip` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Packing Slip' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPacking Slip` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select  a.owner,'Packing Slip' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabPacking Slip` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabPacking Slip` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabPacking Slip` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Packing Slip' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPacking Slip` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
									union all \
									select a.owner,'Purchase Order' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Order` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Purchase Order' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Order` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select  a.owner,'Purchase Order' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabPurchase Order` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabPurchase Order` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabPurchase Order` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}'  " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Purchase Order' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Order` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
									union all \
									select a.owner,'Purchase Receipt' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Receipt` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select a.owner,'Purchase Receipt' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Receipt` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									union all \
									select   a.owner,'Purchase Receipt' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabPurchase Receipt` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabPurchase Receipt` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabPurchase Receipt` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Purchase Receipt' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Receipt` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								\
									union all \
									select a.owner,'Purchase Receipt Item' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Receipt Item` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select a.owner,'Purchase Receipt Item' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Receipt Item` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select  a.owner,'Purchase Receipt Item' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabPurchase Receipt Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabPurchase Receipt Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabPurchase Receipt Item` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner   \
									union all \
									select a.owner,'Purchase Receipt Item' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Receipt Item` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								\
									union all \
									select a.owner,'Purchase Invoice' doctype,'User Total Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Invoice` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select a.owner,'Purchase Invoice' doctype,'Draft Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Invoice` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select  a.owner,'Purchase Invoice' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabPurchase Invoice` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabPurchase Invoice` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabPurchase Invoice` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner   \
									union all \
									select a.owner,'Purchase Invoice' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Invoice` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									\
									union all \
									select a.owner,'Purchase Invoice Item' doctype,'User Total Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Invoice Item` a left join `tabPurchase Invoice` b on a.parent=b.name \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select a.owner,'Purchase Invoice Item' doctype,'Draft Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Invoice Item` a left join `tabPurchase Invoice` b on a.parent=b.name \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select  a.owner,'Purchase Invoice Item' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabPurchase Invoice Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabPurchase Invoice Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabPurchase Invoice Item` a  left join `tabPurchase Invoice` b on a.parent=b.name\
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner   \
									union all \
									select a.owner,'Purchase Invoice Item' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Invoice Item` a left join `tabPurchase Invoice` b on a.parent=b.name \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									\
									union all \
									select a.owner,'Landed Cost Voucher' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabLanded Cost Voucher` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select a.owner,'Landed Cost Voucher' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabLanded Cost Voucher` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select  a.owner,'Landed Cost Voucher' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabLanded Cost Voucher` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabLanded Cost Voucher` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabLanded Cost Voucher` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner   \
									union all \
									select a.owner,'Landed Cost Voucher' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabLanded Cost Voucher` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"     \
									\
									union all \
									select a.owner,'Quotation' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabQuotation` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select a.owner,'Quotation' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabQuotation` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select  a.owner,'Quotation' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabQuotation` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabQuotation` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabQuotation` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner   \
									union all \
									select a.owner,'Quotation' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabQuotation` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								\
									union all \
									select a.owner,'Request for Quotation' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabRequest for Quotation` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select a.owner,'Request for Quotation' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabRequest for Quotation` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select  a.owner,'Request for Quotation' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabRequest for Quotation` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabRequest for Quotation` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabRequest for Quotation` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
									union all \
									select a.owner,'Request for Quotation' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabRequest for Quotation` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"    "
						
		sql_report_data_d =f"   union all \
									select a.owner,'Supplier Quotation' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabSupplier Quotation` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select a.owner,'Supplier Quotation' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabSupplier Quotation` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select  a.owner,'Supplier Quotation' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabSupplier Quotation` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabSupplier Quotation` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabSupplier Quotation` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   group by a.owner  \
									union all \
									select a.owner,'Supplier Quotation' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabSupplier Quotation` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								\
									union all \
									select a.owner,'GL Entry' doctype,'User Total Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabGL Entry` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select a.owner,'GL Entry' doctype,'Draft Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabGL Entry` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select  a.owner,'GL Entry' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabGL Entry` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabGL Entry` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabGL Entry` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner   \
									union all \
									select a.owner,'GL Entry' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabGL Entry` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									\
									union all \
									select a.owner,'Payment Entry' doctype,'User Total Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabPayment Entry` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select a.owner,'Payment Entry' doctype,'Draft Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabPayment Entry` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select   a.owner,'Payment Entry' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabPayment Entry` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabPayment Entry` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabPayment Entry` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner   \
									union all \
									select a.owner,'Payment Entry' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabPayment Entry` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									\
									union all \
									select a.owner,'Hns Provisional Entry' doctype,'User Total Entry' count_type, \
									(case when ifnull(is_opening,'') <> 'Yes' then 1 else 0 end) cnt, \
									(case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabHns Provisional Entry` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select   a.owner,'Hns Provisional Entry' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabHns Provisional Entry` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabHns Provisional Entry` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabHns Provisional Entry` a \
									where 1=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner \
									union all \
									select a.owner,'Hns Provisional Entry' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabHns Provisional Entry` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								\
									union all \
									select a.owner,'User' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabUser` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select   a.owner,'User' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabUser` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabUser` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabUser` a \
									where 1=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									group by a.owner \
									union all \
									select a.owner,'User' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabUser` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"       \
									\
									union all \
									select a.owner,'Communication' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabCommunication` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select   a.owner,'Communication' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabCommunication` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabCommunication` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabCommunication` a \
									where 1=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									group by a.owner \
									union all \
									select a.owner,'Communication' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabCommunication` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								\
									union all \
									select a.owner,'Deleted Document' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabDeleted Document` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"    \
									union all \
									select a.owner,'Deleted Document' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabDeleted Document` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								\
									union all \
									select a.owner,'Role' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									,0 15_days \
									from `tabRole` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select a.owner,'Role' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									,0 15_days \
									from `tabRole` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									union all \
									select a.owner,'Role' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									,0 15_days \
									from `tabRole` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' \
								" + where_users +f"   ) xyz \
								left join `tabUser` zzz on xyz.owner = zzz.name \
								where xyz.owner is not null  " + hns.set_preset_filters(filters.filt_repo_choice) 
		
		
		
		#--- Domain wise docs ----------------------------------------------------------------------------------------------------
		sql_report_data_aa = ''
		sql_report_data_bb = ''
		sql_report_data_cc = ''
		sql_report_data_dd = ''
		sql_report_data_ee = ''
		sql_report_data_ff = ''
		
		texurizing_sql = ''
		texurizing_01 = ''
		if frappe.db.exists("DocType", "Hns Live Beam Production"):
			texurizing_01 = f" union all \
											select a.owner,'Texurizing : Hns Live Beam Production' doctype,'User Total Entry' count_type, \
											1 cnt, \
											0 opn_cnt \
											,0 7_days \
											, 0 15_days \
											from `tabHns Live Beam Production` a \
											where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users } "


		texurizing_02 = ''
		if frappe.db.exists("DocType", "Hns Carton Packing Entry"):
			texurizing_02 = f" union all \
										select a.owner,'Texurizing : Hns Carton Packing Entry' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Carton Packing Entry` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} " 
	
		
		texurizing_03 = ''
		if frappe.db.exists("DocType", "Hns Packing Slip print"):
			texurizing_03 = f" union all \
										select a.owner,'Texurizing : Hns Packing Slip print' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Packing Slip print` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}'  {where_users} "
		
		texurizing_04 = ''
		if frappe.db.exists("DocType", "Hns Delivery Order"):
			texurizing_04 = f" union all \
										select a.owner,'Texurizing : Hns Delivery Order' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Delivery Order` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		texurizing_05 = ''
		if frappe.db.exists("DocType", "Hns GatePass Entry"):
			texurizing_05 = f" union all \
										select a.owner,'Texurizing : Hns GatePass Entry' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns GatePass Entry` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		texurizing_06 = ''
		if frappe.db.exists("DocType", "Hns Live Production"):
			texurizing_06 = f" union all \
										select a.owner,'Texurizing : Hns Live Production' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Live Production` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users}  "
		
		texurizing_07 = ''
		if frappe.db.exists("DocType", "Hns Production"):
			texurizing_07 = f" union all \
										select a.owner,'Texurizing : Hns Production' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Production` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		texurizing_sql = texurizing_01 + texurizing_02 + texurizing_03 + texurizing_04 + texurizing_05 + texurizing_06 + texurizing_07 
		
		if (mfilt_domain == "Texurizing" or 'yarn_texturizer' in app_names ) and texurizing_sql:
			sql_report_data_aa = texurizing_sql
								
								
		#-----------------------------
		process_house_qry =''
		process_house_01 = ''
		if frappe.db.exists("DocType", "Grey Inward") :
			process_house_01 = f" union all \
										select a.owner,'Process House : Grey Inward' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabGrey Inward` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "  

		process_house_02 = ''
		if frappe.db.exists("DocType", "Sale Challan"):
			process_house_02 = f"    union all \
										select a.owner,'Process House : Sale Challan' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabSale Challan` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		process_house_03 = ''
		if frappe.db.exists("DocType", "Physical Stock"):
			process_house_03 = f" union all \
										select a.owner,'Process House : Grey Return' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabPhysical Stock` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		process_house_04 = ''
		if frappe.db.exists("DocType", "Physical Stock"):
			process_house_04 = f" union all \
										select a.owner,'Process House : Physical Stock' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabPhysical Stock` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		process_house_05 = ''
		if frappe.db.exists("DocType", "Production"):
			process_house_05 = f" union all \
										select a.owner,'Process House : Production' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabProduction` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		process_house_06 = ''
		if frappe.db.exists("DocType", "Process Batch"):
			process_house_06 = f" union all \
										select a.owner,'Process House : Process Batch' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabProcess Batch` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		process_house_07 = ''
		if frappe.db.exists("DocType", "Slip Wise Issue"):
			process_house_07 = f" union all \
										select a.owner,'Process House : Slip Wise Issue' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabSlip Wise Issue` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		process_house_08 = ''
		if frappe.db.exists("DocType", "Gate Pass InOut"):
			process_house_08 = f" union all \
										select a.owner,'Process House : Gate Pass InOut' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabGate Pass InOut` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		process_house_09 = ''
		if frappe.db.exists("DocType", "Lot Movement"):
			process_house_09 = f" union all \
										select a.owner,'Process House : Lot Movement' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabLot Movement` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								"
		
		process_house_10 = ''
		if frappe.db.exists("DocType", "Job Issue"):
			process_house_10 = f" union all \
										select a.owner,'Process House : Job Issue' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabJob Issue` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users}  "
		
		process_house_11 = ''
		if frappe.db.exists("DocType", "..."):
			process_house_11 = f" union all \
										select a.owner,'Process House : Job Receive' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabJob Receive` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "        
		
		process_house_qry = process_house_01 + process_house_02 + process_house_03 + process_house_04 + process_house_05 + process_house_06 + process_house_07 + process_house_08 + process_house_09 + process_house_10 + process_house_11
		
		if (mfilt_domain == "Process House" or 'textile_process' in app_names)and process_house_qry :
			sql_report_data_aa = process_house_qry
								
		#---------------------------
		#Solar---
		solar_qry =''
		solar_01 = ''
		if frappe.db.exists("DocType", "Delivery Loading"):
			solar_01 = f" union all \
										select a.owner,'Solar : Delivery Loading' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabDelivery Loading` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users } "
		
		solar_02 = ''
		if frappe.db.exists("DocType", "HNS Dealer Order"):
			solar_02 = f"  union all \
										select a.owner,'Solar : HNS Dealer Order' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Dealer Order` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_03 = ''
		if frappe.db.exists("DocType", "HNS Warranty Certificate"):
			solar_03 = f" union all \
										select a.owner,'Solar : HNS Warranty Certificate' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Warranty Certificate` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}'  {where_users} "
		
		solar_04 = ''
		if frappe.db.exists("DocType", "Carton packing"):
			solar_04 = f" union all \
										select a.owner,'Solar : Carton packing' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabCarton packing` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}'  {where_users} "
		
		solar_05 = ''
		if frappe.db.exists("DocType", "..."):
			solar_05 = f" union all \
										select a.owner,'Solar : HNS Auto Production Entry' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Auto Production Entry` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}'  {where_users} "
		
		solar_06 = ''
		if frappe.db.exists("DocType", "HNS Auto Serial Generation"):
			solar_06 = f" union all \
										select a.owner,'Solar : HNS Auto Serial Generation' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Auto Serial Generation` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_07 = ''
		if frappe.db.exists("DocType", "HNS Daily Production Summary"):
			solar_07 = f" union all \
										select a.owner,'Solar : HNS Daily Production Summary' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Daily Production Summary` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}'  {where_users} "
		
		solar_08 = ''
		if frappe.db.exists("DocType", "Hns Inprocess QC"):
			solar_08 = f" union all \
										select a.owner,'Solar : Hns Inprocess QC' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Inprocess QC` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_09 = ''
		if frappe.db.exists("DocType", "Hns Job Material Receipt"):
			solar_09 = f" union all \
										select a.owner,'Solar : Hns Job Material Receipt' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Job Material Receipt` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_10 = ''
		if frappe.db.exists("DocType", "Hns Live Consumption"):
			solar_10 = f" union all \
										select a.owner,'Solar : Hns Live Consumption' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Live Consumption` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_11 = ''
		if frappe.db.exists("DocType", "Hns Live Production"):
			solar_11 = f" union all \
										select a.owner,'Solar : Hns Live Production' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Live Production` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_12 = ''
		if frappe.db.exists("DocType", "Hns Module Defects"):
			solar_12 = f" union all \
										select a.owner,'Solar : Hns Module Defects' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Module Defects` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_13 = ''
		if frappe.db.exists("DocType", "Hns Module QC"):
			solar_13 = f" union all \
										select a.owner,'Solar : Hns Module QC' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Module QC` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_14 = ''
		if frappe.db.exists("DocType", "Hns Multi Live Production"):
			solar_14 = f" union all \
										select a.owner,'Solar : Hns Multi Live Production' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Multi Live Production` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_15 = ''
		if frappe.db.exists("DocType", "Hns Qc Packing"):
			solar_15 = f" union all \
										select a.owner,'Solar : Hns Qc Packing' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Qc Packing` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_16 = ''
		if frappe.db.exists("DocType", "HNS Quality Check"):
			solar_16 = f" union all \
										select a.owner,'Solar : HNS Quality Check' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Quality Check` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_17 = ''
		if frappe.db.exists("DocType", "HNS Test Certificate"):
			solar_17 = f" union all \
										select a.owner,'Solar : HNS Test Certificate' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Test Certificate` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_18 = ''
		if frappe.db.exists("DocType", "HNS Test Report Entry"):
			solar_18 = f" union all \
										select a.owner,'Solar : HNS Test Report Entry' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Test Report Entry` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_19 = ''
		if frappe.db.exists("DocType", "Pre Challan"):
			solar_19 = f" union all \
										select a.owner,'Solar : Pre Challan' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabPre Challan` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_20 = ''
		if frappe.db.exists("DocType", "Rejected Carton Packing"):
			solar_20 = f" union all \
										select a.owner,'Solar : Rejected Carton Packing' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabRejected Carton Packing` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_qry = solar_01 + solar_02 + solar_03 + solar_04 + solar_05 + solar_06 + solar_07 + solar_08 + solar_09 + solar_10 + solar_11 + solar_12 + solar_13 + solar_14 + solar_15 + solar_16 + solar_17 + solar_18 + solar_19 + solar_20
		
		if (mfilt_domain == "Solar" or 'solar_management' in app_names) and solar_qry:
			sql_report_data_aa = solar_qry
		#---------------------------
		jacquard_qry =''
		jacquard_01 = ''
		if frappe.db.exists("DocType", "Hns Order Closing") :
			jacquard_01 = f" union all \
										select a.owner,'Jacquard : Hns Order Closing' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Order Closing` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "      

		jacquard_02 = ''
		# if frappe.db.exists("DocType", "Hns Taka Receive"):
		# 	jacquard_02 = f" union all \
		# 								select a.owner,'Jacquard : Hns Taka Receive' doctype,'User Total Entry' count_type, \
		# 								1 cnt, \
		# 								0 opn_cnt \
		# 								,0 7_days \
		# 								, 0 15_days \
		# 								from `tabHns Taka Receive` a \
		# 								where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		jacquard_03 = ''
		if frappe.db.exists("DocType", "Hns Jobcard"):
			jacquard_03 = f" union all \
										select a.owner,'Jacquard : Hns Jobcard' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Jobcard` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		jacquard_04 = ''
		if frappe.db.exists("DocType", "Hns Master Jobcard"):
			jacquard_04 = f" union all \
										select a.owner,'Jacquard : Hns Master Jobcard' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Master Jobcard` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		jacquard_05 = ''
		if frappe.db.exists("DocType", "Hns BeamTrn"):
			jacquard_05 = f" union all \
										select a.owner,'Jacquard : Hns BeamTrn' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns BeamTrn` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		jacquard_06 = ''
		if frappe.db.exists("DocType", "Hns Sample Creation"):
			jacquard_06 = f" union all \
										select a.owner,'Jacquard : Hns Sample Creation' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Sample Creation` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								"
		
		jacquard_07 = ''
		if frappe.db.exists("DocType", "Hns Jobwork"):
			jacquard_07 = f" union all \
										select a.owner,'Jacquard : Hns Jobwork' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Jobwork` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		jacquard_08 = ''
		if frappe.db.exists("DocType", "Hns Design Request"):
			jacquard_08 = f" union all \
										select a.owner,'Jacquard : Hns Design Request' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Design Request` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		jacquard_09 = ''
		if frappe.db.exists("DocType", "Hns Design Received"):
			jacquard_09 = f" union all \
										select a.owner,'Jacquard : Hns Design Received' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Design Received` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		jacquard_10 = ''
		if frappe.db.exists("DocType", "Hns Order Closing"):
			jacquard_10 = f" union all \
										select a.owner,'Jacquard : Hns Order Closing' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Order Closing` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "

		
		jacquard_qry = jacquard_01 + jacquard_02 + jacquard_03 + jacquard_04 + jacquard_05 + jacquard_06 + jacquard_07 + jacquard_08 + jacquard_09 + jacquard_10
		
		if (mfilt_domain == "Jacquard" or 'weaving_jakart' in app_names) and jacquard_qry :
			sql_report_data_aa = jacquard_qry
		#---------------------------
		#Yarn ---
		yarn_qry =''
		yarn_qry_01 = ''
		if frappe.db.exists("DocType", "Hns Beam Tran") :
			yarn_qry_01 = f" union all \
										select a.owner,'Yarn : Hns Beam Tran' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Beam Tran` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} " 

		yarn_qry_02 = ''
		if frappe.db.exists("DocType", "Hns Live Beam Production"):
			yarn_qry_02 = f"union all \
										select a.owner,'Yarn : Hns Live Beam Production' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Live Beam Production` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		yarn_qry_03 = ''
		if frappe.db.exists("DocType", "Hns Lot Master"):
			yarn_qry_03 = f"union all \
										select a.owner,'Yarn : Hns Lot Master' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Lot Master` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		yarn_qry_04 = ''
		if frappe.db.exists("DocType", "Hns Production"):
			yarn_qry_04 = f"union all \
										select a.owner,'Yarn : Hns Production' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Production` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		yarn_qry_05 = ''
		if frappe.db.exists("DocType", "Hns Carton Packing Entry"):
			yarn_qry_05 = f"union all \
										select a.owner,'Yarn : Hns Carton Packing Entry' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Carton Packing Entry` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		yarn_qry_06 = ''
		if frappe.db.exists("DocType", "Hns Carton Pick List"):
			yarn_qry_06 = f"union all \
										select a.owner,'Yarn : Hns Carton Pick List' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Carton Pick List` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		yarn_qry_07 = ''
		if frappe.db.exists("DocType", "Hns Delivery Order"):
			yarn_qry_07 = f"union all \
										select a.owner,'Yarn : Hns Delivery Order' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Delivery Order` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		yarn_qry_08 = ''
		if frappe.db.exists("DocType", "Hns Live Production"):
			yarn_qry_08 = f"union all \
										select a.owner,'Yarn : Hns Live Production' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Live Production` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		yarn_qry_09 = ''
		if frappe.db.exists("DocType", "Hns Stock In"):
			yarn_qry_09 = f"union all \
										select a.owner,'Yarn :  Hns Stock In' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Stock In` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		yarn_qry_10 = ''
		if frappe.db.exists("DocType", "Hns Stock Out"):
			yarn_qry_10 = f"union all \
										select a.owner,'Yarn :  Hns Stock Out' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Stock Out` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "

		yarn_qry = yarn_qry_01 + yarn_qry_02 + yarn_qry_03 + yarn_qry_04 + yarn_qry_05 + yarn_qry_06 + yarn_qry_07 + yarn_qry_08 + yarn_qry_09 + yarn_qry_10
		
		if (mfilt_domain == "Yarn" or 'yarn' in app_names)and yarn_qry :
			sql_report_data_aa =  yarn_qry    
		#---------------------------
		#Trading---
		trading_qry =''
		trading_01 = ''
		if frappe.db.exists("DocType", "Grey Godown Inward") :
			trading_01 = f" union all \
										select a.owner,'Trading : Grey Godown Inward' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabGrey Godown Inward` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "  

		trading_02 = ''
		if frappe.db.exists("DocType", "Hns Customer Jobwork Inward"):
			trading_02 = f"union all \
										select a.owner,'Trading : Hns Customer Jobwork Inward' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Customer Jobwork Inward` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_03 = ''
		if frappe.db.exists("DocType", "Hns Cutting"):
			trading_03 = f"union all \
										select a.owner,'Trading : Hns Cutting' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Cutting` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_04 = ''
		if frappe.db.exists("DocType", "Hns Dispatch Cutting Planning"):
			trading_04 = f"union all \
										select a.owner,'Trading : Hns Dispatch Cutting Planning' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Dispatch Cutting Planning` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_05 = ''
		if frappe.db.exists("DocType", "Hns Item Conversion"):
			trading_05 = f"union all \
										select a.owner,'Trading : Hns Item Conversion' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Item Conversion` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_06 = ''
		if frappe.db.exists("DocType", "Hns Item Replacement"):
			trading_06 = f"union all \
										select a.owner,'Trading : Hns Item Replacement' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Item Replacement` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_07 = ''
		if frappe.db.exists("DocType", "Multi Shade Order"):
			trading_07 = f" union all \
										select a.owner,'Trading : Multi Shade Order' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabMulti Shade Order` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
			
			
			
		trading_08 = ''
		if frappe.db.exists("DocType", "HNS Jobwork Issue"):
			trading_08 = f"union all \
										select a.owner,'Trading : HNS Jobwork Issue' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Jobwork Issue` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_09 = ''
		if frappe.db.exists("DocType", "HNS Jobwork Order"):
			trading_09 = f"union all \
										select a.owner,'Trading : HNS Jobwork Order' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Jobwork Order` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_10 = ''
		if frappe.db.exists("DocType", "HNS Jobwork Receive"):
			trading_10 = f"union all \
										select a.owner,'Trading : HNS Jobwork Receive' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Jobwork Receive` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_11 = ''
		if frappe.db.exists("DocType", "Hns Mill Program"):
			trading_11 = f"union all \
										select a.owner,'Trading : Hns Mill Program' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Mill Program` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_12 = ''
		if frappe.db.exists("DocType", "HNS Pre Purhase Order"):
			trading_12 = f"union all \
										select a.owner,'Trading : HNS Pre Purhase Order' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Pre Purhase Order` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_13 = ''
		if frappe.db.exists("DocType", "Hns Reprocess Issue"):
			trading_13 = f"union all \
										select a.owner,'Trading : Hns Reprocess Issue' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Reprocess Issue` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_14 = ''
		if frappe.db.exists("DocType", "Hns Reprocess Receive"):
			trading_14 = f"union all \
										select a.owner,'Trading : Hns Reprocess Receive' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Reprocess Receive` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_15 = ''
		if frappe.db.exists("DocType", "Hns Sales Brokerage Calculation"):
			trading_15 = f"union all \
										select a.owner,'Trading : Hns Sales Brokerage Calculation' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Sales Brokerage Calculation` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_16 = ''
		if frappe.db.exists("DocType", "Hns Taka Split"):
			trading_16 = f"union all \
										select a.owner,'Trading : Hns Taka Split' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Taka Split` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_17 = ''
		if frappe.db.exists("DocType", "Hns Textile Qc"):
			trading_17 = f"union all \
										select a.owner,'Trading : Hns Textile Qc' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Textile Qc` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_18 = ''
		if frappe.db.exists("DocType", "Hns Va Issue"):
			trading_18 = f"union all \
										select a.owner,'Trading : Hns Va Issue' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Va Issue` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_19 = ''
		if frappe.db.exists("DocType", "Hns Va Receive"):
			trading_19 = f"union all \
										select a.owner,'Trading : Hns Va Receive' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Va Receive` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_20 = ''
		if frappe.db.exists("DocType", "Hns Warehouse Transfer"):
			trading_20 = f"union all \
										select a.owner,'Trading : Hns Warehouse Transfer' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Warehouse Transfer` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "        

		trading_qry = trading_01 + trading_02 + trading_03 + trading_04 + trading_05 + trading_06 + trading_07 + trading_08 + trading_09 + trading_10 + trading_11 + trading_12 + trading_13 + trading_14 + trading_15 + trading_16 + trading_17 + trading_18 + trading_19 + trading_20
			
		if (mfilt_domain == "Trading" or 'textile_trade' in app_names) and trading_qry:
			sql_report_data_aa = trading_qry
   
   
   
   
   
   
   
		#---------------------------
		#Garmenting---
		garmenting_qry =''
		garmenting_01 = ''
		if frappe.db.exists("DocType", "Hns FG Style Master") :
			garmenting_01 = f" union all \
										select a.owner,'Garmenting : Hns FG Style Master' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns FG Style Master` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "  

		garmenting_02 = ''
		if frappe.db.exists("DocType", "HNS Jobwork Order"):
			garmenting_02 = f"union all \
										select a.owner,'Garmenting : HNS Jobwork Order' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Jobwork Order` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		garmenting_03 = ''
		if frappe.db.exists("DocType", "Hns Jobwork Issue Without Batch List"):
			garmenting_03 = f"union all \
										select a.owner,'Garmenting : Hns Jobwork Issue Without Batch List' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Jobwork Issue Without Batch List` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		garmenting_04 = ''
		if frappe.db.exists("DocType", "Hns Jobwork Receive Without Batch"):
			garmenting_04 = f"union all \
										select a.owner,'Garmenting : Hns Jobwork Receive Without Batch' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Jobwork Receive Without Batch` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		garmenting_05 = ''
		if frappe.db.exists("DocType", "Hns Production Issue"):
			garmenting_05 = f"union all \
										select a.owner,'Garmenting : Hns Production Issue' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Production Issue` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		garmenting_06 = ''
		if frappe.db.exists("DocType", "Hns Production Receive"):
			garmenting_06 = f"union all \
										select a.owner,'Garmenting : Hns Production Receive' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Production Receive` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		garmenting_07 = ''
		if frappe.db.exists("DocType", "Hns Manufacturing Plan Sheet"):
			garmenting_07 = f" union all \
										select a.owner,'Garmenting : Hns Manufacturing Plan Sheet' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Manufacturing Plan Sheet` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		garmenting_qry = garmenting_01 + garmenting_02 + garmenting_03 + garmenting_04 + garmenting_05 + garmenting_06 + garmenting_07 
			
		if (mfilt_domain == "Garmenting" or 'garmenting' in app_names) and trading_qry:
			sql_report_data_aa = garmenting_qry   
   
   
		#=============================================================================================================
		
		
		
		
		
		
		sql_report_data = sql_report_data_a + sql_report_data_b + sql_report_data_c + sql_report_data_aa+ sql_report_data_bb+ \
					sql_report_data_cc+ sql_report_data_dd+ sql_report_data_ee+ sql_report_data_ff+ sql_report_data_d
		
		
		
		
		if mfilt_repo_choice ==  "DocType Wise" :        
			sql_data = sql_report_data+' group by xyz.doctype,xyz.owner order by xyz.doctype,xyz.owner '
		if mfilt_repo_choice ==  "User Wise" :        
			sql_data = sql_report_data+' group by xyz.owner,xyz.doctype order by xyz.owner,xyz.doctype '
		
		###frappe.msgprint(msg=f"ln-1061 = {sql_data}",title='debug' )
		det_report_data = frappe.db.sql(sql_data, as_dict=True);
		### frappe.msgprint(msg=f"ln-1061 = {det_report_data}",title='debug' )
		
		
		
		
		report_data = det_report_data
		col_string = []
		col_string = col_string+hns.set_df_column("emp_name","Document","Data",'left',250,0,'',1,'1','')
		col_string = col_string+hns.set_df_column("doctype","Document","Data",'left',250,0)
		col_string = col_string+hns.set_df_column("owner","Doctype | User","Data",'left',300,2,"",1)
		col_string = col_string+hns.set_df_column("draft_entry","Draft","Int",'right',125)
		col_string = col_string+hns.set_df_column("submitted_entry","Submitted","Int",'right',125)
		col_string = col_string+hns.set_df_column("cacelled_entry","Cancelled","Int",'right',125)
		col_string = col_string+hns.set_df_column("user_total","Total","Int",'Right',125)
		
		col_string = col_string+hns.set_df_column("7_days_only_submitted","Last 7Days","Int",'Right',125)
		col_string = col_string+hns.set_df_column("15_days_only_submitted","Last 15Days","Int",'Right',125)
		col_string = col_string+hns.set_df_column("opn_total","Total OPN","Int",'Right',125)
		
		#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
		#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1
		
		#---18/12/2025
		if mfilt_repo_choice :
			###result  = hns.gen_report(report_data,frappe.form_dict.report_name,filters.filt_repo_choice,col_string)
			result  = hns.gen_report(report_data,report_name,'User Wise',col_string)
		else :
			frappe.throw(msg=f" <b>****</b> = Type User Wise in select report Choice option when you run the report first time<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...",title='Alert...!!! ' ) 
		
		
		data = result
		#===        
			
   
   
   
   
   
   
   
	#==================================================================================================================================
	#--- Report [3]
	#==================================================================================================================================
	if mfilt_report_mode == "Series wise" :     
			
		mreport_name = 'System Process Monitoring - HnsTool'
		report_name = mreport_name
		
		report_columns = None
		report_data  = None
		report_header = 'Series User Wise'
		chart = None
		report_card_summary = None
		
		mfilt_doc_type ='' if filters.filt_doc_type == None else filters.filt_doc_type
		mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
		mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat
		
		mshow_hns_users = 0 if filters.show_hns_users == None else filters.show_hns_users
		where_users = "" if mshow_hns_users else f" and a.owner not like '%hns.%' and a.owner not like '%hardnsoft.%' and a.owner <> 'Administrator'  " 
		
		
		#--
		repo_choices = 'Series User Wise'            
		#-------          
		mreport_choice_details = hns.hns_update_report_choice(mreport_name,repo_choices)    
		#==    
		
		mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
		if mrep_choi :
			mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
		else :
			mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice
		
	#---
		#--

			
		
	#===
		
		sql_report_data = None
		#=============================================================================================================
		sql_report_data_a =f" select naming_series,concat(zzz.full_name,' : ',xyz.owner) emp_name,zzz.full_name,xyz.doctype,xyz.owner,sum(case when xyz.count_type='User Total Entry' then xyz.cnt else 0 end) user_total, \
							sum(case when xyz.count_type='Draft Entry' then xyz.cnt else 0 end) draft_entry, \
								sum(case when xyz.count_type='Submitted Entry' then xyz.cnt else 0 end) submitted_entry, \
								sum(case when xyz.count_type='Cacelled Entry' then xyz.cnt else 0 end) cacelled_entry \
								,sum(xyz.7_days_only_submitted) 7_days_only_submitted\
								,sum(xyz.15_days_only_submitted) 15_days_only_submitted \
								,sum(case when xyz.count_type='User Total Entry' then xyz.opn_cnt else 0 end) opn_total \
								"+hns.set_additional_fields(filters.filt_repo_choice)+ f"    \
								from \
								(select naming_series,a.owner,'Sales Invoice' doctype,'User Total Entry' count_type,\
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Invoice` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f" \
							union all \
									select naming_series, a.owner,'Sales Invoice' doctype,'Draft Entry' count_type,\
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Invoice` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f" \
							union all \
									select  naming_series, a.owner,'Sales Invoice' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabSales Invoice` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days_only_submitted \
									,(SELECT ifnull(count(name),0) FROM `tabSales Invoice` aa WHERE  aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner ) 15_days_only_submitted \
									from `tabSales Invoice` a  \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f" group by a.owner \
							union all \
									select  naming_series, a.owner,'Sales Invoice' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Invoice` a  \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									\
							union all \
									select  naming_series, a.owner,'Customer' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabCustomer` a  \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  naming_series, a.owner,'Customer' doctype,'Submitted Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,ifnull((SELECT  ifnull(count(name),0) FROM `tabCustomer` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT  ifnull(count(name),0) FROM `tabCustomer` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabCustomer` a  \
									where 1=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									\
							union all   \
									select  naming_series, a.owner,'Supplier' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSupplier` a  \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  naming_series,  a.owner,'Supplier' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabSupplier` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabSupplier` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabSupplier` a  \
									where 1=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									group by a.owner \
									\
							union all \
									select  '' naming_series, a.owner,'Account' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabAccount` a  \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select '' naming_series, a.owner,'Account' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabAccount` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabAccount` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabAccount` a  \
									where 1=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									group by a.owner \
									\
							union all \
									select  '' naming_series, a.owner,'BOM' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabBOM` a  \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  '' naming_series, a.owner,'BOM' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabBOM` a  \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select ''  naming_series,  a.owner,'BOM' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabBOM` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabBOM` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabBOM` a  \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select '' naming_series,  a.owner,'BOM' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabBOM` a  \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
							union all \
									select  '' naming_series, a.owner,'BOM Item' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabBOM Item` a  \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  '' naming_series, a.owner,'BOM Item' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabBOM Item` a  \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select ''  naming_series, a.owner,'BOM Item' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabBOM Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabBOM Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabBOM Item` a  \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select '' naming_series,  a.owner,'BOM Item' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabBOM Item` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
							union all \
									select '' naming_series,  a.owner,'Subcontracting BOM' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting BOM` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select '' naming_series, a.owner,'Subcontracting BOM' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting BOM` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select '' naming_series,  a.owner,'Subcontracting BOM' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting BOM` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
							union all \
									select naming_series, a.owner,'Production Plan' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabProduction Plan` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select naming_series, a.owner,'Production Plan' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabProduction Plan` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select naming_series, a.owner,'Production Plan' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabProduction Plan` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabProduction Plan` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabProduction Plan` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select naming_series, a.owner,'Production Plan' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabProduction Plan` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
							union all \
									select '' naming_series, a.owner,'Production Plan Item' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabProduction Plan Item` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select '' naming_series, a.owner,'Production Plan Item' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabProduction Plan Item` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select '' naming_series, a.owner,'Production Plan Item' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabProduction Plan Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabProduction Plan Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabProduction Plan Item` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select '' naming_series, a.owner,'Production Plan Item' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabProduction Plan Item` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
							union all \
									select naming_series, a.owner,'Material Request' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabMaterial Request` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select naming_series, a.owner,'Material Request' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabMaterial Request` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select naming_series, a.owner,'Material Request' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabMaterial Request` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabMaterial Request` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabMaterial Request` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}'  " + where_users +f"  group by a.owner  \
							union all \
									select naming_series, a.owner,'Material Request' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabMaterial Request` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  "
		
		
		
		sql_report_data_b =f"   union all \
								select '' naming_series, a.owner,'Material Request Item' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
								,0 7_days_only_submitted \
								,0 15_days_only_submitted \
								from `tabMaterial Request Item` a   \
								where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
								select '' naming_series,  a.owner,'Material Request Item' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
								,0 7_days_only_submitted \
								,0 15_days_only_submitted \
								from `tabMaterial Request Item` a   \
								where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
								select '' naming_series, a.owner,'Material Request Item' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabMaterial Request Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabMaterial Request Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabMaterial Request Item` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select '' naming_series, a.owner,'Material Request Item' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabMaterial Request Item` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
							union all \
									select naming_series, a.owner,'Stock Entry' doctype,'User Total Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Entry` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select naming_series, a.owner,'Stock Entry' doctype,'Draft Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Entry` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select naming_series, a.owner,'Stock Entry' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabStock Entry` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabStock Entry` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabStock Entry` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select naming_series, a.owner,'Stock Entry' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Entry` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
							union all \
									select  '' naming_series, a.owner,'Stock Entry Detail' doctype,'User Total Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Entry Detail` a left join `tabStock Entry` b on a.parent=b.name     \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  '' naming_series, a.owner,'Stock Entry Detail' doctype,'Draft Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Entry Detail` a left join `tabStock Entry` b on a.parent=b.name     \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  '' naming_series, a.owner,'Stock Entry Detail' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabStock Entry Detail` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabStock Entry Detail` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabStock Entry Detail` a left join `tabStock Entry` b  on a.parent=b.name     \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select  '' naming_series, a.owner,'Stock Entry Detail' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Entry Detail` a left join `tabStock Entry` b on a.parent=b.name   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
									\
							union all \
									select naming_series, a.owner,'Stock Reconciliation' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Reconciliation` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select naming_series, a.owner,'Stock Reconciliation' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Reconciliation` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select naming_series, a.owner,'Stock Reconciliation' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabStock Reconciliation` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabStock Reconciliation` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabStock Reconciliation` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select naming_series, a.owner,'Stock Reconciliation' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabStock Reconciliation` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
							union all \
									select  naming_series, a.owner,'Subcontracting Order' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting Order` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  naming_series, a.owner,'Subcontracting Order' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting Order` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  naming_series, a.owner,'Subcontracting Order' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabSubcontracting Order` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabSubcontracting Order` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabSubcontracting Order` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select  naming_series, a.owner,'Subcontracting Order' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting Order` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
							union all \
									select  naming_series, a.owner,'Subcontracting Receipt' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting Receipt` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  naming_series, a.owner,'Subcontracting Receipt' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting Receipt` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  naming_series, a.owner,'Subcontracting Receipt' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabSubcontracting Receipt` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabSubcontracting Receipt` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabSubcontracting Receipt` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select  naming_series, a.owner,'Subcontracting Receipt' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSubcontracting Receipt` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
							union all \
									select  naming_series, a.owner,'Work Order' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabWork Order` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  naming_series, a.owner,'Work Order' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabWork Order` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  naming_series, a.owner,'Work Order' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabWork Order` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabWork Order` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabWork Order` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select  naming_series, a.owner,'Work Order' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabWork Order` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
							union all \
									select  '' naming_series, a.owner,'Work Order Item' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabWork Order Item` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  ''  naming_series, a.owner,'Work Order Item' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabWork Order Item` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  '' naming_series, a.owner,'Work Order Item' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabWork Order Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabWork Order Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabWork Order Item` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select  ''  naming_series, a.owner,'Work Order Item' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabWork Order Item` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
							union all \
									select  naming_series, a.owner,'Sales Order'  doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Order` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  naming_series, a.owner,'Sales Order' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Order` a   \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  naming_series, a.owner,'Sales Order' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabSales Order` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabSales Order` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabSales Order` a   \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select  naming_series, a.owner,'Sales Order' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Order` a   \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
							union all \
									select  ''  naming_series, a.owner,'Sales Order Item' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Order Item` a   \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  ''  naming_series, a.owner,'Sales Order Item' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Order Item` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  ''  naming_series, a.owner,'Sales Order Item' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabSales Order Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabSales Order Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabSales Order Item` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select  ''  naming_series, a.owner,'Sales Order Item' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Order Item` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
							union all \
									select  ''  naming_series, a.owner,'Sales Invoice Item' doctype,'User Total Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Invoice Item` a left join `tabSales Invoice` b on a.parent=b.name \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  '' naming_series, a.owner,'Sales Invoice Item' doctype,'Draft Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Invoice Item` a left join `tabSales Invoice` b on a.parent=b.name  \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  ''  naming_series, a.owner,'Sales Invoice Item' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabSales Invoice Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabSales Invoice Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabSales Invoice Item` a left join `tabSales Invoice` b on a.parent=b.name  \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select  ''  naming_series, a.owner,'Sales Invoice Item' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabSales Invoice Item` a left join `tabSales Invoice` b on a.parent=b.name  \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"    "
		
		sql_report_data_c =f"   union all \
									select  naming_series, a.owner,'Delivery Note' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabDelivery Note` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  naming_series, a.owner,'Delivery Note' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabDelivery Note` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select   naming_series, a.owner,'Delivery Note' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabDelivery Note` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabDelivery Note` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabDelivery Note` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select  naming_series, a.owner,'Delivery Note' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabDelivery Note` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
							union all \
									select  ''  naming_series, a.owner,'Delivery Note Item' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabDelivery Note Item` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  ''  naming_series, a.owner,'Delivery Note Item' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabDelivery Note Item` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  '' naming_series, a.owner,'Delivery Note Item' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabDelivery Note Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabDelivery Note Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabDelivery Note Item` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select  '' naming_series, a.owner,'Delivery Note Item' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabDelivery Note Item` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f" \
								\
							union all \
									select  naming_series, a.owner,'Packing Slip' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPacking Slip` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  naming_series, a.owner,'Packing Slip' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPacking Slip` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select   naming_series, a.owner,'Packing Slip' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabPacking Slip` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabPacking Slip` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabPacking Slip` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select  naming_series, a.owner,'Packing Slip' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPacking Slip` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
							union all \
									select  naming_series, a.owner,'Purchase Order' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Order` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  naming_series, a.owner,'Purchase Order' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Order` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select   naming_series, a.owner,'Purchase Order' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabPurchase Order` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabPurchase Order` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabPurchase Order` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}'  " + where_users +f"  group by a.owner  \
							union all \
									select  naming_series, a.owner,'Purchase Order' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Order` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
								\
							union all \
									select  naming_series, a.owner,'Purchase Receipt' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Receipt` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  naming_series, a.owner,'Purchase Receipt' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Receipt` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  \
							union all \
									select  naming_series, a.owner,'Purchase Receipt' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabPurchase Receipt` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabPurchase Receipt` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabPurchase Receipt` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select  naming_series, a.owner,'Purchase Receipt' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Receipt` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								\
							union all \
									select  ''  naming_series, a.owner,'Purchase Receipt Item' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Receipt Item` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select  ''  naming_series, a.owner,'Purchase Receipt Item' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Receipt Item` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select  ''  naming_series,  a.owner,'Purchase Receipt Item' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabPurchase Receipt Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabPurchase Receipt Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabPurchase Receipt Item` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner   \
							union all \
									select  ''  naming_series,  a.owner,'Purchase Receipt Item' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Receipt Item` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								\
							union all \
									select  naming_series, a.owner,'Purchase Invoice' doctype,'User Total Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Invoice` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select  naming_series, a.owner,'Purchase Invoice' doctype,'Draft Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Invoice` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select   naming_series, a.owner,'Purchase Invoice' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabPurchase Invoice` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabPurchase Invoice` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabPurchase Invoice` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner   \
							union all \
									select naming_series,  a.owner,'Purchase Invoice' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Invoice` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									\
							union all \
									select  ''  naming_series,  a.owner,'Purchase Invoice Item' doctype,'User Total Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Invoice Item` a left join `tabPurchase Invoice` b on a.parent=b.name \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select  '' naming_series,  a.owner,'Purchase Invoice Item' doctype,'Draft Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Invoice Item` a left join `tabPurchase Invoice` b on a.parent=b.name \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select  '' naming_series,   a.owner,'Purchase Invoice Item' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabPurchase Invoice Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabPurchase Invoice Item` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabPurchase Invoice Item` a  left join `tabPurchase Invoice` b on a.parent=b.name\
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner   \
							union all \
									select  '' naming_series,  a.owner,'Purchase Invoice Item' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days_only_submitted \
									,0 15_days_only_submitted \
									from `tabPurchase Invoice Item` a left join `tabPurchase Invoice` b on a.parent=b.name \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									\
							union all \
									select naming_series,  a.owner,'Landed Cost Voucher' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabLanded Cost Voucher` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select naming_series,  a.owner,'Landed Cost Voucher' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabLanded Cost Voucher` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select naming_series,   a.owner,'Landed Cost Voucher' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabLanded Cost Voucher` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabLanded Cost Voucher` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabLanded Cost Voucher` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner   \
							union all \
									select naming_series,  a.owner,'Landed Cost Voucher' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabLanded Cost Voucher` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"     \
									\
							union all \
									select naming_series,  a.owner,'Quotation' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabQuotation` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select naming_series,  a.owner,'Quotation' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabQuotation` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select  naming_series,  a.owner,'Quotation' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabQuotation` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabQuotation` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabQuotation` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner   \
							union all \
									select  naming_series, a.owner,'Quotation' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabQuotation` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								\
							union all \
									select naming_series,  a.owner,'Request for Quotation' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabRequest for Quotation` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select naming_series,  a.owner,'Request for Quotation' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabRequest for Quotation` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select  naming_series,  a.owner,'Request for Quotation' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabRequest for Quotation` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabRequest for Quotation` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabRequest for Quotation` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner  \
							union all \
									select  naming_series, a.owner,'Request for Quotation' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabRequest for Quotation` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"    "
						
		sql_report_data_d =f"   union all \
									select naming_series,  a.owner,'Supplier Quotation' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabSupplier Quotation` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select  naming_series, a.owner,'Supplier Quotation' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabSupplier Quotation` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select   naming_series, a.owner,'Supplier Quotation' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabSupplier Quotation` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabSupplier Quotation` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabSupplier Quotation` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   group by a.owner  \
							union all \
									select naming_series,  a.owner,'Supplier Quotation' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabSupplier Quotation` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								\
							union all \
									select '' naming_series,  a.owner,'GL Entry' doctype,'User Total Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabGL Entry` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select '' naming_series, a.owner,'GL Entry' doctype,'Draft Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabGL Entry` a \
									where  a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select  ''  naming_series,  a.owner,'GL Entry' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabGL Entry` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabGL Entry` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabGL Entry` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner   \
							union all \
									select  ''  naming_series, a.owner,'GL Entry' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabGL Entry` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									\
							union all \
									select  naming_series, a.owner,'Payment Entry' doctype,'User Total Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabPayment Entry` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select  naming_series, a.owner,'Payment Entry' doctype,'Draft Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabPayment Entry` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select  naming_series,   a.owner,'Payment Entry' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabPayment Entry` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabPayment Entry` aa WHERE aa.docstatus=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabPayment Entry` a \
									where a.docstatus=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner   \
							union all \
									select naming_series,  a.owner,'Payment Entry' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabPayment Entry` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									\
							union all \
									select naming_series,  a.owner,'Hns Provisional Entry' doctype,'User Total Entry' count_type, \
									(case when ifnull(is_opening,'') <> 'Yes' then 1 else 0 end) cnt, \
									(case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabHns Provisional Entry` a \
									where   date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select  naming_series,  a.owner,'Hns Provisional Entry' doctype,'Submitted Entry' count_type, \
									sum(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									sum(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabHns Provisional Entry` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabHns Provisional Entry` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabHns Provisional Entry` a \
									where 1=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"  group by a.owner \
							union all \
									select  naming_series, a.owner,'Hns Provisional Entry' doctype,'Cacelled Entry' count_type, \
									(case when is_opening <> 'Yes' then 1 else 0 end) cnt, \
									(case when is_opening = 'Yes' then 1 else 0 end) opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabHns Provisional Entry` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								\
							union all \
									select '' naming_series, a.owner,'User' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabUser` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select ''  naming_series,   a.owner,'User' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabUser` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabUser` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabUser` a \
									where 1=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									group by a.owner \
							union all \
									select '' naming_series, a.owner,'User' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabUser` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"       \
									\
							union all \
									select '' naming_series, a.owner,'Communication' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabCommunication` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select '' naming_series, a.owner,'Communication' doctype,'Submitted Entry' count_type, \
									sum(1) cnt, \
									sum(0) opn_cnt \
									,ifnull((SELECT ifnull(count(name),0) FROM `tabCommunication` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 7 DAY and aa.owner=a.owner ),0) 7_days \
									,(SELECT ifnull(count(name),0) FROM `tabCommunication` aa WHERE 1=1 and date(aa.creation) >= NOW() - INTERVAL 15 DAY and aa.owner=a.owner) 15_days \
									from `tabCommunication` a \
									where 1=1 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
									group by a.owner \
							union all \
									select ''  naming_series,  a.owner,'Communication' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabCommunication` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								\
							union all \
									select '' naming_series, a.owner,'Deleted Document' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabDeleted Document` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"    \
							union all \
									select '' naming_series, a.owner,'Deleted Document' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									, 0 15_days \
									from `tabDeleted Document` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								\
							union all \
									select '' naming_series, a.owner,'Role' doctype,'User Total Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									,0 15_days \
									from `tabRole` a \
									where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select '' naming_series, a.owner,'Role' doctype,'Draft Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									,0 15_days \
									from `tabRole` a \
									where a.docstatus=0 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
							union all \
									select '' naming_series, a.owner,'Role' doctype,'Cacelled Entry' count_type, \
									1 cnt, \
									0 opn_cnt \
									,0 7_days \
									,0 15_days \
									from `tabRole` a \
									where a.docstatus=2 and date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' \
								" + where_users +f"   ) xyz \
								left join `tabUser` zzz on xyz.owner = zzz.name \
								where xyz.owner is not null  " + hns.set_preset_filters(filters.filt_repo_choice) 
		
		
		
		#--- Domain wise docs ----------------------------------------------------------------------------------------------------
		sql_report_data_aa = ''
		sql_report_data_bb = ''
		sql_report_data_cc = ''
		sql_report_data_dd = ''
		sql_report_data_ee = ''
		sql_report_data_ff = ''
		
		texurizing_sql = ''
		texurizing_01 = ''
		if frappe.db.exists("DocType", "Hns Live Beam Production"):
			texurizing_01 = f" union all \
											select '' naming_series,a.owner,'Texurizing : Hns Live Beam Production' doctype,'User Total Entry' count_type, \
											1 cnt, \
											0 opn_cnt \
											,0 7_days \
											, 0 15_days \
											from `tabHns Live Beam Production` a \
											where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users } "


		texurizing_02 = ''
		if frappe.db.exists("DocType", "Hns Carton Packing Entry"):
			texurizing_02 = f" union all \
										select naming_series,a.owner,'Texurizing : Hns Carton Packing Entry' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Carton Packing Entry` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} " 
	
		
		texurizing_03 = ''
		if frappe.db.exists("DocType", "Hns Packing Slip print"):
			texurizing_03 = f" union all \
										select '' naming_series,a.owner,'Texurizing : Hns Packing Slip print' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Packing Slip print` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}'  {where_users} "
		
		texurizing_04 = ''
		if frappe.db.exists("DocType", "Hns Delivery Order"):
			texurizing_04 = f" union all \
										select '' naming_series,a.owner,'Texurizing : Hns Delivery Order' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Delivery Order` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		texurizing_05 = ''
		if frappe.db.exists("DocType", "Hns GatePass Entry"):
			texurizing_05 = f" union all \
										select '' naming_series,a.owner,'Texurizing : Hns GatePass Entry' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns GatePass Entry` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		texurizing_06 = ''
		if frappe.db.exists("DocType", "Hns Live Production"):
			texurizing_06 = f" union all \
										select naming_series,a.owner,'Texurizing : Hns Live Production' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Live Production` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users}  "
		
		texurizing_07 = ''
		if frappe.db.exists("DocType", "Hns Production"):
			texurizing_07 = f" union all \
										select naming_series,a.owner,'Texurizing : Hns Production' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Production` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		texurizing_08 = ''
		if frappe.db.exists("DocType", "Hns Support Activities"):
			texurizing_08 = f" union all \
										select '' naming_series,a.owner,'Texurizing : Hns Support Activities' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Support Activities` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users}  "
		
		texurizing_09 = ''
		if frappe.db.exists("DocType", "Hns Performa Invoice"):
			texurizing_09 = f" union all \
										select naming_series,a.owner,'Texurizing : Hns Performa Invoice' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Performa Invoice` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		texurizing_10 = ''
		if frappe.db.exists("DocType", "Hns Product Complaints"):
			texurizing_10 = f" union all \
										select naming_series,a.owner,'Texurizing : Hns Product Complaints' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Product Complaints` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		texurizing_11 = ''
		if frappe.db.exists("DocType", "Hns Pre Series Printing"):
			texurizing_11 = f" union all \
										select naming_series,a.owner,'Texurizing : Hns Pre Series Printing' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Pre Series Printing` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		texurizing_12 = ''
		if frappe.db.exists("DocType", "Hns Carton Pick List"):
			texurizing_12 = f" union all \
										select naming_series, a.owner,'Texurizing : Hns Carton Pick List' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Carton Pick List` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "    
		
		texurizing_sql = texurizing_01 + texurizing_02 + texurizing_03 + texurizing_04 + texurizing_05 + texurizing_06 + texurizing_07 + texurizing_08 + texurizing_09 + texurizing_10 + texurizing_11 + texurizing_12
		
		if (mfilt_domain == "Texurizing" or 'yarn_texturizer' in app_names )and texurizing_sql:
			sql_report_data_aa = texurizing_sql
								
								
		#-----------------------------
		process_house_qry =''
		process_house_01 = ''
		if frappe.db.exists("DocType", "Grey Inward") :
			process_house_01 = f" union all \
										select naming_series,a.owner,'Process House : Grey Inward' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabGrey Inward` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "  

		process_house_02 = ''
		if frappe.db.exists("DocType", "Sale Challan"):
			process_house_02 = f"    union all \
										select naming_series,a.owner,'Process House : Sale Challan' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabSale Challan` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		process_house_03 = ''
		if frappe.db.exists("DocType", "Grey Return"):
			process_house_03 = f" union all \
										select naming_series,a.owner,'Process House : Grey Return' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabGrey Return` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		process_house_04 = ''
		if frappe.db.exists("DocType", "Physical Stock"):
			process_house_04 = f" union all \
										select '' naming_series,a.owner,'Process House : Physical Stock' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabPhysical Stock` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		process_house_05 = ''
		if frappe.db.exists("DocType", "Production"):
			process_house_05 = f" union all \
										select naming_series,a.owner,'Process House : Production' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabProduction` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		process_house_06 = ''
		if frappe.db.exists("DocType", "Process Batch"):
			process_house_06 = f" union all \
										select naming_series,a.owner,'Process House : Process Batch' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabProcess Batch` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		process_house_07 = ''
		if frappe.db.exists("DocType", "Slip Wise Issue"):
			process_house_07 = f" union all \
										select '' naming_series,a.owner,'Process House : Slip Wise Issue' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabSlip Wise Issue` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		process_house_08 = ''
		if frappe.db.exists("DocType", "Gate Pass InOut"):
			process_house_08 = f" union all \
										select naming_series,a.owner,'Process House : Gate Pass InOut' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabGate Pass InOut` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		process_house_09 = ''
		if frappe.db.exists("DocType", "Lot Movement"):
			process_house_09 = f" union all \
										select naming_series,a.owner,'Process House : Lot Movement' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabLot Movement` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								"
		
		process_house_10 = ''
		if frappe.db.exists("DocType", "Job Issue"):
			process_house_10 = f" union all \
										select naming_series,a.owner,'Process House : Job Issue' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabJob Issue` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users}  "
		
		process_house_11 = ''
		if frappe.db.exists("DocType", "..."):
			process_house_11 = f" union all \
										select naming_series,a.owner,'Process House : Job Receive' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabJob Receive` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "        
		
		process_house_qry = process_house_01 + process_house_02 + process_house_03 + process_house_04 + process_house_05 + process_house_06 + process_house_07 + process_house_08 + process_house_09 + process_house_10 + process_house_11
		
		if (mfilt_domain == "Process House" or 'textile_process' in app_names)and process_house_qry :
			sql_report_data_aa = process_house_qry
								
		#---------------------------
		#Solar---
		solar_qry =''
		solar_01 = ''
		if frappe.db.exists("DocType", "Delivery Loading"):
			solar_01 = f" union all \
										select '' naming_series,a.owner,'Solar : Delivery Loading' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabDelivery Loading` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users } "
		
		solar_02 = ''
		if frappe.db.exists("DocType", "HNS Dealer Order"):
			solar_02 = f"  union all \
										select naming_series,a.owner,'Solar : HNS Dealer Order' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Dealer Order` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_03 = ''
		if frappe.db.exists("DocType", "HNS Warranty Certificate"):
			solar_03 = f" union all \
										select '' naming_series,a.owner,'Solar : HNS Warranty Certificate' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Warranty Certificate` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}'  {where_users} "
		
		solar_04 = ''
		if frappe.db.exists("DocType", "Carton packing"):
			solar_04 = f" union all \
										select naming_series,a.owner,'Solar : Carton packing' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabCarton packing` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}'  {where_users} "
		
		solar_05 = ''
		if frappe.db.exists("DocType", "..."):
			solar_05 = f" union all \
										select '' naming_series,a.owner,'Solar : HNS Auto Production Entry' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Auto Production Entry` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}'  {where_users} "
		
		solar_06 = ''
		if frappe.db.exists("DocType", "HNS Auto Serial Generation"):
			solar_06 = f" union all \
										select '' naming_series,a.owner,'Solar : HNS Auto Serial Generation' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Auto Serial Generation` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_07 = ''
		if frappe.db.exists("DocType", "HNS Daily Production Summary"):
			solar_07 = f" union all \
										select '' naming_series,a.owner,'Solar : HNS Daily Production Summary' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Daily Production Summary` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}'  {where_users} "
		
		solar_08 = ''
		if frappe.db.exists("DocType", "Hns Inprocess QC"):
			solar_08 = f" union all \
										select '' naming_series,a.owner,'Solar : Hns Inprocess QC' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Inprocess QC` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_09 = ''
		if frappe.db.exists("DocType", "Hns Job Material Receipt"):
			solar_09 = f" union all \
										select naming_series,a.owner,'Solar : Hns Job Material Receipt' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Job Material Receipt` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_10 = ''
		if frappe.db.exists("DocType", "Hns Live Consumption"):
			solar_10 = f" union all \
										select naming_series,a.owner,'Solar : Hns Live Consumption' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Live Consumption` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_11 = ''
		if frappe.db.exists("DocType", "Hns Live Production"):
			solar_11 = f" union all \
										select naming_series,a.owner,'Solar : Hns Live Production' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Live Production` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_12 = ''
		if frappe.db.exists("DocType", "Hns Module Defects"):
			solar_12 = f" union all \
										select naming_series,a.owner,'Solar : Hns Module Defects' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Module Defects` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_13 = ''
		if frappe.db.exists("DocType", "Hns Module QC"):
			solar_13 = f" union all \
										select naming_series,a.owner,'Solar : Hns Module QC' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Module QC` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_14 = ''
		if frappe.db.exists("DocType", "Hns Multi Live Production"):
			solar_14 = f" union all \
										select naming_series,a.owner,'Solar : Hns Multi Live Production' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Multi Live Production` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_15 = ''
		if frappe.db.exists("DocType", "Hns Qc Packing"):
			solar_15 = f" union all \
										select naming_series,a.owner,'Solar : Hns Qc Packing' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Qc Packing` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_16 = ''
		if frappe.db.exists("DocType", "HNS Quality Check"):
			solar_16 = f" union all \
										select naming_series,a.owner,'Solar : HNS Quality Check' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Quality Check` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_17 = ''
		if frappe.db.exists("DocType", "HNS Test Certificate"):
			solar_17 = f" union all \
										select '' naming_series,a.owner,'Solar : HNS Test Certificate' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Test Certificate` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_18 = ''
		if frappe.db.exists("DocType", "HNS Test Report Entry"):
			solar_18 = f" union all \
										select '' naming_series,a.owner,'Solar : HNS Test Report Entry' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Test Report Entry` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_19 = ''
		if frappe.db.exists("DocType", "Pre Challan"):
			solar_19 = f" union all \
										select naming_series,a.owner,'Solar : Pre Challan' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabPre Challan` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_20 = ''
		if frappe.db.exists("DocType", "Rejected Carton Packing"):
			solar_20 = f" union all \
										select naming_series,a.owner,'Solar : Rejected Carton Packing' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabRejected Carton Packing` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		solar_qry = solar_01 + solar_02 + solar_03 + solar_04 + solar_05 + solar_06 + solar_07 + solar_08 + solar_09 + solar_10 + solar_11 + solar_12 + solar_13 + solar_14 + solar_15 + solar_16 + solar_17 + solar_18 + solar_19 + solar_20
		
		if (mfilt_domain == "Solar" or 'solar_management' in app_names) and solar_qry:
			sql_report_data_aa = solar_qry
		#---------------------------
		jacquard_qry =''
		jacquard_01 = ''
		if frappe.db.exists("DocType", "Hns Order Closing") :
			jacquard_01 = f" union all \
										select '' naming_series,a.owner,'Jacquard : Hns Order Closing' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Order Closing` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "      

		jacquard_02 = ''
		# if frappe.db.exists("DocType", "Hns Taka Receive"):
		# 	jacquard_02 = f" union all \
		# 								select '' naming_series,a.owner,'Jacquard : Hns Taka Receive' doctype,'User Total Entry' count_type, \
		# 								1 cnt, \
		# 								0 opn_cnt \
		# 								,0 7_days \
		# 								, 0 15_days \
		# 								from `tabHns Taka Receive` a \
		# 								where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		jacquard_03 = ''
		if frappe.db.exists("DocType", "Hns Jobcard"):
			jacquard_03 = f" union all \
										select naming_series,a.owner,'Jacquard : Hns Jobcard' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Jobcard` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		jacquard_04 = ''
		if frappe.db.exists("DocType", "Hns Master Jobcard"):
			jacquard_04 = f" union all \
										select naming_series,a.owner,'Jacquard : Hns Master Jobcard' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Master Jobcard` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		jacquard_05 = ''
		if frappe.db.exists("DocType", "Hns BeamTrn"):
			jacquard_05 = f" union all \
										select naming_series,a.owner,'Jacquard : Hns BeamTrn' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns BeamTrn` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		jacquard_06 = ''
		if frappe.db.exists("DocType", "Hns Sample Creation"):
			jacquard_06 = f" union all \
										select naming_series,a.owner,'Jacquard : Hns Sample Creation' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Sample Creation` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' " + where_users +f"   \
								"
		
		jacquard_07 = ''
		if frappe.db.exists("DocType", "Hns Jobwork"):
			jacquard_07 = f" union all \
										select naming_series,a.owner,'Jacquard : Hns Jobwork' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Jobwork` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		jacquard_08 = ''
		if frappe.db.exists("DocType", "Hns Design Request"):
			jacquard_08 = f" union all \
										select naming_series,a.owner,'Jacquard : Hns Design Request' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Design Request` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		jacquard_09 = ''
		if frappe.db.exists("DocType", "Hns Design Received"):
			jacquard_09 = f" union all \
										select naming_series,a.owner,'Jacquard : Hns Design Received' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Design Received` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		jacquard_10 = ''
		if frappe.db.exists("DocType", "Hns Order Closing"):
			jacquard_10 = f" union all \
										select '' naming_series,a.owner,'Jacquard : Hns Order Closing' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Order Closing` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "

		
		jacquard_qry = jacquard_01 + jacquard_02 + jacquard_03 + jacquard_04 + jacquard_05 + jacquard_06 + jacquard_07 + jacquard_08 + jacquard_09 + jacquard_10
		
		if (mfilt_domain == "Jacquard"  or 'weaving_jakart' in app_names)and jacquard_qry :
			sql_report_data_aa = jacquard_qry
		#---------------------------
		#Yarn ---
		yarn_qry =''
		yarn_qry_01 = ''
		if frappe.db.exists("DocType", "Hns Beam Tran") :
			yarn_qry_01 = f" union all \
										select naming_series,a.owner,'Yarn : Hns Beam Tran' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Beam Tran` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} " 

		yarn_qry_02 = ''
		if frappe.db.exists("DocType", "Hns Live Beam Production"):
			yarn_qry_02 = f"union all \
										select '' naming_series,a.owner,'Yarn : Hns Live Beam Production' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Live Beam Production` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		yarn_qry_03 = ''
		if frappe.db.exists("DocType", "Hns Lot Master"):
			yarn_qry_03 = f"union all \
										select '' naming_series,a.owner,'Yarn : Hns Lot Master' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Lot Master` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		yarn_qry_04 = ''
		if frappe.db.exists("DocType", "Hns Production"):
			yarn_qry_04 = f"union all \
										select naming_series,a.owner,'Yarn : Hns Production' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Production` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		yarn_qry_05 = ''
		if frappe.db.exists("DocType", "Hns Carton Packing Entry"):
			yarn_qry_05 = f"union all \
										select naming_series,a.owner,'Yarn : Hns Carton Packing Entry' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Carton Packing Entry` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		yarn_qry_06 = ''
		if frappe.db.exists("DocType", "Hns Carton Pick List"):
			yarn_qry_06 = f"union all \
										select naming_series,a.owner,'Yarn : Hns Carton Pick List' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Carton Pick List` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		yarn_qry_07 = ''
		if frappe.db.exists("DocType", "Hns Delivery Order"):
			yarn_qry_07 = f"union all \
										select '' naming_series,a.owner,'Yarn : Hns Delivery Order' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Delivery Order` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		yarn_qry_08 = ''
		if frappe.db.exists("DocType", "Hns Live Production"):
			yarn_qry_08 = f"union all \
										select naming_series,a.owner,'Yarn : Hns Live Production' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Live Production` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		yarn_qry_09 = ''
		if frappe.db.exists("DocType", "Hns Stock In"):
			yarn_qry_09 = f"union all \
										select '' naming_series,a.owner,'Yarn :  Hns Stock In' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Stock In` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		yarn_qry_10 = ''
		if frappe.db.exists("DocType", "Hns Stock Out"):
			yarn_qry_10 = f"union all \
										select '' naming_series,a.owner,'Yarn :  Hns Stock Out' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Stock Out` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "

		yarn_qry = yarn_qry_01 + yarn_qry_02 + yarn_qry_03 + yarn_qry_04 + yarn_qry_05 + yarn_qry_06 + yarn_qry_07 + yarn_qry_08 + yarn_qry_09 + yarn_qry_10
		
		if (mfilt_domain == "Yarn" or 'yarn' in app_names) and yarn_qry :
			sql_report_data_aa =  yarn_qry    
		#---------------------------
		#Trading---
		trading_qry =''
		trading_01 = ''
		if frappe.db.exists("DocType", "Grey Godown Inward") :
			trading_01 = f" union all \
										select naming_series,a.owner,'Trading : Grey Godown Inward' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabGrey Godown Inward` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "  

		trading_02 = ''
		if frappe.db.exists("DocType", "Hns Customer Jobwork Inward"):
			trading_02 = f"union all \
										select naming_series,a.owner,'Trading : Hns Customer Jobwork Inward' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Customer Jobwork Inward` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_03 = ''
		if frappe.db.exists("DocType", "Hns Cutting"):
			trading_03 = f"union all \
										select naming_series,a.owner,'Trading : Hns Cutting' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Cutting` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_04 = ''
		if frappe.db.exists("DocType", "Hns Dispatch Cutting Planning"):
			trading_04 = f"union all \
										select naming_series,a.owner,'Trading : Hns Dispatch Cutting Planning' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Dispatch Cutting Planning` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_05 = ''
		if frappe.db.exists("DocType", "Hns Item Conversion"):
			trading_05 = f"union all \
										select naming_series,a.owner,'Trading : Hns Item Conversion' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Item Conversion` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_06 = ''
		if frappe.db.exists("DocType", "Hns Item Replacement"):
			trading_06 = f"union all \
										select naming_series,a.owner,'Trading : Hns Item Replacement' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Item Replacement` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_07 = ''
		if frappe.db.exists("DocType", "Multi Shade Order"):
			trading_07 = f" union all \
										select naming_series,a.owner,'Trading : Multi Shade Order' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabMulti Shade Order` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
			
			
			
		trading_08 = ''
		if frappe.db.exists("DocType", "HNS Jobwork Issue"):
			trading_08 = f"union all \
										select naming_series,a.owner,'Trading : HNS Jobwork Issue' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Jobwork Issue` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_09 = ''
		if frappe.db.exists("DocType", "HNS Jobwork Order"):
			trading_09 = f"union all \
										select naming_series,a.owner,'Trading : HNS Jobwork Order' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Jobwork Order` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_10 = ''
		if frappe.db.exists("DocType", "HNS Jobwork Receive"):
			trading_10 = f"union all \
										select naming_series,a.owner,'Trading : HNS Jobwork Receive' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Jobwork Receive` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_11 = ''
		if frappe.db.exists("DocType", "Hns Mill Program"):
			trading_11 = f"union all \
										select naming_series,a.owner,'Trading : Hns Mill Program' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Mill Program` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_12 = ''
		if frappe.db.exists("DocType", "HNS Pre Purhase Order"):
			trading_12 = f"union all \
										select naming_series,a.owner,'Trading : HNS Pre Purhase Order' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Pre Purhase Order` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_13 = ''
		if frappe.db.exists("DocType", "Hns Reprocess Issue"):
			trading_13 = f"union all \
										select naming_series,a.owner,'Trading : Hns Reprocess Issue' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Reprocess Issue` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_14 = ''
		if frappe.db.exists("DocType", "Hns Reprocess Receive"):
			trading_14 = f"union all \
										select naming_series,a.owner,'Trading : Hns Reprocess Receive' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Reprocess Receive` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_15 = ''
		if frappe.db.exists("DocType", "Hns Sales Brokerage Calculation"):
			trading_15 = f"union all \
										select naming_series,a.owner,'Trading : Hns Sales Brokerage Calculation' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Sales Brokerage Calculation` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_16 = ''
		if frappe.db.exists("DocType", "Hns Taka Split"):
			trading_16 = f"union all \
										select naming_series,a.owner,'Trading : Hns Taka Split' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Taka Split` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_17 = ''
		if frappe.db.exists("DocType", "Hns Textile Qc"):
			trading_17 = f"union all \
										select naming_series,a.owner,'Trading : Hns Textile Qc' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Textile Qc` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_18 = ''
		if frappe.db.exists("DocType", "Hns Va Issue"):
			trading_18 = f"union all \
										select naming_series,a.owner,'Trading : Hns Va Issue' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Va Issue` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_19 = ''
		if frappe.db.exists("DocType", "Hns Va Receive"):
			trading_19 = f"union all \
										select naming_series,a.owner,'Trading : Hns Va Receive' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Va Receive` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		trading_20 = ''
		if frappe.db.exists("DocType", "Hns Warehouse Transfer"):
			trading_20 = f"union all \
										select naming_series,a.owner,'Trading : Hns Warehouse Transfer' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Warehouse Transfer` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "        

		trading_qry = trading_01 + trading_02 + trading_03 + trading_04 + trading_05 + trading_06 + trading_07 + trading_08 + trading_09 + trading_10 + trading_11 + trading_12 + trading_13 + trading_14 + trading_15 + trading_16 + trading_17 + trading_18 + trading_19 + trading_20
			
		if (mfilt_domain == "Trading" or 'textile_trade' in app_names) and trading_qry:
			sql_report_data_aa = trading_qry









		#---------------------------
		#Garmenting---
		garmenting_qry =''
		garmenting_01 = ''
		if frappe.db.exists("DocType", "Hns FG Style Master") :
			garmenting_01 = f" union all \
										select a.naming_series,a.owner,'Garmenting : Hns FG Style Master' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns FG Style Master` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "  

		garmenting_02 = ''
		if frappe.db.exists("DocType", "HNS Jobwork Order"):
			garmenting_02 = f"union all \
										select a.naming_series,a.owner,'Garmenting : HNS Jobwork Order' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHNS Jobwork Order` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		garmenting_03 = ''
		if frappe.db.exists("DocType", "Hns Jobwork Issue Without Batch"):
			garmenting_03 = f"union all \
										select a.naming_series,a.owner,'Garmenting : Hns Jobwork Issue Without Batch' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Jobwork Issue Without Batch` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		garmenting_04 = ''
		if frappe.db.exists("DocType", "Hns Jobwork Receive Without Batch"):
			garmenting_04 = f"union all \
										select a.naming_series,a.owner,'Garmenting : Hns Jobwork Receive Without Batch' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Jobwork Receive Without Batch` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		garmenting_05 = ''
		if frappe.db.exists("DocType", "Hns Production Issue"):
			garmenting_05 = f"union all \
										select a.naming_series,a.owner,'Garmenting : Hns Production Issue' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Production Issue` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		garmenting_06 = ''
		if frappe.db.exists("DocType", "Hns Production Receive"):
			garmenting_06 = f"union all \
										select a.naming_series,a.owner,'Garmenting : Hns Production Receive' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Production Receive` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		garmenting_07 = ''
		if frappe.db.exists("DocType", "Hns Manufacturing Plan Sheet"):
			garmenting_07 = f" union all \
										select '' naming_series,a.owner,'Garmenting : Hns Manufacturing Plan Sheet' doctype,'User Total Entry' count_type, \
										1 cnt, \
										0 opn_cnt \
										,0 7_days \
										, 0 15_days \
										from `tabHns Manufacturing Plan Sheet` a \
										where date(a.creation)>='{mfilt_fdat}' and date(a.creation)<='{mfilt_tdat}' {where_users} "
		
		garmenting_qry = garmenting_01 + garmenting_02 + garmenting_03 + garmenting_04 + garmenting_05 + garmenting_06 + garmenting_07 
			
		if (mfilt_domain == "Garmenting" or 'garmenting' in app_names) and trading_qry:
			sql_report_data_aa = garmenting_qry

		#=============================================================================================================
		
		
		
		
		
		
		sql_report_data = sql_report_data_a + sql_report_data_b + sql_report_data_c + sql_report_data_aa+ sql_report_data_bb+ \
					sql_report_data_cc+ sql_report_data_dd+ sql_report_data_ee+ sql_report_data_ff+ sql_report_data_d
		
		###frappe.msgprint(msg=f"ln-7010 = {sql_report_data_d}",title='debug' )
		
		
		#if mfilt_repo_choice ==  "DocType Series Wise" :        
		#    sql_data = sql_report_data+' group by xyz.doctype,xyz.owner order by xyz.doctype,xyz.owner '
		if mfilt_repo_choice ==  "Series User Wise" :        
			sql_data = sql_report_data+' group by xyz.owner,xyz.doctype,xyz.naming_series order by xyz.owner,xyz.doctype,xyz.naming_series '
		
		###    frappe.msgprint(msg=f"ln-7019 = {sql_data}",title='debug' )
		det_report_data = frappe.db.sql(sql_data, as_dict=True);
		### frappe.msgprint(msg=f"ln-1061 = {det_report_data}",title='debug' )
		
		
		
		
		report_data = det_report_data
		col_string = []
		col_string = col_string+hns.set_df_column("emp_name","Document","Data",'left',250,0,'',1,'1','')
		col_string = col_string+hns.set_df_column("doctype","Document","Data",'left',250,0)
		col_string = col_string+hns.set_df_column("naming_series","Document Series","Data",'left',250,0)
		col_string = col_string+hns.set_df_column("owner","Doctype | User","Data",'left',300,2,"",1)
		col_string = col_string+hns.set_df_column("draft_entry","Draft","Int",'right',125)
		col_string = col_string+hns.set_df_column("submitted_entry","Submitted","Int",'right',125)
		col_string = col_string+hns.set_df_column("cacelled_entry","Cancelled","Int",'right',125)
		col_string = col_string+hns.set_df_column("user_total","Total","Int",'Right',125)
		
		col_string = col_string+hns.set_df_column("7_days_only_submitted","Last 7Days","Int",'Right',125)
		col_string = col_string+hns.set_df_column("15_days_only_submitted","Last 15Days","Int",'Right',125)
		col_string = col_string+hns.set_df_column("opn_total","Total OPN","Int",'Right',125)
		
		#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
		#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1
		
		#---18/12/2025
		if mfilt_repo_choice :
			###result  = hns.gen_report(report_data,frappe.form_dict.report_name,filters.filt_repo_choice,col_string)
			result  = hns.gen_report(report_data,report_name,'Series User Wise',col_string)
		else :
			frappe.throw(msg=f" <b>****</b> = Type Series User Wise in select report Choice option when you run the report first time<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...",title='Alert...!!! ' ) 
		
		
		data = result
		#===        
			
		#---START Prepared report removal
		# frappe.db.set_value("Report","System Process Monitoring - HnsTool","prepared_report",0)
		doc = frappe.get_doc("Report",report_name)
		doc.prepared_report = 0
		doc.db_update()
		frappe.db.commit()   
		#===END Prepared report removal
 
	return  data

