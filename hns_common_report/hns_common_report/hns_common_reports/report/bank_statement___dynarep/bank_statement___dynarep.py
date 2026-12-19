# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
import frappe
import frappe.utils
from frappe.core.doctype.report import report 
report_columns = None
report_data  = None
# report_header = 'Ledger '
chart = None
report_card_summary = None
from hns_common_report.utils.report import hns_common_report as hns

def execute(filters=None):

	report_name = "Bank Statement - DynaRep"
	mreport_name = report_name

	#frappe.throw(msg=f"data-000 = {mreport_name} ",title='debug' )

	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None

	mfilt_repo_type = filters.filt_repo_type
	mfilt_period = filters.filt_period
	mfilt_fdat = filters.from_date
	mfilt_tdat = filters.to_date
	mfilt_bank = filters.paid_bank

	where7 =  f" and  a.clearance_date  >= '{mfilt_fdat}'" if mfilt_fdat else ""
	where8 =  f" and  a.clearance_date  <= '{mfilt_tdat}'" if mfilt_tdat else ""


	where10 =  f" and  b.clearance_date  >= '{mfilt_fdat}'" if mfilt_fdat else ""
	where11 =  f" and  b.clearance_date  <= '{mfilt_tdat}'" if mfilt_tdat else ""

	where9 = f" '{mfilt_fdat}'" 

	bankfilter =  f" and  (a.paid_from like '%{mfilt_bank}%' or a.paid_to like '%{mfilt_bank}%')" if mfilt_bank else ""

	accountfilter =  f" and  (a.account like '%{mfilt_bank}%')" if mfilt_bank else ""
		
	sql = None

	sql = "with bankstat as (  \
				Select row_number() over(order by cleardate,posting_date,party_name) id,y.*  \
				from  \
					(  \
						Select \
							x.name,x.posting_date,x.payment_type,  'Opening' as party_name,x.mode_of_payment,x.reference_no \
							, x.reference_date,max(x.cleardate) cleardate \
							,case when sum(x.DebitAmount-x.CreditAmount)<0 then abs(sum(x.DebitAmount-x.CreditAmount)) else 0 end as CreditAmount \
							,case when sum(x.DebitAmount-x.CreditAmount)>0 then sum(x.DebitAmount-x.CreditAmount) else 0 end as DebitAmount  \
						From ( \
							Select \
								'' as name, '' as posting_date, '' as payment_type, 'Opening' as party_name, \
								'' as mode_of_payment, ''as reference_no, '' as reference_date, a.clearance_date as cleardate,\
								case when (Case When a.payment_type= 'Pay' then a.paid_amount*-1 else a.paid_amount End)<0  \
								then abs(Case When a.payment_type= 'Pay' then a.paid_amount*-1 else a.paid_amount End) else 0 end as CreditAmount,\
								case when (Case When a.payment_type= 'Pay' then a.paid_amount*-1 else a.paid_amount End)>0  \
								then Case When a.payment_type= 'Pay' then a.paid_amount*-1 else a.paid_amount End else 0 end as DebitAmount  \
							From `tabPayment Entry` as a  \
							where a.docstatus=1 and a.clearance_date < " + where9 + bankfilter + " \
						union all \
						\
						select  \
							b.name as name, b.posting_date , b.voucher_type , '' as party_name , '' as mode_of_payment , b.cheque_no as reference_no, \
							b.cheque_date as reference_date, b.clearance_date,\
							a.credit as CreditAmount,\
							a.debit as DebitAmount \
						From `tabJournal Entry Account` as a \
						inner join `tabJournal Entry` as b on b.name=a.parent \
						where b.docstatus=1 and b.clearance_date < " + where9 + accountfilter + " \
					) x \
				Union All  \
					Select \
						a.name as name, a.posting_date , a.payment_type , a.party_name ,\
						a.mode_of_payment , a.reference_no, a.reference_date,\
						a.clearance_date, Case When a.payment_type= 'Pay' then a.paid_amount else 0 End as CreditAmount, \
						Case When a.payment_type= 'Receive' then a.paid_amount else 0 End as DebitAmount  \
					From `tabPayment Entry` as a  \
					where a.docstatus=1 " + where7 + where8 + bankfilter + " \
				Union All  \
				select  \
					b.name as name, b.posting_date , b.voucher_type , a.against_account as party_name , '' as mode_of_payment ,\
					b.cheque_no as reference_no,b.cheque_date as reference_date, b.clearance_date,\
					a.credit as CreditAmount,\
					a.debit as DebitAmount  \
				From `tabJournal Entry Account` as a \
				inner join `tabJournal Entry` as b on b.name=a.parent \
				where b.docstatus=1 " + where10 + where11 + accountfilter + " \
			) y \
			)  \
			Select \
				a.id,a.name as name ,a.posting_date as 102date ,a.payment_type as 103paytype ,\
				a.party_name as 104partyname \
				,a.mode_of_payment as 105paymentmode ,\
				a.reference_no as 106chequeno ,a.reference_date as 107chequedate,\
				CreditAmount 108CreditAmount ,DebitAmount 109DebitAmount ,cleardate 110cleardate,\
				(select abs(sum(DebitAmount-CreditAmount)) from bankstat where id<=a.id ) 112Balance,\
				(select case when sum(DebitAmount-CreditAmount)>0 then 'DR' else 'CR' end from bankstat where id<=a.id ) 113DC  \
				" +hns.set_additional_fields(filters.filt_repo_choice,report_name)+ f" \
			from bankstat a \
			" +hns.add_join_table(filters.filt_repo_choice,report_name)+ f" \
			Where 1=1  Order By a.id,cleardate,a.posting_date,a.party_name \
			" + hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
		hns.add_custom_filters(report_name,filters)

	# frappe.msgprint(msg=f" sql = {sql}",title='debug')
	det_report_data = frappe.db.sql(sql, as_dict=True);

	hns.show_report_query(report_name,sql)


	report_data = det_report_data
	col_string = []
	col_string =col_string+hns.set_df_column("name","Voucher","Data",'Left',150)
	col_string =col_string+hns.set_df_column("102date","Date","Date",'left',150)
	col_string =col_string+hns.set_df_column("103paytype","Payment Type","Data",'left',150)
	col_string =col_string+hns.set_df_column("104partyname","Party","Data",'left',150)
	col_string =col_string+hns.set_df_column("id","Id","Data",'left',150)
	col_string =col_string+hns.set_df_column("105paymentmode","Payment Mode","Data",'Left',200)
	col_string =col_string+hns.set_df_column("106chequeno","Cheque No","Data",'left',150)
	col_string =col_string+hns.set_df_column("107chequedate","Cheque Date","Date",'left',150)
	col_string =col_string+hns.set_df_column("110cleardate","Clear Date","Date",'left',150)
	col_string =col_string+hns.set_df_column("108CreditAmount","Credit Amount","Float",'left',150)
	col_string =col_string+hns.set_df_column("109DebitAmount","Debit Amount","Float",'left',120)
	col_string =col_string+hns.set_df_column("112Balance","Balance","Float",'left',120)
	col_string =col_string+hns.set_df_column("113DC","CR/DR","Data",'left',120)
	hns.gen_default_report_choice(col_string,mreport_name,"Register Report")

	#para = hns.get_report_col_list(report_data,report_name,filters.filt_repo_choice)
	#report_data = hns.hns_report_grp_subgrp(para[0],para[1],"","",True)
	#data = para[2],report_data       

	result  = hns.gen_report(report_data,frappe.form_dict.report_name,filters.filt_repo_choice,col_string)

	data = result




	return data
