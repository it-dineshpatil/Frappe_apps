# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt
#======================
# 10 Oct 26
# Account number included optional
# 01 Sep 26
# In case previous year Proft and Loss not closed 
## There is a option in trial balance generation 
### i.e. Previous year PnL closed by default it is checked.
### If actually previou A/C year is closed then checkmark it.
## It is important to maintain 2 new accounts for previous year Profit or Loss amounts
### Provisional Profit ... and 
### Provisional Loss ...
### To maintain sequence at top use Parent and acount sort order field.

# 03 Feb 26
# Hide Year Closing Entry dfault changed to uncheck (Alpesh bhai)
# 10 dec 25
# Year closing entry option bug rectified
# 25 Nov 25
# Decimal as per System Settings=> float_precision
# Account Closing entry consider or not option provided
# 13 Nov 25
# Customer, Supplier Group subgroup Separate or Merged option activated
# 11 Nov 25
# Bug rectified for maccount_type missing
# 04 Nov 2025
# Merged company trial balance in case of company not selected
# In GL Account Company wise account balance done
# Note: If we select any Account group from any company it will 
## remove company from that group and applicable for all companies when Company field is blank.
# 04 Oct 25
# Auto Closing Stock balance value from Stock Balance report capture using a button.
# Hide zero balance bug rectified
# Ledger link bug rectified
# ver 22 jul 2025
# Employee summary added
# ver 06 jun 2025
# Party Account bug rectified
# ver 02 may 2025
# Missing Balance Dr/Cr corrected for compacr OB and CB.
# ver 27 feb
# bug rectification in Cutomer/Supplier Account filter
# ver 01 jan 25
# Always run in Alphabetical mode for Merged Trial Balance
# ver 13 sep 24
# Dr/cr for Compact Balance added
# ver 12 sep 24
# Grand total activated
# Employee option activated
# ver 05 sep
# Ledger link corrected
#======================


import frappe
import frappe.utils
from hns_common_report.utils.report import hns_common_report as hns
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
import re
#=============================================================================================

#NOTE = "In case this report gives error please check report- Master Sanitisation  Tool for name/ID field issues"
#frappe.msgprint(msg=f" NOTE = {NOTE}   ",title='NOTICE ' ) 

#---01/09/2026
global api_token, headers,api_url,hns_str,mbold_on,mbold_off,mdefa_grand_total_format,mdefa_group_total_format,mdefa_subgroup_total_format,mparty, filters,prev_yr_prof_loss
#===01/09/2026

mbold_on='<b>'       
mbold_off='</b>'   


###report_name = "Trial Balance - HnsReport"
###site_url= frappe.utils.get_url()

#------

#---

#---
# def hns_data_char_validation_tool(x_mode,x_parameters) : 
#     if x_mode == 'display' : 
#         parameter_array = x_parameters.split('~')
#         para_nos = len(parameter_array)
#         i=0
#         while i<para_nos : 
#             tmp_para = parameter_array[i]
#             if  'doctype='  in tmp_para : 
#                 x_doctype = tmp_para.split('doctype=')[1]
#             if  'field_list='  in tmp_para : 
#                 x_field_name_list = tmp_para.split('field_list=')[1]
#             i=i+1
#         #==== end while 
#         x_sql = f" select {x_field_name_list} from `tab{x_doctype}` where {x_field_name_list} like concat('%','" +    f"chr(39)"  +  ",'%')  "
#         
#         tmp_report_data = frappe.db.sql(x_sql, as_dict=True);    
#     return f"{tmp_report_data}"
#     #======== end_if_mode == 'display' : 

report_columns = None
report_data  = None
report_header = 'Trial Balance - HnsReport'
chart = None
report_card_summary = None
#-------------------------




def xxx(mfilt_mode,mfilt_company='') : 
    mdoctype = ''
    mtable = ''
    #------------ for detailed report (default) 
    if mfilt_mode == 'Account'   : 
        sql_flds = " Select 'Account' mode,name account, account_name "
        sql_from = " from `tabAccount` p "  
        #sql_where = f" where (account_name like concat('%',chr(39),'%') or name like concat('%',chr(39),'%')) and company like '{mfilt_company}' " 
        sql_where = f" where (LOCATE(chr(39), name)>0 or LOCATE(chr(39), account_name)>0) and company like '{mfilt_company}'  "    
        sql_report_data  = sql_flds+sql_from +sql_where
    
    elif mfilt_mode == 'Customer'   : 
        sql_flds = " 'Customer' mode,name customer, customer_name" 
        sql_from = " from `tabCustomer` p  "  
        #sql_where = f" where (customer_name like concat('%',chr(39),'%') or name like concat('%',chr(39),'%'))   " 
        sql_where = f" where (LOCATE(chr(39), name)>0 or LOCATE(chr(39), customer_name)>0)  "     
        sql_report_data  = "select "+sql_flds+sql_from + sql_where+" order by customer_name "
    
    elif mfilt_mode == 'Supplier'   : 
        sql_flds = " 'Supplier' mode,name supplier, supplier_name " 
        sql_from = " from `tabSupplier` p  "  
        #sql_where = f" where (supplier_name like concat('%',chr(39),'%') or name like concat('%',chr(39),'%') ) " 
        sql_where = f" where (LOCATE(chr(39), name)>0 or LOCATE(chr(39), supplier_name)>0)  "  
        sql_report_data  = "select "+sql_flds+sql_from + sql_where+" order by supplier_name "

    elif mfilt_mode == 'Employee'   : 
        sql_flds = " 'Employee' mode,name employee, employee_name " 
        sql_from = " from `tabEmployee` p  "  
        #sql_where = f" where (supplier_name like concat('%',chr(39),'%') or name like concat('%',chr(39),'%') ) " 
        sql_where = f" where (LOCATE(chr(39), name)>0 or LOCATE(chr(39), employee_name)>0)  "  
        sql_report_data  = "select "+sql_flds+sql_from + sql_where+" order by employee_name "
                
    tmp_report_data = frappe.db.sql(sql_report_data, as_dict=True);    
    ###note= "Following Account/Customer/Supplier having single quote \n which must not be \n so correct if its name having only \n or create new one and merge it if Id/Name having it:"
    return tmp_report_data
#-----------------

#--- START 01/09/2026 New function for previous year Profit or loss If yezar closing not performed
def prev_yr_prof_loss(mfdat,mcompany):
    #mfdat = frappe.db.get_value("Hns Trial Balance",filters.select_base_trbal,"from_date")
    #mcompany = '' if filters.filt_company == none else filters.filt_company
    sql = f"select sum(debit)-sum(credit) previous_yr_net_profi_loss \
            from \
                ( \
                select a.account,b.root_type,a.debit,a.credit\
                from `tabGL Entry` a \
                left join `tabAccount` b on a.account=b.name \
                where b.root_type in ('Expense','Income') \
                and a.company = '{mcompany}' \
                and a.posting_date <'{mfdat}' \
                ) akb"
    prevyr_prof_loss_data = frappe.db.sql(sql,as_list=True);
    return prevyr_prof_loss_data[0][0]
#=== END 01/09/2026 New function for previous year Profit or loss If yezar closing not performed    
    



#-------------  


