# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt
#==========================================
# 02 jun 26
# Provided option in Purchase avewrage rate for Only purchase based rate 
## or Purchase + stock based rate.
# 12 May 26
# Hns Group,sub-group and category filters added
# 28 Apr 26
# Item Group filter added
# 11 Sep 25
# Missing filter error corrected
# Exclude item filter provided
# Only zero rate replacement option provided
# ver 09 Sep 25
# Markup rate based on any of 6 avg rates and given %
## It replaces Markup rate in Item master.
# 07 jul 25
# Bug rectified in posting voucher series error
# ver 19 jun 25
# Auto account group in report choice bug rectified
# ver 29 apr 25
# Auto Interest posting in Journal Entry
# ver 12 apr 25
# Customer, Supplier and Employee wise options added.
# ver 06 Jan 25
# Report name corrected
# Updated to Standard
# ver 16 oct 24
# log bug rectified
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
	global api_token, headers,dev_api_urlm_filt , hns_numeric,cstr,mbold_on,mbold_off,create_cols,create_pivot_header_cols,parameters
	report_name = "Tool for Item Rate update - HnsTools"
	report_columns = None
	report_data = None
	report_header = 'Tool for Item Rate update - HnsTools'
	report_graph = None
	report_card_summary= None

	###=== <<< START New Functions Set >>> ===================================================================
	#---- 
	mbold_on='<b>'
	mbold_off='</b>'
	#--------  xxx

	###================================================================================================================

	###================================================================================================================
	#-----------------------------------
	def hns_str(num,deci,mode='plain') : 
		num=float(num)
		bold_on=''
		bold_off = '' 
		if '~bold' in mode :
			mode = mode.split('~')[0]
			bold_on = '<b>'
			bold_off = '</b>'
		#----- 
		if mode == 'plain' :
			retval = f"{num:.{deci}f}"
		elif mode == 'comma' :
			retval = f"{num:,.{deci}f}"
		elif mode == 'zero' :
			num = int(num)
			retval = f"{num:0{deci}d}"
		#---- 
		return bold_on+retval+bold_off
	###--------------------------------- 
	def hns_numeric(func_val,func_mode='') : 
		#========================================
		# Version : 14 Jun 24
		# incorporated - in valid characters 
		#========================================
		retval =  0 if func_val == None  else func_val
		retval = f"{retval}"
		valid_number = 1
		i=0
		while i<len(retval) : 
			if retval[i] not in '-0123456789.'  :
				valid_number = 0
				break
			i = i+1
		#----- 
		if retval.isnumeric() == True :  
			retval =   float(retval)
		elif retval== '' :
			retval = 0
		elif valid_number== 1 :
			retval =   float(retval)
		else :
			retval = 0 
			
			
		return retval


	###=============================================================================================

	#=============================================================

	#---
	def create_cols(fld_name,fld_label,fld_type,align,width,precision=2,fld_opt='') :
		tmp_columns = [
			{
				'fieldname': fld_name,
				'label': fld_label,
				'fieldtype': fld_type,
				'align': align,
				'width': width,
				'options': fld_opt,            
				'precision': precision
			},
		]
		return tmp_columns

	def cstr(number,decimals=0,mode='in') :
		other_groups=2
		if mode=='us' : other_groups=3
		int_num = int(number)
		deci_str=''
		last=''
		if decimals>0 and '.' in str(number) :
			deci_str = str(number).split('.')[1]
			if len(deci_str)<decimals : deci_str=deci_str+'000000000'
			deci_str = '.'+deci_str[:decimals]
		num_str = str(int_num)
		reversed_str = num_str[::-1]
		#--------  
		if len(reversed_str)>3 :
			last=reversed_str[:3]
			last=last[::-1]
			#----- 
			front=reversed_str[3:]
			count = 0
			comma_separated=''
			for char in front :
				comma_separated = comma_separated+char
				count = count+ 1
				if count % other_groups == 0 and count != len(front):
					comma_separated = comma_separated+','
			tmp =  comma_separated[::-1] 
			tmp = tmp+','+last+deci_str
		else  : 
			comma_separated = reversed_str
			tmp =  comma_separated[::-1] +deci_str
		#-------
		if tmp=='0' :
			tmp='0'
		return  tmp


	###=== <<< END New Functions Set >>> =============================================================
	###===============================================================================================
	#-------------    
	def hns_date_2_fmtdate(mdate,mode) : 
		if mode == 'ddmmmyyyy' :
			mfmt = '%d-%b-%Y'
		elif mode == 'ddmmmyy' : 
			mfmt = '%d-%b-%y'
		elif mode == 'ddmmmyyddd' : 
			mfmt = '%d-%b-%y-%a'
		#---- 
		sql = f"select date_format('{mdate}' , '{mfmt}' ) as cur_date"
		data = frappe.db.sql(sql,as_dict=True)
		for row in data : 
			tmp = row.get('cur_date')
			break
		retval = tmp
		return retval
		
		
	def spl_period(mode) : 
		#=====================================
		# valid modes : ytd,current month,previous month,today,yesterday,last 365 days,last 30 days,last 7 days
		#=====================================
		mode = mode.lower()
		if mode  == 'ytd'  : 
			mtoday = f"{frappe.utils.today()}"
			cmon = mtoday[5:7]
			cyear = mtoday[0:4]
			mmonth = int(cmon)
			myer = int(cyear) 
			if mmonth <=12 : 
				fdat = str(myer)+'-04-01' 
			else :
				fdat = str(myer-1)+'-04-01' 
			#---- 
			tdat = frappe.utils.today()  
		elif mode == 'today' : 
			fdat = frappe.utils.today()
			tdat=fdat
		elif mode == 'yesterday' : 
			mdays = -1      
			mtoday = frappe.utils.today()
			fdat=frappe.utils.add_to_date(mtoday,days=-1)
			tdat=fdat
		elif mode  == 'as of now'  : 
			fdat = '1900-01-01'
			tdat = frappe.utils.today()   
		elif mode  == 'previous month'  : 
			#---- 
			mtoday = frappe.utils.today()
			fdat = frappe.utils.get_first_day(mtoday,d_months=-1)
			tdat = frappe.utils.get_last_day(fdat)
			#---- 
		elif mode == 'current month' : 
			mtoday = frappe.utils.today()
			fdat = frappe.utils.get_first_day(mtoday)
			tdat = frappe.utils.today() 
		elif mode == 'current quarter' : 
			mtoday = frappe.utils.today()
			fdat = frappe.utils.get_quarter_start(mtoday)
			tdat = frappe.utils.today() 
		elif mode == 'previous quarter' : 
			mtoday = frappe.utils.today()
			current_fdat = frappe.utils.get_quarter_start(mtoday)
			tdat = frappe.utils.add_to_date(current_fdat,days=-1)
			fdat = frappe.utils.get_quarter_start(tdat)
		else :
			if mode == 'last 365 days' : 
				mdays = -365        
			elif mode == 'last 30 days' : 
				mdays = -30        
			elif mode == 'last 7 days' : 
				mdays = -7        
			#----- 
			tdat = frappe.utils.today()
			fdat=frappe.utils.add_to_date(tdat,days=mdays)
			#-------- 
		return fdat,tdat
		
		
	def factor_in_words(num,mode='with_brackets') : 
		retval = ''
		if num == 10000000  : 
			retval = '(Crores)' 
		if num == 1000000  : 
			retval = '(10 Lacs)' 
		if num == 100000  : 
			retval = '(Lacs)' 
		if num == 10000  : 
			retval = '(10K)' 
		if num == 1000  : 
			retval = '(K)' 
		if num == 100  : 
			retval = "(100's)"
		if num == 10  : 
			retval = "(10's)" 
		if num == 1  : 
			retval = ''

		return retval

	#=== <<< End of Function Area >>> ==============================================================

	#-------------    
	global sql_report_data_cmp,mfilt_fdat_cmp,mfilt_tdat_cmp,mfilt_repo_type,mcolor1,mfilt_graph_type,\
			mgrand_tot,cgrand_tot,mfilt_summary_amt,chart_sql,mhns_dim_account,custom_hns_dim_account,sort_field
	#------------
	sql_report_data_cmp=''
	mcolor1 =  '<h4><b><span style="color: red; background-color :white;">' 
	#-------
	mfilt_company = '' if filters.filt_company == None else filters.filt_company

	mchart_group_by = '' if filters.filt_chart_group_by == None else filters.filt_chart_group_by
	mchart_group_by_a = filters.filt_chart_group_by
	#----
	mfilt_period = '' if filters.filt_period == None else filters.filt_period
	mfilt_fdat = '2000-01-01' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat = '2099-01-01' if filters.filt_tdat == None else filters.filt_tdat
	#----
	#mfilt_graph_type = filters.filt_graph_type
	monly_zero_rate = 0 if filters.only_zero_rate == None else filters.only_zero_rate

	mexclude_item = '' if filters.exclude_item == None else filters.exclude_item
	mexclude_item = ", ".join([f"'{code}'" for code in mexclude_item])
	where_exclude_item =  f" and  name not IN ({mexclude_item}) " if mexclude_item else ""


	mitem_group = '' if filters.item_group == None else filters.item_group
	mitem_group = ", ".join([f"'{code}'" for code in mitem_group])
	where_item_group =  f" and  item_group IN ({mitem_group}) " if mitem_group else ""

	#---11/05/2026 START
	mhns_group = '' if filters.hns_group == None else filters.hns_group
	mhns_group = ", ".join([f"'{code}'" for code in mhns_group])
	where_hns_group =  f" and  ifnull(custom_hns_group,'') IN ({mhns_group}) " if mhns_group else ""

	mhns_subgroup = '' if filters.hns_subgroup == None else filters.hns_subgroup
	mhns_subgroup = ", ".join([f"'{code}'" for code in mhns_subgroup])
	where_hns_subgroup =  f" and  ifnull(custom_hns_subgroup,'') IN ({mhns_subgroup}) " if mhns_subgroup else ""

	mhns_category = '' if filters.hns_category == None else filters.hns_category
	mhns_category = ", ".join([f"'{code}'" for code in mhns_category])
	where_hns_category =  f" and  ifnull(custom_hns_category,'') IN ({mhns_category}) " if mhns_category else ""
	#===11/05/2026 END
 
	#---02/06/2026 
	monly_from_purchase = 0 if filters.only_from_purchase == None else filters.only_from_purchase
	if monly_from_purchase == 1 :
		munion = ""
	else :    
		munion = f"union \
					select 'Stock' typ,a.item_code,sum(a.basic_amount) pur_amt,sum(a.qty) pur_qty,sum(a.basic_amount) pur_net_amt \
					,c.custom_hns_group,c.custom_hns_subgroup,c.custom_hns_category \
					from `tabStock Entry` b \
					left join `tabStock Entry Detail` a on a.parent=b.name \
					left join `tabItem` c on a.item_code=c.name \
					where (stock_entry_type = 'Material Receipt' or stock_entry_type = 'Repack')  and b.docstatus=1 and \
					a.item_code  not like 'QC%' \
					group by a.item_code \
					,c.custom_hns_group,c.custom_hns_subgroup,c.custom_hns_category \
					union \
					select 'Recon' typ,a.item_code,sum(a.amount) pur_amt,sum(a.qty) pur_qty,sum(a.amount) pur_net_amt \
					,c.custom_hns_group,c.custom_hns_subgroup,c.custom_hns_category \
					from `tabStock Reconciliation` b \
					left join `tabStock Reconciliation Item` a on a.parent=b.name \
					left join `tabItem` c on a.item_code=c.name \
					where  b.purpose like  'Opening%' and b.docstatus=1 \
					group by a.item_code \
					,c.custom_hns_group,c.custom_hns_subgroup,c.custom_hns_category "
		
	#=== 

	###=== <<< Filter Completion Check >>> ===================================================================
	incom_flt=0
	if filters.filt_company == None :
		incom_flt=incom_flt+1
		frappe.msgprint(msg=f"  Error!!! : Please provide Company  ",title='<b style="color:red;"> WARNING </b>' )

	if mchart_group_by != 'B - Tool to Mark-up the Rate' :
		filters.filt_markup_percent = 1

	if filters.filt_markup_percent == None :
		incom_flt=incom_flt+1
		frappe.throw(msg=f"  Error!!! : Please provide pecentage  ",title='<b style="color:red;"> WARNING </b>' )
	if filters.filt_markup_field == None :
		incom_flt=incom_flt+1
		frappe.throw(msg=f"  Error!!! : Please provide markup field  ",title='<b style="color:red;"> WARNING </b>' )
		
	if filters.filt_period == None and (filters.filt_fdat == None or filters.filt_fdat == None) :
		incom_flt=incom_flt+1
		frappe.msgprint(msg=f"  Error!!! : Please provide either Period or Dates (From and To)  ",title='<b style="color:red;"> WARNING </b>' )
	if filters.filt_chart_group_by == None :
		incom_flt=incom_flt+1    
		frappe.msgprint(msg=f"  Error!!! : Please check dropdown and select an option... \n \
							If no dropdown opens... please consult your ERP Admin \n \
							for Authorisation in Hns Report Choice (DocType)...  ",title='<b style="color:red;"> WARNING </b>' )
		
		

	if  incom_flt <1 :
		where_company = " and ifnull(b.company,'') like '%" + mfilt_company +"%' "
		#--------
		
		if len(mfilt_period) >0 :
			period_data = frappe.get_doc('Hns Period Master',mfilt_period)
			mfilt_fdat = period_data.from_date
			mfilt_tdat = period_data.upto_date
			mperiod_keyword = period_data.keyword
			if len(mperiod_keyword)>0 : 
				mdates = hns.spl_period(mperiod_keyword)
				mfilt_fdat = mdates[0]
				mfilt_tdat = mdates[1]
		#--------
		cfilt_fdat = hns.hns_date_2_fmtdate(mfilt_fdat,'ddmmmyy')
		cfilt_tdat = hns.hns_date_2_fmtdate(mfilt_tdat,'ddmmmyy')
		#--------
		
		mreport_header_prefix = '<h2><span style="color:green;">' 
		mreport_header_suffix =   f'</h2>   <h4>Period : {cfilt_fdat} to {cfilt_tdat} </span> </h4>'
		report_header=mchart_group_by_a   
		report_header = mreport_header_prefix + report_header+mreport_header_suffix
		

		where_fdat =  f" and  b.posting_date  >= '{mfilt_fdat}'"
		###where_tdat =  f" and  posting_date  <= '{mfilt_tdat}' and item_group like '%%' "
		where_tdat =  f" and  b.posting_date  <= '{mfilt_tdat}' "
		
		where_cond =  where_company +  where_fdat + where_tdat 




	
	
		#--- START  08/09/2025  
		
		#mfilt_hns_group = '' if filters.filt_hns_group == None else filters.filt_hns_group
		##mfilt_hns_group = ", ".join([f"'{code}'" for code in mfilt_hns_group])
		#where_hns_group =  f" and  ifnull(custom_hns_group,'') like '%{mfilt_hns_group}%' " if mfilt_hns_group else ""
		#mfilt_hns_subgroup = '' if filters.filt_hns_subgroup == None else filters.filt_hns_subgroup
		#where_hns_subgroup =  f" and  ifnull(custom_hns_subgroup,'') like '%{mfilt_hns_subgroup}%' " if mfilt_hns_subgroup else "" 
		#mfilt_hns_itemcategory = '' if filters.filt_hns_itemcategory == None else filters.filt_hns_itemcategory
		#where_hns_itemcategory =  f" and  ifnull(custom_hns_category,'') like '%{mfilt_hns_itemcategory}%' " if mfilt_hns_itemcategory else "" 
		
		
		mfilt_chart_group_by = '' if filters.filt_chart_group_by == None else filters.filt_chart_group_by
		mfilt_markup_percent = 0.00 if filters.filt_markup_percent == None else filters.filt_markup_percent
		mfilt_markup_field = '' if filters.filt_markup_field == None else filters.filt_markup_field
		
		
		###frappe.throw(msg=f"  report_sql : {mfilt_chart_group_by,mfilt_markup_percent,mfilt_markup_field}   ",title='debug ' )
		#-- END 08/09/2025    
		#============================================================= 

	
	
	
	
	
		
		#======= 
		if mchart_group_by == 'Step-2 Update Avg - Sale Rate and Net Sale Rate' :
			report_sql=  f" select item_group,item_code,sal_amt/sal_qty avg_sal_rate,sal_net_amt/sal_qty avg_net_sal_rate \
					,ifnull(custom_hns_group,'') custom_hns_group,ifnull(custom_hns_subgroup,'') custom_hns_subgroup, \
						ifnull(custom_hns_category,'') custom_hns_category \
							from \
								(select a.item_group,a.item_code,sum(a.amount) sal_amt,sum(a.qty) sal_qty,sum(amount+igst_amount+cgst_amount+sgst_amount) sal_net_amt \
					,c.custom_hns_group,c.custom_hns_subgroup,c.custom_hns_category \
								from `tabSales Invoice Item` a \
								left join `tabSales Invoice`  b on a.parent=b.name \
					left join `tabItem` c on a.item_code=c.name \
								where a.item_code is not null and b.docstatus=1 {where_cond} \
								group by a.item_group,a.item_code, \
					c.custom_hns_group,c.custom_hns_subgroup,custom_hns_category \
								) xyz where 1=1 {where_item_group} \
					{where_hns_group} {where_hns_subgroup} {where_hns_category}"

		if mchart_group_by == 'Step-1 Update Avg - Purchase Rate and Net Purchase Rate' :
			report_sql=  f" select item_group,item_code,(case when pur_avg_base_rate>0 then pur_avg_base_rate when pur_avg_base_rate=0 and stk_avg_base_rate >0 then stk_avg_base_rate else recon_avg_base_rate end) avg_pur_rate \
								,(case when pur_avg_net_rate>0 then pur_avg_net_rate when pur_avg_net_rate=0 and stk_avg_net_rate >0 then stk_avg_net_rate else recon_avg_net_rate end) avg_pur_net_rate \
					,ifnull(custom_hns_group,'') custom_hns_group,ifnull(custom_hns_subgroup,'') custom_hns_subgroup, \
					ifnull(custom_hns_category,'') custom_hns_category \
								from \
								( \
								select m.item_group,abc.item_code,sum(case when typ='Purchase' then avg_pur_rate else 0 end) pur_avg_base_rate, \
								sum(case when typ='Purchase' then avg_pur_net_rate else 0 end) pur_avg_net_rate, \
								sum(case when typ='Stock' then avg_pur_rate else 0 end) stk_avg_base_rate, \
									sum(case when typ='Stock' then avg_pur_net_rate else 0 end) stk_avg_net_rate, \
									sum(case when typ='Recon' then avg_pur_rate else 0 end) recon_avg_base_rate, \
									sum(case when typ='Recon' then avg_pur_net_rate else 0 end) recon_avg_net_rate \
									,custom_hns_group,custom_hns_subgroup,custom_hns_category \
									from \
								(select typ,item_code,pur_amt/pur_qty avg_pur_rate,pur_net_amt/pur_qty avg_pur_net_rate \
								from \
									(select 'Purchase' typ,a.item_code,sum(a.base_amount) pur_amt,sum(a.qty) pur_qty,sum(base_amount+igst_amount+cgst_amount+sgst_amount) pur_net_amt \
									,c.custom_hns_group,c.custom_hns_subgroup,c.custom_hns_category \
									from `tabPurchase Invoice Item` a \
									left join `tabPurchase Invoice`  b on a.parent=b.name \
									left join `tabItem` c on a.item_code=c.name \
									where a.item_code is not null and b.docstatus=1 "+where_cond+f" \
									group by a.item_code \
									,c.custom_hns_group,c.custom_hns_subgroup,c.custom_hns_category "\
                +munion+ f" \
                    			) xyz where ifnull(pur_amt/pur_qty,0)+ifnull(pur_net_amt/pur_qty,0)<>0) abc \
								left join `tabItem` m on abc.item_code=m.name \
								group by m.item_group,abc.item_code\
					,custom_hns_group,custom_hns_subgroup,custom_hns_category \
								) hns  where 1=1 {where_item_group} \
					{where_hns_group} {where_hns_subgroup} {where_hns_category}            "
			
			
		if mchart_group_by == 'Step-3 Upate Avg - Cost and Net Cost' :
			report_sql=  f" select * from ( \
							select a.item_group,a.item_code,sum(b.avg_net_cost) avg_net_cost,sum(b.avg_cost) avg_cost \
					,ifnull(custom_hns_group,'') custom_hns_group,ifnull(custom_hns_subgroup,'') custom_hns_subgroup, \
						ifnull(custom_hns_category,'') custom_hns_category \
							from \
							(select item_group,name item_code,custom_hns_avg_net_sale_rate,custom_hns_avg_sale_rate,custom_hns_avg_net_purchase_rate, \
							custom_hns_avg_purchase_rate,custom_hns_avg_cost,custom_hns_avg_net_cost,default_bom \
					,custom_hns_group,custom_hns_subgroup, custom_hns_category   \
							from `tabItem` \
							where default_bom is not null and default_bom!='' and item_group='Semi Finished' \
							and item_code like 'QC1%') a \
							left join \
							(select bb.item,aa.item_code,aa.qty,cc.custom_hns_avg_net_purchase_rate,cc.custom_hns_avg_purchase_rate, \
							aa.qty*(case when ifnull(cc.custom_hns_avg_net_purchase_rate,0) =0 then ifnull(cc.custom_hns_avg_net_cost,0) \
											else ifnull(cc.custom_hns_avg_net_purchase_rate,0) end) avg_net_cost, \
							aa.qty*(case when ifnull(cc.custom_hns_avg_purchase_rate,0) = 0 then ifnull(cc.custom_hns_avg_cost,0) \
											else ifnull(cc.custom_hns_avg_purchase_rate,0) end ) avg_cost \
							from `tabBOM Item` aa \
							left join `tabBOM` bb on aa.parent=bb.name \
							left join `tabItem` cc on aa.item_code=cc.name \
							left join `tabItem` dd on bb.item=dd.name where dd.default_bom=bb.name) b on a.item_code=b.item \
							group by a.item_group,a.item_code \
						union all \
							\
							select a.item_group,a.item_code,sum(b.avg_net_cost) avg_net_cost,sum(avg_cost) avg_cost \
				,a.custom_hns_group,a.custom_hns_subgroup, a.custom_hns_category   \
							from \
							(select item_group,name item_code,custom_hns_avg_net_sale_rate,custom_hns_avg_sale_rate,custom_hns_avg_net_purchase_rate, \
							custom_hns_avg_purchase_rate,custom_hns_avg_cost,custom_hns_avg_net_cost,default_bom \
					,custom_hns_group,custom_hns_subgroup, custom_hns_category   \
							from `tabItem` \
							where default_bom is not null and default_bom!='' and item_group='Semi Finished' \
							and item_code like 'QC2%') a \
							left join \
							(select bb.item,aa.item_code,aa.qty,cc.custom_hns_avg_net_purchase_rate,cc.custom_hns_avg_purchase_rate, \
							aa.qty*(case when ifnull(cc.custom_hns_avg_net_purchase_rate,0) =0 then ifnull(cc.custom_hns_avg_net_cost,0) \
											else ifnull(cc.custom_hns_avg_net_purchase_rate,0) end) avg_net_cost, \
							aa.qty*(case when ifnull(cc.custom_hns_avg_purchase_rate,0) = 0 then ifnull(cc.custom_hns_avg_cost,0) \
											else ifnull(cc.custom_hns_avg_purchase_rate,0) end ) avg_cost \
							from `tabBOM Item` aa \
							left join `tabBOM` bb on aa.parent=bb.name \
							left join `tabItem` cc on aa.item_code=cc.name \
							left join `tabItem` dd on bb.item=dd.name where dd.default_bom=bb.name) b on a.item_code=b.item \
							group by a.item_group,a.item_code\
						union all \
							\
							select a.item_group,a.item_code,sum(b.avg_net_cost) avg_net_cost,sum(avg_cost) avg_cost \
				,a.custom_hns_group,a.custom_hns_subgroup, a.custom_hns_category   \
							from \
							(select item_group,name item_code,custom_hns_avg_net_sale_rate,custom_hns_avg_sale_rate,custom_hns_avg_net_purchase_rate, \
							custom_hns_avg_purchase_rate,custom_hns_avg_cost,custom_hns_avg_net_cost,default_bom \
					,custom_hns_group,custom_hns_subgroup, custom_hns_category   \
							from `tabItem` \
							where default_bom is not null and default_bom!='' and item_group='Finished Good') a \
							left join \
							(select bb.item,aa.item_code,aa.qty,cc.custom_hns_avg_net_purchase_rate,cc.custom_hns_avg_purchase_rate, \
							aa.qty*(case when ifnull(cc.custom_hns_avg_net_purchase_rate,0) =0 then ifnull(cc.custom_hns_avg_net_cost,0) \
											else ifnull(cc.custom_hns_avg_net_purchase_rate,0) end) avg_net_cost, \
							aa.qty*(case when ifnull(cc.custom_hns_avg_purchase_rate,0) = 0 then ifnull(cc.custom_hns_avg_cost,0) \
											else ifnull(cc.custom_hns_avg_purchase_rate,0) end ) avg_cost \
							from `tabBOM Item` aa \
							left join `tabBOM` bb on aa.parent=bb.name \
							left join `tabItem` cc on aa.item_code=cc.name \
							left join `tabItem` dd on bb.item=dd.name where dd.default_bom=bb.name) b on a.item_code=b.item \
							group by a.item_group,a.item_code) hns where 1=1 {where_item_group} \
				{where_hns_group} {where_hns_subgroup} {where_hns_category}" 





	#--- START 08/09/2025
		if mchart_group_by == 'B - Tool to Mark-up the Rate' :
			if mfilt_markup_field == 'Hns Avg Net Sale Rate' :
				mfilt_markup_field =  'custom_hns_avg_net_sale_rate'
			if mfilt_markup_field == 'Hns Avg Sale Rate' :
				mfilt_markup_field =  'custom_hns_avg_sale_rate'
			if mfilt_markup_field == 'Hns Avg Net Purchase Rate' :
				mfilt_markup_field =  'custom_hns_avg_net_purchase_rate'
			if mfilt_markup_field == 'Hns Avg Purchase Rate' :
				mfilt_markup_field =  'custom_hns_avg_purchase_rate'
			if mfilt_markup_field == 'Hns Avg Cost' :
				mfilt_markup_field =  'custom_hns_avg_cost'
			if mfilt_markup_field == 'Hns Avg Net Cost' :
				mfilt_markup_field =  'custom_hns_avg_net_cost'           
			
			if monly_zero_rate == 1 :
				where_zero = f" and custom_hns_markup_rate == 0 " 
			else :
				where_zero = ""
				
			report_sql=  f" select custom_hns_group,custom_hns_subgroup,custom_hns_category, \
								name,item_name,round({mfilt_markup_percent},2) markup_percent, \
								ifnull({mfilt_markup_field},'0.0') markup_field, \
								round({mfilt_markup_field}+{mfilt_markup_field}*({mfilt_markup_percent})/100,2) markup_rate \
					,ifnull(custom_hns_group,'') custom_hns_group,ifnull(custom_hns_subgroup,'') custom_hns_subgroup, \
						ifnull(custom_hns_category,'') custom_hns_category \
							from tabItem \
							where 1=1 " + where_zero + where_exclude_item \
								+ where_hns_group + where_hns_subgroup + where_hns_category  + where_item_group

	#--- END 08/09/2025

		#=============================================
		###       frappe.msgprint(msg=f"  check-279 : {report_sql}   ",title='debug ' ) 
		report_data  = frappe.db.sql(report_sql,as_dict=True)
		
		
		
		chart=None
		#---
		column_dict=[]
		if mchart_group_by != 'B - Tool to Mark-up the Rate' :
			column_dict=column_dict+hns.create_cols("item_group","Item Group","Data","left",200)
			#---11/05/2026
			column_dict=column_dict+hns.create_cols("custom_hns_group","Hns Group","Link","left",125,0,'Hns Item Group')
			column_dict=column_dict+hns.create_cols("custom_hns_subgroup","Hns Sub-Group","Link","left",125,0,'Hns Item Subgroup')
			column_dict=column_dict+hns.create_cols("custom_hns_category","Hns Item Category","Link","left",125,0,'Hns Item Category')
			#===        
			
			column_dict=column_dict+hns.create_cols("item_code","Item Code","Link","left",200,0,'Item')
			if mchart_group_by == 'Step-2 Update Avg - Sale Rate and Net Sale Rate' :
				column_dict=column_dict+hns.create_cols("avg_sal_rate","Avg Sal Rate","Float","right",100,2)
				column_dict=column_dict+hns.create_cols("avg_net_sal_rate","Avg Net Sal Rate","Float","right",100,2)
			if mchart_group_by == 'Step-1 Update Avg - Purchase Rate and Net Purchase Rate' :
				column_dict=column_dict+hns.create_cols("avg_pur_rate","Avg Pur Rate","Float","right",100,2)
				column_dict=column_dict+hns.create_cols("avg_pur_net_rate","Avg Net Pur Rate","Float","right",100,2)
			if mchart_group_by == 'Step-3 Upate Avg - Cost and Net Cost' :
				column_dict=column_dict+hns.create_cols("avg_net_cost","Avg Net Cost","Float","right",100,2)
				column_dict=column_dict+hns.create_cols("avg_cost","Avg Cost","Float","right",100,2)
			#---
		if mchart_group_by == 'B - Tool to Mark-up the Rate' :
			column_dict=column_dict+hns.create_cols("item_group","Item Group","Data","left",200)
			column_dict=column_dict+hns.create_cols("custom_hns_group","Hns Group","Data","left",200)
			column_dict=column_dict+hns.create_cols("custom_hns_subgroup","Hns SubGroup","Data","left",200)
			column_dict=column_dict+hns.create_cols("custom_hns_category","Hns Category","Data","left",200)
			column_dict=column_dict+hns.create_cols("name","Item Code","Link","left",170,0,'Item')
			column_dict=column_dict+hns.create_cols("item_name","Item Name","Data","left",250)
			column_dict=column_dict+hns.create_cols("markup_percent","Markup %","Float","right",100,2)
			column_dict=column_dict+hns.create_cols("markup_field","Markup Field","Float","right",100,2)

			column_dict=column_dict+hns.create_cols("markup_rate","Markup Rate","Float","right",100,2)
			#---        
		report_columns = column_dict
		data = report_columns,report_data,report_header,chart,report_card_summary		
	
		#return data
	
	
	
	
	#frappe.msgprint(msg=f"  ln-556 :{row}   ",title='debug ' ) 
	###===========================<<< Start of Data Saving Part >>>======================================================================================================
				
	# frappe.msgprint(msg=f"  ln-556 :{mchart_group_by}||||{report_data}   ",title='debug ' ) 
						
	msave_data = 0 if  filters.save_data == None else filters.save_data
	if msave_data == 1 and mchart_group_by != 'B - Tool to Mark-up the Rate' :
		mdoctype = "Item"
		for row in report_data :   
			mitem=row.get('item_code')

			mavg_sal_rate=0 if row.get('avg_sal_rate')==None else row.get('avg_sal_rate')
			mavg_net_sal_rate=0 if  row.get('avg_net_sal_rate')==None else row.get('avg_net_sal_rate')
			
			mavg_pur_rate=0 if row.get('avg_pur_rate')==None else row.get('avg_pur_rate')
			mavg_pur_net_rate=0 if row.get('avg_pur_net_rate')==None else row.get('avg_pur_net_rate')
			
			mavg_cost=0 if row.get('avg_cost')==None else row.get('avg_cost')
			mavg_net_cost=0 if row.get('avg_net_cost')==None else row.get('avg_net_cost')

			if mchart_group_by == 'Step-2 Update Avg - Sale Rate and Net Sale Rate'   :
				frappe.db.set_value("Item",mitem,"custom_hns_avg_sale_rate",mavg_sal_rate)
				frappe.db.set_value("Item",mitem,"custom_hns_avg_net_sale_rate",mavg_net_sal_rate)
			
			if mchart_group_by == 'Step-1 Update Avg - Purchase Rate and Net Purchase Rate'   :	
				frappe.db.set_value("Item",mitem,"custom_hns_avg_purchase_rate",mavg_pur_rate)
				frappe.db.set_value("Item",mitem,"custom_hns_avg_net_purchase_rate",mavg_pur_net_rate)

			if mchart_group_by == 'Step-3 Upate Avg - Cost and Net Cost'   :
				frappe.db.set_value("Item",mitem,"custom_hns_avg_cost",mavg_cost)
				frappe.db.set_value("Item",mitem,"custom_hns_avg_net_cost",mavg_net_cost)            
			
			frappe.db.commit()  
			

			
	item_list= frappe.get_all("Item",fields=["name","custom_hns_avg_cost","custom_hns_avg_net_cost","custom_hns_avg_purchase_rate","custom_hns_avg_net_purchase_rate"],filters={"custom_hns_avg_cost":0,"custom_hns_avg_net_cost":0, "item_group":'Finished Good'})
	for item_data in item_list :
		#log(item_data.get("name"))
		frappe.db.set_value("Item",item_data.get("name"),"custom_hns_avg_cost",item_data.get("custom_hns_avg_purchase_rate"))
		frappe.db.set_value("Item",item_data.get("name"),"custom_hns_avg_net_cost",item_data.get("custom_hns_avg_net_purchase_rate"))
		frappe.db.commit() 
			
	###---End of Data Export Part ==============================================================================================







	###frappe.msgprint(msg=f"  ln-556 :{report_data}   ",title='debug ' ) 
	#--- START 08/09/2025 : WORKING
	###===========================<<< Start of Data Saving Part for B section>>>======================================================================================================
	msave_data = 0 if  filters.save_data == None else filters.save_data
	if msave_data == 1 and mchart_group_by == 'B - Tool to Mark-up the Rate' :
		mdoctype = "Item"
		for row in report_data :
			mitem=row.get('name')
			mmarkup_rate=0 if row.get('markup_rate')==None else row.get('markup_rate')
			frappe.db.set_value("Item",mitem,"custom_hns_markup_rate",mmarkup_rate)
			
			frappe.db.commit()  
			
	item_list= frappe.get_all("Item",fields=["name","custom_hns_avg_cost","custom_hns_avg_net_cost","custom_hns_avg_purchase_rate","custom_hns_avg_net_purchase_rate"],filters={"custom_hns_avg_cost":0,"custom_hns_avg_net_cost":0, "item_group":'Finished Good'})
	for item_data in item_list :
		#log(item_data.get("name"))
		frappe.db.set_value("Item",item_data.get("name"),"custom_hns_avg_cost",item_data.get("custom_hns_avg_purchase_rate"))
		frappe.db.set_value("Item",item_data.get("name"),"custom_hns_avg_net_cost",item_data.get("custom_hns_avg_net_purchase_rate"))
		frappe.db.commit() 
			
	###---End of Data Export Part ==============================================================================================

	#--- END 08/09/2025





	return data 
	