#-------------    
def execute(filters=None):    
    
    # frappe.msgprint(msg=f" tmp : {filters} ",title='debug ' ) 
    #--- 01/09/2026
    #mfilt_prevyr_pnl_closed = 0 if filters.filt_prevyr_pnl_closed == None else filters.filt_prevyr_pnl_closed
    #if mfilt_prevyr_pnl_closed == 0 :
    #    frappe.msgprint(msg=f"Note: Please add follwoing 2 accounts in Account master :<br>Provisional Profit <br> Provisional Loss ",title='You have removed tick on Previous year PnL closed' )
    
    #=== 01/09/2026
    
    mhide_zero_closing = 0 if filters.hide_zero_closing == None else filters.hide_zero_closing
    ###For Script Report (nonstandarrd)
    mfilt_mode = '' if filters.filt_mode == None else filters.filt_mode
    report_name = "Trial Balance - HnsReport"
    site_url= frappe.utils.get_url()
    global api_token, headers,api_url,hns_str,mbold_on,mbold_off,mdefa_grand_total_format,mdefa_group_total_format,mdefa_subgroup_total_format,mparty
    mbold_on='<b>'       
    mbold_off='</b>' 

    report_columns = None
    report_data  = None
    report_header = 'Trial Balance - HnsReport'
    chart = None
    report_card_summary = None
    #-------------------------

    

    ### Standard Report script starts from here =======================================================================

    #------------------------------------------
    ###mbold_on='<b>' if filters.for_data_export == None else ''       
    ###mbold_off='</b>' if filters.for_data_export == None else ''  
    mbold_on='<b>' if filters.for_data_export  else ''       
    mbold_off='</b>' if filters.for_data_export  else ''  

    #--- 
    mhide_zero_closing = 0 if filters.hide_zero_closing == None else filters.hide_zero_closing
    mcolor1 =  '<h4><b><span style="color: red; background-color :white;">' 
    #--------
    mfilt_clos_stk_val =0 if filters.clos_stk_val == None else filters.clos_stk_val
    mfilt_mode = filters.filt_mode

    mhide_year_closing_entry = 0 if filters.hide_year_closing_entry == None else filters.hide_year_closing_entry

    mfilt_company = '' if filters.filt_company == None else filters.filt_company
    where_company = f" and t.company = '{mfilt_company}' " if mfilt_company else ""

    if mhide_year_closing_entry == 1 and mfilt_mode == 'GL Account':      # Sk sir's permission permanently blocked year closing entries only for PnL, Balance sheet entries will be vallied.
        # where_company = where_company + f" and t.voucher_type != 'Period Closing Voucher' "
        where_company = where_company + f" and concat(t.voucher_type,account.report_type) != 'Period Closing VoucherProfit and Loss' "

    if filters.filt_Account_Type :
        mfilt_Account_Type = filters.filt_Account_Type if filters.filt_Account_Type else ""
        mfilt_Account_Type = ", ".join([f"'{i}'" for i in filters.filt_Account_Type])
    else :
        mfilt_Account_Type = ""    
    #--- 
    mfilt_account  = '' if filters.filt_account == None else filters.filt_account
    mfilt_cust = '' if filters.filt_cust == None else filters.filt_cust
    mfilt_supp = '' if filters.filt_supp == None else filters.filt_supp
    #---
    mfilt_period = filters.filt_period
    mfilt_fdat = filters.filt_fdat
    mfilt_tdat = filters.filt_tdat

    mfilt_sort = '' if filters.filt_sort== None else filters.filt_sort

    #--- 
    mshow_anote =  0 if filters.show_anote == None else filters.show_anote
    mshow_misc_cols =  0 if filters.show_misc_cols == None else filters.show_misc_cols
    #---- 
    mshow_voucher_type =  0 if filters.show_voucher_type == None else filters.show_voucher_type
    #---- 
    mshow_separate_grp_subgrp  =  0 if filters.show_separate_grp_subgrp == None else filters.show_separate_grp_subgrp
    mshow_grp_subgrp_summary =  0 if filters.show_grp_subgrp_summary == None else filters.show_grp_subgrp_summary

    mshow_income =  1 #if filters.show_income == None else filters.show_income
    mshow_expenses =  1 #if filters.show_expenses == None else filters.show_expenses
    mshow_assets =  1 #if filters.show_assets == None else filters.show_assets
    mshow_liabilities =  1 #if filters.show_liabilities == None else filters.show_liabilities
    msave_trbal_data =  0 if filters.save_trbal_data == None else filters.save_trbal_data
    mshow_group = filters.show_group

    mpervious_year_balance_effect = 'no' if filters.pervious_year_balance_effect == None else filters.pervious_year_balance_effect.lower()
    minclude_provisional_transactions = 'no' if filters.include_provisional_transactions == None else filters.include_provisional_transactions.lower()

    ###------
    mpervious_year_balance_effect =  read_parameter("ignore previous year transactions","ignore previous year transactions").lower()
    mpervious_year_balance_effect_date= read_parameter("Opening Date","opening_date").lower()
    minclude_provisional_transactions = read_parameter("include provisional transactions","include_provisional_transactions").lower()

    
    mfilt_billtran = 1 if mpervious_year_balance_effect=='yes' else 0
    mfilt_billtran_date = '' if mpervious_year_balance_effect == None else mpervious_year_balance_effect_date
    minclude_provisional_transactions =  1 if minclude_provisional_transactions == 'yes' else 0
    ###------




    mshow_opbal =  0 if filters.show_opbal == None else filters.show_opbal
    mshow_compact =  0 if filters.show_compact == None else filters.show_compact

    mwith_cost_center = filters.with_cost_center if filters.with_cost_center else 0

    mfilt_cost_center = '' if filters.filt_cost_center == None else filters.filt_cost_center
    mfilt_cost_center =  ", ".join([f"'{i}'" for i in mfilt_cost_center])
    where_cost_center = f" and ifnull(cost_center,'') in ({mfilt_cost_center}) " if mfilt_cost_center else ""


    if mwith_cost_center == 1 :
        mcost_center = f",ifnull(cost_center,'') cost_center"
        mg_cc = f"ifnull(cost_center,''),"
        
    else :
        mcost_center = '' 
        mg_cc = ''
    
    #-------------

    mreport_header_prefix = '<h3><span style="color:red;">' 
    mreport_header_suffix =   '</h3> </span> <b>'
    #--------
                

    #---     
    if mfilt_fdat == None :
        mfilt_fdat = '2000-01-01'
    if mfilt_tdat == None :    #---------- based on Period Selection Option
        mfilt_tdat = '2099-01-01'
    if mfilt_fdat == None :
        mfilt_fdat = '2000-01-01'
    if mfilt_tdat == None :    #---------- based on Period Selection Option
        mfilt_tdat = '2099-01-01'

    where7 =  f" and  posting_date  >= '{mfilt_fdat}'"
    where8 =  f" and  posting_date  <= '{mfilt_tdat}'"

    where_opening_date =  f" and  posting_date  < '{mfilt_fdat}'"
    where_closing_date =  f" and  posting_date  <= '{mfilt_tdat}'"

    #-------
    mfrom = "  FROM `tabGL Entry` as T "
    mjoin = " left join tabAccount as M on T.account=M.name  "
    mjoin2 = " left join tabCustomer as C on T.party=C.name  "
    mjoin3 = " left join tabSupplier as S on T.party=S.name  "
    #-------
    where1 = "T.docstatus = 1  "
    where2 = " and ifnull(T.company,'') like '%" + mfilt_company +"%' "


    """ #START 04/11/2025 
    if mfilt_mode == 'GL Account' : 
        where_parent = f" and account.parent_account  like '%{mfilt_account}%' "
        where_root_type ='' if mfilt_Account_Type == '' else f" and account.root_type in ({mfilt_Account_Type}) "
        where_parent = where_parent + where_root_type
    """ #END 04/11/2025 
    master_name = ''  #hns_mn(mfilt_account,'Account')



    

    where_group=''
    if mfilt_mode == 'Customer' : 
        where_group = f" and ifnull(customer.customer_group,'')  like '%{mfilt_cust}%' "
    #master_name = hns_mn(mfilt_cust,'Customer')
    if mfilt_mode == 'Supplier' : 
        where_group = f" and ifnull(supplier.supplier_group,'')  like '%{mfilt_supp}%' "
        
        
        
        
        
        
        
        
        
        
    #----- 
    report_header = f'<h4>Trial Balance for {mfilt_mode} : </h4>{mreport_header_prefix} {master_name} {mreport_header_suffix} '
    where_root_filter = ' and '
    where_assets = '' if mshow_assets == 0 else " account.root_type  = 'Asset' "
    where_liabilities = '' if mshow_liabilities == 0 else " account.root_type  = 'Liability' "
    where_income = '' if mshow_income == 0 else " account.root_type  = 'Income' "
    where_expense = '' if mshow_expenses == 0 else " account.root_type  = 'Expense' "
    mshow_all = mshow_assets+mshow_liabilities+mshow_income+mshow_expenses
    where_root_filter = '' 
    if mshow_all==4 : 
        where_root_filter = '' 
    else :
        if len(where_assets)>0 and len(where_root_filter) ==0  : 
            where_root_filter =  f"({where_assets} " 
        #-----
        if len(where_liabilities)>0 :
            if len(where_root_filter) ==0  : 
                where_root_filter =  f"({where_liabilities} " 
            else : 
                where_root_filter =  where_root_filter+ f" or {where_liabilities} " 
        #-----
        if len(where_income)>0 : 
            if len(where_root_filter) ==0  : 
                where_root_filter =  f"({where_income} " 
            else : 
                where_root_filter =  where_root_filter+ f" or {where_income} " 
        #-----
        if len(where_expense)>0 : 
            if  len(where_root_filter) ==0  : 
                where_root_filter =  f"({where_expense} " 
            else : 
                where_root_filter =  where_root_filter+ f" or {where_expense} " 
        #-----
        where_root_filter = 'and ' +where_root_filter+')' if len(where_root_filter)>0 else ''
    #---------
    





    ###--- START Change 04/11/2025 ==================================================================================
    mgl_ac = ''
    mac = ''
    mfilt_gl_account = '' if filters.filt_gl_account == None else filters.filt_gl_account
    mfilt_account = '' if filters.filt_account == None else filters.filt_account
    if mfilt_company == '' or mfilt_company == None :
        macc =  [macc.strip() for macc in mfilt_account.split('-')]
        mfilt_account = macc[0]
        mgl_acc = [mgl_acc.strip() for mgl_acc in mfilt_gl_account.split('-')]
        mfilt_gl_account = mgl_acc[0] 


    if mfilt_mode == 'GL Account' : 
        where_parent = f" and account.parent_account  like '%{mfilt_account}%' "
        where_root_type ='' if mfilt_Account_Type == '' else f" and account.root_type in ({mfilt_Account_Type}) "
        where_parent = where_parent + where_root_type
    master_name = ''  #hns_mn(mfilt_account,'Account')    

    if mfilt_company and mfilt_mode == 'Customer' : 
        #where_account = f" and ifnull(aa.account,'') = '{mfilt_gl_account}' " if mfilt_gl_account else "" 
        where_account = f" and (case when ifnull(aa.account,'') =''  then concat(ifnull(cc_a.account,''),ifnull(dd_a.account,''))  else aa.account end) = '{mfilt_gl_account}' " if mfilt_gl_account else "" 
    elif mfilt_company and mfilt_mode == 'Supplier' :     
        #where_account = f" and ifnull(bb.account,'') = '{mfilt_gl_account}' " if mfilt_gl_account else "" 
        where_account = f" and (case when ifnull(bb.account,'') =''  then concat(ifnull(cc_a.account,''),ifnull(dd_a.account,''))  else bb.account end) = '{mfilt_gl_account}' " if mfilt_gl_account else "" 
    elif mfilt_company and mfilt_mode == 'Employee' :     
        where_account = f" and (case when ifnull(bb.account,'') =''  then concat(ifnull(cc_a.account,''),ifnull(dd_a.account,''))  else bb.account end) = '{mfilt_gl_account}' " if mfilt_gl_account else "" 

    elif mfilt_company == '' and mfilt_mode == 'Customer' : 
        where_account = f" and (case when ifnull(aa.account,'') =''  then concat(ifnull(cc_a.account,''),ifnull(dd_a.account,''))  else aa.account end) like '%{mfilt_gl_account}%' " if mfilt_gl_account else "" 
    elif mfilt_company == '' and mfilt_mode == 'Supplier' :     
        where_account = f" and (case when ifnull(bb.account,'') =''  then concat(ifnull(cc_a.account,''),ifnull(dd_a.account,''))  else bb.account end) like '%{mfilt_gl_account}%' " if mfilt_gl_account else "" 
    elif mfilt_company == '' and mfilt_mode == 'Employee' :     
        where_account = f" and (case when ifnull(bb.account,'') =''  then concat(ifnull(cc_a.account,''),ifnull(dd_a.account,''))  else bb.account end) like '%{mfilt_gl_account}%' " if mfilt_gl_account else "" 
    else :
        where_account = "" 

    if mfilt_mode == 'GL Account' : 
        where_parent = f" and account.parent_account  like '%{mfilt_account}%' "
        where_root_type ='' if mfilt_Account_Type == '' else f" and account.root_type in ({mfilt_Account_Type}) "
        where_parent = where_parent + where_root_type
    #master_name = ''  #hns_mn(mfilt_account,'Account')

            
    ###--- END Change 04/11/2025 ==================================================================================



    #========================== START PERFORMANCE LOG 
    # log_report_header = report_name
    # mfilt_user = '' if filters.filt_user == None else filters.filt_user
    # msession_id = frappe.utils.nowtime()[0:5]
    # muser_name = frappe.session.user
    # #where_cond = user_cond+except_cond
    # mstart_time = frappe.utils.now()
    # log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mfilt_sort,\
    #                                       "session_milestone":"00-Start","remark":"period dates thru api","filter_condition":"",\
    #                                       "session_id":msession_id,"user_name":muser_name})
    # log_data.insert()
    # frappe.db.commit() 
    #========================== END  PERFORMANCE LOG        
    #===============================================================================================
    if mfilt_mode == 'GL Account' and minclude_provisional_transactions != 1 : 
        if mshow_voucher_type == 1 : 
            sql_flds = f"select ifnull(t.company,'') company,ifnull(account.root_type,'') root_type,ifnull(account.parent_account,'') parent_account, t.account,account.account_name,voucher_type {mcost_center},"
        else  : 
            sql_flds = f"select ifnull(t.company,'') company,ifnull(account.root_type,'') root_type,ifnull(account.parent_account,'') parent_account, t.account,account.account_name {mcost_center},"
    elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier'  or mfilt_mode == 'Employee') and  minclude_provisional_transactions != 1 : 
        if mshow_voucher_type == 1 and mfilt_mode == 'Customer' : 
            sql_flds = f"select t.company,party_type root_type,ifnull(customer.customer_group,'') party_group,party,voucher_type {mcost_center},"
        if mshow_voucher_type == 1 and mfilt_mode == 'Supplier' : 
            sql_flds = f"select t.company,party_type root_type,ifnull(supplier.supplier_group,'') party_group,party,voucher_type {mcost_center},"       
        elif mfilt_mode == 'Customer':
            sql_flds = f"select t.company,party_type root_type,ifnull(customer.customer_group,'') party_group,party,(case when ifnull(aa.account,'') =''  then concat(ifnull(cc_a.account,''),ifnull(dd_a.account,''))  else aa.account end) account {mcost_center}, "
        elif  mfilt_mode == 'Supplier'  :
            sql_flds = f"select t.company,party_type root_type,ifnull(supplier.supplier_group,'') party_group,party,(case when ifnull(bb.account,'') =''  then concat(ifnull(cc_a.account,''),ifnull(dd_a.account,''))  else bb.account end) account {mcost_center},"
        else  : 
            sql_flds = f"select t.company,party {mcost_center},"




    ### Start Modify on 01/04/2024 for OB/CB special effect
    whr_pl_ac = f" and posting_date< '{mfilt_fdat}' "
    whr7 = f" '{mfilt_fdat}' "
    whr8 = f" and posting_date <= '{mfilt_tdat}' "
    ###===============<<< START Finding Opening Date for given Period >>>================================
    f_dd=mfilt_fdat[8:10]
    f_mm=mfilt_fdat[5:7]
    f_yyyy=mfilt_fdat[0:4]
    if int(f_mm)>3 :
        s_dd='01'
        s_mm='04'
        s_yyyy=mfilt_fdat[0:4]
    else :
        s_dd='01'
        s_mm='04'
        s_yyyy=int(mfilt_fdat[0:4])-1
    yr_opn_dt= x=str(s_yyyy)+'-'+s_mm+'-'+s_dd  
    ###whr_opn_dt = f" posting_date>='{yr_opn_dt}' "

    ###if mfilt_fdat>mpervious_year_balance_effect_date :
    if frappe.utils.getdate(mfilt_fdat)>frappe.utils.getdate(mpervious_year_balance_effect_date) :
        whr_opn_dt = f" posting_date>='{mpervious_year_balance_effect_date}' "
    else :
        whr_opn_dt = f" posting_date>='{yr_opn_dt}' "


    ###===============<<< END Finding Opening Date for given Period >>>================================
    whr_ob_all =  f" and  (posting_date  < '{mfilt_fdat}' or report_type='Yes')"

    ###===============<<< START Finding Last accounting Year's Last Date for given Period >>>================================
    #flt_opn_dt=f" posting_date>=DATE_ADD('{yr_opn_dt}', INTERVAL -1 DAY) and posting_date<'{yr_opn_dt}' "
    flt_opn_dt=f" posting_date<'{mfilt_billtran_date}' "
    ###===============<<< END Finding Last accounting Year's Last Date for given Period >>>================================



    ###----------------------------------------------------------------------
    mgrp_by = ''
    mord_by = ''
    if mfilt_sort == 'Group Wise' and mfilt_mode == 'GL Account' :
        mgrp_by = f" group by {mg_cc} account.root_type,account.parent_account, account.account_name,t.account "
        mord_by = f" order by {mg_cc} account.root_type,account.parent_account, account.account_name,t.account "
    if mfilt_sort == 'Group Wise' and (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' ) :
        mgrp_by = f" group by {mg_cc} party_type ,ifnull(supplier.supplier_group,'') , party,\
                    (case when bb.account is null then concat(ifnull(cc_a.account,''),ifnull(cc_a.account,''))  else bb.account end) "
        mord_by = f" order by {mg_cc} party_group,party "

    if mfilt_sort == 'Alphabetical Wise' and mfilt_mode == 'GL Account' :
        mgrp_by = f" group by  {mg_cc} account.account_name,t.account "
        mord_by = f" order by {mg_cc} account.account_name,t.account "
    if mfilt_sort == 'Alphabetical Wise' and (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' ) :
        mgrp_by = f" group by {mg_cc} party_type ,ifnull(supplier.supplier_group,'') , party,\
                    (case when bb.account is null then concat(ifnull(cc_a.account,''),ifnull(cc_a.account,''))  else bb.account end) "
        mord_by = f" order by {mg_cc} party "
    ###----------------------------------------------------------------------

    mdecimal = frappe.db.get_value('System Settings', 'System Settings','float_precision') if frappe.db.get_value('System Settings', 'System Settings','float_precision') else 2
        


    fy_start_dt=hns.acyr_fdat(mfilt_fdat)
    if mfilt_billtran== 0 :
        if mfilt_mode != "GL Account" :
            """
            sql_amt = f" \
                        sum(case when t.posting_date < '{mfilt_fdat}' or t.is_opening='Ýes' then t.debit else 0 end ) as op_dr,\
                        sum(case when t.posting_date < '{mfilt_fdat}'  or t.is_opening='Ýes' then t.credit else 0 end ) as op_cr, \
                        sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening!='Ýes' then t.debit else 0 end ) as dr_tot, \
                        sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening!='Ýes'  then t.credit else 0 end ) as cr_tot, \
                        sum(case when t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ) as dr_bal, \
                        sum(case when t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ) as cr_bal "
            """
            sql_amt = f" \
                        round(sum(case when t.posting_date < '{mfilt_fdat}' or t.is_opening='Ýes' then t.debit else 0 end ),{mdecimal}) as op_dr,\
                        round(sum(case when t.posting_date < '{mfilt_fdat}'  or t.is_opening='Ýes' then t.credit else 0 end ),{mdecimal}) as op_cr, \
                        round(sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening!='Ýes' then t.debit else 0 end ),{mdecimal}) as dr_tot, \
                        round(sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening!='Ýes'  then t.credit else 0 end ),{mdecimal}) as cr_tot, \
                        round(sum(case when t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ),{mdecimal}) as dr_bal, \
                        round(sum(case when t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ),{mdecimal}) as cr_bal "
        
        
        
        if mfilt_mode == "GL Account" :  
            """
            sql_amt = f" \
                    sum(case when (t.posting_date < '{mfilt_fdat}' or t.is_opening='Ýes') and ifnull(account.report_type,'')='Balance Sheet' then t.debit \
                    when ifnull(account.report_type,'')!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.debit \
                    else 0 end ) as op_dr,\
                    sum(case when (t.posting_date < '{mfilt_fdat}' or t.is_opening='Ýes') and ifnull(account.report_type,'')='Balance Sheet' then t.credit \
                    when ifnull(account.report_type,'')!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.credit \
                    else 0 end  ) as op_cr, \
                    sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening != 'Ýes'  then t.debit else 0 end ) as dr_tot, \
                    sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening != 'Ýes'  then t.credit else 0 end ) as cr_tot, \
                    sum(case when t.posting_date <= '{mfilt_tdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.debit \
                    when ifnull(account.report_type,'') !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ) as dr_bal, \
                    sum(case when t.posting_date <= '{mfilt_tdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.credit \
                    when ifnull(account.report_type,'') !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ) as cr_bal "
            """
            sql_amt = f" \
                    round(sum(case when (t.posting_date < '{mfilt_fdat}' or t.is_opening='Ýes') and ifnull(account.report_type,'')='Balance Sheet' then t.debit \
                        when ifnull(account.report_type,'')!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.debit \
                        else 0 end ),{mdecimal}) as op_dr,\
                    round(sum(case when (t.posting_date < '{mfilt_fdat}' or t.is_opening='Ýes') and ifnull(account.report_type,'')='Balance Sheet' then t.credit \
                        when ifnull(account.report_type,'')!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.credit \
                        else 0 end  ),{mdecimal}) as op_cr, \
                    round(sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening != 'Ýes'  then t.debit else 0 end ),{mdecimal}) as dr_tot, \
                    round(sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening != 'Ýes'  then t.credit else 0 end ),{mdecimal}) as cr_tot, \
                    round(sum(case when t.posting_date <= '{mfilt_tdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.debit \
                        when ifnull(account.report_type,'') !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ),{mdecimal}) as dr_bal, \
                    round(sum(case when t.posting_date <= '{mfilt_tdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.credit \
                        when ifnull(account.report_type,'') !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ),{mdecimal}) as cr_bal "
        
    if mfilt_billtran== 1 :
        """
        sql_amt = f" \
                sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or \
                ("+whr_opn_dt+whr_pl_ac+")) then t.debit  else 0 end ) as op_dr,\
                sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or \
                ("+whr_opn_dt+whr_pl_ac+")) then t.credit else 0 end  ) as op_cr, \
                \
                sum(case when 1=1 "+where7 +where8 + " and t.is_opening!='Yes' then t.debit else 0 end ) as dr_tot, \
                sum(case when 1=1 "+where7 +where8 + " and t.is_opening!='Yes' then t.credit else 0 end ) as cr_tot, \
                \
                sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or ("+whr_opn_dt+whr8+")) then t.debit else 0 end ) as dr_bal, \
                sum(case when 1=1 and (("+flt_opn_dt+" and is_opening='Yes') or ("+whr_opn_dt+whr8+")) then t.credit else 0 end ) as cr_bal "
        """
        sql_amt = f" \
                round(sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or \
                ("+whr_opn_dt+whr_pl_ac+")) then t.debit  else 0 end ),{mdecimal}) as op_dr,\
                round(sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or \
                ("+whr_opn_dt+whr_pl_ac+")) then t.credit else 0 end  ),{mdecimal}) as op_cr, \
                \
                round(sum(case when 1=1 "+where7 +where8 + " and t.is_opening!='Yes' then t.debit else 0 end ),{mdecimal}) as dr_tot, \
                round(sum(case when 1=1 "+where7 +where8 + " and t.is_opening!='Yes' then t.credit else 0 end ),{mdecimal}) as cr_tot, \
                \
                round(sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or ("+whr_opn_dt+whr8+")) then t.debit else 0 end ),{mdecimal}) as dr_bal, \
                round(sum(case when 1=1 and (("+flt_opn_dt+" and is_opening='Yes') or ("+whr_opn_dt+whr8+")) then t.credit else 0 end ),{mdecimal}) as cr_bal "    

    ### END Modify on 01/04/2024 for OB/CB special effect



    if mhide_zero_closing == 1 :
        where_zero_filt = f" and ifnull(dr_bal,0)-ifnull(cr_bal,0) != 0 and ifnull(dr_bal,0)-ifnull(cr_bal,0) != 0.01 " 
    else :
        where_zero_filt = f""

    if mfilt_mode == 'GL Account'  and minclude_provisional_transactions != 1: 
        if mshow_voucher_type == 1 : 
            sql_post = f" \
                    from `tabGL Entry` as t \
                    left join tabAccount as account on t.account = account.name \
                    where 1=1 "+ where_company +f" and t.docstatus = 1 and is_cancelled = 0  {where_root_filter} {where_parent} {where_cost_center} \
                    {mgrp_by},t.voucher_type having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0 "+where_zero_filt+ f" \
                    {mord_by},t.voucher_type"
        else : 
            sql_post = f" \
                    from `tabGL Entry` as t \
                    left join tabAccount as account on t.account = account.name \
                    where 1=1  "+ where_company +f"  and t.docstatus = 1 and is_cancelled = 0  {where_root_filter} {where_parent} {where_cost_center} \
                    {mgrp_by} having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0  "+where_zero_filt+ f" {mord_by}"
    elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier') and  minclude_provisional_transactions != 1 : 
        if mshow_voucher_type == 1 : 
            sql_post = f" \
                    from `tabGL Entry` as t \
                    left join `tabCustomer` as customer on t.party = customer.name and party_type='Customer'\
                    left join `tabParty Account` aa on customer.name=aa.parent and t.company=aa.company and t.party_type=aa.parenttype \
                    left join `tabSupplier` as supplier on t.party = supplier.name and party_type='Supplier' \
                    left join `tabParty Account` bb on supplier.name=bb.parent and t.company=bb.company and t.party_type=bb.parenttype   \
                    left join `tabCustomer Group` cc on customer.customer_group=cc.name \
                    left join `tabParty Account` cc_a on cc.name=cc_a.parent  and t.company=cc_a.company and t.party_type=cc_a.parenttype  \
                    left join `tabSupplier Group` dd on supplier.supplier_group=dd.name \
                    left join `tabParty Account` dd_a on dd.name=dd_a.parent and t.company=dd_a.company and t.party_type=dd_a.parenttype   \
                    where 1=1  "+ where_company +f"  and t.docstatus = 1  and is_cancelled = 0 and party_type = '{mfilt_mode}' \
                    "+ where_account+ f" {where_group}  {where_cost_center} \
                    {mgrp_by},voucher_type having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0  "+where_zero_filt+ f"  \
                    {mord_by},voucher_type "
        else  : 
            if mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' :
                sql_post = f" \
                    from `tabGL Entry` as t \
                    left join `tabCustomer` as customer on t.party = customer.name and party_type='Customer'\
                    left join `tabParty Account` aa on customer.name=aa.parent and t.company=aa.company and t.party_type=aa.parenttype    \
                    left join `tabSupplier` as supplier on t.party = supplier.name and party_type='Supplier' \
                    left join `tabParty Account` bb on supplier.name=bb.parent  and t.company=bb.company and t.party_type=bb.parenttype   \
                    left join `tabCustomer Group` cc on customer.customer_group=cc.name \
                    left join `tabParty Account` cc_a on cc.name=cc_a.parent  and t.company=cc_a.company and t.party_type=cc_a.parenttype  \
                    left join `tabSupplier Group` dd on supplier.supplier_group=dd.name \
                    left join `tabParty Account` dd_a on dd.name=dd_a.parent  and t.company=dd_a.company and t.party_type=dd_a.parenttype  \
                    where 1=1  "+ where_company +f"  and t.docstatus = 1  and is_cancelled = 0 and party_type = '{mfilt_mode}' \
                    "+ where_account+ f" {where_group}  {where_cost_center}  \
                    {mgrp_by} having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0  "+where_zero_filt + f"   \
                    {mord_by}  "
    else    :
                sql_post = f" \
                    from `tabGL Entry` as t \
                    left join `tabCustomer` as customer on t.party = customer.name and party_type='Customer'\
                    left join `tabParty Account` aa on customer.name=aa.parent  and t.company=aa.company and t.party_type=aa.parenttype    \
                    left join `tabSupplier` as supplier on t.party = supplier.name and party_type='Supplier' \
                    left join `tabParty Account` bb on supplier.name=bb.parent  and t.company=bb.company and t.party_type=bb.parenttype    \
                    left join `tabCustomer Group` cc on customer.customer_group=cc.name \
                    left join `tabParty Account` cc_a on cc.name=cc_a.parent and t.company=cc_a.company and t.party_type=cc_a.parenttype  \
                    left join `tabSupplier Group` dd on supplier.supplier_group=dd.name \
                    left join `tabParty Account` dd_a on dd.name=dd_a.parent and t.company=dd_a.company and t.party_type=dd_a.parenttype   \
                    where 1=1  "+ where_company +f"  and t.docstatus = 1  and is_cancelled = 0 and party_type = '{mfilt_mode}' \
                    "+ where_account+ f" {where_group} {where_cost_center}  \
                    group by party having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0   "+where_zero_filt+ f" \
                    order by party  "
                                
                        
                        
                    
    #join tabCustomer as customer on t.party = customer.name \



    #-----


    if mfilt_mode == 'GL Account' and minclude_provisional_transactions != 1: 
        sql = sql_flds+sql_amt+sql_post
        
        # frappe.msgprint(msg=f"chk-000-691 = {sql}",title='debug' )
        report_data = frappe.db.sql(sql, as_dict=True);
        ###frappe.msgprint(msg=f"chk-111 = {report_data}",title='debug' )


    elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee') and minclude_provisional_transactions != 1 :
        sql = sql_flds+sql_amt+sql_post
        ###frappe.msgprint(msg=f"chk-000 = {sql}",title='debug' )
        report_data = frappe.db.sql(sql, as_dict=True);
        ###frappe.msgprint(msg=f"chk-111 = {report_data}",title='debug' )



    ledger_rep_name = 'General Ledger - HnsReport'
    ledger_url=f"{site_url}/app/query-report/{ledger_rep_name}"
    ###if mfilt_mode == 'GL Account' and minclude_provisional_transactions != 1: 
    if minclude_provisional_transactions != 1: 
        for row in report_data : 
            acc_details = '' 
            mparty_name = ''
            if mfilt_mode == 'GL Account' and minclude_provisional_transactions != 1 : 
                mparty = ''
                maccount  = '' if row.get('account') == None else row.get('account')
                mparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
                mparent_account = hns.hns_mn(mparent_account,'Account')
                row.update({'parent_account':mparent_account})

                if len(maccount) >0 :
                    filter_url =  f"{ledger_url}?filt_company={mfilt_company}&filt_mode={mfilt_mode}&filt_account={maccount}&filt_fdat={mfilt_fdat}&filt_tdat={mfilt_tdat}&show_anote=1"
                    
                    sql_det = f"select against,credit,debit,date_format(posting_date,'%d-%b-%y') as mdate \
                                    from`tabGL Entry` \
                                    where is_cancelled = 0 \
                                        and account = '{maccount}' \
                                        and posting_date >='{mfilt_fdat}'  \
                                        and posting_date<='{mfilt_tdat}'  \
                                    order by posting_date"


            
            elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee') and minclude_provisional_transactions != 1  : 
                mparty  = '' if row.get('party') == None else row.get('party')
                if len(mparty) >0 :
                    #----- 
                    mparty_name= hns.hns_mn(mparty,mfilt_mode)
                    ###filter_field = 'filt_cust' if mfilt_mode == 'Customer' else 'filt_supp'
                    filter_field = 'filt_cust' if mfilt_mode == 'Customer' else 'filt_supp'  if mfilt_mode == 'Supplier' else 'filt_emp' 
                    
                    
                    
                    filter_url =  f"{ledger_url}?filt_company={mfilt_company}&filt_mode={mfilt_mode}&{filter_field}={mparty}&filt_fdat={mfilt_fdat}&filt_tdat={mfilt_tdat}&show_anote=1"

                    
                    #----- 
                    sql_det = f"select against,credit,debit,date_format(posting_date,'%d-%b-%y') as mdate \
                                    from`tabGL Entry` \
                                    where is_cancelled = 0 \
                                        and party = '{mparty}' \
                                        and posting_date >='{mfilt_fdat}'  \
                                        and posting_date<='{mfilt_tdat}' \
                                    order by mdate"
            if mshow_anote == 1 :
                det_data = frappe.db.sql(sql_det, as_dict=True);

                
                retval = '' 
                for row_det in det_data : 
                    posting_date = '' if row_det.get('mdate') == None else row_det.get('mdate')
                    against = '' if row_det.get('against') == None else row_det.get('against')[0:20]
                    credit = 0 if row_det.get('credit') == None else row_det.get('credit')
                    debit = 0 if row_det.get('debit') == None else row_det.get('debit')
                    camt = hns.hns_cstr(debit,0,'comma')+'(Dr)' if debit >0 else hns.hns_cstr(credit,0,'comma')+'(Cr)'
                    retval = retval+f"{camt}=>{against} {posting_date} <br>"
                
                    
                acc_details = acc_details+retval

            #-------------- 
            op_dr_bal = row.get('op_dr') - row.get('op_cr')  if row.get('op_dr')>row.get('op_cr') else 0 
            op_cr_bal = row.get('op_cr') - row.get('op_dr')  if row.get('op_cr')>row.get('op_dr') else 0
            op_bal = op_dr_bal if op_dr_bal>0 else (-1)*op_cr_bal
            op_drcr = 'Dr' if op_dr_bal>0 else 'Cr'
            
            
            
            #--- 
            cl_dr_bal = row.get('dr_bal') - row.get('cr_bal')  if row.get('dr_bal')>row.get('cr_bal') else 0 
            cl_cr_bal = row.get('cr_bal') - row.get('dr_bal')  if row.get('cr_bal')>row.get('dr_bal') else 0
            cl_bal = cl_dr_bal if cl_dr_bal>0 else (-1)*cl_cr_bal
            cl_drcr = 'Dr' if cl_dr_bal>0 else 'Cr'

            op_bal = abs(op_bal)
            cl_bal = abs(cl_bal)

            
            ###ref_link = f'<h5><a href= "{filter_url}"   target= "_blank"  ><u>Ledger</u></a></h5> '
            mstd='Standard'
            msyn='Yes'
            maccount=row.get('account')
            if mfilt_mode == "GL Account"   :
                mled_url=f" {ledger_url}?filt_company={mfilt_company}&filt_doctype=Account&filt_value={maccount}&filt_fdat={mfilt_fdat}&filt_tdat={mfilt_tdat}&filt_repo_type={mstd}&ledger_summary=No"
            else    :
                mled_url=f" {ledger_url}?filt_company={mfilt_company}&filt_doctype={mfilt_mode}&filt_value={mparty}&filt_fdat={mfilt_fdat}&filt_tdat={mfilt_tdat}&filt_repo_type={mstd}&ledger_summary=No"
            
            mled_url = mled_url.replace('http://127.0.0.1 ','')
            ref_link = f'<h5><a href= "{mled_url}"   target= "_blank"  ><u>Ledger</u></a></h5> ' 
            
            ###frappe.msgprint(msg=f"ln-942/605 = {mled_url.replace('http://127.0.0.1 ','')}",title='debug' )
            
            row.update({'party':mparty_name,'op_dr_bal':op_dr_bal,'op_cr_bal':op_cr_bal,'op_bal':op_bal,'op_drcr':op_drcr,\
                        'cl_dr_bal':cl_dr_bal,'cl_cr_bal':cl_cr_bal,'cl_bal':cl_bal,'cl_drcr':cl_drcr,\
                        'acc_details':acc_details,'ref_link':ref_link})






    #---

    #--- 

    #==========================================Start Provisional Entry=======================================================

    if mfilt_mode == 'GL Account' and minclude_provisional_transactions == 1 : 
        if mshow_voucher_type == 1 : 
            sql_flds = f"select account.root_type,account.parent_account, t.account,account.account_name,voucher_type,"
        else  : 
            sql_flds = f"select account.root_type,account.parent_account, t.account,account.account_name,"
    elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee') and minclude_provisional_transactions == 1: 
        if mshow_voucher_type == 1 : 
            sql_flds = f"select party,voucher_type,"
        else  : 
            sql_flds = f"select party,"

    fy_start_dt=hns.acyr_fdat(mfilt_fdat)
    if mfilt_billtran== 0 :
        if mfilt_mode != "GL Account" :
            """
            sql_amt = f" \
                        sum(case when t.posting_date < '{mfilt_fdat}' or t.is_opening='Ýes' then t.debit else 0 end ) as op_dr,\
                        sum(case when t.posting_date < '{mfilt_fdat}'  or t.is_opening='Ýes' then t.credit else 0 end ) as op_cr, \
                        sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening!='Ýes' then t.debit else 0 end ) as dr_tot, \
                        sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening!='Ýes'  then t.credit else 0 end ) as cr_tot, \
                        sum(case when t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ) as dr_bal, \
                        sum(case when t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ) as cr_bal "
            """
            sql_amt = f" \
                        round(sum(case when t.posting_date < '{mfilt_fdat}' or t.is_opening='Ýes' then t.debit else 0 end ),{mdecimal}) as op_dr,\
                        round(sum(case when t.posting_date < '{mfilt_fdat}'  or t.is_opening='Ýes' then t.credit else 0 end ),{mdecimal}) as op_cr, \
                        round(sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening!='Ýes' then t.debit else 0 end ),{mdecimal}) as dr_tot, \
                        round(sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening!='Ýes'  then t.credit else 0 end ),{mdecimal}) as cr_tot, \
                        round(sum(case when t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ),{mdecimal}) as dr_bal, \
                        round(sum(case when t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ),{mdecimal}) as cr_bal "
                            
        if mfilt_mode == "GL Account" :    
            """
            sql_amt = f" \
                    sum(case when t.posting_date < '{mfilt_fdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.debit \
                    when ifnull(account.report_type,'')!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.debit \
                    else 0 end ) as op_dr,\
                    sum(case when t.posting_date < '{mfilt_fdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.credit \
                    when ifnull(account.report_type,'')!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.credit \
                    else 0 end  ) as op_cr, \
                    sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ) as dr_tot, \
                    sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ) as cr_tot, \
                    sum(case when t.posting_date <= '{mfilt_tdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.debit \
                    when ifnull(account.report_type,'') !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ) as dr_bal, \
                    sum(case when t.posting_date <= '{mfilt_tdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.credit \
                    when ifnull(account.report_type,'') !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ) as cr_bal "
            """
            sql_amt = f" \
                    round(sum(case when t.posting_date < '{mfilt_fdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.debit \
                        when ifnull(account.report_type,'')!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.debit \
                        else 0 end ),{mdecimal}) as op_dr,\
                    round(sum(case when t.posting_date < '{mfilt_fdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.credit \
                        when ifnull(account.report_type,'')!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.credit \
                        else 0 end  ),{mdecimal}) as op_cr, \
                    round(sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ),{mdecimal}) as dr_tot, \
                    round(sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ),{mdecimal}) as cr_tot, \
                    round(sum(case when t.posting_date <= '{mfilt_tdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.debit \
                        when ifnull(account.report_type,'') !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ),{mdecimal}) as dr_bal, \
                    round(sum(case when t.posting_date <= '{mfilt_tdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.credit \
                        when ifnull(account.report_type,'') !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ),{mdecimal}) as cr_bal "
            

    

    if mfilt_billtran== 1 :
        """
        sql_amt = f" \
                sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or ("+whr_opn_dt+whr_pl_ac+")) then t.debit  else 0 end ) as op_dr,\
                sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or ("+whr_opn_dt+whr_pl_ac+")) then t.credit else 0 end  ) as op_cr, \
                sum(case when 1=1 "+where7 +where8 + " and t.is_opening!='Yes' then t.debit else 0 end ) as dr_tot, \
                sum(case when 1=1 "+where7 +where8 + " and t.is_opening!='Yes' then t.credit else 0 end ) as cr_tot, \
                sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or ("+whr_opn_dt+whr8+")) then t.debit else 0 end ) as dr_bal, \
                sum(case when 1=1 and (("+flt_opn_dt+" and is_opening='Yes') or ("+whr_opn_dt+whr8+")) then t.credit else 0 end ) as cr_bal "
        """
        sql_amt = f" \
                round(sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or ("+whr_opn_dt+whr_pl_ac+")) then t.debit  else 0 end ),{mdecimal}) as op_dr,\
                round(sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or ("+whr_opn_dt+whr_pl_ac+")) then t.credit else 0 end  ),{mdecimal}) as op_cr, \
                round(sum(case when 1=1 "+where7 +where8 + " and t.is_opening!='Yes' then t.debit else 0 end ),{mdecimal}) as dr_tot, \
                round(sum(case when 1=1 "+where7 +where8 + " and t.is_opening!='Yes' then t.credit else 0 end ),{mdecimal}) as cr_tot, \
                round(sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or ("+whr_opn_dt+whr8+")) then t.debit else 0 end ),{mdecimal}) as dr_bal, \
                round(sum(case when 1=1 and (("+flt_opn_dt+" and is_opening='Yes') or ("+whr_opn_dt+whr8+")) then t.credit else 0 end ),{mdecimal}) as cr_bal "
        
    ### END Modify on 01/04/2024 for OB/CB special effect

    if mhide_zero_closing == 1 :
        where_zero_filt = f" and ifnull(dr_bal,0)-ifnull(cr_bal,0) != 0 and ifnull(dr_bal,0)-ifnull(cr_bal,0) != 0.01 " 
    else :
        where_zero_filt = f""

    if mfilt_mode == 'GL Account' and minclude_provisional_transactions == 1: 
        if mshow_voucher_type == 1 : 
            sql_post = f" \
                    from `tabGL Entry` as t \
                    left join tabAccount as account on t.account = account.name \
                    where 1=1  "+ where_company +f"  and t.docstatus = 1 and is_cancelled = 0  {where_root_filter} {where_parent}\
                    {mgrp_by},t.voucher_type having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0 "+where_zero_filt
                    #group by account.root_type,account.parent_account, account.account_name,t.account,t.voucher_type "
        else : 
            sql_post = f" \
                    from `tabGL Entry` as t \
                    left join tabAccount as account on t.account = account.name \
                    where  1=1  "+ where_company +f"  and t.docstatus = 1 and is_cancelled = 0  {where_root_filter} {where_parent}\
                    \
                    {mgrp_by} having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0  "+where_zero_filt
                    #group by account.root_type,account.parent_account, account.account_name,t.account "
    elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee') and minclude_provisional_transactions == 1: 
        if mshow_voucher_type == 1 : 
            sql_post = f" from `tabGL Entry` as t \
                    left join `tabCustomer` as customer on t.party = customer.name and party_type='Customer'\
                    left join `tabParty Account` aa on customer.name=aa.parent and t.company=aa.company and t.party_type=aa.parenttype   \
                    left join `tabSupplier` as supplier on t.party = supplier.name and party_type='Supplier' \
                    left join `tabParty Account` bb on supplier.name=bb.parent and t.company=bb.company and t.party_type=bb.parenttype    \
                    left join `tabCustomer Group` cc on customer.customer_group=cc.name \
                    left join `tabParty Account` cc_a on cc.name=cc_a.parent  and t.company=cc_a.company and t.party_type=cc_a.parenttype  \
                    left join `tabSupplier Group` dd on supplier.supplier_group=dd.name \
                    left join `tabParty Account` dd_a on dd.name=dd_a.parent and t.company=dd_a.company and t.party_type=dd_a.parenttype   \
                    where  1=1  "+ where_company +f"  and t.docstatus = 1  and is_cancelled = 0 and party_type = '{mfilt_mode}' \
                    "+ where_account+ f" {where_group} \
                    {mgrp_by},voucher_type having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0  "+where_zero_filt
        else  : 
            if mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee' :
                sql_post = f" \
                    from `tabGL Entry` as t \
                    left join `tabCustomer` as customer on t.party = customer.name and party_type='Customer'\
                    left join `tabParty Account` aa on customer.name=aa.parent and t.company=aa.company and t.party_type=aa.parenttype    \
                    left join `tabSupplier` as supplier on t.party = supplier.name and party_type='Supplier' \
                    left join `tabParty Account` bb on supplier.name=bb.parent  and t.company=bb.company and t.party_type=bb.parenttype   \
                    left join `tabCustomer Group` cc on customer.customer_group=cc.name \
                    left join `tabParty Account` cc_a on cc.name=cc_a.parent  and t.company=cc_a.company and t.party_type=cc_a.parenttype  \
                    left join `tabSupplier Group` dd on supplier.supplier_group=dd.name \
                    left join `tabParty Account` dd_a on dd.name=dd_a.parent  and t.company=dd_a.company and t.party_type=dd_a.parenttype  \
                    where  1=1  "+ where_company +f"  and t.docstatus = 1  and is_cancelled = 0 and party_type = '{mfilt_mode}' \
                    "+ where_account+ f" {where_group}  \
                    {mgrp_by} having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0  "+where_zero_filt
    else    :
                sql_post = f" \
                    from `tabGL Entry` as t \
                    left join `tabCustomer` as customer on t.party = customer.name and party_type='Customer'\
                    left join `tabParty Account` aa on customer.name=aa.parent  and t.company=aa.company and t.party_type=aa.parenttype    \
                    left join `tabSupplier` as supplier on t.party = supplier.name and party_type='Supplier' \
                    left join `tabParty Account` bb on supplier.name=bb.parent  and t.company=bb.company and t.party_type=bb.parenttype    \
                    left join `tabCustomer Group` cc on customer.customer_group=cc.name \
                    left join `tabParty Account` cc_a on cc.name=cc_a.parent  and t.company=cc_a.company and t.party_type=cc_a.parenttype  \
                    left join `tabSupplier Group` dd on supplier.supplier_group=dd.name \
                    left join `tabParty Account` dd_a on dd.name=dd_a.parent and t.company=dd_a.company and t.party_type=dd_a.parenttype   \
                    where  1=1  "+ where_company +f"  and t.docstatus = 1  and is_cancelled = 0 and party_type = '{mfilt_mode}' \
                    "+ where_account+ f" {where_group}  \
                    group by party having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0   "+where_zero_filt
    #join tabCustomer as customer on t.party = customer.name \

    ###---------------------------------------------------------------------------------------------------------------------
    if mfilt_mode == 'GL Account' and minclude_provisional_transactions == 1 : 
        if mshow_voucher_type == 1 : 
            sql_flds1 = f"select account.root_type,account.parent_account, t.account,account.account_name,voucher_type,"
        else  : 
            sql_flds1 = f"select account.root_type,account.parent_account, t.account,account.account_name,"

    elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee') and minclude_provisional_transactions == 1: 
        if mshow_voucher_type == 1 : 
            sql_flds1 = f"select party,voucher_type,"
        else  : 
            sql_flds1 = f"select party,"

    fy_start_dt=hns.acyr_fdat(mfilt_fdat)
    """
    sql_amt1 = f" \
                sum(case when t.posting_date < '{mfilt_fdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.debit \
                when ifnull(account.report_type,'')!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.debit \
                else 0 end ) as op_dr,\
                sum(case when t.posting_date < '{mfilt_fdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.credit \
                when ifnull(account.report_type,'')!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.credit \
                else 0 end  ) as op_cr, \
                sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ) as dr_tot, \
                sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ) as cr_tot, \
                sum(case when t.posting_date <= '{mfilt_tdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.debit \
                when ifnull(account.report_type,'') !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ) as dr_bal, \
                sum(case when t.posting_date <= '{mfilt_tdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.credit \
                when ifnull(account.report_type,'') !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ) as cr_bal "
    """
    sql_amt1 = f" \
                round(sum(case when t.posting_date < '{mfilt_fdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.debit \
                    when ifnull(account.report_type,'')!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.debit \
                    else 0 end ),{mdecimal}) as op_dr,\
                round(sum(case when t.posting_date < '{mfilt_fdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.credit \
                    when ifnull(account.report_type,'')!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.credit \
                    else 0 end  ),{mdecimal}) as op_cr, \
                round(sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ),{mdecimal}) as dr_tot, \
                round(sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ),{mdecimal}) as cr_tot, \
                round(sum(case when t.posting_date <= '{mfilt_tdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.debit \
                    when ifnull(account.report_type,'') !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ),{mdecimal}) as dr_bal, \
                round(sum(case when t.posting_date <= '{mfilt_tdat}' and ifnull(account.report_type,'')='Balance Sheet' then t.credit \
                    when ifnull(account.report_type,'') !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ),{mdecimal}) as cr_bal "


    if mfilt_mode == 'GL Account' and minclude_provisional_transactions == 1  : 
        if mshow_voucher_type == 1 : 
            sql_post1 = f" \
                    from `tabHns Provisional GL Entry` as t \
                    left join tabAccount as account on t.account = account.name \
                    where 1=1 and  t.company = '{mfilt_company}'  {where_root_filter} {where_parent}\
                    {mgrp_by},t.voucher_type having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0 "+where_zero_filt
                    #+ f" {mord_by},t.voucher_type "
                    #group by account.root_type,account.parent_account, account.account_name,t.account,t.voucher_type \
                    #order by root_type,parent_account, account_name,account,voucher_type"
        else : 
            sql_post1 = f" \
                    from `tabHns Provisional GL Entry` as t \
                    left join tabAccount as account on t.account = account.name \
                    where  1=1  "+ where_company +f"   {where_root_filter} {where_parent}\
                    {mgrp_by} having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0  "+where_zero_filt
                    #+ f" {mord_by} "
                    #group by account.root_type,account.parent_account, account.account_name,t.account \
                    #order by root_type,parent_account, account_name,account"
    elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee') and minclude_provisional_transactions == 1: 
        if mshow_voucher_type == 1 : 
            sql_post1 = f" \
                    from `tabHns Provisional GL Entry` as t \
                    left join `tabCustomer` as customer on t.party = customer.name and party_type='Customer'\
                    left join `tabParty Account` aa on customer.name=aa.parent and t.company=aa.company and t.party_type=aa.parenttype   \
                    left join `tabSupplier` as supplier on t.party = supplier.name and party_type='Supplier' \
                    left join `tabParty Account` bb on supplier.name=bb.parent and t.company=bb.company and t.party_type=bb.parenttype    \
                    left join `tabCustomer Group` cc on customer.customer_group=cc.name \
                    left join `tabParty Account` cc_a on cc.name=cc_a.parent  and t.company=cc_a.company and t.party_type=cc_a.parenttype  \
                    left join `tabSupplier Group` dd on supplier.supplier_group=dd.name \
                    left join `tabParty Account` dd_a on dd.name=dd_a.parent and t.company=dd_a.company and t.party_type=dd_a.parenttype   \
                    left join tabAccount as account on t.account=account.name \
                    where  1=1  "+ where_company +f"  and t.docstatus = 1  and is_cancelled = 0 and party_type = '{mfilt_mode}' \
                    "+ where_account+ f" {where_group} \
                    {mgrp_by},voucher_type having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0  "+where_zero_filt
                    #+ f"       {mord_by},voucher_type "
        else  : 
            if mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee' :
                sql_post1 = f" \
                    from `tabHns Provisional GL Entry` as t \
                    left join `tabCustomer` as customer on t.party = customer.name and party_type='Customer'\
                    left join `tabParty Account` aa on customer.name=aa.parent and t.company=aa.company and t.party_type=aa.parenttype    \
                    left join `tabSupplier` as supplier on t.party = supplier.name and party_type='Supplier' \
                    left join `tabParty Account` bb on supplier.name=bb.parent  and t.company=bb.company and t.party_type=bb.parenttype   \
                    left join `tabCustomer Group` cc on customer.customer_group=cc.name \
                    left join `tabParty Account` cc_a on cc.name=cc_a.parent  and t.company=cc_a.company and t.party_type=cc_a.parenttype  \
                    left join `tabSupplier Group` dd on supplier.supplier_group=dd.name \
                    left join `tabParty Account` dd_a on dd.name=dd_a.parent and t.company=dd_a.company and t.party_type=dd_a.parenttype  \
                    left join tabAccount as account on t.account=account.name \
                    where  1=1  "+ where_company +f"  and t.docstatus = 1  and is_cancelled = 0 and party_type = '{mfilt_mode}' \
                    "+ where_account+ f" {where_group}  \
                    {mgrp_by} having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0  "+where_zero_filt 
                    #+ f"   {mord_by}  "
    else    :
                sql_post1 = f" \
                    from `tabHns Provisional GL Entry` as t \
                    left join `tabCustomer` as customer on t.party = customer.name and party_type='Customer'\
                    left join `tabParty Account` aa on customer.name=aa.parent  and t.company=aa.company and t.party_type=aa.parenttype    \
                    left join `tabSupplier` as supplier on t.party = supplier.name and party_type='Supplier' \
                    left join `tabParty Account` bb on supplier.name=bb.parent  and t.company=bb.company and t.party_type=bb.parenttype    \
                    left join `tabCustomer Group` cc on customer.customer_group=cc.name \
                    left join `tabParty Account` cc_a on cc.name=cc_a.parent  and t.company=cc_a.company and t.party_type=cc_a.parenttype  \
                    left join `tabSupplier Group` dd on supplier.supplier_group=dd.name \
                    left join `tabParty Account` dd_a on dd.name=dd_a.parent and t.company=dd_a.company and t.party_type=dd_a.parenttype   \
                    left join tabAccount as account on t.account=account.name \
                    where 1=1  "+ where_company +f"  and t.docstatus = 1  and is_cancelled = 0 and party_type = '{mfilt_mode}' \
                    "+ where_account+ f" {where_group}  \
                    group by party having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0   "+where_zero_filt
                    #+ f"   order by party  "
    #----- 
    if mfilt_mode == 'GL Account' and minclude_provisional_transactions == 1 :
        sql = " select root_type,parent_account, account,account_name, sum(op_dr) op_dr, sum(op_cr) op_cr, sum(dr_tot) dr_tot, sum(cr_tot) cr_tot, sum(dr_bal) dr_bal, sum(cr_bal) cr_bal from ( "+sql_flds+sql_amt+sql_post + " union all "+sql_flds1+sql_amt1+sql_post1 + " ) xyz group by root_type,parent_account, account,account_name order by root_type,parent_account, account,account_name"

    elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee') and minclude_provisional_transactions == 1 :
        sql = " select party, sum(op_dr) op_dr, sum(op_cr) op_cr, sum(dr_tot) dr_tot, sum(cr_tot) cr_tot, sum(dr_bal) dr_bal, sum(cr_bal) cr_bal from ( "+sql_flds+sql_amt+sql_post + " union all "+sql_flds1+sql_amt1+sql_post1 + " ) xyz group by party order by party"

    
    #-----
    ###---------------------------------------------------------------------------------------------------------------------
    if minclude_provisional_transactions == 1 :
        
        report_data = frappe.db.sql(sql, as_dict=True);
        

        
        ledger_rep_name = 'General Ledger - HnsReport'
        #ledger_rep_name = 'Script General Ledger - HnsReport'
        
        ledger_url=f"{site_url}/app/query-report/{ledger_rep_name}"


        for row in report_data : 
            acc_details = '' 
            mparty_name = ''
            if mfilt_mode == 'GL Account' and minclude_provisional_transactions == 1 : 
                mparty = ''
                maccount  = '' if row.get('account') == None else row.get('account')
                mparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
                mparent_account = hns.hns_mn(mparent_account,'Account')
                
                if len(maccount) >0 :
                    filter_url =  f"{ledger_url}?filt_company={mfilt_company}&filt_mode={mfilt_mode}&filt_account={maccount}&filt_fdat={mfilt_fdat}&filt_tdat={mfilt_tdat}&show_anote=1"
                    
                    sql_det = f"select against,credit,debit,date_format(posting_date,'%d-%b-%y') as mdate \
                                    from`tabGL Entry` \
                                    where is_cancelled = 0 \
                                        and account = '{maccount}' \
                                        and posting_date >='{mfilt_fdat}'  \
                                        and posting_date<='{mfilt_tdat}'  \
                                        union all \
                                    select against,credit,debit,date_format(posting_date,'%d-%b-%y') as mdate \
                                    from `tabHns Provisional GL Entry` \
                                    where is_cancelled = 0 \
                                        and account = '{maccount}' \
                                        and posting_date >='{mfilt_fdat}'  \
                                        and posting_date<='{mfilt_tdat}'  \
                                    order by mdate "


            elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee') and minclude_provisional_transactions == 1: 
                mparty  = '' if row.get('party') == None else row.get('party')
                if len(mparty) >0 :
                    #----- 
                    mparty_name= hns.hns_mn(mparty,mfilt_mode)
                    
                    #filter_field = 'filt_cust' if mfilt_mode == 'Customer' else 'filt_supp'
                    filter_field = 'filt_cust' if mfilt_mode == 'Customer' else 'filt_supp'  if mfilt_mode == 'Supplier' else 'filt_emp' 
                    
                    

                    filter_url =  f"{ledger_url}?filt_company={mfilt_company}&filt_mode={mfilt_mode}&{filter_field}={mparty}&filt_fdat={mfilt_fdat}&filt_tdat={mfilt_tdat}&show_anote=1"
                    #----- 
                    sql_det = f"select against,credit,debit,date_format(posting_date,'%d-%b-%y') as mdate \
                                    from`tabGL Entry` \
                                    where is_cancelled = 0 \
                                        and party = '{mparty}' \
                                        and posting_date >='{mfilt_fdat}'  \
                                        and posting_date<='{mfilt_tdat}'  \
                                        union all \
                                select against,credit,debit,date_format(posting_date,'%d-%b-%y') as mdate \
                                    from `tabHns Provisional GL Entry` \
                                    where is_cancelled = 0 \
                                        and party = '{mparty}' \
                                        and posting_date >='{mfilt_fdat}'  \
                                        and posting_date<='{mfilt_tdat}'  \
                                    order by mdate "

            if mshow_anote == 1 :
                det_data = frappe.db.sql(sql_det, as_dict=True);
                ###frappe.msgprint(msg=f"ln-000-982 = {sql_det}",title='debug' )
                ###frappe.msgprint(msg=f"data-6 / 543 = {det_data}",title='debug' )
                
                retval = '' 
                for row_det in det_data : 
                    posting_date = '' if row_det.get('mdate') == None else row_det.get('mdate')
                    against = '' if row_det.get('against') == None else row_det.get('against')[0:20]
                    credit = 0 if row_det.get('credit') == None else row_det.get('credit')
                    debit = 0 if row_det.get('debit') == None else row_det.get('debit')
                    camt = hns.hns_cstr(debit,0,'comma')+'(Dr)' if debit >0 else hns.hns_cstr(credit,0,'comma')+'(Cr)'
                    retval = retval+f"{camt}=>{against} {posting_date} <br>"

                acc_details = acc_details+retval
            #-------------- 
            op_dr_bal = row.get('op_dr') - row.get('op_cr')  if row.get('op_dr')>row.get('op_cr') else 0 
            op_cr_bal = row.get('op_cr') - row.get('op_dr')  if row.get('op_cr')>row.get('op_dr') else 0
            op_bal = op_dr_bal if op_dr_bal>0 else (-1)*op_cr_bal
            op_drcr = 'Dr' if op_dr_bal>0 else 'Cr'
            #--- 
            cl_dr_bal = row.get('dr_bal') - row.get('cr_bal')  if row.get('dr_bal')>row.get('cr_bal') else 0 
            cl_cr_bal = row.get('cr_bal') - row.get('dr_bal')  if row.get('cr_bal')>row.get('dr_bal') else 0
            cl_bal = cl_dr_bal if cl_dr_bal>0 else (-1)*cl_cr_bal
            cl_drcr = 'Dr' if cl_dr_bal>0 else 'Cr'
            ###ref_link = f'<h5><a href= "{filter_url}"   target= "_blank"  ><u>Ledger</u></a></h5> ' 
            
            mstd='Standard'
            msyn='Yes'
            mled_url=f" {ledger_url}?filt_company={mfilt_company}&filt_doctype={mfilt_mode}&account={mparty}&filt_fdat={mfilt_fdat}&filt_tdat={mfilt_tdat}&filt_repo_type={mstd}&ledger_summary=No"
            ###ref_link = f'<h5><a href= "{filter_url}"   target= "_blank"  ><u>Ledger</u></a></h5> ' +mled_url
            
            

            
            ref_link = f'<h5><a href= "{mled_url}"   target= "_blank"  ><u>Ledger</u></a></h5> ' 

            op_bal = abs(op_bal)
            cl_bal = abs(cl_bal)
            row.update({'party':mparty_name,'op_dr_bal':op_dr_bal,'op_cr_bal':op_cr_bal,'op_bal':op_bal,'op_drcr':op_drcr,\
                        'cl_dr_bal':cl_dr_bal,'cl_cr_bal':cl_cr_bal,'cl_bal':cl_bal,'cl_drcr':cl_drcr,\
                        'acc_details':acc_details,'ref_link':ref_link})
            

    #============================================Close Provisional Entry=====================================================






    ### START Add OPN and CLS with +/- 24/09/2024=================================================
    for row in report_data :
        row.update({'opn':float(row.get('op_dr'))-float(row.get('op_cr'))})
        row.update({'cls':float(row.get('dr_bal'))-float(row.get('cr_bal'))})

    ### START Add OPN and CLS with +/- 24/09/2024=================================================






    ### START NEW Developement for Merged Reports 04/11/2025 ========================================================

    if mfilt_company == '' :
        for row in report_data :
            if row.get('root_type') == 'GL Account' :
                
                mparent_account = [mpacc.strip() for mpacc in row.get('parent_account').split('-')]
                mparent_account = mparent_account[0]
                row.update({'parent_account':mparent_account})
                maccount_a = [macc.strip() for macc in row.get('account').split('-')]
                maccount = maccount_a[0]
                row.update({'account':maccount})
                
            else    :
                
                maccount_a = [macc.strip() for macc in row.get('account').split('-')]
                maccount = maccount_a[0]
                row.update({'account':maccount})
                
    ### END NEW Developement for Merged Reports  04/11/2025 ==========================================================





    #---14/04/2024
    ar = []
    if mfilt_mode != 'GL Account' and mfilt_sort == 'Alphabetical Wise' :
        ar.append("party")  # Here are 2 columns sorting we can use more columns use negative sine for descinding sort e.g. :ar.append("-group_name")
        report_data = hns.hns_sort_data(report_data,ar)
    #---
    #-------------- 
    if mfilt_company and mfilt_mode == 'GL Account' : 
        grp_subgrp_option = '~show_report_summary'  if mshow_grp_subgrp_summary == 1 else ''
        merged_separate = 'merged' if mshow_separate_grp_subgrp != 1 else 'separate'
        merged_separate = merged_separate+grp_subgrp_option
        if mfilt_sort == 'Group Wise'    :
        ###parameters = f"{merged_separate},root_type,parent_account,account_name,op_bal,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal,opn,cls"
            parameters = f"{merged_separate},root_type,parent_account,account_name,opn,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal,opn,cls"
        else :
            mshow_grp_subgrp_summary = 0
            grp_subgrp_option = '~show_report_summary'  if mshow_grp_subgrp_summary == 1 else ''
            merged_separate = 'merged' if mshow_separate_grp_subgrp == 0 else 'separate'
            merged_separate = merged_separate+grp_subgrp_option
            ###parameters = f"{merged_separate}~no_sub_totals,,,account_name,op_bal,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal"
            parameters = f"{merged_separate}~no_sub_totals,,,account_name,opn,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal,cls"
        
        #--- START 01/09/2026
        # report_data_a = []
        #if mfilt_mode == 'GL Account' and mfilt_prevyr_pnl_closed == 0   :
        if mfilt_mode == 'GL Account'  :
            # previous_year_pnl = prev_yr_prof_loss(mfilt_fdat,mfilt_company)              
            
            mop_dr =0
            mop_cr =0
            mcl_dr_bal =0
            mcl_cr_bal =0
            mdr_bal =0
            mcr_bal =0
            
            mop_dr_bal =0
            mop_cr_bal =0
            mopn =0
            mcls =0
            
            # if previous_year_pnl > 0 :                
            #     mroot_type = 'Liability'                
            #     mparent_account = 'Previous Year C/F'
            #     maccount =  'Provisional Loss'
            #     maccount_name = 'Provisional Loss'
            #     mop_bal = abs(previous_year_pnl)
            #     mop_drcr = 'Dr'
            #     mop_dr = abs(previous_year_pnl)
            #     mcl_bal = abs(previous_year_pnl)
            #     mcl_drcr = 'Dr'
            #     mcl_dr_bal = abs(previous_year_pnl)
            #     mdr_bal = abs(previous_year_pnl)
            #     mopn = previous_year_pnl
            #     mcls = previous_year_pnl
            #     mop_dr_bal = abs(previous_year_pnl)
            # else :
            #     mroot_type = 'Asset'
            #     mparent_account = 'Previous Year C/F'
            #     maccount =  'Provisional Profit'
            #     maccount_name = 'Provisional Profit'
            #     mop_bal = abs(previous_year_pnl)
            #     mop_drcr = 'Cr'  
            #     mop_cr = abs(previous_year_pnl)
            #     mcl_bal = abs(previous_year_pnl)
            #     mcl_drcr = 'Cr' 
            #     mcl_cr_bal = abs(previous_year_pnl)  
            #     mcr_bal = abs(previous_year_pnl)        
            #     mopn = previous_year_pnl
            #     mcls = previous_year_pnl 
            #     mop_cr_bal = abs(previous_year_pnl) 
            
            # report_data_a.append({'company':mfilt_company,'root_type':mroot_type,'parent_account':mparent_account,\
            #             'account':maccount,'account_name':maccount_name,'op_bal':mop_bal,'op_drcr':mop_drcr,'cl_bal':mcl_bal,\
            #                 'cl_drcr':mcl_drcr,'op_dr':mop_dr,'op_cr':mop_cr,'cl_cr_bal':mcl_cr_bal,'cl_dr_bal':mcl_dr_bal,\
            #                   'dr_bal':mdr_bal,'cr_bal':mcr_bal,'opn':mopn,'cls':mcls,'op_dr_bal':mop_dr_bal,'op_cr_bal': mop_cr_bal})  

            # frappe.msgprint(msg=f"check-1111 = {report_data_a}",title='debug' ) 	
            # frappe.msgprint(msg=f"check-2222 = {report_data}",title='debug' ) 		

        # report_data = report_data_a + report_data
        # frappe.msgprint(msg=f"check-3333 = {report_data}",title='debug' ) 
        #=== END 01/09/2026    
  
       
        report_data = hns.hns_report_grp_subgrp(report_data,parameters)

    #-------------------------------
    elif mfilt_company and (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' )  : 
        grp_subgrp_option = '~show_report_summary'  if mshow_grp_subgrp_summary == 1 else ''
        merged_separate = 'merged' if mshow_separate_grp_subgrp != 1 else 'separate'
        merged_separate = merged_separate+grp_subgrp_option
        if mfilt_sort == 'Group Wise'    :
            ###parameters = f"{merged_separate},root_type,party_group,party,op_bal,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal"
            parameters = f"{merged_separate},root_type,party_group,party,opn,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal,cls"
        else :
            mshow_grp_subgrp_summary = 0
            grp_subgrp_option = '~show_report_summary'  if mshow_grp_subgrp_summary == 1 else ''
            merged_separate = 'merged' if mshow_separate_grp_subgrp == 0 else 'separate'
            merged_separate = merged_separate+grp_subgrp_option
            ###parameters = f"{merged_separate}~~no_sub_totals,,,party,op_bal,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal"
            parameters = f"{merged_separate}~no_sub_totals,,,party,opn,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal,cls"
        report_data = hns.hns_report_grp_subgrp(report_data,parameters)

    elif mfilt_company and (mfilt_mode == 'Employee')  : 
        grp_subgrp_option = ''  if mshow_grp_subgrp_summary == 1 else ''
        merged_separate = 'merged' if mshow_separate_grp_subgrp == 0 else 'separate'
        merged_separate = merged_separate+grp_subgrp_option
        if mfilt_sort == 'Group Wise'    :
            ###parameters = f"{merged_separate},root_type,party_group,party,op_bal,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal"
            parameters = f"{merged_separate}~no_sub_totals,,,party,opn,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal,cls"
        else :
            mshow_grp_subgrp_summary = 0
            grp_subgrp_option = '~show_report_summary'  if mshow_grp_subgrp_summary == 1 else ''
            merged_separate = 'merged' if mshow_separate_grp_subgrp == 0 else 'separate'
            merged_separate = merged_separate+grp_subgrp_option
            ###parameters = f"{merged_separate}~~no_sub_totals,,,party,op_bal,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal"
            parameters = f"{merged_separate}~no_sub_totals,,,party,opn,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal,cls"
        
        
        
        report_data = hns.hns_report_grp_subgrp(report_data,parameters)
        

    #--- START 04/11/2025 =======================================================================

    elif mfilt_company == '' and mfilt_mode == 'GL Account' : 
        grp_subgrp_option = '~show_report_summary'  if mshow_grp_subgrp_summary == 1 else ''
        merged_separate = 'merged' if mshow_separate_grp_subgrp == 0 else 'separate'
        merged_separate = merged_separate+grp_subgrp_option
        if mfilt_sort == 'Group Wise'    :
        ###parameters = f"{merged_separate},root_type,parent_account,account_name,op_bal,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal,opn,cls"
            parameters = f"{merged_separate},root_type,account_name,company,opn,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal,opn,cls"
        else :
            mshow_grp_subgrp_summary = 0
            grp_subgrp_option = '~show_report_summary'  if mshow_grp_subgrp_summary == 1 else ''
            merged_separate = 'merged' if mshow_separate_grp_subgrp == 0 else 'separate'
            merged_separate = merged_separate+grp_subgrp_option
            parameters = f"{merged_separate}~no_sub_totals,,,account_name,opn,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal,cls"
        report_data = hns.hns_report_grp_subgrp(report_data,parameters)


    
    #--- END 04/11/2025 =======================================================================





    #---------
    report_columns=[]
    if mwith_cost_center == 1 :
        report_columns=report_columns+hns.create_cols("cost_center","Cost Center",'Data','left',150)
    if mfilt_mode == 'GL Account' :
        if mshow_separate_grp_subgrp == 1 and mshow_group == 1:
            if mfilt_company :
                report_columns=report_columns+hns.create_cols("root_type","Account Type",'Data','left',150)
                report_columns=report_columns+hns.create_cols("parent_account","Account Group",'Data','left',200)
                report_columns=report_columns+hns.create_cols("account_name","Account Name",'Data','left',300)
            else :
                report_columns=report_columns+hns.create_cols("root_type","Account Type",'Data','left',150)
                report_columns=report_columns+hns.create_cols("account_name","Account Name",'Data','left',300)
                report_columns=report_columns+hns.create_cols("company","Company",'Data','left',200)
        
        elif mshow_separate_grp_subgrp == 0    : 
            #report_columns=report_columns+hns.create_cols("root_type","Account Type",'Data','left',150)
            #report_columns=report_columns+hns.create_cols("parent_account","Account Group",'Data','left',200)
            report_columns=report_columns+hns.create_cols("account_name","Account Name",'Data','left',300)

        if mshow_voucher_type == 1 :
            report_columns=report_columns+hns.create_cols("voucher_type","Voucher Type",'Data','left',150)

#---10/10/2026
        if filters.with_account_no :
            report_columns=report_columns+hns.create_cols("account_number","Account no.",'Data','Left',120,0)
#===

    elif mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee':
        if mshow_separate_grp_subgrp == 1 :
            if (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier') and mshow_group == 1 :
                ###report_columns=report_columns+hns.create_cols("root_type","Party Type",'Data','left',150)
                report_columns=report_columns+hns.create_cols("party_group","Party Group",'Data','left',150)
            report_columns=report_columns+hns.create_cols("account","Party Account",'Data','left',150)
            report_columns=report_columns+hns.create_cols("party","Party Name",'Data','left',300)
            if mshow_voucher_type == 1 :
                report_columns=report_columns+hns.create_cols("voucher_type","Voucher Type",'Data','left',150)
        
        elif mshow_separate_grp_subgrp != 1 :
            #if (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier') and mshow_group == 1 :
            report_columns=report_columns+hns.create_cols("party","Party Name",'Data','left',300)
            if mshow_voucher_type == 1 :
                report_columns=report_columns+hns.create_cols("voucher_type","Voucher Type",'Data','left',150)    
        
    #---
    """
    if mshow_opbal == 1 :
        if mshow_compact == 1 :
            ###report_columns=report_columns+hns.create_cols("op_bal","Opening Bal",'Float','right',150,2)
            report_columns=report_columns+hns.create_cols("opn","Opening Bal",'Float','right',150,2)
            report_columns=report_columns+hns.create_cols("op_drcr"," Dr/Cr ",'Data','right',65,0)
        else : 
            report_columns=report_columns+hns.create_cols("op_dr_bal","Dr Opening Bal",'Float','right',150,2)
            report_columns=report_columns+hns.create_cols("op_cr_bal","Cr Opening Bal",'Float','right',150,2)
    #--- 
    report_columns=report_columns+hns.create_cols("dr_tot","Dr Amt",'Float','right',150,2)
    report_columns=report_columns+hns.create_cols("cr_tot","Cr Amt",'Float','right',150,2)

    #---
    if mshow_compact == 1 :
        ###report_columns=report_columns+hns.create_cols("cl_bal","Closing Bal",'Float','right',150,2)
        report_columns=report_columns+hns.create_cols("cls","Closing Bal",'Float','right',150,2)
        
        report_columns=report_columns+hns.create_cols("cl_drcr"," Dr/Cr ",'Data','right',65,0)
    else : 
        report_columns=report_columns+hns.create_cols("cl_dr_bal","Dr Closing Bal",'Float','right',150,2)
        report_columns=report_columns+hns.create_cols("cl_cr_bal","Cr Closing Bal",'Float','right',150,2)
    #---
    report_columns=report_columns+hns.create_cols("ref_link","Link",'Data','left',75)

    
    #---
    if mshow_anote == 1 :
        report_columns=report_columns+hns.create_cols("acc_details","Account Details",'Data','left',200)

    if mshow_misc_cols == 1 :
        #---
        report_columns=report_columns+hns.create_cols("op_dr","Opn Dr Tot",'Float','right',120,2)
        report_columns=report_columns+hns.create_cols("op_cr","Opn Cr Tot",'Float','right',120,2)
        #---
        report_columns=report_columns+hns.create_cols("dr_bal","Dr Tot",'Float','right',120,2)
        report_columns=report_columns+hns.create_cols("cr_bal","Cr Tot",'Float','right',120,2)
    #=================================================================================================
    """
    #---
    if mshow_opbal == 1 :
        if mshow_compact == 1 :
            ###report_columns=report_columns+hns.create_cols("op_bal","Opening Bal",'Float','right',150,mdecimal)
            report_columns=report_columns+hns.create_cols("opn","Opening Bal",'Float','right',150,mdecimal)
            report_columns=report_columns+hns.create_cols("op_drcr"," Dr/Cr ",'Data','right',65,0)
        else : 
            report_columns=report_columns+hns.create_cols("op_dr_bal","Dr Opening Bal",'Float','right',150,mdecimal)
            report_columns=report_columns+hns.create_cols("op_cr_bal","Cr Opening Bal",'Float','right',150,mdecimal)
    #--- 
    report_columns=report_columns+hns.create_cols("dr_tot","Dr Amt",'Float','right',150,mdecimal)
    report_columns=report_columns+hns.create_cols("cr_tot","Cr Amt",'Float','right',150,mdecimal)
    #---
    if mshow_compact == 1 :
        ###report_columns=report_columns+hns.create_cols("cl_bal","Closing Bal",'Float','right',150,mdecimal)
        report_columns=report_columns+hns.create_cols("cls","Closing Bal",'Float','right',150,mdecimal)
        
        report_columns=report_columns+hns.create_cols("cl_drcr"," Dr/Cr ",'Data','right',65,0)
    else : 
        report_columns=report_columns+hns.create_cols("cl_dr_bal","Dr Closing Bal",'Float','right',150,mdecimal)
        report_columns=report_columns+hns.create_cols("cl_cr_bal","Cr Closing Bal",'Float','right',150,mdecimal)
    #---
    report_columns=report_columns+hns.create_cols("ref_link","Link",'Data','left',75)

    
    #---
    if mshow_anote == 1 :
        report_columns=report_columns+hns.create_cols("acc_details","Account Details",'Data','left',200)

    if mshow_misc_cols == 1 :
        #---
        report_columns=report_columns+hns.create_cols("op_dr","Opn Dr Tot",'Float','right',120,mdecimal)
        report_columns=report_columns+hns.create_cols("op_cr","Opn Cr Tot",'Float','right',120,mdecimal)
        #---
        report_columns=report_columns+hns.create_cols("dr_bal","Dr Tot",'Float','right',120,mdecimal)
        report_columns=report_columns+hns.create_cols("cr_bal","Cr Tot",'Float','right',120,mdecimal)

    #=================================================================================================











    #=================================================================================
    if msave_trbal_data == 1 :

        fmt_fdat = hns.hns_date_2_fmtdate(mfilt_fdat,'ddmmmyy')
        fmt_tdat = hns.hns_date_2_fmtdate(mfilt_tdat,'ddmmmyy')

        mtrbal_period = f"{fmt_fdat} to {fmt_tdat}" 
        muser = frappe.session.user 
        mtoday= hns.hns_today('now_formatted')  
        mtb_generation_details = mtoday+'~'+muser   
        
        ###mtrbal_name = f"{mtrbal_period}~{mfilt_company}~TB"
        if minclude_provisional_transactions == 1 :
            mtrbal_name = f"{mtrbal_period}~{mfilt_company}~Prov~TB"
        else :
            mtrbal_name = f"{mtrbal_period}~{mfilt_company}~TB"
        
        mdoctype = "Hns Trial Balance"
        frappe.delete_doc(mdoctype, mtrbal_name)
        frappe.db.commit()
        #---- 
        trbal_doc = frappe.get_doc({
            "doctype": mdoctype,
            "trbal_name": mtrbal_name,
            "company" : mfilt_company,
            "closing_stock_value" : mfilt_clos_stk_val,
            "include_provisional" : minclude_provisional_transactions,
            "period_code" : mtrbal_period,
            "tb_generation_details":mtb_generation_details,
            "from_date":mfilt_fdat,
            "upto_date":mfilt_tdat
            })
        trbal_doc.insert()
        trbal_doc.save()
        frappe.db.commit()
        



        doc = frappe.get_doc("Hns Trial Balance",{"trbal_name":mtrbal_name})
        mac_fields = ''
        mpraty_group = ''
        maccount_type = ''
        mroot_type = ''
        mparent_account = ''
        mreport_type = ''
        
        for row in report_data :
            # frappe.msgprint(msg=f"check-1111 = {row}",title='debug' )
       
        ### START NEW Developement for Merged Reports ========================================================
        #--- START 01/09/2026
            mac = ''
            if mfilt_mode == 'GL Account' and row.get('account') and row.get('account') != 'Provisional Profit' and row.get('account') != 'Provisional Loss'  :                   
                mac_fields = frappe.db.get_value('Account',row.get('account'),('custom_hns_report_sub_type','report_type','parent_account','account_type','root_type'))
            if mfilt_mode == 'GL Account' and row.get('account') and row.get('account') == 'Provisional Profit'  :                               
                mac = frappe.db.get_value("Account",{"name": ["like", "%Provisional Profit%"],"company":mfilt_company},"name")
                row.update({'account':mac})
                mac_fields = frappe.db.get_value('Account',mac,('custom_hns_report_sub_type','report_type','parent_account','account_type','root_type'))
            if mfilt_mode == 'GL Account' and row.get('account') and row.get('account') == 'Provisional Loss'  :                               
                mac = frappe.db.get_value("Account",{"name": ["like", "%Provisional Loss%"],"company":mfilt_company},"name")
                row.update({'account':mac})
                mac_fields = frappe.db.get_value('Account',mac,('custom_hns_report_sub_type','report_type','parent_account','account_type','root_type'))
                                    
            # frappe.msgprint(msg=f"check-2222 = {row}",title='debug' )
        #=== END 01/09/2026
            
                
            if mac_fields[0] :
                mcustom_hns_report_sub_type = mac_fields[0]
            if mac_fields[1] :
                mreport_type = mac_fields[1]
            if mac_fields[2] :
                mparent_account = mac_fields[2] 
            if mac_fields[3] :
                maccount_type = mac_fields[3]  
            if mac_fields[4] :
                mroot_type = mac_fields[4]
                    
            if mfilt_mode != 'GL Account' :
                mpraty_group = row.get('party_group')    
        ### END NEW Developement for Merged Reports ==========================================================       
            
            maccount = '' if row.get('account') == None else row.get('account')
            if len(maccount)>0 : 
                doc.append("trial_bal_detail",{
                    "account":maccount,
                    "opening_dr_bal": row.get('op_dr_bal'),
                    "opening_cr_bal": row.get('op_cr_bal'),
                    "period_dr_tot": row.get('dr_tot'),
                    "period_cr_tot": row.get('cr_tot'),
                    "closing_cr_bal": row.get('cl_cr_bal'),
                    "closing_dr_bal": row.get('cl_dr_bal'),
                    "parent_account" : mparent_account,
                    "root_type" : mroot_type,
                    "account_type" : maccount_type,
                    }
                )
        doc.save()
        frappe.db.commit()

             
        



    ### START Special update for negative sign removal 25/04/2024 ======================================== 
    report_data1=[{}]
    for row in report_data :
        if row.get('opn') :
            row.update({'opn':abs(row.get('opn'))})
        if row.get('cls') :
            row.update({'cls':abs(row.get('cls'))})
    ### END Special update for negative sign removal 25/04/2024 ========================================
    
    
    #---14/04/2024
    """
    ar = []
    if mfilt_mode != 'GL Account' and mfilt_sort == 'Alphabetical Wise' :
        ar.append("party")  # Here are 2 columns sorting we can use more columns use negative sine for descinding sort e.g. :ar.append("-group_name")
        report_data = hns.hns_sort_data(report_data,ar)
    """
    #---
    

    
    
    #---
    for row in report_data :
        if (row.get('op_cr_bal') or row.get('op_dr_bal'))  and (row.get('op_drcr') == None or row.get('op_drcr') == '')  :
            if row.get('op_dr_bal') > row.get('op_cr_bal')  :
                row.update({'op_drcr':'Dr'})
            elif row.get('op_cr_bal') > row.get('op_dr_bal') :
                row.update({'op_drcr':'Cr'})

        if (row.get('cl_cr_bal') or row.get('cl_dr_bal'))  and (row.get('cl_drcr') == None or row.get('cl_drcr') == '')  :  
            
            if row.get('cl_dr_bal') > row.get('cl_cr_bal')  :
                row.update({'cl_drcr':'Dr'})
            elif row.get('cl_cr_bal') > row.get('cl_dr_bal') :
                row.update({'cl_drcr':'Cr'})

        if filters.with_account_no :
            mac_no = frappe.db.get_value("Account",row.get('account'),"account_number") if frappe.db.get_value("Account",row.get('account'),"account_number") else ""
            row.update({"account_number":mac_no})      

                 
        
    # frappe.msgprint(msg=f"check-4444 = {report_data}",title='debug' )                
       
    
    data = report_columns,report_data,report_header,chart,report_card_summary
    return data







    """#=== START For only STANDARD
    @frappe.whitelist()    
    """#=== END For only STANDARD
@frappe.whitelist()    
def stk_bal(mcompany,mfrom_date,mto_date):
    stdreport_name ="Stock Balance"
    report = frappe.get_doc('Report', "Stock Balance")
    custom_filter = {
                        'company': mcompany,
                        'from_date': mfrom_date,
                        'to_date':  mto_date,
    }
    report_data = report.get_data(user='Administrator',filters=custom_filter,as_dict=True,ignore_prepared_report=True,are_default_filters=True)
    # columns = report_data[0]                          #- This contains the column headers i.e. fields
    data = report_data[1][-1].get("bal_val")                #-1 for last row data 0 for rist row data. report_data[1] contains complete dictiionery
    
    ###frappe.msgprint(msg=f"check-1079 = {report_data[1]}",title='debug' )    
    return data



