###======================
# Must Copy:
# Hns Parameter: General Ledger - HnsReport Parameter
# Client Script: Hns Report Choice Details
#---------------------------------
#---------------------------------
#==================================================
# 30 sep 26
# Option provided for width selection of accounts
# Bug rectified for Bill of Entry against column
# 26 sep 26
# Execute report option shifted to Erpnext default button Reload Report.
## Now onwards whenever user made changes in filter he must have to click the said button
# 22 Sep 26
# Bill of entry Against field bug rectified.
# 18 Sep 26
# New column added for clearance_date : On request of Sai as metioned by him that Sk sir is concern to do it.
# 17 Sep 26
# On request by Bhomik and Rajesh bhai Blank Anote items blocked. Earlier all items ware visible to check any info is absent
## but now onwards it is not possible.
# 14 Sep 26
# Supplier without Purchase Invoice
## Or Customer without sales invoice "total_qty" bug solved
# 07 Sep 26
# India Compliace Tax in Bill of entry considered to solve missing Description error.
# 23 Jul 26 
# STANDARD
# 20 Jul 26 Beta-1 [for checking]
# New Report Choice Parameter based Anote system added
## Using this we can get selective anote in selecive sequence.
# 16 Jul 26
# All as per Bhomik's requirements:
# Anote made full flexible option controlled 
## whatever selected will be showing in report
# Referance Number for Sales: If Sales Return then Returned Sale Invoice number 
## else Sales invoice number.
# 10 jul 26
# Bug in export also rectified by removing blank column in the report.
# Optimised report 
## get_doc replaced wirh get_value and
## 12 For loops reduced to 5 loops.
# 06 Jun 26
# Running total decimal bug rectified.
# 09 Apr 26
# extra running totals removed.
# 03 Mar 26
# Period total added
# Bill to and Ship to address added in Anote.
# 25 Feb 26
# Bill to and Ship to address added in Anote.
# 14 Feb 26
# Floating precesson corrected
# 05 Feb 26
# Running total bug due to Float replaced by round and decimal veriable.
# 24 dec 25
# bill_no bug rectified
# 19 Dec 25
# field custom_invoice_against_number missing bug rectified 
# 06/10/2025 : WORKING Employee wise permission on only self ledger
# 03 Oct 25
# Message added for empty account or party filter.
# 12 Aug 25
# RCM entry only filter incorporated.
# 08 Aug 25
# Against summary total also included
# Against summary updated for Account, Customer, Supplier, Employee Name
# ~RCM added in Puchase invoice remark if is_reverse_charge = 1
# 23 jun 25
# missing sub entry type added for summary
# 17 jun 25
# Total provided for Total Quantity
# 16 jun 25
# Fields added in remark: (Alpesh bhai)
# 10 jun 25
# Standard optional field "remarks" added.
# 05 jun 25
# Options for User Remark and Hns Notes optional in Anote
# Option added for only agaianst name or 
# full name i.e. including number,company etc.
# 04 jun 25
# Only OB account/party missing bug rectified.
# 22 may 25
# This option in Hns Report choice provides control 
#    on anote in case of Slected Anote report choice 
#    selected "Ref~Remarks" in Report Parameters field 
#    of Hns Report Choice Details.
# Anote data options increased
# Dynamically update of custom_hns_notes field.
# Updated for Currency. 
# 09 may 25
# customer_hns_notes non availability bug rectified
# 15 apr 25
# Party Currency wise figure option added.
# 17 apr 25
# Company mixing bug rectified.
# 01 apr 25
# Two internal filters added for voucher type and voucher number to access this GL report from any entry.
# 01 mar 25
# Default date filters YTD in case of blank fdate and tdate
# 24 feb 2025
# Journal Entry hns_notes and user_remark fields included
# 06 feb 25
# Sale / Purhcase Total Qty and Row wise qty, two fields added.
# ver 25 jan 25
# TDS amount column bug rectified
# ver 28 & 29 oct 24
# TDS Juounar link to Supplier Purchase invoice no. print
# Purchase Invoice Hns Notes field print 
#---------------
# ver 09 oct 24
# All parameters synchronised
# Parameter based :Provisional Entry,
#                  Year Start Date and 
#                  Year Balace effect
#----------------
# Ver 20 sep 24
# 'ignore previous year transactions' selection is added in Hns Parameters => 
# => 'Global-ignore previous year transactions' 
#------------------
# Ver 12 sep 24
# Cheque numbert included in Ref no field.
#-----------------------------------------
# Ver 29 aug 24
# Sales and Purchase invoice type naming and referance bug rectified
#-------------------------
# Version : 05 aug 24
# Now no need to add voucher type in script for link, system will automatically set the link.
#--------------------------------------
# Version : 02 aug 24
# New doctypes added to solve the error
# -------------------------------------
# Version : 01 jul 24 
# Balance Sheet type ledger opening balance rectified.
#---------------------
# Version : 20 jun 24
# Summary Yes / No : if parameter not set then default is No.
# Sales Return non visibility issue solved
#-------------------
# Version : 5 jun 24 
# Bug : additional notes contents - optional 
# introduced : Autotext Report Choice
# introduced prepared_report value to 
# bug rectified : running balance calculation
# Bug rectified :Openiong balance will show in case of no trnsaction ledger
#----------
#Note: 1. With Running Balance bug rectification.
### 2. With Gokul Tex Print: For Payment Reconciled entry dr-cr balance display.
#To DO:
### 1. New Dynamic variable implementation
### 2. Before entry date base filter bug rectification: 
###### a) if frappe.util s.getdate(whr7) >= frappe.utils.getdate('2024-04-01') :
###### b) if.... frappe.utils.getdate(whr7) < frappe.utils.getdate('2024-04-01')  :
### Dt. 16/05/2024
### 1. Report Columns: Auto report column generation added. 
### Dt. 18/05/2024
### 1. Report Summary option implemented which is linked with Hns Parameters
### Dt. 22/05/2024
### By default Cancel entries will not show.
### By default Voucher Breakup will not show.
### Dt. 30/05/2024
### 1. Same Debit Credit entries removed from Extended, Extra Wide, Compact and Standard
### 2. 0 Debit Credit bug also rectified.
### Dt. 31/05/2024
### Solution for single quote ' issue in AGAINST field provided
### Dt. 03/05/2024
### Closing total bug rectified , which was showing same debit creit entry efect in closing total
###============================================================================
from erpnext.accounts.utils import get_balance_on
from ast import And
import frappe
import frappe.utils
# from frappe.core.doctype.report import report 
report_columns = None
report_data  = None
report_header = 'Ledger '
chart = None
report_card_summary = None
from hns_common_report.utils.report import hns_common_report as hns  # noqa: E402
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter  # noqa: E402

def hns_trn_link(mvoucher_type,mvno) :  
    site_url= frappe.utils.get_url()
    retval = '' 
    if mvoucher_type == 'Purchase Invoice' : 
        mvch_type_url = 'purchase-invoice'
    elif mvoucher_type == 'Sales Invoice' : 
        mvch_type_url = 'sales-invoice'
    elif mvoucher_type == 'Journal Entry' : 
        mvch_type_url = 'journal-entry'
    elif mvoucher_type == 'Payment Entry' : 
        mvch_type_url = 'payment-entry'
    elif mvoucher_type == 'Purchase Receipt' : 
        mvch_type_url = 'purchase_receipt'     
    elif mvoucher_type == 'Stock Entry' : 
        mvch_type_url = 'stock-entry' 
    elif mvoucher_type == 'Credit Note' : 
        mvch_type_url = 'credit_note'         
    #---    
    elif mvoucher_type == 'Hns Provisional Entry' : 
        mvch_type_url = 'hns-provisional-gl-entry' 
    #---    
    elif mvoucher_type == 'Delivery Note' : 
       mvch_type_url = 'delivery-note' 
    elif mvoucher_type == 'Stock Reconciliation' : 
        mvch_type_url = 'stock-reconciliation'
    elif mvoucher_type == 'Subcontracting Receipt' : 
        mvch_type_url = 'subcontracting-receipt'
    elif mvoucher_type == 'Period Closing Voucher' : 
        mvch_type_url = 'period-closing-voucher'
    
    #Start New Development 05/08/2024 
    else : 
        mvoucher_type=mvoucher_type.lower()
        mvoucher_type=mvoucher_type.replace(' ','-')
        mvch_type_url = mvoucher_type       
    #END        

    #---
    #----- 
    trn_url = f"{site_url}/app/{mvch_type_url}/{mvno}"
    retval = f'<h5><a href= "{trn_url}"   target= "_blank"  ><u>View</u></a></h5> ' 
    return retval 


def execute(filters=None):   
    
    
    #---03/10/2025
    if filters.filt_value == None :
        frappe.throw(msg=f"Please provide Account/Customer/Supplier/Employee, and press button <b>Reload Report</b> ...!!! ",title='Warning' )
    else :
    #---    

        report_name= 'General Ledger - HnsReport'   
        
        doc = frappe.get_doc("Report",report_name)
        doc.prepared_report = 0 
        doc.db_update()
        # print("Line 218 ",doc.prepared_report)
        frappe.db.commit() 
        
        
        
        
        
        #--- START : Temporarily Blocked , Must be activated when to be coppied to VS ======================
        #============validation for authorize user to view Ledger============
        party=filters.filt_value
        party_type=filters.filt_doctype
        if party_type and party:
            allow_user_list = frappe.db.get_all(
                "Multi User", 
                filters={"parenttype":party_type,"parent": party}, 
                pluck="user"
            )
            if allow_user_list:
                if frappe.session.user not in allow_user_list:              
                    msg=f"You are Unauthorized to View the Ledger of <b>{party}</b>"
                    frappe.msgprint(msg,indicator="red",title="Access Denied")
                    return [],[]
        #============validation for authorize user view Ledger============
        #--- END : Temporarily Blocked , Must be activated when to be coppied to VS ======================
        
        
        
        
        ###-------------------------------------------------------------
        global mfilt_repo_type,mcolor1,mfilt_graph_type,manote,manote_variables,mcurrency,\
                mgrand_tot,cgrand_tot,chart_sql,sort_field,mfilt_billtran_date,mshow_referance,mrmk,mtaxes,m_bil_ship_addr,m_remarks
        #------------- 
        m_bil_ship_addr = []  
        m_child_tax = '' 
        mrep_name = ''
        m_remarks = ''
        #-------------    
        mcolor1 =  '<h4><b><span style="color: red; background-color :white;">' 
        #--------
        mfilt_doctype = filters.filt_doctype
        mfilt_company = filters.filt_company
        ###mfilt_billtran= 0 if filters.billtran is None else filters.billtran
        # mpervious_year_balance_effect = frappe.db.get_value('Hns Parameters Item', {'Parent':'Global-ignore previous year transactions'},'parameter_value')
        # mpervious_year_balance_effect_date= frappe.db.get_value('Hns Parameters Item', {'Parent':'Global-Opening Date'},'parameter_value')
        # mfilt_billtran = 1 if mpervious_year_balance_effect.lower()=='yes' else 0
        # mfilt_billtran_date = '' if mpervious_year_balance_effect is None else mpervious_year_balance_effect_date
        
        mshow_rcm_only = 0 if filters.show_rcm_only == None else filters.show_rcm_only
        
        #---14/04/2025
        mshow_party_currency = 0 if filters.show_party_currency == None else filters.show_party_currency
        if mshow_party_currency == 1 :
            mdebit = 'debit_in_account_currency'
            mcredit = 'credit_in_account_currency'
        else :
            mdebit = 'debit'
            mcredit = 'credit'
        #---
        
        mshow_full_against = 0 if filters.show_full_against == None else filters.show_full_against
        mshow_user_remarks = 0 if filters.show_user_remarks == None else filters.show_user_remarks
        mshow_hns_notes = 0 if filters.show_hns_notes == None else filters.show_hns_notes
        mshow_standard_remarks = 0 if filters.show_standard_remarks == None else filters.show_standard_remarks
        mshow_hns_doc_remark = 0 if filters.show_hns_doc_remark == None else filters.show_hns_doc_remark
        
        mshow_pono_dat = 0 if filters.show_pono_dat == None else filters.show_pono_dat
        mshow_billto_shipto = 0 if filters.show_billto_shipto == None else filters.show_billto_shipto
        mfilt_vch_type_and_no = 0 if filters.filt_vch_type_and_no == None else filters.filt_vch_type_and_no
        
        #----04/04/2025
        mfilt_voucher_no = '' if filters.filt_voucher_no == None else filters.filt_voucher_no
        where_voucher_no = f" and voucher_no = '{mfilt_voucher_no}' " if mfilt_voucher_no else ""
        #--- 
        
        

        #---16/03/2026
        mfilt_cost_center = '' if filters.filt_cost_center == None else filters.filt_cost_center
        mfilt_cost_center = ", ".join([f"'{code}'" for code in mfilt_cost_center])
        where_cost_center = f" and cost_center in ({mfilt_cost_center}) "  if mfilt_cost_center else ""
        
        mshow_cost_center = 0 if filters.show_cost_center == None else filters.show_cost_center
        m_cost_center = ',T.cost_center ' if mshow_cost_center else ''
        #===        


        #mpervious_year_balance_effect = read_parameter("ignore previous year transactions","ignore previous year transactions")
        #mpervious_year_balance_effect_date = read_parameter("Opening Date","opening_date")
        #mfilt_provisional_transactions = read_parameter("include provisional transactions","include_provisional_transactions")
        
        mpervious_year_balance_effect = ''
        mpervious_year_balance_effect_date = '2020-04-01'
        mfilt_provisional_transactions = ''
        mfilt_billtran = 1 if mpervious_year_balance_effect.lower()=='yes' else 0
        mfilt_billtran_date = '' if mpervious_year_balance_effect_date is None else mpervious_year_balance_effect_date
        minclude_provisional_transactions =  1 if mfilt_provisional_transactions.lower() == 'yes' else 0
        
        mshow_address = 0 if filters.show_address == None else filters.show_address
        mshow_address = 1
        #--- 
        # mfilt_value  = "" if filters.filt_value is None else filters.filt_value if filters.account is None else filters.account   
        mfilt_value = "" if filters.filt_value is None else filters.filt_value
        
        if filters.account and not filters.filt_value:
            mfilt_value = filters.account
        
        #---
        #mfilt_period = filters.filt_period
        
        #---
        mfilt_period=''
        if filters.filt_fdat == None and filters.filt_tdat == None :
            mfilt_period = 'YTD'
        #--------
        
        
        if len(mfilt_period) >0 :
        
            #--- START Optimisation update
            #period_data = frappe.get_doc('Hns Period Master',mfilt_period)
            #mfilt_fdat = period_data.from_date
            #mfilt_tdat = period_data.upto_date
            #mperiod_keyword = period_data.keyword
            period_data = frappe.db.get_value('Hns Period Master','YTD',['from_date','upto_date','keyword'])
            mfilt_fdat = period_data[0]
            mfilt_tdat = period_data[1]
            mperiod_keyword = period_data[2]
            #=== END Optimisation update
            
            
            if len(mperiod_keyword)>0 : 
                mdates = hns.spl_period(mperiod_keyword)
                mfilt_fdat = mdates[0]
                mfilt_tdat = mdates[1]
        else :
            mfilt_fdat = filters.filt_fdat
            mfilt_tdat = filters.filt_tdat
        #--------
        #---
        mfilt_interest_rate = filters.interest_rate if filters.interest_rate else 0
        
        mbold_on='<b>' if filters.for_data_export is None else ''       
        mbold_off='</b>' if filters.for_data_export is None else ''   
        #--- 
        mreport_header_prefix = '<h3><span style="color:red;">' 
        mreport_header_suffix =   '</h3> </span> <b>'
        #--------
        mexport_to_excel=0 if filters.export_to_excel is None else filters.export_to_excel
        mno_view_link = 0 if filters.no_view_link is None else filters.no_view_link
        
        ###=== <<< START 17/05/2024 >>> =======================================
        ###---
        #--- START Optimisation update
        #para_record_details = frappe.get_doc('Hns Parameters', {'mode':'Report','report_name':report_name})
        #for row in para_record_details.parameters :
        #    if row.get('parameter_name')=='ledg_sum'  :
        #        mledger_summary=row.get('parameter_value')
        mledger_summary = frappe.db.get_value("Hns Parameters Item",{"parameter_name": "ledg_sum"},"parameter_value")
        #=== END Optimisation update
        
        
        
        ###=== <<< End 17/05/2024 >>> =======================================
        mledger_summary = 'No' if filters.ledger_summary is None else filters.ledger_summary
        
        ###-------------------------------------------------------------
        ###=== <<< START Function use update 10/05/2024 >>> =======================================
        #-----------------------
        repo_choices = 'Default Report Columns,Compact,Standard,Extended,Extra Wide,Selective Anote'
        
        #------- 
        # print("Line 277")                    
        mreport_choice_details = hns.hns_update_report_choice(report_name,repo_choices)    
        
        
        
        #---USE OF FUNCTION : REPORT CHOICE
        mfilt_repo_id  = filters.filt_repo_type
        if mfilt_repo_id is None : 
            report_choice_details = ''
        else :  
            #--- START Optimisation update

            ###report_choice_details = frappe.get_doc('Hns Report Choice Details', mfilt_repo_id)
            #report_choice_details = frappe.get_doc('Hns Report Choice Details', {'report_choice':filters.filt_repo_type})
            #mreport_columns = '' if report_choice_details.report_columns is None else report_choice_details.report_columns    
            mreport_columns = frappe.db.get_value("Hns Report Choice Details",{"report_name": report_name,'report_choice':filters.filt_repo_type or ''},"report_columns")
                        
            #=== END Optimisation update
            
            
            mfilt_repo_type = filters.filt_repo_type if filters.filt_repo_type else ''
            #mreport_columns = '' if report_choice_details.custom_report_columns is None else report_choice_details.custom_report_columns
            #mreport_columns = '' if report_choice_details.report_columns is None else report_choice_details.report_columns
        
    
            #mformatting_parameters = '' if report_choice_details.custom_formatting_parameters is None else report_choice_details.custom_formatting_parameters
            #mreport_parameters = '' if report_choice_details.custom_report_parameters is None else report_choice_details.custom_report_parameters
        #---  
        ###=== <<< END  Function use update 10/05/2024 >>> ====================================================
        
        
        
        
        #-------------   
        ###=== <<< START New Development 16/05/2024 : Insert default column data  >>> =======================================
        #--- 19/03/2025
        
        #--- START Optimisation update
        doc = frappe.db.get_value("Hns Report Choice Details",{"variant":mfilt_repo_type},['report_columns','name','report_id'])
        

        if doc[0] is None or doc[0] == '' :

            if doc[2] == 'General Ledger - HnsReport - Selective Anote - Selective Anote' :   
                frappe.db.set_value("Hns Report Choice Details",doc[1],"report_columns",'Posting Date,Against,Debit,Credit,Running Balance,Ref No,Ref Link,Anote,Total Qty,Detail Qty')
                frappe.db.commit()
            if doc[2] == 'General Ledger - HnsReport - Compact - Compact' :   
                frappe.db.set_value("Hns Report Choice Details",doc[1],"report_columns",'Posting Date,Against,Debit,Credit,Ref Link,Anote')
                frappe.db.commit()    
            if doc[2] == 'General Ledger - HnsReport - Standard - Standard' :   
                frappe.db.set_value("Hns Report Choice Details",doc[1],"report_columns",'Posting Date,Against,Debit,Credit,Running Balance,Ref No,Ref Link,Anote')
                frappe.db.commit() 

            if doc[2] == 'General Ledger - HnsReport - Extended - Extended' :   
                frappe.db.set_value("Hns Report Choice Details",doc[1],"report_columns",'Posting Date,Against,Debit,Credit,Running Balance,Ref No,Ref Link,Anote')
                frappe.db.commit() 
            if doc[2] == 'General Ledger - HnsReport - Extra Wide - Extra Wide' :   # Remove Script 
                frappe.db.set_value("Hns Report Choice Details",doc[1],"report_columns",'Posting Date,Account,Against,\
                                        Cancell Status,Debit,Credit,Remark,Voucher No,Company,Report Type,Is Opening,\
                                        Ref Link,Anote,Tds Rate,Tds Amount,Transaction Type,Ref No,Ref Date,Total Bill Amt,\
                                        Running Balance,Interest Days,Interest Amount,Entry Mode,Total Qty,Detail Qty,Cost Center')
                frappe.db.commit() 

    #=== END Optimisation update


        

        
        ###mrepo_choi='General Ledger - HnsRep-Default Report Columns'
        ###doc = frappe.get_doc("Hns Report Choice Details",{"report_id":mrepo_choi})
        ###if doc.report_columns is None :
        ###    doc.report_columns= ''
        ###    doc.save()
        ###    frappe.db.commit()   
            
        ###=== <<< END New Development 16/05/2024 : Insert default column data  >>> ========================================
        #-------------  
        
        #--- 
        
        
        ###if filters.filt_repo_type == '2fq7sajlsf':
        if mfilt_repo_type == 'Default Report Columns':
            mshow_posting_details =  0 if filters.show_posting_details is None else filters.show_posting_details
            mshow_voucher_breakup =  0 if filters.show_voucher_breakup is None else filters.show_voucher_breakup
            mshow_anote =  1 if filters.show_anote is None else filters.show_anote
            mshow_remarks =  1 if filters.show_remarks is None else filters.show_remarks
            mshow_add_cols =  1 if filters.show_add_cols is None else filters.show_add_cols
            ##mshow_draft =  0 if filters.show_draft is None else filters.show_draft
            mshow_cancelled =  0 if filters.show_cancelled is None else filters.show_cancelled
            mshow_currency =  1   #----  0 if filters.show_currency is None else filters.show_currency
            mshow_decimals =  1   #---  if filters.show_decimals is None else filters.show_decimals
            mshow_item_details  =  0 if filters.show_item_details is None else filters.show_item_details
            mshow_taxes_details =  0 if filters.show_taxes_details is None else filters.show_taxes_details
            mshow_referance = 0 if filters.show_referance == None else filters.show_referance
            mshow_tds =  0 if filters.show_tds==None else filters.show_tds
            mshow_data_audit  =  0 if filters.show_data_audit is None else filters.show_data_audit
            mshow_run_bal =  1 if filters.show_run_bal is None else filters.show_run_bal
            mshow_interest =  1 if filters.show_interest is None else filters.show_interest
        else :
            #mshow_posting_details =  1
            mshow_posting_details =  0 if filters.show_posting_details is None else filters.show_posting_details
            #mshow_voucher_breakup =  0
            mshow_voucher_breakup =  0 if filters.show_voucher_breakup is None else filters.show_voucher_breakup
            
            #mshow_anote =  1
            mshow_anote =  1 if filters.show_anote is None else filters.show_anote
            #mshow_remarks =  1
            mshow_remarks =  1 if filters.show_remarks is None else filters.show_remarks
            #mshow_add_cols =  1
            mshow_add_cols =  1 if filters.show_add_cols is None else filters.show_add_cols
            ##mshow_draft =  1
            mshow_cancelled =  0
            mshow_cancelled =  0 if filters.show_cancelled is None else filters.show_cancelled
            mshow_currency = 1 if filters.show_currency is None else filters.show_currency
            mshow_decimals = 1  if filters.show_decimals is None else filters.show_decimals
            #mshow_item_details  =  1
            mshow_item_details  =  0 if filters.show_item_details is None else filters.show_item_details
            #mshow_taxes_details =  1
            mshow_taxes_details =  0 if filters.show_taxes_details is None else filters.show_taxes_details
            
            mshow_tds = 0 if filters.show_tds == None else filters.show_tds
            #mshow_data_audit  =  1
            mshow_data_audit  =  0 if filters.show_data_audit is None else filters.show_data_audit
            mshow_run_bal =  1
            mshow_interest =  1
            mshow_referance = 0 if filters.show_referance == None else filters.show_referance
        #-------------
        
        
        
        ###-------------------------------------------------------------
        
        
        #---     
        if mfilt_fdat is None :
            mfilt_fdat = '2000-01-01'
        if mfilt_tdat is None :    #---------- based on Period Selection Option
            mfilt_tdat = '2099-01-01'
        if mfilt_fdat is None :
            mfilt_fdat = '2000-01-01'
        if mfilt_tdat is None :    #---------- based on Period Selection Option
            mfilt_tdat = '2099-01-01'
        
        where7 =  f" and  posting_date  >= '{mfilt_fdat}'" + where_voucher_no           #---04/04/2025
        where8 =  f" and  posting_date  <= '{mfilt_tdat}'"
        
        
        where_opening_date =  f" and  posting_date  < '{mfilt_fdat}'"
        where_closing_date =  f" and  posting_date  <= '{mfilt_tdat}'"
        
        
        #-------
        mfrom = "  FROM `tabGL Entry` as T "
        mfromp = "  FROM `tabHns Provisional GL Entry` as T "
        mjoin = " left join tabAccount as M on T.account=M.name  "
        mjoin2 = " left join tabCustomer as C on T.party=C.name  "
        mjoin3 = " left join tabSupplier as S on T.party=S.name  "
        
        mjoin_emp = " left join tabEmployee as E on T.party=E.name  "
        
        #---For Same account same amount dr/cr filter =====================================
        mjoin_flts = f" left join  (select z.voucher_no vno,z.voucher_type v_type,z.party pty,z.posting_date post_dt, z.account, sum(z.debit) dr,sum(z.credit) cr,count(z.account) cnt from `tabGL Entry` z where z.party = '{mfilt_value}' group by z.party,z.posting_date,z.voucher_no,z.voucher_type, z.account having count(z.account)>1) zzz on T.voucher_no=zzz.vno and T.voucher_type=zzz.v_type and zzz.v_type!= 'Payment Entry'  and zzz.v_type!= 'Journal Entry' and zzz.v_type!= 'Credit Note' "
        mjoin_fltc = f" left join  (select y.voucher_no vno,y.voucher_type v_type,y.party pty,y.posting_date post_dt, y.account, sum(y.debit) dr,sum(y.credit) cr,count(y.account) cnt from `tabGL Entry` y where y.party = '{mfilt_value}' group by y.party,y.posting_date,y.voucher_no,y.voucher_type, y.account having count(y.account)>1) yyy on T.voucher_no=yyy.vno and T.voucher_type=yyy.v_type and zzz.v_type!= 'Payment Entry'  and zzz.v_type!= 'Journal Entry' and zzz.v_type!= 'Credit Note' "
        #-------
        #where_cancel = '' if mshow_cancelled == 1 else ' and is_cancelled =  0 '
        where_cancel = '' if mshow_cancelled == 1 else ' and is_cancelled =  0 '
        
        #---16/03/2026    
        where1 = "T.docstatus = 1  "+where_cancel + where_cost_center
        #=== 

        where2 = " and ifnull(T.company,'') like '%" + mfilt_company +"%' "
        #where2 = ' and ifnull(T.company,"") like "%' + mfilt_company +'%" '
        if mfilt_doctype == "Customer" :
            where4 = f" and  party_type='Customer' and party = '{mfilt_value}'" 
            master_name = hns.hns_mn(mfilt_value,'Customer')
            #akb=hns.hns_mn(mfilt_value,'Customer',customer_name)
        
        elif mfilt_doctype == "Supplier" :
            where4 = f" and  party_type='Supplier' and party =  '{mfilt_value}'" 
            master_name = hns.hns_mn(mfilt_value,'Supplier')
        elif mfilt_doctype == "Employee" :
            where4 = f" and  party_type='Employee' and party =  '{mfilt_value}'" 
            master_name = hns.hns_mn(mfilt_value,'Employee')
        else :
            where4 = " and ifnull(T.account,'')  =  '" + mfilt_value +"'"
            #where4 = ' and ifnull(T.account,"")  =  "'      + mfilt_value +'"'
            master_name = hns.hns_mn(mfilt_value,'Account')
        
        where_obfltspl = '' ###f" and concat(T.voucher_no,T.voucher_type) != concat( ifnull(zzz.vno,''),ifnull(zzz.v_type,'') ) " 
        where_obfltcst = '' ###f" and concat(T.voucher_no,T.voucher_type) != concat( ifnull(yyy.vno,''),ifnull(yyy.v_type,'') ) "  
        #----- 
        report_header = f'<h4>Ledger for {mfilt_doctype} : </h4>{mreport_header_prefix} {master_name} {mreport_header_suffix} '
        where_cond = " Where " + where1 + where2 +  where4 +  where7+ where8 
        where_open = " Where " + where1 + where2 + where4 +  where_opening_date
        where_close = " Where " + where1 + where2 +where4 +   where_closing_date + where_obfltspl + where_obfltcst
        where_prov = " Where 1=1 " + where2 +where4 +   where_closing_date
        
        #=============================================================================================================================
        
        
        
        #---------START SQL qry 
        if minclude_provisional_transactions != 1  :
            if mshow_decimals == 1 : 
                #mamt_sql = 'debit,credit,'
                mamt_sql = f'{mdebit} debit,{mcredit} credit,'
            else :
                #mamt_sql = 'round(debit,0) as debit,round(credit,0) as credit,'
                mamt_sql = f'round({mdebit},0) as debit,round({mcredit},0) as credit,'
            
            field_list  = "date_format(posting_date,'%d-%b-%y') as posting_date,T.account,against,against_voucher,is_cancelled,posting_date as dat," 
            
            field_list  = field_list+mamt_sql
            
            field_list  = field_list+ " T.party as party, \
                        (case when party_type = 'Customer' then C.customer_name when party_type = 'Supplier' then S.supplier_name \
                                when party_type = 'Employee' then E.employee_name else '' end) as party_name,\
                        party_type,remarks,voucher_type,voucher_no,T.company,M.report_type,T.is_opening,ifnull(voucher_subtype,'') voucher_subtype "  
            
        
            if mshow_voucher_breakup == 1 : 
                order_by = "date_format(posting_date,'%y%m%d'), voucher_type,voucher_no,date_format(posting_date,'%d-%b-%y'),ifnull(voucher_subtype,'')"
                #sql_report_data  =  "SELECT "+field_list + mfrom + mjoin + mjoin2 + mjoin3 + where_cond + " order by "+order_by 
                sql_report_data  =  'SELECT '+field_list + mfrom + mjoin + mjoin2 + mjoin3 + mjoin_emp + mjoin_flts + mjoin_fltc + where_cond+ where_obfltspl + where_obfltcst +  " order by "+order_by 
        
            else :   
                #---16/03/2026
                order_by = "M.report_type,date_format(posting_date,'%y%m%d'), voucher_type,voucher_no,against,date_format(posting_date,'%d-%b-%y'),posting_date,T.is_opening,ifnull(voucher_subtype,''),T.cost_center   "
                #===          
                #order_by = "M.report_type,date_format(posting_date,'%y%m%d'), voucher_type,voucher_no,against,date_format(posting_date,'%d-%b-%y'),posting_date,T.is_opening,ifnull(voucher_subtype,'') "
                
                ###=== <<< START Correction 02/05/2024 >>> ===    
                #---16/03/2026 
                #---15/04/2025
                sql_report_data  =  f"SELECT date_format(posting_date,'%d-%b-%y') as posting_date,posting_date as dat, T.cost_center,   \
                    against,\
                        voucher_type,ifnull(voucher_subtype,'') voucher_subtype,\
                            voucher_no,M.report_type,T.is_opening  \
                    ,case when sum({mdebit})-sum({mcredit})<0 then abs(sum({mdebit})-sum({mcredit})) else 0 end credit \
                    ,case when sum({mdebit})-sum({mcredit})>0 then abs(sum({mdebit})-sum({mcredit})) else 0 end as debit "   \
                    + mfrom + mjoin + mjoin2 + mjoin3 + mjoin_flts + mjoin_fltc + where_cond+ where_obfltspl + where_obfltcst +  " group by "+order_by + " having debit+credit<>0 Order By "+order_by
                #---
                #===
                ###=== <<< END Correction 02/05/2024 >>> ===   
            
            sql_report_data_for_closing = sql_report_data
            
            # frappe.msgprint(msg=f"data-652 = {sql_report_data}",title='debug' )
        #================================================<<< Include Provisional >>>=============================================================================
        #Regular Data =======================================
        elif minclude_provisional_transactions == 1  :
            if mshow_decimals == 1 : 
                #mamt_sql = 'debit,credit,'
                mamt_sql = f'{mdebit},{mcredit},'
            else :
                #mamt_sql = 'round({mdebit},0) as debit,round(credit,0) as credit,'
                mamt_sql = f'round({mdebit},0) as debit,round({mcredit},0) as credit,'
                
            field_list  = "date_format(posting_date,'%d-%b-%y') as posting_date,T.account,against,against_voucher,is_cancelled,posting_date as dat,"
            field_list  = field_list+mamt_sql
            field_list  = field_list+ " T.party as party, \
                        (case when party_type = 'Customer' then C.customer_name when party_type = 'Supplier' then S.supplier_name \
                            when party_type = 'Employee' then E.employee_name  else '' end) as party_name,\
                        party_type,remarks,voucher_type,voucher_no,T.company,ifnull(voucher_subtype,'') voucher_subtype "    
            if mshow_voucher_breakup == 1 : 
                order_by = "date_format(posting_date,'%y%m%d'), voucher_type,voucher_no,date_format(posting_date,'%d-%b-%y'),ifnull(voucher_subtype,'')"
                sql_report_data  =  "SELECT "+field_list + mfromp + mjoin+ mjoin_emp + mjoin2 + mjoin3+ mjoin_flts + mjoin_fltc + where_cond  + where_obfltspl + where_obfltcst + "   "     #+ " order by "+order_by 
            else :     
                ###order_by = "M.report_type,date_format(posting_date,'%y%m%d'), voucher_type,voucher_no,against,remarks,date_format(posting_date,'%d-%b-%y'),posting_date,ifnull(voucher_subtype,'') "
                order_by = "M.report_type,date_format(posting_date,'%y%m%d'), voucher_type,voucher_no,against,date_format(posting_date,'%d-%b-%y'),posting_date,ifnull(voucher_subtype,'') "
                #---15/04/2025
                sql_report_data  =  f"SELECT date_format(posting_date,'%d-%b-%y') as posting_date,posting_date as dat,    \
                    against,\
                        voucher_type,ifnull(voucher_subtype,'') voucher_subtype,\
                            voucher_no,M.report_type,T.is_opening  \
                    ,case when sum({mdebit})-sum({mcredit})<0 then abs(sum({mdebit})-sum({mcredit})) else 0 end credit \
                    ,case when sum({mdebit})-sum({mcredit})>0 then abs(sum({mdebit})-sum({mcredit})) else 0 end as debit "   \
                    + mfrom + mjoin + mjoin2 + mjoin3 + mjoin_flts + mjoin_fltc + where_cond+ where_obfltspl + where_obfltcst +  " group by "+order_by + " having debit+credit<>0" ### Order By "+order_by
                #---        
                ###=== <<< END Correction 02/05/2024 >>> ===      
            
            
            
            #Provisional Data ================================================          
            if mshow_decimals == 1 : 
                #mamt_sql = 'debit,credit,'
                mamt_sql = f'{mdebit},{mcredit},'
            else :
                #mamt_sql = 'round(debit,0) as debit,round(credit,0) as credit,'
                mamt_sql = f'round({mdebit},0) as debit,round({mcredit},0) as credit,'
            
            field_list  = "date_format(posting_date,'%d-%b-%y') as posting_date,account,party against,against_voucher,is_cancelled,posting_date as dat"
            
            if mshow_voucher_breakup == 1 : 
                field_list = field_list
            else:
                field_list = field_list+",'','',''"
            
            field_list  = field_list+mamt_sql
            field_list  = field_list+ " T.party as party, \
                        (case when party_type = 'Customer' then C.customer_name when party_type = 'Supplier' then S.supplier_name \
                                when party_type = 'Employee' then E.employee_name else '' end) as party_name,\
                        party_type,remarks,voucher_type,voucher_no,T.company "    
            if mshow_voucher_breakup == 1 : 
                order_by = "date_format(posting_date,'%y%m%d'), voucher_type,voucher_no,date_format(posting_date,'%d-%b-%y')"
        #        sql_report_data1  =  "SELECT "+field_list + mfromp + mjoin + mjoin2 + mjoin3 + mjoin_emp + where_prov + "  order by "+order_by
                sql_report_data1  =  "SELECT "+field_list + mfromp + mjoin + mjoin2 + mjoin3 + mjoin_emp + where_prov + "   order by "+order_by 
            else :     
                order_by = "date_format(posting_date,'%y%m%d'), voucher_type,voucher_no,against,date_format(posting_date,'%d-%b-%y'),posting_date "

                #--- 15/04/2025
                sql_report_data1  =  f"SELECT date_format(posting_date,'%d-%b-%y') as posting_date,posting_date as dat,    \
                    against,voucher_type,'',voucher_no,'','',  \
                    sum({mcredit}) credit,sum({mdebit}) as debit "   \
                    + mfromp + mjoin + mjoin2 + mjoin3 + where_prov +" group by "+order_by  ###+ " Order By "   +order_by        
                #---
            sql_report_data= sql_report_data + " union all " + sql_report_data1 + " order by dat,date_format(posting_date,'%y%m%d'), voucher_type,voucher_no,against, date_format(posting_date,'%d-%b-%y'),posting_date "
        
            sql_report_data_for_closing = sql_report_data
                
            
        
        #print("Line No 543 : ",sql_report_data_for_closing)
        
        
        #------ END of SQL qry
        #=============================================================================================================================
        
        
        all_filt_ok = 1
        if mfilt_doctype == "Customer" and mfilt_value == '' :
            all_filt_ok = 0
            filt_message = 'Please select Customer ......'
        elif mfilt_doctype == "Supplier" and mfilt_value == '' :
            all_filt_ok = 0
            filt_message = 'Please select Supplier ......'
        elif mfilt_doctype == "Employee"  and mfilt_value == '' :
            all_filt_ok = 0
            filt_message = 'Please select Employee ......'
        elif mfilt_doctype == "GL Account"  and mfilt_value == '':
            all_filt_ok = 0
            filt_message = 'Please select GL Account ......'
        #-------   
        # frappe.msgprint(msg=f" tmp-733 : {sql_report_data} ",title='debug ' ) 
        
        report_data = []
        if all_filt_ok == 0  : 
            frappe.msgprint(msg=f" {filt_message}   ",title='Improper Filter Selection' )            
        else : 
            report_data = frappe.db.sql(sql_report_data, as_dict=True)
        

                       
        # frappe.msgprint(msg=f"chk:0000:-763= {report_data}",title='debug' ) 
        #--- 04/06/2025
        mcheck_ob =dict(frappe.db.sql(f"""select party,sum(debit-credit) 
                        from `tabGL Entry` where party='{mfilt_value}' """, as_list=1))
        #---
        
        # frappe.msgprint(msg=f" tmp-738 : {sql_report_data} ",title='debug ' ) 
        
        
        #if len(report_data) :  
        if len(report_data) or mcheck_ob :      #--- 04/06/2025 update  
            #----- to update against with master name
            anote_string = ""
            tot_tds_amt = 0
            sub_voucher_type = ''
            
            mhns_notes = ''
            mfields = '' 
            
            #mtot_qty = 0
            #mdtl_qty = 0
            #mtot_qtyp = 0
            #mdtl_qtyp = 0
            
            # frappe.msgprint(msg=f" chk:0000: - 770 : {report_data} ",title='debug ' ) 
            
            for row in report_data :     
                
                if mshow_full_against :
                    tmp_code  = row.get('against')
                    
                    ###=== <<< START Solution for single quote issue in AGAINST field >>> ========================
                    if tmp_code is not None :
                        tmp_code=tmp_code.replace("'","")
                    ###=== <<< END Solution for single quote issue in AGAINST field >>> ==========================       
                    
                    
                    #--- START Optimisation update
                    if row.get('voucher_type') == 'Bill of Entry':
                        #cdoc_record = frappe.get_doc(row.get('voucher_type'), row.get('voucher_no'))
                        cdoc_record = frappe.db.get_value(row.get('voucher_type'), row.get('voucher_no'),'customs_expense_account')
                                                  
                        #tmp_name=cdoc_record.customs_expense_account
                        #tmp_name = cdoc_record[0]    
                        tmp_name = cdoc_record.split(" - ", 2)[1]

                            
                        # frappe.msgprint(msg=f"chk:0000: 809) = {tmp_name}||{cdoc_record}||{row}",title='debug' )                       
                        
                    #=== END Optimisation update  
        
                    else:
                        tmp_name = hns.hns_mn(tmp_code)

                    tmp_name = hns.format_html(tmp_name)
                    
                    if len(tmp_name)>100 :
                        tmp_name = tmp_name.replace(',','<br>')
                    row.update({'against':tmp_name})
                #---  
                else :
                    tmp_code  = row.get('against')
                    
                    ###=== <<< START Solution for single quote issue in AGAINST field >>> ========================
                    if tmp_code :
                        tmp_code=tmp_code.replace("'","")
                    ###=== <<< END Solution for single quote issue in AGAINST field >>> ==========================    
                    
                    #--- START Optimisation update
                    if row.get('voucher_type') == 'Bill of Entry':
                        #cdoc_record = frappe.get_doc(row.get('voucher_type'), row.get('voucher_no'))
                        cdoc_record = frappe.db.get_value(row.get('voucher_type'), row.get('voucher_no'),'customs_expense_account')
                                                  
                        #tmp_name=cdoc_record.customs_expense_account
                        #tmp_name = cdoc_record[0]                           
                        tmp_name = cdoc_record

                        # frappe.msgprint(msg=f"chk:0000: 809) = {tmp_name}||{cdoc_record}||{row}",title='debug' )                       
                        
                    #=== END Optimisation update  
        
                    else:
                    #     tmp_name = hns.hns_mn(tmp_code)
                        tmp_name = tmp_code
                    
                    tmp_name = hns.format_html(tmp_name)
                    
                    if len(tmp_name)>100 :
                        tmp_name = tmp_name.replace(',','<br>')
                    row.update({'against':tmp_name})
                
                #===



                rep_typ=row.get('report_type')     
                if rep_typ == '' and (mfilt_doctype=='Customer' or mfilt_doctype=='Supplier' or mfilt_doctype=='Employee'):
                    rep_typ = 'Balance Sheet'
                #===
                #---
                ##frappe.msgprint(msg=f" chk point-977 :{row} ",title='debug ' ) 
            
                cvoucher_type = row.get('voucher_type')
                cvoucher_no =  row.get('voucher_no')    
                cref_link = hns_trn_link(cvoucher_type,cvoucher_no)
                
                #---07/05/2025
                cmain_voucher_type = row.get('voucher_type')
                
                
                #------ 
                
                
                #--- START Optimisation update
                #cdoc_record = frappe.get_doc(cvoucher_type, cvoucher_no)
                m_flds=''
                m_child_tax = ''
                m_child_item = ''
                if (frappe.get_meta(cvoucher_type).has_field("remark")) == 1 :
                    m_flds = m_flds + 'remark,'
                if (frappe.get_meta(cvoucher_type).has_field("remarks")) == 1 :
                    m_flds = m_flds + 'remarks,'     
                if (frappe.get_meta(cvoucher_type).has_field("user_remark")) == 1 :
                    m_flds = m_flds + 'user_remark,'
                if (frappe.get_meta(cvoucher_type).has_field("custom_hns_doc_remarks")) == 1 :
                    m_flds = m_flds + 'custom_hns_doc_remarks,'
                if (frappe.get_meta(cvoucher_type).has_field("custom_hns_notes")) == 1 :
                    m_flds = m_flds + 'custom_hns_notes,'
                if (frappe.get_meta(cvoucher_type).has_field("reference_no")) == 1 :
                    m_flds = m_flds + 'reference_no,'
                if (frappe.get_meta(cvoucher_type).has_field("reference_date")) == 1 :
                    m_flds = m_flds + 'reference_date,'           
                if (frappe.get_meta(cvoucher_type).has_field("cheque_no")) == 1 :
                    m_flds = m_flds + 'cheque_no,'
                if (frappe.get_meta(cvoucher_type).has_field("cheque_date")) == 1 :
                    m_flds = m_flds + 'cheque_date,'               
                                
                #if (frappe.get_meta(cvoucher_type).has_field("name")) == 1 :                    
                m_flds = m_flds + 'name,'                 
                    
                if (frappe.get_meta(cvoucher_type).has_field("posting_date")) == 1 :
                    m_flds = m_flds + 'posting_date,' 
                if (frappe.get_meta(cvoucher_type).has_field("bill_no")) == 1 :
                    m_flds = m_flds + 'bill_no,'         
                if (frappe.get_meta(cvoucher_type).has_field("total")) == 1 :
                    m_flds = m_flds + 'total,'                 
                if (frappe.get_meta(cvoucher_type).has_field("rounded_total")) == 1 :
                    m_flds = m_flds + 'rounded_total,' 
                if (frappe.get_meta(cvoucher_type).has_field("bill_date")) == 1 :
                    m_flds = m_flds + 'bill_date,'  
                if (frappe.get_meta(cvoucher_type).has_field("tax_withholding_category")) == 1 :
                    m_flds = m_flds + 'tax_withholding_category,'  
                if (frappe.get_meta(cvoucher_type).has_field("payment_type")) == 1 :
                    m_flds = m_flds + 'payment_type,' 
                if (frappe.get_meta(cvoucher_type).has_field("mode_of_payment")) == 1 :
                    m_flds = m_flds + 'mode_of_payment,' 
                if (frappe.get_meta(cvoucher_type).has_field("paid_amount")) == 1 :
                    m_flds = m_flds + 'paid_amount,' 
                #---14/07/2026
                if (frappe.get_meta(cvoucher_type).has_field("custom_invoice_against_number")) == 1 :
                    m_flds = m_flds +'custom_invoice_against_number,'   
                elif (frappe.get_meta(cvoucher_type).has_field("return_against")) == 1 : 
                    m_flds = m_flds +'return_against,'                  
                #---    
                
                if (frappe.get_meta(cvoucher_type).has_field("taxes")) == 1 and frappe.get_meta(cvoucher_type).get_field("taxes").fieldtype == "Table" :
                    m_child_tax = frappe.get_meta(cvoucher_type).get_options("taxes") 
                if (frappe.get_meta(cvoucher_type).has_field("item")) == 1 and frappe.get_meta("cvoucher_type").get_field("items").fieldtype == "Table" :
                    m_child_item = frappe.get_meta(cvoucher_type).get_options("items")                 
                
                if (frappe.get_meta(cvoucher_type).has_field("items")) == 1 and frappe.get_meta(cvoucher_type).get_field("items").fieldtype == "Table" :
                    m_child_item = frappe.get_meta(cvoucher_type).get_options("items")  
                                        
                
                
                # frappe.msgprint(msg=f" chk point-000000 : {m_child_tax} ",title='debug ' ) 
                
                cdoc_record = frappe.db.get_value(cvoucher_type, cvoucher_no,[m_flds],as_dict=True )           
                
                mname = cdoc_record.name

                # frappe.msgprint(msg=f" chk point-0000-1 : {cdoc_record} ",title='debug ' ) 
                
                #=== END Optimisation update
                
                
                
                
                # print("Line No 791 : ",cdoc_record)
                ###sub_voucher_type = cvoucher_type
                sub_voucher_type ='' if row.get('voucher_subtype') is None else row.get('voucher_subtype')
                cvoucher_type = cvoucher_type if sub_voucher_type == '' else sub_voucher_type
                
                #02-07-2026
                # ic,mc,mccube,pcarton = frappe.db.get_value("Item",{"name":itemcode},["inner_carton","master_carton","each_mc_cube","carton_item"])                        
                if row.get('voucher_type') =='Purchase Invoice' :
                    #mvtype=row.get('voucher_type')
                    mvno=row.get('voucher_no')
                    misreturn = frappe.db.get_value('Purchase Invoice', mvno,'is_return')
                    miscreditnote = frappe.db.get_value('Purchase Invoice', mvno,'custom_is_credit_note')
                    if misreturn != 1 or miscreditnote != 1 :
                        cvoucher_type = 'Purchase Invoice'
                        sub_voucher_type = 'Purchase Invoice'
                if row.get('voucher_type') =='Sales Invoice' :
                    #mvtype=row.get('voucher_type')
                    mvno=row.get('voucher_no')
                    misreturn = frappe.db.get_value('Sales Invoice', mvno,'is_return')
                    misdebitnote = frappe.db.get_value('Sales Invoice', mvno,'is_debit_note')
                    if misreturn != 1 or misdebitnote != 1 :
                        cvoucher_type = 'Sales Invoice'     
                        sub_voucher_type =  'Sales Invoice' 
                mentry_mode=row.get('voucher_type')
                
                
                
                tmp_rmk = '' if row.get('remarks') is None else row.get('remarks')
                tmp_rmk = hns.format_html(tmp_rmk,width=0)
                row.update({'remarks':tmp_rmk})
                ctds_rate = 0 
                ctds_amt = 0
                cbill_amt2 = 0
                #------ 
                ref_no=''
                ref_date=''
                anote_string = ''
                cis_cancelled = row.get('is_cancelled') 
                cis_cancelled = f"{cis_cancelled}"
                cancelled_string = "CANCELLED : " if cis_cancelled == '1' else ''
                #--- 
                vch_type_and_no = '\0'
                if mfilt_vch_type_and_no :
                    vch_type_and_no = f"{mbold_on}{cancelled_string}{cvoucher_type}{mbold_off} V No :{mbold_on}{cvoucher_no}{mbold_off} \n "
                
                mrmk = ''           
                mchk_ref_no=''
                mchk_ref_dt =''
                #---22/02/2025
                mcnote = ''
                murmk = ''
                mremk = ''          #16/06/024
                mremks = ''         #16/06/024      
                mhnsdrem = ''       #16/06/024
                
                # START : this part is for SCRIPT report only NOTE: This may work for Both
                #if cdoc_record.remark != 'No Remarks' :
                if cdoc_record.remark and cdoc_record.remark != 'No Remarks' :
                    mremk = cdoc_record.remark if cdoc_record.remark else ''                            #16/06/024
                    
                #if cdoc_record.remarks != 'No Remarks' :
                #    mremks = cdoc_record.remarks if cdoc_record.remarks else ''                         #16/06/024     
                if cdoc_record.remarks and cdoc_record.remarks != 'No Remarks' :
                    mremks = cdoc_record.remarks if cdoc_record.remarks else ''                         #16/06/024    
                if cdoc_record.user_remark :
                    murmk =cdoc_record.user_remark if cdoc_record.user_remark  else ''                      #16/06/024
                if cdoc_record.custom_hns_doc_remarks :
                    mhnsdrem = cdoc_record.custom_hns_doc_remarks if cdoc_record.custom_hns_doc_remarks  else ''    #16/06/024  
                if cdoc_record.custom_hns_notes :
                    mcnote = cdoc_record.custom_hns_notes if cdoc_record.custom_hns_notes  else ''           #16/06/024      

                # ---
                #frappe.throw(msg=f" chk point-111111 : {mremk}|{mremks}|{murmk}|{mhnsdrem}|{mcnote} ",title='debug ' ) 
                #---
                if cvoucher_type == 'Pay' or cvoucher_type == 'Receive' or cmain_voucher_type == 'Journal Entry':

                ###01 New Development 11/09/2024 =============================================================================      
                        
                    
                    if cmain_voucher_type != 'Journal Entry' :
                        if cdoc_record.reference_no :
                            mchk_ref_no = cdoc_record.reference_no 
                        if cdoc_record.reference_date :  
                            mchk_ref_dt = cdoc_record.reference_date
                ###01 END 11/09/2024 ========================================================================================= 
                row.update({'remarks':mremks+ '  '+mcnote+'  ' +murmk+'  '+ mremk+'  '+ mhnsdrem})
        
                
        
                ###01 New Development 28/11/2024 =============================================================================          
                mjv_ref_no = ''
                mjv_ref_dt = '' 
                if  row.get('voucher_type') == 'Journal Entry' :
                    if cdoc_record.cheque_no :
                        mjv_ref_no = cdoc_record.cheque_no
                    if cdoc_record.cheque_date   :
                        mjv_ref_dt = cdoc_record.cheque_date                
                ###frappe.msgprint(mjv_ref_no)
                ###01 END 28/11/2024 ========================================================================================= 
                                            
                #-----------------------------
                

                mref_no=''
                mref_date=''
                tmp3=''  

                #---[Anote. 00] 18/07/2026   
                m_payment_receive = ''
                m_gl_posting_detail = '' 
                m_gl_audit  = ''
                m_vch_type_and_no  = ''
                m_tds_details  = ''
                m_user_remark  = ''
                m_standard_remarks  = ''
                m_standard_remark  = ''
                m_hns_doc_remark  = ''
                m_po_no  = ''
                m_po_date  = ''
                m_bill_to_address = ''
                m_ship_to_address = ''
                m_hns_notes = ''
                m_entry_type = ''
                m_referance = ''
                m_tds_detail = ''
                m_item_detail = ''
                m_tax_details = ''
                #===            

                #---[Anote. 5.] 18/07/2026  
                m_entry_type = m_entry_type + '\n <b>Entry Type : '+ cvoucher_type +'</b>'
                #===  
                
                mtaxes =[]
                if (cvoucher_type == "Sales Invoice" or cvoucher_type == "Purchase Invoice" )  :
                    if cvoucher_type == "Sales Invoice" : 
                        tmp1 = cdoc_record.name or ''
                        tmp2 = cdoc_record.posting_date or ''
                        
                        #---START 14/07/2026 
                                            
                        if cdoc_record.custom_invoice_against_number :
                            tmp3 = cdoc_record.custom_invoice_against_number
                        if cdoc_record.return_against : 
                            tmp3 = cdoc_record.return_against
                            

                    if cvoucher_type == "Purchase Invoice"  : 
                        tmp1 = cdoc_record.bill_no
                        tmp2 = cdoc_record.bill_date
                    if mshow_referance == 1 :                        
                        anote_string = anote_string+f"Bill No : {tmp1} Dt:{tmp2} \n "
                    
                     
                    
                    #---[Anote. 1] 18/07/2026                       
                    if tmp1 or tmp2 :    
                        m_referance = m_referance + f"Bill No : {tmp1} Dt:{tmp2} \n "
                    #===   
                        
                    # frappe.msgprint(msg=f" chk:0000 : {tmp1}||{tmp3} ",title='debug ' )                     
                        
                    if tmp3  :
                        mref_no = (mref_no + "\n" + tmp3) if tmp3 else ''
                    else :    
                        mref_no = cdoc_record.name if tmp1 is None else tmp1  
                    mref_date='' if tmp2 is None else tmp2
                    #===END 14/07/2026 
                     
                    
                    # frappe.msgprint(msg=f" chk:1111-2 : {mref_no} ",title='debug ' ) 
                    
                    
                    tmp1 = cdoc_record.total
                    tmp2 = cdoc_record.rounded_total
                    #=========<<< Start-A : 19/04/2024 >>>=====================
                    mtaxes =[]
                    tmp_vno=cdoc_record.name            ###
                    
                    # frappe.msgprint(msg=f" chk:0000 : {report_data} ",title='debug ' ) 
                    
                    
                    # if cdoc_record.taxes :
                    if  m_child_tax :
                        mtaxes = frappe.get_all(
                                    m_child_tax,
                                    filters={
                                        "parent": ["in", tmp_vno],
                                        "parenttype": cvoucher_type ,       
                                    },
                                    fields=[
                                        "parent",
                                        "account_head",
                                        "description" ,
                                        "rate",
                                        "tax_amount",
                                        "base_tax_amount",
                                        "base_total",
                                    ],
                                    order_by="parent, idx",
                                )
                        
                        # frappe.msgprint(msg=f" chk:1086: : {m_child_tax,row.get('voucher_no')} ",title='debug ' )   
                                
                        for b in mtaxes:
                            if tmp_vno == b.get('parent') and 'TDS' in b.account_head : 
                                ctds_rate = b.rate
                                cbill_amt11=round(b.base_total,0)
                                cbill_amt22 = round(b.tax_amount,0)+tmp2
                                cbill_amt33=round(b.base_tax_amount,0)
                                anote_string = anote_string + f"\n {cbill_amt11} = {cbill_amt22} - {cbill_amt33} (TDS) \n"
                                
                            #---[Anote. 2] 18/07/2026  
                            ctds_rate = b.rate
                            cbill_amt11=round(b.base_total,0)
                            cbill_amt22 = round(b.tax_amount,0)+tmp2
                            cbill_amt33=round(b.base_tax_amount,0) 
                            if cbill_amt11 :                       
                                m_tds_detail = m_tds_detail + f"\n {cbill_amt11} = {cbill_amt22} - {cbill_amt33} (TDS) \n"
                            #===
                            
                    ###frappe.throw(msg=f" chk point-111111 : {anote_string}||{cdoc_record} ",title='debug ' )           
                            
                            
                    #=========<<< End-A >>>=====================
                    #--- 
                    cum_spl_doctype = '' 
                    # spl_doctype = '' if cdoc_record.is_return == 0 else 'Goods Return'
                    spl_doctype = '' if cdoc_record.is_return == 0 or cdoc_record.is_return == None else 'Goods Return'
                    cum_spl_doctype = cum_spl_doctype + spl_doctype
                    #--- 
                    #if cvoucher_type == "Purchase Invoice" : 
                    #    spl_doctype = '' if cdoc_record.is_debit_note == 0 else 'Debit Note'
                    #    cum_spl_doctype = cum_spl_doctype + spl_doctype
                    if cvoucher_type == "Sales Invoice" : 
                        #spl_doctype = '' if cdoc_record.is_debit_note == 0 else 'Debit Note'
                        spl_doctype = '' if cdoc_record.is_debit_note == 0 else row.get('voucher_subtype')  # 15/07/2026: Changed on request of Bhomik
                        cum_spl_doctype = cum_spl_doctype + ' ' +spl_doctype
                    #--- 
                    if len(cum_spl_doctype)>0 : 
                        sub_voucher_type = cum_spl_doctype
                        if mfilt_vch_type_and_no :
                            vch_type_and_no = f"{mbold_on}{cum_spl_doctype}{mbold_off} V No :{mbold_on}{cvoucher_no}{mbold_off} \n "
                    #---
                    #anote_string = anote_string+f"Item Tot : {tmp1} Final : {tmp2} \n "
                    # mname = cdoc_record.name
                    #---                 
                    if cdoc_record and mshow_item_details == 1 :
                        mitems = []
                        anote_string = anote_string+ f"\n{mbold_on}Invoice Items Details : {mbold_off} <br> "  #----- blank row before Invoice Item details
                        
                        if m_child_item :
                            mitems = frappe.get_all(
                                        m_child_item,
                                        filters={
                                            "parent": ["in", mname ],
                                            "parenttype": cvoucher_type ,       
                                        },
                                        fields=[
                                            "parent",
                                            "item_name",
                                            "description" ,
                                            "base_net_amount",
                                        ],
                                        order_by="parent, idx",
                                    )                      
                         
                        # frappe.throw(msg=f" chk:1149 : {filters} ",title='debug ' )
                                                
                        for a in mitems:
                            item_name = a.item_name
                            item_name = '' if item_name is None else item_name[0:40]
                            anote_string = anote_string + f"{a.base_net_amount} => {item_name} \n"   

                    #---[Anote. 3] 18/07/2026 
                    mitems = []   
                    m_item_detail = m_item_detail + f"\n{mbold_on}Invoice Items Details : {mbold_off} <br> "
                    #=== 
                    # frappe.msgprint(msg=f" chk:1160 : {m_child_item} ",title='debug ' )
                    #---[Anote. 4] 18/07/2026 
                    if m_child_item :
                        mitems = frappe.get_all(
                                    m_child_item,
                                    filters={
                                        "parent": ["in", mname ],
                                        "parenttype": cvoucher_type ,       
                                    },
                                    fields=[
                                        "parent",
                                        "item_name",
                                        "description" ,
                                        "base_net_amount",
                                    ],
                                    order_by="parent, idx",
                                )                      
                    
                     
                                          
                    for a in mitems:
                        item_name = a.item_name
                        item_name = '' if item_name is None else item_name[0:40]
                        m_item_detail =m_item_detail + f"{a.base_net_amount} => {item_name} <br>"
                    #===                        
                            
                        
                #elif cvoucher_type == "Journal Entry" and cdoc_record.voucher_type != "Journal Entry" : 
                elif cvoucher_type == "Journal Entry" and cvoucher_type != "Journal Entry" : 
                    #tmp = '' if cdoc_record.voucher_type is None else cdoc_record.voucher_type
                    tmp = '' if cdoc_record.voucher_type is None else cvoucher_type
                    anote_string = anote_string+'\n Entry Type : <b>'+ tmp +'</b>'
        

        
                if (cvoucher_type == "Sales Invoice" or cvoucher_type == "Purchase Invoice") and ( mshow_taxes_details == 1 or mshow_tds == 1)  :
                    if cdoc_record and mshow_taxes_details == 1 :
                        anote_string = anote_string+ f"\n{mbold_on}Invoice Taxes Details{mbold_off} \n "  #----- blank row before Invoice Tax details
                        
                        # frappe.throw(msg=f" chk:1160-1178 :1199: : {m_child_tax} ",title='debug ' ) 
                        
                        # if cdoc_record.taxes :
                        if  m_child_tax :
                            mtaxes = frappe.get_all(
                                    m_child_tax,
                                    filters={
                                        "parent": ["in", mname],
                                        "parenttype": cvoucher_type ,       ###
                                    },
                                    fields=[
                                        "parent",
                                        "account_head",
                                        "description" ,
                                        "rate",
                                        "tax_amount",
                                        "base_tax_amount",
                                        "base_total",
                                    ],
                                    order_by="parent, idx",
                                ) 
                        #for b in cdoc_record.taxes:
                        for b in mtaxes:
                            anote_string = anote_string + f" {b.account_head} @{b.rate} ={b.tax_amount} \n"
                            
                            #---[Anote. 5] 18/07/2026  
                            if b.tax_amount :
                                m_tax_details = m_tax_details + f" {b.account_head} @{b.rate} ={b.tax_amount} \n"
                            #===
                            
                            if 'TDS' in b.account_head : 
                                ctds_rate = b.rate
                                ctds_amt = b.tax_amount
                                cbill_amt2 = round(b.base_total+b.tax_amount,0)
                
                #---[Anote. 6] 18/07/2026  
                if m_tax_details   :   
                    m_tax_details = m_tax_details + f"<br>{mbold_on}Invoice Taxes Details{mbold_off} :  "
                #===
                # frappe.msgprint(msg=f" tmp-1237 : {m_child_tax,row.get('voucher_no')} ",title='debug ' ) 
                
                #--- START 07/09/2026             
                if  m_child_tax and m_child_tax != 'India Compliance Taxes and Charges':
    #=== END 07/09/2026                
                    mtaxes = frappe.get_all(
                            m_child_tax,
                            filters={
                                "parent": ["in", mname],
                                "parenttype": cvoucher_type ,       ###
                            },
                            fields=[
                                "parent",
                                "account_head",
                                "description",
                                "rate",
                                "tax_amount",
                                "base_tax_amount",
                                "base_total",
                            ],
                            order_by="parent, idx",
                        ) 
    #--- START 07/09/2026                    
                elif m_child_tax and m_child_tax == 'India Compliance Taxes and Charges' :
                    mtaxes = frappe.get_all(
                            m_child_tax,
                            filters={
                                "parent": ["in", mname],
                                "parenttype": cvoucher_type ,       ###
                            },
                            fields=[
                                "parent",
                                "account_head",
                                "item_wise_tax_rates",
                                "rate",
                                "tax_amount",
                                #"base_tax_amount",
                                "base_total",
                            ],
                            order_by="parent, idx",
                        )       
#=== END 07/09/2026   
                
                # frappe.msgprint(msg=f" tmp-1236-1258 : {m_child_tax,row.get('voucher_no')} ",title='debug ' ) 
                    
                for b in mtaxes:
                    #---[Anote. 7] 18/07/2026  
                    m_tax_details = m_tax_details + f"<br> {b.account_head} @{b.rate} ={b.tax_amount} \n"
                    #===
                    if 'TDS' in b.account_head : 
                        ctds_rate = b.rate
                        ctds_amt = b.tax_amount
                        cbill_amt2 = round(b.base_total+b.tax_amount,0)            
                
                if cvoucher_type == "Purchase Invoice" and mshow_tds == 1 :
                    anote_string = anote_string + f"\n TDS Cat : {cdoc_record.tax_withholding_category} \n "
                    
                #---[Anote. 8] 18/07/2026    
                if  cdoc_record.tax_withholding_category :               
                    m_tds_detail = m_tds_detail + f"\n TDS Cat : {cdoc_record.tax_withholding_category} \n "    
                #===
            
                if cvoucher_type == "Payment Entry":
                    if cdoc_record.payment_type == 'Receive' : 
                        if mfilt_vch_type_and_no :
                            vch_type_and_no = f"{mbold_on}Receipt Entry{mbold_off} V No :{mbold_on}{cvoucher_no}{mbold_off} \n "
                        sub_voucher_type = 'Receipt Entry'
                    #--- 
                    anote_string = anote_string + f"{cdoc_record.payment_type}, Mode : {cdoc_record.mode_of_payment}, \n \
                                                    Chq No : {cdoc_record.reference_no}, Chq Dt : {cdoc_record.reference_date} \n"     #Cheque No & Date : reference_no, reference_date
                    #---[Anote. 9] 18/07/2026   
                    if cdoc_record.payment_type :          
                        m_payment_receive = m_payment_receive + f"{cdoc_record.payment_type}, Mode : {cdoc_record.mode_of_payment}, \n \
                                                    Chq No : {cdoc_record.reference_no}, Chq Dt : {cdoc_record.reference_date} \n"  
                    #===
                
                ###02 New Development 11/09/2024 =============================================================================                   
                
                if cvoucher_type == 'Pay' or cvoucher_type == 'Receive' :
                    mref_no='' if mref_no is None else mref_no
                    mchk_ref_no='' if mchk_ref_no is None else mchk_ref_no
                    mref_no = mref_no+'    '+mchk_ref_no
                    mref_date = mchk_ref_dt
                ###02 28/11/2024
                if row.get('voucher_type') == 'Journal Entry'  :
                    mref_no = '' if mjv_ref_no == None else mjv_ref_no
                    mref_date = mjv_ref_dt 
                ###02 28/11/2024
                #print("ln-949",mref_date)
                ###02 END 11/09/2024 =============================================================================          
                
                
                #tmp = cdoc_record.tot_amount
                tmp_account = ''
                tmp_account_name = ''
                tmp_credit =  0
                tmp_debit  = 0
                tmp_owner = ''
                tmp_creation = ''
                #---- 
                if mshow_posting_details == 1 or mshow_data_audit == 1 : 
                    #sql_gl_entry = f"select account,credit,debit,date_format(creation,'%d-%b-%y') as creation,owner from `tabGL Entry` where voucher_type='{cvoucher_type}' and voucher_no = '{cvoucher_no}' "
                    sql_gl_entry = f"select account,{mcredit},{mdebit},date_format(creation,'%d-%b-%y') as creation,owner from `tabGL Entry` where voucher_type='{cvoucher_type}' and voucher_no = '{cvoucher_no}' "
                    
                    # frappe.throw(msg=f" tmp-1301 : {sql_gl_entry} ",title='debug ' ) 
                    
                    gl_entry_recordset = frappe.db.sql(sql_gl_entry, as_dict=True)
                    if mshow_posting_details == 1 : 
                        anote_string = anote_string+ f"{mbold_on}GL Posting Details{mbold_off}  "  #----- blank row before GL Posting details
                    
                    
                        
                    for row_gl in gl_entry_recordset : 
                        tmp_account = row_gl.get('account')
                        tmp_account_name = hns.hns_mn(tmp_account,'Account')
                        tmp_credit =  row_gl.get('credit')
                        tmp_debit  = row_gl.get('debit')
                        tmp_owner = row_gl.get('owner')
                        tmp_creation = f"{row_gl.get('creation')}"[0:16]
                        #---- 
                        tmp_amt = f"{tmp_credit} (Cr)" if tmp_debit == 0 else f"{tmp_debit} (Dr)"
                        if mshow_posting_details == 1 : 
                            anote_string = anote_string+ f"\n Amt: {tmp_amt} =>{tmp_account_name}  " 
                        if mshow_data_audit == 1 : 
                            anote_string = anote_string+ f"\n By :{tmp_owner} On: {tmp_creation}  " 

                            
                
                #---[Anote. 10] 18/07/2026 
                sql_gl_entry = f"select account,{mcredit},{mdebit},date_format(creation,'%d-%b-%y') as creation,owner from `tabGL Entry` where voucher_type='{cvoucher_type}' and voucher_no = '{cvoucher_no}' "
                gl_entry_recordset = frappe.db.sql(sql_gl_entry, as_dict=True)
                m_gl_posting_detail = m_gl_posting_detail + f"{mbold_on}GL Posting Details{mbold_off} : <br>  "
                #===
                
                for row_gl in gl_entry_recordset : 
                    tmp_account = row_gl.get('account')
                    tmp_account_name = hns.hns_mn(tmp_account,'Account')
                    tmp_credit =  row_gl.get('credit')
                    tmp_debit  = row_gl.get('debit')
                    tmp_owner = row_gl.get('owner')
                    tmp_creation = f"{row_gl.get('creation')}"[0:16]
                    #---- 
                    tmp_amt = f"{tmp_credit} (Cr)" if tmp_debit == 0 else f"{tmp_debit} (Dr)"
                    #---[Anote. 11] 18/07/2026 
                    m_gl_posting_detail = m_gl_posting_detail + f"\n Amt: {tmp_amt} =>{tmp_account_name} <br> " 
                    #===   
                    #---[Anote. 12] 18/07/2026 
                    m_gl_audit = m_gl_audit + f"\n By :{tmp_owner} On: {tmp_creation}  " 
                    #===  
                            
                            
                #------ 
                tmp_rmk = '' if 'No Remarks' in  tmp_rmk else tmp_rmk
                if len(tmp_rmk)>0  : 
                    anote_string = anote_string+f"\n {mbold_on}Remarks{mbold_off} \n "+tmp_rmk
                    
                    #---[Anote. 13] 18/07/2026 
                    if tmp_rmk :
                        m_remarks = m_remarks + f"\n {mbold_on}Remarks{mbold_off} \n "+(tmp_rmk or '' )
                    #===
                    
                #----- 
                anote_string = hns.format_html(anote_string,width=0)
                anote_string = vch_type_and_no+anote_string
                
                #---[Anote. 14] 18/07/2026   
                if vch_type_and_no  :       
                    m_vch_type_and_no = vch_type_and_no or ''     
                #===
                
                 
                
                mref_date = frappe.utils.formatdate(mref_date, "dd-mm-yy")
                mtax_amt = frappe.db.get_value('Advance Taxes and Charges',{'parent':cdoc_record.name,'account_head':('like','TDS%')},'tax_amount') if frappe.db.get_value('Advance Taxes and Charges',{'parent':cdoc_record.name,'account_head':('like','TDS%')},'tax_amount') else 0
                
                if row.get('voucher_type') == 'Payment Entry' and mtax_amt>0  :          # frappe.db.get_value('Advance Taxes and Charges',{'parent':cdoc_record.name,'account_head':('like','TDS%')},'tax_amount') > 0 :
                    mtds_amt = frappe.db.get_value('Advance Taxes and Charges',{'parent':cdoc_record.name,'account_head':('like','TDS%')},'tax_amount')     
                    mtds_on = frappe.db.get_value('Advance Taxes and Charges',{'parent':cdoc_record.name,'account_head':('like','TDS%')},'base_total')      
                    mtds_ac_head = frappe.db.get_value('Advance Taxes and Charges',{'parent':cdoc_record.name,'account_head':('like','TDS%')},'account_head')       
                    mbill_amt = cdoc_record.paid_amount
                    anote_string = anote_string +'\n <br> <b>TDS Details: </b>'+ str(mtds_on) + ' = ' + str(mbill_amt) + ' - ' + str(mtds_amt) + '(TDS)  =>' + mtds_ac_head + '<br>'
                    
                    #---[Anote. 15] 18/07/2026    
                    if mtds_amt :
                        m_tds_details = m_tds_details + '\n <br> <b>TDS Details: </b>'+ (str(mtds_on) or '') + ' = ' + (str(mbill_amt) or '') + ' - ' + (str(mtds_amt) or '' ) + '(TDS)  =>' + (mtds_ac_head or '' ) + '<br>'
                    #===                
                    
                    ctds_amt = ctds_amt + mtds_amt
        
                
                if 'TDS' not in row.get('against')    :
                    ctds_amt = 0
        
                
        
                #=== Start 09&10 /06/2025 =================================================================================================================================
                # START : this part is for Script report only
                
                if anote_string and mshow_user_remarks == 1 and cdoc_record.user_remark :       
                    anote_string = anote_string +'<br><b>Remark:</b>'+cdoc_record.user_remark
                    
                #---[Anote. .16] 18/07/2026  
                if cdoc_record.user_remark :                  
                    m_user_remark = m_user_remark + '<br><b> :</b>'+(cdoc_record.user_remark or '' )
                #===    
                    
                if anote_string and mshow_hns_notes == 1 and cdoc_record.custom_hns_notes : 
                    anote_string = anote_string +'<br><b>Remark:</b>'+cdoc_record.custom_hns_notes

                #---[Anote. 17] 18/07/2026     
                if cdoc_record.custom_hns_notes :           
                    m_hns_notes = m_hns_notes + '<br><b>Hns Notes:</b>'+(cdoc_record.custom_hns_notes or '')
                #===       
                
        
                if anote_string and mshow_standard_remarks == 1 and cdoc_record.remarks :
                    anote_string = anote_string +'<br><b>Remarks:</b>'+cdoc_record.remarks
                
                #---[Anote. 18] 18/07/2026 
                if cdoc_record.remarks : 
                    m_standard_remarks = m_standard_remarks + '<br><b>Remarks:</b>'+(cdoc_record.remarks or '' )
                #===                
                    
                if anote_string and mshow_standard_remarks == 1 and cdoc_record.remark :
                    anote_string = anote_string +'<br><b>Remark:</b>'+cdoc_record.remark

                #---[Anote. 19] 18/07/2026  
                if cdoc_record.remark :
                    m_standard_remark = m_standard_remark + '<br><b>Remark:</b>'+(cdoc_record.remark or '')
                #===
                    
                if anote_string and mshow_hns_doc_remark == 1 and mhnsdrem :    
                    anote_string = anote_string +'<br><b>Remark:</b>'+mhnsdrem  

                #---[Anote. 20] 18/07/2026  
                if m_hns_doc_remark :
                    m_hns_doc_remark = m_hns_doc_remark + '<br> : '+(mhnsdrem  or '')                
                #===                
                    
                    
                # END : this part is for Script report ony  
                #---13/08/2025
                
                if row.get('voucher_type') == 'Sales Invoice' :
                    mpo_no_date = frappe.db.get_value('Sales Invoice',row.get('voucher_no'),['po_no','po_date'])
                    m_bil_ship_addr = frappe.db.get_value('Sales Invoice',row.get('voucher_no'),['customer_address','shipping_address_name'])

                    if mshow_pono_dat and mpo_no_date[0] :
                        anote_string = anote_string + '<br>PO No : '+mpo_no_date[0]
                        
                    #---[Anote. 21] 18/07/2026 
                    if mpo_no_date[0] :
                        m_po_no = m_po_no + '<br>PO No : '+(mpo_no_date[0] or '')
                    #===                    
                        
                    if mshow_pono_dat and mpo_no_date[1] :
                        anote_string = anote_string + ' PO Date : ' +str(mpo_no_date[1])
                        
                    #---[Anote. 22] 18/07/2026  
                    if mpo_no_date[1] :
                        m_po_date = m_po_date + ' PO Date : ' +str(mpo_no_date[1] or '' )
                    #===                    

                    if mshow_billto_shipto and m_bil_ship_addr[0] :
                        anote_string = anote_string + '<br>Bill To : '+m_bil_ship_addr[0]
                        
                    #---[Anote. 23] 18/07/2026  
                    if m_bil_ship_addr[0] :
                        m_bill_to_address = m_bill_to_address + '<br>Bill To : '+(m_bil_ship_addr[0] or '')
                    #===                    
                        
                    if mshow_billto_shipto and m_bil_ship_addr[1] :
                        anote_string = anote_string + '<br>Ship To : '+m_bil_ship_addr[1]    
                        
                    #---[Anote. 24] 18/07/2026  
                    if m_bil_ship_addr[1] : 
                        m_ship_to_address = m_ship_to_address + '<br>Ship To : '+(m_bil_ship_addr[1] or '')
                    #===                    
                
                     
            #---         
                #---START 01/102026 
                if row.get('voucher_type') == "Bill of Entry" :
                    ma_vno = row.get('voucher_no')
                    mref_no = frappe.db.get_value("Bill of Entry",ma_vno,"bill_of_entry_no")
                    ma_vno = ""
                #===END 01/10/2026
                
                # frappe.msgprint(msg=f" chk point-1591 :{mref_no}||{row.get('voucher_type')}|{row.get('voucher_no')} ",title='debug ' )    
                    
                #=== End 09/06/2025 =================================================================================================================================
                row.update({'anote':anote_string,'tds_rate':ctds_rate,'tds_amt':ctds_amt,'sub_voucher_type':sub_voucher_type,'ref_link':cref_link,'total_bill_amt':cbill_amt2,'ref_no':mref_no,'ref_date':mref_date,'entry_mode':mentry_mode})                  
                tot_tds_amt= tot_tds_amt+ctds_amt  
                
                # frappe.msgprint(msg=f" chk point-1513 :{mref_no} ",title='debug ' ) 
            #===

            ###=== START Updation 28/10/2024 for new fields =========================================================
                mvoucher_type= row.get('voucher_type')
                mvoucher_no= row.get('voucher_no')
        
            #---To change on 10/05/2025
                
                if  mvoucher_type :
                    mmeta = frappe.get_meta(mvoucher_type)
                    mfields = [df.fieldname for df in mmeta.fields if df.fieldname]
                    
                if mvoucher_type and 'custom_hns_notes' in mfields :            
                #if mvoucher_type and (mvoucher_no == 'Purchase Receipt' or mvoucher_no == 'Sales Invoice' or mvoucher_no == 'Purchase Invoice' or mvoucher_no == 'Journal Entry' or mvoucher_no == 'GL Entry' or mvoucher_no == 'Delivery Note' or mvoucher_no == 'Payment Entry') :
                    mhns_notes= frappe.db.get_value(mvoucher_type,mvoucher_no,'custom_hns_notes')   
                
                
            #---
                if row.get('voucher_type') and mfilt_doctype=='Supplier':
        
                    mmeta = frappe.get_meta(row.get('voucher_type'))
                    if  'Journal Entry' in row.get('voucher_type') and mmeta.has_field("custom_linked_tds_invoice_type"):                        
                        mcustom_linked_tds_invoice_type= frappe.db.get_value(mvoucher_type,mvoucher_no,'custom_linked_tds_invoice_type')    
                        mcustom_linked_tds_invoice= frappe.db.get_value(mvoucher_type,mvoucher_no,'custom_linked_tds_invoice')  
                    
                    
                    mbill_no =''        
                    if  mmeta.has_field("custom_linked_tds_invoice_type") and mcustom_linked_tds_invoice_type and mcustom_linked_tds_invoice :
                        if row.get('voucher_type') == 'Purchase Invoice' :
                            mbill_no= frappe.db.get_value(mcustom_linked_tds_invoice_type,mcustom_linked_tds_invoice,"bill_no")
                        if row.get('voucher_type') == 'Sales Invoice' :
                            mbill_no= frappe.db.get_value(mcustom_linked_tds_invoice_type,mcustom_linked_tds_invoice,"custom_bill_no")  
        
                            if  mbill_no :                  
                                row.update({'tds_ref_no':mbill_no})
                                manote= row.get('anote')+' Tds Ref: '+mbill_no
                                row.update({'anote':manote})
            ###=== END Updation 28/10/2024 for new fields =========================================================        
                
                
                #---[Anote. 99] 18/07/2026 
                manote_filter = frappe.db.get_value("Hns Report Choice Details",{'variant':mfilt_repo_id},'report_parameters')
                manote_filter_chk = manote_filter
                if manote_filter :
                    manote_filter = manote_filter.replace('anote=','')
                    manote_filter = manote_filter.split("~")
                    n=0
                    m=len(manote_filter)
                    
                    # frappe.msgprint(msg=f" chk:0000-0 : {m,n}||{manote_filter}||{(manote_filter_chk)} ",title='debug ' ) 
                    
                    
                    if manote_filter and 'anote=' in manote_filter_chk :
                        manote=''
                        while n<m :
                            
                            # frappe.msgprint(msg=f" chk:0000-1 : {m,n}||{manote_filter}||{(manote_filter_chk)} ",title='debug ' ) 
                            ##frappe.msgprint(msg=f" chk:0000-0 : {manote} ",title='debug ' )
                            ##match manote_filter[n] :
                            
                            if manote_filter[n].strip() == 'm_payment_receive' :
                            #case 'm_payment_receive' :
                                m_payment_receive = m_payment_receive.replace('<br>','')
                                m_payment_receive = m_payment_receive.replace('\n','')
                                manote = "\n"+ manote + (('<b>Payment Receive</b> :' + m_payment_receive + '<br>') if m_payment_receive else '')
                            
                            if manote_filter[n].strip() == 'm_gl_posting_detail' :
                            #case 'm_gl_posting_detail' :
                                #m_gl_posting_detail = m_gl_posting_detail.replace('<br>','')
                                #m_gl_posting_detail = m_gl_posting_detail.replace('\n','')    
                                manote = manote + ((m_gl_posting_detail) if m_gl_posting_detail else '')
                                
                            if manote_filter[n].strip() == 'm_gl_audit' :
                            #case 'm_gl_audit' :
                                m_gl_audit = m_gl_audit.replace('<br>','')
                                m_gl_audit = m_gl_audit.replace('\n','')  
                                manote = "\n"+ manote + (('<b>Audit </b> :' + m_gl_audit + '<br>') if m_gl_audit else '')
                            
                            if manote_filter[n].strip() == 'm_vch_type_and_no' :  
                            #case 'm_vch_type_and_no' : 
                                m_vch_type_and_no = m_vch_type_and_no.replace('<br>','')
                                m_vch_type_and_no = m_vch_type_and_no.replace('\n','') 
                                manote =  manote + (('<b>Voucher </b> :' + m_vch_type_and_no + '<br>') if m_vch_type_and_no else '')
                            
                            if manote_filter[n].strip() == 'm_tds_details' :  
                            #case 'm_tds_details' : 
                                m_tds_details = m_tds_details.replace('<br>','')
                                m_tds_details = m_tds_details.replace('\n','')
                                manote = "\n"+ manote + (('<b>Voucher </b> :' + m_tds_details + '<br>') if m_tds_details else '')
                            
                            if manote_filter[n].strip() == 'm_user_remark' : 
                            #case 'm_user_remark' : 
                                m_user_remark = m_user_remark.replace('<br>','')
                                m_user_remark = m_user_remark.replace('\n','') 
                                manote = "\n"+ manote + (('<b>User Remarks </b>' + m_user_remark + '<br>') if m_user_remark else '')
                            
                            if manote_filter[n].strip() == 'm_standard_remarks' :  
                            #case 'm_standard_remarks' : 
                                m_standard_remarks = m_standard_remarks.replace('<br>','')
                                m_standard_remarks = m_standard_remarks.replace('\n','') 
                                manote = "\n"+ manote + ((m_standard_remarks + '<br>') if m_standard_remarks else '')
                                
                            if manote_filter[n].strip() == 'm_standard_remark' :     
                            #case 'm_standard_remark' : 
                                m_standard_remark = m_standard_remark.replace('<br>','')
                                m_standard_remark = m_standard_remark.replace('\n','') 
                                manote = "\n"+ manote + ((m_standard_remark + '<br>') if m_standard_remark else '')
                            
                            # frappe.msgprint(msg=f" chk:0000-2 : {m,n}||{manote_filter[n]}||{manote_filter}||{(manote_filter_chk)} ",title='debug ' ) 
                            
                            if manote_filter[n].strip() == "m_hns_doc_remark" :                                 
                            #case 'm_hns_doc_remark' :  
                                m_hns_doc_remark = m_hns_doc_remark.replace('<br>','')
                                m_hns_doc_remark = m_hns_doc_remark.replace('\n','')    
                                manote = "\n"+ manote + (('<b>Doc Remark </b>' + m_hns_doc_remark + '<br>') if m_hns_doc_remark else '')
                                
                                
                                                                                             
                                
                            if manote_filter[n].strip() == 'm_po_no' :   
                            #case 'm_po_no' : 
                                m_po_no = m_po_no.replace('<br>','')
                                m_po_no = m_po_no.replace('\n','')  
                                manote = "\n"+ manote + (('<b>PO No. </b> :' + m_po_no + '<br>') if m_po_no else '')
                            
                            if manote_filter[n].strip() == 'm_po_date' :    
                            #case 'm_po_date' :
                                m_po_date = m_po_date.replace('<br>','')
                                m_po_date = m_po_date.replace('\n','') 
                                manote = "\n"+ manote + (('<b>PO Dt. </b> :' + m_po_date + '<br>') if m_po_date else '')
                            
                            if manote_filter[n].strip() == 'm_bill_to_address' :    
                            #case 'm_bill_to_address' :    
                                m_bill_to_address = m_bill_to_address.replace('<br>','')
                                m_bill_to_address = m_bill_to_address.replace('\n','')
                                manote = "\n"+ manote + (('<b>Bill To </b> :' + m_bill_to_address + '<br>') if m_bill_to_address else '')
                            
                            if manote_filter[n].strip() == 'm_ship_to_address' :    
                            #case 'm_ship_to_address' : 
                                m_ship_to_address = m_ship_to_address.replace('<br>','')
                                m_ship_to_address = m_ship_to_address.replace('\n','')
                                manote = "\n"+ manote + (('<b>Ship To </b> :' + m_ship_to_address + '<br>') if m_ship_to_address else '')
                            
                            if manote_filter[n].strip() == 'm_hns_notes' :  
                            #case 'm_hns_notes' : 
                                m_hns_notes = m_hns_notes.replace('<br>','')
                                m_hns_notes = m_hns_notes.replace('\n','')
                                manote = "\n"+ manote + ((m_hns_notes + '<br>') if m_hns_notes else '')
                                
                            if manote_filter[n].strip() == 'm_entry_type' :  
                            #case 'm_entry_type' :  
                                m_entry_type = m_entry_type.replace('<br>','')
                                m_entry_type = m_entry_type.replace('\n','')           
                                manote = "\n"+ manote + ((m_entry_type + '<br>') if m_entry_type else '')

                            if manote_filter[n].strip() == 'm_item_detail' :  
                                #m_item_detail = m_item_detail.replace('<br>','')
                                #m_item_detail = m_item_detail.replace('\n','')           
                                manote =manote + ((m_item_detail) if m_item_detail else "")

                            if manote_filter[n].strip() == 'm_referance' :  
                                m_referance = m_referance.replace('<br>','')
                                m_referance = m_referance.replace('\n','')           
                                manote =manote + (("<b>Referance</b> : "+m_referance) if m_referance else "")                            

                            if manote_filter[n].strip() == 'm_tax_details' :  
                                #m_tax_details = m_tax_details.replace('<br>','')
                                #m_tax_details = m_tax_details.replace('\n','')           
                                manote =manote + ((m_tax_details) if m_tax_details else "")                                
                                
                            """
                            manote = (('<b><span style="color:red;">m_referance</span></b> :' + m_referance + '<br>') if m_referance else '') \
                                + (('<b><span style="color:red;">m_tds_detail</span></b> :' + m_tds_detail + '<br>') if m_tds_detail else '') \
                                + (('<b><span style="color:red;">m_item_detail</span></b> :' + m_item_detail + '<br>') if m_item_detail else '') \
                                + (('<b><span style="color:red;">m_tax_details</span></b> :' + m_tax_details + '<br>') if m_tax_details else '') \
                                + (('<b><span style="color:red;">m_payment_receive</span></b> :' + m_payment_receive + '<br>') if m_payment_receive else '') \
                                + (('<b><span style="color:red;">m_gl_posting_detail</span></b> :' + m_gl_posting_detail + '<br>') if m_gl_posting_detail else '') \
                                + (('<b><span style="color:red;">m_gl_audit</span></b> :' + m_gl_audit + '<br>') if m_gl_audit else '') \
                                + (('<b><span style="color:red;">m_vch_type_and_no</span></b> :' + m_vch_type_and_no + '<br>') if m_vch_type_and_no else '') \
                                + (('<b><span style="color:red;">m_tds_details</span></b> :' + m_tds_details + '<br>') if m_tds_details else '') \
                                + (('<b><span style="color:red;">m_user_remark</span></b> :' + m_user_remark + '<br>') if m_user_remark else '') \
                                + (('<b><span style="color:red;">m_standard_remark</span></b> :' + m_standard_remark + '<br>') if m_standard_remark else '') \
                                + (('<b><span style="color:red;">m_hns_doc_remark</span></b> :' + m_hns_doc_remark + '<br>') if m_hns_doc_remark else '') \
                                + (('<b><span style="color:red;">m_po_no</span></b> :' + m_po_no + '<br>') if m_po_no else '') \
                                + (('<b><span style="color:red;">m_po_date</span></b> :' + m_po_date + '<br>') if m_po_date else '') \
                                + (('<b><span style="color:red;">m_bill_to_address</span></b> :' + m_bill_to_address + '<br>') if m_bill_to_address else '') \
                                + (('<b><span style="color:red;">m_ship_to_address</span></b> :' + m_ship_to_address + '<br>') if m_bill_to_address else '') \
                                + (('<b><span style="color:red;">m_hns_notes</span></b> :' + m_hns_notes + '<br>') if m_hns_notes else '')  \
                                + (('<b><span style="color:red;">m_entry_type</span></b> :' + m_entry_type + '<br>') if m_entry_type else '')                    
                                    
                            # manote = (row.get('anote') or '').replace('\x00', '')
                            # manote1 = manote.lstrip('\r\n')
                            # # manote = (row.get('anote') or '').replace('\n', '')
                            """
                            row.update({'anote':manote})
                            n=n+1
                        
                manote=''
                m_payment_receive = ''
                m_payment_receive = ''
                m_gl_posting_detail = ''
                m_gl_audit = ''
                m_gl_audit = '' 
                m_vch_type_and_no = ''
                m_vch_type_and_no = '' 
                m_tds_details = ''
                m_tds_details = ''
                m_user_remark = ''
                m_user_remark = ''
                m_standard_remarks = ''
                m_standard_remarks = '' 
                m_standard_remark = ''
                m_standard_remark = ''
                m_hns_doc_remark = ''
                m_hns_doc_remark = ''  
                m_po_no = ''
                m_po_no = '' 
                m_po_date = ''
                m_po_date = ''
                m_bill_to_address = ''
                m_bill_to_address = ''
                m_ship_to_address = ''
                m_ship_to_address = ''
                m_hns_notes = ''
                m_hns_notes = ''
                #===        
            
                
            
                #==============================================================================================================  
                
                
            # frappe.msgprint(msg=f"chk:1111:-757-1776 = {report_data}",title='debug' )
            
            ###--- 22/03/2024 and 26/03/2024
            whr_pl_ac = f" and posting_date< '{mfilt_fdat}' "
            whr7 = f" '{mfilt_fdat}' "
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
            whr_opn_dt = f" and posting_date>='{yr_opn_dt}' "
            ###===============<<< END Finding Opening Date for given Period >>>================================
            whr_ob_all =  f" and  (posting_date  < '{mfilt_fdat}' or report_type='Yes')"
            
            ###===============<<< START Finding Last accounting Year's Last Date for given Period >>>================================
            #flt_opn_dt=f" and posting_date>=DATE_ADD('{yr_opn_dt}', INTERVAL -1 DAY) and posting_date<=DATE_ADD('{yr_opn_dt}', INTERVAL -1 DAY) "
            #flt_opn_dt=f" and posting_date>=DATE_ADD('{yr_opn_dt}', INTERVAL -1 DAY) and posting_date<'{yr_opn_dt}' "
            flt_opn_dt=f" and is_opening='Yes' and posting_date < '{mfilt_billtran_date}' "
            ###===============<<< END Finding Last accounting Year's Last Date for given Period >>>================================
            rep_typ=''
            #for row in report_data  : #NOTE:- shifted at ln-
            #        rep_typ=row.get('report_type')
            #if rep_typ == '' and (mfilt_doctype=='Customer' or mfilt_doctype=='Supplier' or mfilt_doctype=='Employee'):
            #    rep_typ = 'Balance Sheet'
        
            ###==============================================================================================================
            ###--- Start OB 
            ###==============================================================================================================
            if mfilt_billtran == 0  :
                if rep_typ == 'Balance Sheet' :
                    sql_opening1  =  f"Select sum(debit) debit, sum(credit) credit from \
                                        (SELECT sum(case when (M.report_type='Balance Sheet' or \
                                        T.party_type in('Supplier','Customer')) "+whr_pl_ac+f" then {mdebit} else 0 end) as debit \
                                        ,sum(case when (M.report_type='Balance Sheet' or T.party_type in('Supplier','Customer')) \
                                        "+whr_pl_ac+f" then {mcredit} else 0 end) as credit \
                                        "+ mfrom +mjoin+ where_open+ "  ) xyz "
                                        
                    ###================= START OF COMMENT =======================================
                    #sql_opening1  =  "Select sum(debit) debit, sum(credit) credit from \
                    #                   (SELECT sum(case when (M.report_type='Balance Sheet' or T.party_type in('Supplier','Customer')) "+whr_pl_ac+" then debit else 0 end) as debit \
                    #                   ,sum(case when (M.report_type='Balance Sheet' or T.party_type in('Supplier','Customer')) "+whr_pl_ac+" then credit else 0 end) as credit \
                    #                   "+ mfrom +mjoin+ where_open+ "  ) xyz "
                    #                   union all \
                    #                   SELECT sum(case when M.report_type='Balance Sheet' then debit else 0 end) as debit, \
                    #                   sum(case when M.report_type='Balance Sheet' then credit else 0 end) as credit " \
                    #                   + mfrom+ mjoin +" where 1=1 and "+ where1 + where2 + where4+ "  ) xyz "
                    #  
                    ###================= END OF COMMENT =======================================
                    sql_opening = sql_opening1
                if rep_typ != 'Balance Sheet' :
                    sql_opening2  =  f"Select sum(debit) debit, sum(credit) credit from \
                                        (SELECT sum(case when M.report_type='Profit and Loss' "+whr_opn_dt +whr_pl_ac +f" then {mdebit} \
                                        when M.report_type='Balance Sheet' "+whr_pl_ac+f" then {mdebit} else 0 end) as debit \
                                        ,sum(case when M.report_type='Profit and Loss' "+whr_opn_dt  +whr_pl_ac +f" then {mcredit} \
                                        when M.report_type='Balance Sheet' "+whr_pl_ac+f" then {mcredit} else 0 end) as credit \
                                        "+ mfrom +mjoin+ where_open +"   \
                                        ) xyz"        
                    sql_opening = sql_opening2
        ### START Update 21/09/2024 ================================================================
            elif mfilt_billtran == 1  :
                if rep_typ == 'Balance Sheet' :
                        sql_opening3  =   f"Select sum(debit) debit,sum(credit) credit from ( \
                                            SELECT sum(case when M.report_type='Balance Sheet' then {mdebit} else 0 end) as debit, \
                                            sum(case when M.report_type='Balance Sheet'then {mcredit} else 0 end) as credit \
                                            "+ mfrom+ mjoin + where_open+whr_opn_dt  +f"    \
                                            union all \
                                            select sum(case when M.report_type='Balance Sheet' then {mdebit} else 0 end) as debit, \
                                            sum(case when M.report_type='Balance Sheet' then {mcredit} else 0 end) as credit \
                                            "+ mfrom+ mjoin + f" where 1=1 "+where4+ \
                                            flt_opn_dt+ "  ) xyz" 
                        
                        sql_opening = sql_opening3
                if rep_typ != 'Balance Sheet' :           
                    
                    sql_opening4  =   f"Select sum(debit) debit,sum(credit) credit from ( \
                                        SELECT sum(case when M.report_type='Profit and Loss' "+whr_opn_dt +whr_pl_ac +\
                                        f" then {mdebit} else 0 end) as debit, \
                                        sum(case when M.report_type='Profit and Loss' "+whr_opn_dt +whr_pl_ac +f" then {mcredit}  \
                                        else 0 \
                                        end) as credit \
                                        "+ mfrom+ mjoin + where_open + flt_opn_dt+ \
                                        f"   \
                                        union all \
                                        select sum(case when M.report_type='Profit and Loss' "+whr_opn_dt +whr_pl_ac +f" then {mdebit} \
                                        else 0 end) as debit, \
                                        sum(case when M.report_type='Profit and Loss' "+whr_opn_dt +whr_pl_ac +f" then {mcredit} else 0 \
                                        end) as credit \
                                        "+ mfrom+ mjoin + where_open + \
                                        f" and "+ whr7+f" >= "+ yr_opn_dt+ f"   ) xyz" 
                    sql_opening = sql_opening4          
        ### END Update 21/09/2024 ==================================================================
        
        
        
            
        
            ###frappe.msgprint(msg=f"data-111 = {sql_opening}",title='debug' ) 
            ###---
            opening_data = frappe.db.sql(sql_opening, as_dict=True)         
        
            op_debit=0
            op_credit=0
            ###--- 22/03/2024 ---
            for row in  opening_data : 
                op_debit= 0 if row.get('debit') is None else row.get('debit')
                op_credit= 0 if row.get('credit') is None else row.get('credit')
        
            ###--- end ---    
            
            
            debit_bal = op_debit-op_credit if op_debit>op_credit else 0
            credit_bal = op_credit-op_debit if op_credit>op_debit  else 0
            #---- 
            opening_bal = [{'against':mbold_on+'Opening Balance =>'+mbold_off,'debit':debit_bal,'credit':credit_bal}]
            #--- 09/04/2026
            opening_bal1 = [{'against':mbold_on+'Opening Balance : '+mbold_off,'debit':debit_bal,'credit':credit_bal}]
            #===            
            #------
            #--- Old Closing Calculation
            #sql_closing  =  "SELECT sum(debit) as debit,sum(credit) as credit "+ mfrom + where_close +  " order by "+order_by
            #---Totals from begining
            #sql_closing  =  "SELECT sum(debit) as debit,sum(credit) as credit "+ mfrom + mjoin_flts + mjoin_fltc + where_close +   " order by "+order_by
            ###=======================================================================
            ###--- CB
            ###=======================================================================
            #---New Closing calculation 04/02/2024 AKB updated on 22/03/2024
            sql_closing1 = ''
            if mfilt_billtran == 0  :
                # print("Line No 719 : ",sql_report_data_for_closing)
                if rep_typ == 'Balance Sheet' :
                    sql_closing1  =  "Select sum(debit) debit, sum(credit) credit from \
                                        (select (case when debit > credit then debit-credit else 0 end) debit,\
                                                (case when credit > debit then credit-debit else 0 end) credit \
                                        from    \
                                        (" + sql_opening1 +") xxx \
                                        union all select sum(debit) debit,sum(credit) as credit from("\
                                        +sql_report_data_for_closing +") xyy ) xyz "
        
                    sql_closing = sql_closing1
                if rep_typ != 'Balance Sheet' :
                    sql_closing2  =  "Select sum(debit) debit, sum(credit) credit from \
                                        (select (case when debit > credit then debit-credit else 0 end) debit,\
                                                (case when credit > debit then credit-debit else 0 end) credit \
                                        from    \
                                        (" + sql_opening2 +") xxx \
                                        union all select sum(debit) debit,sum(credit) as credit from("\
                                        +sql_report_data_for_closing +") xyy ) xyz "
                    sql_closing = sql_closing2
        
            elif mfilt_billtran == 1  :
                if rep_typ == 'Balance Sheet' :
                    sql_closing3  =   "Select sum(debit) debit, sum(credit) credit from \
                                        (select (case when debit > credit then debit-credit else 0 end) debit,\
                                                (case when credit > debit then credit-debit else 0 end) credit \
                                        from    \
                                        (" + sql_opening3 +") xxx \
                                        union all select sum(debit) debit,sum(credit) as credit from("\
                                        +sql_report_data_for_closing +") xyy ) xyz "
                    sql_closing = sql_closing3
                if rep_typ != 'Balance Sheet' :           
                    sql_closing4  =    "Select sum(debit) debit, sum(credit) credit from \
                                        (select (case when debit > credit then debit-credit else 0 end) debit,\
                                                (case when credit > debit then credit-debit else 0 end) credit \
                                        from    \
                                        (" + sql_opening4 +") xxx \
                                        union all select sum(debit) debit,sum(credit) as credit from("\
                                        +sql_report_data_for_closing +") xyy ) xyz "
                    sql_closing = sql_closing4 
            
            # print("Line No 756 : ",sql_closing)
            closing_data = frappe.db.sql(sql_closing, as_dict=True)
        
            #---- 
            cl_debit=0
            cl_credit=0
            for row in  closing_data : 
                cl_debit= 0 if row.get('debit') is None else row.get('debit')
                cl_credit= 0 if row.get('credit') is None else row.get('credit')
        
            row.update({'account':'Totals'})
            debit_bal = cl_debit-cl_credit if cl_debit>cl_credit else 0
            credit_bal = cl_credit-cl_debit if cl_credit>cl_debit  else 0
            #-----                  
            mperiod_rmk = f"{hns.hns_date_2_fmtdate(mfilt_fdat,'ddmmmyy')} => {hns.hns_date_2_fmtdate(mfilt_tdat,'ddmmmyy')}"
            closing_bal = [{'against':mbold_on+'Closing Balance =>'+mbold_off,'debit':debit_bal,'credit':credit_bal}]
            header = []
            header  = header+[{'posting_date':mbold_on+'Company :'+mbold_off,'against':mbold_on+mfilt_company+mbold_off}]
            header  = header+[{'posting_date':mbold_on+'Period :'+mbold_off,'against':mbold_on+mperiod_rmk+mbold_off}]
            if mfilt_doctype == "Customer" :
                header  = header+[{'posting_date':mbold_on+'Customer :'+mbold_off,'against':mbold_on+master_name+mbold_off}]
            elif mfilt_doctype == "Supplier" :
                header  = header+[{'posting_date':mbold_on+'Supplier :'+mbold_off,'against':mbold_on+master_name+mbold_off}]
            elif mfilt_doctype == "Employee" :
                header  = header+[{'posting_date':mbold_on+'Employee :'+mbold_off,'against':mbold_on+master_name+mbold_off}]
            else :
                header  = header+[{'posting_date':mbold_on+'GL Account :'+mbold_off,'against':mbold_on+master_name+mbold_off}]
        
        
            ###frappe.throw(msg=f" chk point-111111-1409 :{mcheck_ob}||{report_data} ",title='debug ' ) 
            
            #--- 03/03/2026 period totals
            period_total_sql = f"select '<b>Period Totals</b>' against,sum(debit) debit,sum(credit) credit \
                                from \
                                (" + sql_report_data + f") akb "
            period_total_data = frappe.db.sql(period_total_sql,as_dict=1);
            
            #===            
            
            
            
            
            for row in closing_data : 
                row.update({'against':mbold_on+'Totals =>'+mbold_off,'tds_amt':tot_tds_amt})
            #------ 
            if mexport_to_excel == 1 :
                #report_data = header+opening_bal+ report_data + closing_data + closing_bal
                report_data = header+opening_bal+ report_data + period_total_data + closing_data + closing_bal
            else :
                #report_data = opening_bal+ report_data + closing_data + closing_bal    
                report_data = opening_bal+ report_data + period_total_data + closing_data + closing_bal 
            #---------
            report_columns=[]
            report_columns=report_columns+hns.create_cols("posting_date","Posting Date","Data",'left',120)
            report_columns=report_columns+["Against:Data:300"]  
        
            #---START 22/08/2025 Decimal Control for all numberic fields =======================================================
            mshow_decimal_currency = 0 if filters.show_decimal_currency == None else filters.show_decimal_currency
            mshow_decimal_float = 0 if filters.show_decimal_float == None else filters.show_decimal_float
            mdecimal = 0
            if mshow_decimal_float == 1 :       
                mdecimal = frappe.db.get_value('System Settings', 'System Settings','float_precision') if frappe.db.get_value('System Settings', 'System Settings','float_precision') else 2
            elif mshow_decimal_currency == 1 :      
                mdecimal = frappe.db.get_value('System Settings', 'System Settings','currency_precision') if frappe.db.get_value('System Settings', 'System Settings','currency_precision') else 2
            else :      
                mdecimal = 2    
        
            #---END 22/08/2025              

            #---16/03/2026
            if mshow_cost_center == 1 :
                report_columns = report_columns+hns.create_cols("cost_center","Cost Center","Data",'left',120)
            #===            
            
            #---- 
            
            if mshow_currency == 1 : 
                report_columns=report_columns+hns.create_cols("debit","Debit","Currency",'right',150)
                report_columns=report_columns+hns.create_cols("credit","Credit","Currency",'right',150)
            else : 
                report_columns=report_columns+hns.create_cols("debit","Debit","Float",'right',150,mdecimal)
                report_columns=report_columns+hns.create_cols("credit","Credit","Float",'right',150,mdecimal)
            #----- 
            report_columns=report_columns+hns.create_cols("ref_link","Link","Data",'left',75)
            #---- 
            if mshow_run_bal == 1 :         
                report_columns=report_columns+hns.create_cols("run_bal","Running Balance","Data",'right',150,mdecimal)
            if mshow_tds == 1 :         
                report_columns=report_columns+hns.create_cols("tds_rate","TDS Rate","Float",'right',100,mdecimal)
                report_columns=report_columns+hns.create_cols("tds_amt","TDS Amt","Float",'right',100,mdecimal)
                
                #=========<<< Start-C : 19/04/2024 >>>=====================
                report_columns=report_columns+hns.create_cols("total_bill_amt","Total Bill Amt","Float",'right',100,mdecimal)
                #=========<<< End-C >>>====================================
            
            if mshow_interest == 1 :         
                report_columns=report_columns+hns.create_cols("int_days","Interest Days","Int",'right',100)
                report_columns=report_columns+hns.create_cols("int_amt","Interest Amt","Float",'right',150,mdecimal)
            
            #----- 
            
            if mshow_anote == 1 : 
                report_columns=report_columns+hns.create_cols("anote","Additional Notes","Data",'left',300)
            if mshow_remarks == 1 : 
                report_columns=report_columns+["Remarks:Data:200"]
            #----- 
            if mshow_add_cols == 1 : 
                #report_columns=report_columns+["Voucher No::200"]
                report_columns=report_columns+hns.set_df_column("voucher_no","Voucher No.","Dynamic Link",'left',150,0,"voucher_type")
                
                report_columns=report_columns+hns.create_cols("is_cancelled","Cancelled","Data",'left',10)
                report_columns=report_columns+["::200"]
                report_columns=report_columns+["Voucher Type::120"]
                report_columns=report_columns+hns.create_cols("entry_mode","Entry Mode","Data",'left',150)          
                report_columns=report_columns+hns.create_cols("sub_voucher_type","Transaction Type","Data",'left',150)
                report_columns=report_columns+["Account:Data:250"]
                report_columns=report_columns+["Against Voucher:Data:100"]
                report_columns=report_columns+["Party Name::250"]   
                report_columns=report_columns+["Party Type::200"]
                report_columns=report_columns+["Party::125"]
                report_columns=report_columns+["Details:Data:300"]
            mrun_bal = 0          
            mint_days = 0 
            mstart_dat = f"{mfilt_fdat}"
            odat = mstart_dat
            ndat = mstart_dat
            #---- 
            #mint_rate = 10
            mint_rate = float(mfilt_interest_rate)
            mprev_bal = 0
            tot_int = 0
            #----- 
            
            cr_sal=0
            dr_sal = cr_pur = dr_pur = cr_jur = dr_jur = cr_dnote = dr_dnote= cr_cnote = dr_cnote = cr_gret = dr_gret = cr_rec = dr_rec \
                = cr_pay = dr_pay  =cr_bank = dr_bank=cr_boe = dr_boe=cr_cash = dr_cash=cr_credit_card = dr_credit_card=cr_int_trn = dr_int_trn=cr_opn_rnt = dr_opn_ent = cr_sal
            summary = [{}]
            ###if mledger_summary == 'Yes' :    
            summary = summary+[{'against':mbold_on+'** Transaction Wise Summary **'+mbold_off}]
            #---opening_bal1 veriable used to remove running total in summary 09/04/2026-Akb 
            summary = summary+opening_bal1          
            #===

            #summary = summary+opening_bal
            for row in  report_data :
                magainst= '' if row.get('against') is None else row.get('against')
                mdat = '' if row.get('dat') is None else row.get('dat')
                mdat = f"{mdat}"
                if mdat >= mstart_dat  : 
                    cint_dat = f"{mdat}"
                    mint_days = frappe.utils.date_diff(cint_dat,odat)
                    odat = cint_dat
                #----
        
                ###--- 22/03/2024
                mcramt = 0 if row.get('credit') is None else row.get('credit')
                mdramt = 0 if row.get('debit') is None else row.get('debit')
                ###--- 22/03/2024
                
                if 'Totals =>' in magainst  or 'Closing Balance =>' in magainst  : 
                    if 'Totals =>' in magainst : 
                        row.update({'int_amt':tot_int}) 
                else :
                    #mrun_bal = mrun_bal +mdramt-mcramt
                    #if row.get('against') != 'Temporary Opening' :
                    ###mrun_bal = float(mrun_bal)+(float(mdramt)-float(mcramt))
                    mdecimal = int(mdecimal) if mdecimal else 0
                    ###mrun_bal = round(mrun_bal,mdecimal)+(round(mdramt,mdecimal)-round(mcramt,mdecimal))
                    mrun_bal = round(round(mrun_bal,mdecimal)+(round(mdramt,mdecimal)-round(mcramt,mdecimal)),mdecimal)     # Update on 06/06/2026

                    suffix= ' Dr ' if mrun_bal >=0 else ' Cr '
                    ##mrun_balc = hns.hns_str(abs(mrun_bal),mdecimal,'comma')+suffix
                    mrun_balc = hns.cstr(abs(mrun_bal),mdecimal,mode='in')+suffix

                    mint_amt = mprev_bal*mint_days*mint_rate/36500
                    mprev_bal = mrun_bal
                    row.update({'run_bal':mrun_balc,'int_days':mint_days,'int_amt':mint_amt}) 
                    tot_int = tot_int+mint_amt
                
                #----
                sub_voucher_type = '' if row.get('sub_voucher_type') is None else row.get('sub_voucher_type')
                if sub_voucher_type == 'Sales Invoice' : 
                    cr_sal = cr_sal+mcramt
                    dr_sal = dr_sal+mdramt
                if sub_voucher_type == 'Purchase Invoice' : 
                    cr_pur = cr_pur+mcramt
                    dr_pur = dr_pur+mdramt
                #if sub_voucher_type == 'Receipt Entry' : 
                if sub_voucher_type == 'Receive' :
                    cr_rec = cr_rec+mcramt
                    dr_rec = dr_rec+mdramt
                #if sub_voucher_type == 'Payment Entry' :
                if sub_voucher_type == 'Pay' : 
                    cr_pay = cr_pay+mcramt
                    dr_pay = dr_pay+mdramt
                if sub_voucher_type == 'Debit Note' : 
                    cr_dnote = cr_dnote+mcramt
                    dr_dnote = dr_dnote+mdramt
                if sub_voucher_type == 'Credit Note' : 
                    cr_cnote = cr_cnote+mcramt
                    dr_cnote = dr_cnote+mdramt
                if sub_voucher_type == 'Goods Return' : 
                    cr_gret = cr_gret+mcramt
                    dr_gret = dr_gret+mdramt
                if sub_voucher_type == 'Journal Entry' : 
                    cr_jur = cr_jur+mcramt
                    dr_jur = dr_jur+mdramt
        
                if sub_voucher_type == 'Bank Entry' : 
                    cr_bank = cr_bank+mcramt
                    dr_bank = dr_bank+mdramt
                if sub_voucher_type == 'Bill of Entry' : 
                    cr_boe = cr_boe+mcramt
                    dr_boe = dr_boe+mdramt
                if sub_voucher_type == 'Cash Entry' : 
                    cr_cash = cr_cash+mcramt
                    dr_cash = dr_cash+mdramt            
                if sub_voucher_type == 'Credit Card Entry' : 
                    cr_credit_card = cr_credit_card+mcramt
                    dr_credit_card = dr_credit_card+mdramt
                if sub_voucher_type == 'Internal Transfer' : 
                    cr_int_trn = cr_int_trn+mcramt
                    dr_int_trn = dr_int_trn+mdramt
                if sub_voucher_type == 'Opening Entry' : 
                    cr_opn_rnt = cr_opn_rnt+mcramt
                    dr_opn_ent = dr_opn_ent+mdramt
        
        
            #---- 
            if cr_sal > 0 or dr_sal > 0 : 
                summary = summary+[{'against':mbold_on+'Sales Invoice'+mbold_off,'credit':cr_sal,'debit':dr_sal}]
            if cr_pur > 0 or dr_pur > 0 : 
                summary = summary+[{'against':mbold_on+'Purchase Invoice'+mbold_off,'credit':cr_pur,'debit':dr_pur}]
            if cr_dnote > 0 or dr_dnote > 0 : 
                summary = summary+[{'against':mbold_on+'Debit Note'+mbold_off,'credit':cr_dnote,'debit':dr_dnote}]
            if cr_cnote > 0 or dr_cnote > 0 : 
                summary = summary+[{'against':mbold_on+'Credit Note'+mbold_off,'credit':cr_cnote,'debit':dr_cnote}]
            if cr_gret > 0 or dr_gret > 0 : 
                summary = summary+[{'against':mbold_on+'Goods Return'+mbold_off,'credit':cr_gret,'debit':dr_gret}]
            if cr_rec > 0 or dr_rec > 0 : 
                summary = summary+[{'against':mbold_on+'Receipt Entry'+mbold_off,'credit':cr_rec,'debit':dr_rec}]
            if cr_pay > 0 or dr_pay > 0 : 
                summary = summary+[{'against':mbold_on+'Payment Entry'+mbold_off,'credit':cr_pay,'debit':dr_pay}]
            if cr_jur > 0 or dr_jur > 0 : 
                summary = summary+[{'against':mbold_on+'Journal Entry'+mbold_off,'credit':cr_jur,'debit':dr_jur}]
                
            if cr_bank or dr_bank: 
                summary = summary+[{'against':mbold_on+'Bank Entry'+mbold_off,'credit':cr_bank,'debit':dr_bank}]    
            if cr_boe or dr_boe: 
                summary = summary+[{'against':mbold_on+'Bill of Entry'+mbold_off,'credit':cr_boe,'debit':dr_boe}]
            if cr_cash or dr_cash: 
                summary = summary+[{'against':mbold_on+'Cash Entry'+mbold_off,'credit':cr_cash,'debit':dr_cash}]
            if cr_credit_card or dr_credit_card: 
                summary = summary+[{'against':mbold_on+'Credit Card Entry'+mbold_off,'credit':cr_credit_card,'debit':dr_credit_card}]
            if cr_int_trn or dr_int_trn: 
                summary = summary+[{'against':mbold_on+'Internal Transfer'+mbold_off,'credit':cr_int_trn,'debit':dr_int_trn}]
            if cr_opn_rnt or dr_opn_ent: 
                summary = summary+[{'against':mbold_on+'Opening Entry'+mbold_off,'credit':cr_opn_rnt,'debit':dr_opn_ent}]
        
            #---- 
            summary = summary+ closing_data+closing_bal
            #----
            
            if mledger_summary == 'Yes' :
                report_data = report_data  +summary
            else :
                report_data = report_data
            

            
            #mvoucher_type=''
            ###=== <<< START Report Choice Utilisation update 10/05/2024 >>> ====================================================
            col_string=report_columns
            def hns_gen_col_str(mcol_dict,mmode='label')  : 
                retval = '' 
                for row in mcol_dict :         
                    retval = retval+row.get(mmode)+','
                return retval
                
            ### Default Report Columns
            ###if filters.filt_repo_type == '2fq7sajlsf':
            if mfilt_repo_type == 'Default Report Columns':
                report_columns = col_string
        
            
        
        #--- 19/03/2025
            ### Selective Anote
            if mfilt_repo_type == 'Selective Anote':
                if mreport_columns and len(mreport_columns) >0  : 
                    column_array = mreport_columns.split(',')
                    tot_columns = len(column_array)
                    i = 0 
                    col_string=[]
                    while i< tot_columns : 
                        if column_array[i] == 'Posting Date' : 
                            col_string = col_string + hns.create_cols("posting_date","Posting Date","Data",'left',150)
                        if column_array[i] == 'Account' : 
                            col_string = col_string+hns.create_cols("account","Account","Data",'left',200)
                        if column_array[i] == 'Against' : 
                            col_string = col_string+hns.create_cols("against","Against","Data",'left',300)
                        if column_array[i] == 'Against Vno' : 
                            col_string = col_string+hns.create_cols("against_voucher","Against Vno","Data",'left',150)
                        if column_array[i] == 'Cancell Status' : 
                            col_string = col_string+hns.create_cols("is_cancelled","Cancell Status","Data",'left',150)
                        ###if column_array[i] == 'Date A' : 
                        ###    col_string = col_string+hns.create_cols("dat","Date A","Data",'left',150)
                        if column_array[i] == 'Debit' : 
                            col_string = col_string+hns.create_cols("debit","Debit","Float",'right',150,mdecimal)
                        if column_array[i] == 'Credit' : 
                            col_string =col_string+hns.create_cols("credit","Credit","Float",'right',150,mdecimal)
                        if column_array[i] == 'Party' : 
                            col_string =col_string+hns.create_cols("party","Party","Data",'left',150)
                        if column_array[i] == 'Party Name' : 
                            col_string =col_string+hns.create_cols("party_name","Party Name","Data",'left',200)
                        if column_array[i] == 'Party Type' : 
                            col_string =col_string+hns.create_cols("party_type","Party Type","Data",'left',150)
                        if column_array[i] == 'Remark' : 
                            col_string =col_string+hns.create_cols("remarks","Remark","Data",'left',200)
                        
                        if column_array[i] == 'Voucher No' : 
                            # col_string =col_string+hns.create_cols("voucher_no","Voucher No","Data",'left',100)
                            col_string =col_string+hns.create_cols("voucher_no","Voucher No.","Dynamic Link",'left',150,0,"voucher_type")
                        
                        if column_array[i] == 'Company' : 
                            col_string =col_string+hns.create_cols("company","Company","Data",'left',100)
                        if column_array[i] == 'Report Type' : 
                            col_string =col_string+hns.create_cols("report_type","Report Type","Data",'left',100)
                        if column_array[i] == 'Is Opening' : 
                            col_string =col_string+hns.create_cols("is_opening","Is Opening","Data",'left',100)
                        if column_array[i] == 'Anote' : 
                            col_string =col_string+hns.create_cols("anote","Anote","Data",'left',100)
                        if column_array[i] == 'Tds Rate' : 
                            col_string =col_string+hns.create_cols("tds_rate","Tds Rate","Float",'right',100,mdecimal)
                        if column_array[i] == 'Tds Amount' : 
                            col_string =col_string+hns.create_cols("tds_amt","Tds Amount","Float",'right',100,mdecimal)
                        if column_array[i] == 'Entry Mode' : 
                            col_string =col_string+hns.create_cols("entry_mode","Entry Mode","Data",'left',100)
                        
                        if column_array[i] == 'Transaction Type' : 
                            col_string =col_string+hns.create_cols("sub_voucher_type","Transaction Type","Data",'left',100)
                        if column_array[i] == 'Ref Link' and mno_view_link == 0 : 
                            col_string =col_string+hns.create_cols("ref_link","Ref Link","Data",'left',100)
                        if column_array[i] == 'Total Bill Amt' : 
                            col_string =col_string+hns.create_cols("total_bill_amt","Total Bill Amt","Float",'right',100,mdecimal)  
                        if column_array[i] == 'Running Balance' : 
                            col_string =col_string+hns.create_cols("run_bal","Running Balance","Data",'right',100,mdecimal)
                        if column_array[i] == 'Interest Days' : 
                            col_string =col_string+hns.create_cols("int_days","Interest Days","Int",'right',100)
                        if column_array[i] == 'Interest Amount' : 
                            col_string =col_string+hns.create_cols("int_amt","Interest Amount","Float",'right',100,mdecimal)   
                        if column_array[i] == 'Ref No' : 
                            col_string =col_string+hns.create_cols("ref_no","Ref No","Data",'left',100)
                        if column_array[i] == 'Ref Date' : 
                            col_string =col_string+hns.create_cols("ref_date","Ref date","Data",'left',100)                 
                        
                        if column_array[i] == 'Bill To' : 
                            col_string =col_string+hns.create_cols("billto_addr","Bill To","Data",'left',100)                        
                        if column_array[i] == 'Ship To' : 
                            col_string =col_string+hns.create_cols("shipto_addr","Ship To","Data",'left',100)       
                                
                        if column_array[i] == 'Hns Notes' : 
                            col_string = col_string+hns.create_cols("hns_notes","Hns Notes","Data",'left',150)
                        if column_array[i] == 'Tds Ref' : 
                            col_string = col_string+hns.create_cols("tds_ref_no","Tds Ref","Data",'left',150)
        
                        if mfilt_doctype == 'Customer' or mfilt_doctype == 'Supplier' :
                            if column_array[i] == 'Total Qty' :
                                col_string = col_string+hns.create_cols("tot_qty","Total Qty","Data",'right',150)
                            if column_array[i] == 'Detail Qty' :
                                col_string = col_string+hns.create_cols("dtl_qty","Detail Qty","Data",'right',150)                                  
                        
                        if column_array[i] == 'Currency' and mshow_party_currency == 1 :    
                            col_string = col_string+hns.create_cols("currency","Currency","Data",'left',100)

                        if column_array[i] == 'Clearance Date'  :    
                            col_string = col_string+hns.create_cols("payment_clearance_date","Clearance Date","Data",'left',100)


                        #---16/03/2026
                        if mshow_cost_center == 1 :
                            if column_array[i] == 'Cost Center' : 
                                col_string = col_string+hns.create_cols("cost_center","Cost Center","Data",'left',120)
                        #===                        
                        #======================== 
                        i=i+1
                    default_col_string = hns_gen_col_str(col_string,'label')
            
                        
        #---
            
            ### Extra Wide    
            ###if filters.filt_repo_type == '2fq7021qq1':
            if mfilt_repo_type == 'Extra Wide':
                if mreport_columns and len(mreport_columns) >0  : 
                    column_array = mreport_columns.split(',')
                    tot_columns = len(column_array)
                    i = 0 
                    col_string=[]
                    while i< tot_columns : 
        
                        if column_array[i] == 'Posting Date' : 
                            col_string = col_string + hns.create_cols("posting_date","Posting Date","Data",'left',150)
                        if column_array[i] == 'Account' : 
                            col_string = col_string+hns.create_cols("account","Account","Data",'left',200)
                        if column_array[i] == 'Against' : 
                            col_string = col_string+hns.create_cols("against","Against","Data",'left',300)
                        if column_array[i] == 'Against Vno' : 
                            col_string = col_string+hns.create_cols("against_voucher","Against Vno","Data",'left',150)
                        if column_array[i] == 'Cancell Status' : 
                            col_string = col_string+hns.create_cols("is_cancelled","Cancell Status","Data",'left',150)
                        ###if column_array[i] == 'Date A' : 
                        ###    col_string = col_string+hns.create_cols("dat","Date A","Data",'left',150)
                        if column_array[i] == 'Debit' : 
                            col_string = col_string+hns.create_cols("debit","Debit","Float",'right',150,mdecimal)
                        if column_array[i] == 'Credit' : 
                            col_string =col_string+hns.create_cols("credit","Credit","Float",'right',150,mdecimal)
                        if column_array[i] == 'Party' : 
                            col_string =col_string+hns.create_cols("party","Party","Data",'left',150)
                        if column_array[i] == 'Party Name' : 
                            col_string =col_string+hns.create_cols("party_name","Party Name","Data",'left',200)
                        if column_array[i] == 'Party Type' : 
                            col_string =col_string+hns.create_cols("party_type","Party Type","Data",'left',150)
                        if column_array[i] == 'Remark' : 
                            col_string =col_string+hns.create_cols("remarks","Remark","Data",'left',200)
                        
                        if column_array[i] == 'Voucher No' : 
                            # col_string =col_string+hns.create_cols("voucher_no","Voucher No","Data",'left',100)
                            col_string =col_string+hns.create_cols("voucher_no","Voucher No.","Dynamic Link",'left',150,0,"voucher_type")
                        
                        if column_array[i] == 'Company' : 
                            col_string =col_string+hns.create_cols("company","Company","Data",'left',100)
                        if column_array[i] == 'Report Type' : 
                            col_string =col_string+hns.create_cols("report_type","Report Type","Data",'left',100)
                        if column_array[i] == 'Is Opening' : 
                            col_string =col_string+hns.create_cols("is_opening","Is Opening","Data",'left',100)
                        if column_array[i] == 'Anote' : 
                            col_string =col_string+hns.create_cols("anote","Anote","Data",'left',100)
                        if column_array[i] == 'Tds Rate' : 
                            col_string =col_string+hns.create_cols("tds_rate","Tds Rate","Float",'right',100,mdecimal)
                        if column_array[i] == 'Tds Amount' : 
                            col_string =col_string+hns.create_cols("tds_amt","Tds Amount","Float",'right',100,mdecimal)
                        if column_array[i] == 'Entry Mode' : 
                            col_string =col_string+hns.create_cols("entry_mode","Entry Mode","Data",'left',100)
                        
                        if column_array[i] == 'Transaction Type' : 
                            col_string =col_string+hns.create_cols("sub_voucher_type","Transaction Type","Data",'left',100)
                        if column_array[i] == 'Ref Link' and mno_view_link == 0 : 
                            col_string =col_string+hns.create_cols("ref_link","Ref Link","Data",'left',100)
                        if column_array[i] == 'Total Bill Amt' : 
                            col_string =col_string+hns.create_cols("total_bill_amt","Total Bill Amt","Float",'right',100,mdecimal)  
                        if column_array[i] == 'Running Balance' : 
                            col_string =col_string+hns.create_cols("run_bal","Running Balance","Data",'right',100,mdecimal)
                        if column_array[i] == 'Interest Days' : 
                            col_string =col_string+hns.create_cols("int_days","Interest Days","Int",'right',100)
                        if column_array[i] == 'Interest Amount' : 
                            col_string =col_string+hns.create_cols("int_amt","Interest Amount","Float",'right',100,mdecimal)   
                        if column_array[i] == 'Ref No' : 
                            col_string =col_string+hns.create_cols("ref_no","Ref No","Data",'left',100)
                        if column_array[i] == 'Ref Date' : 
                            col_string =col_string+hns.create_cols("ref_date","Ref date","Data",'left',100)                    
                        
                        if column_array[i] == 'Bill To' : 
                            col_string =col_string+hns.create_cols("billto_addr","Bill To","Data",'left',100)                        
                        if column_array[i] == 'Ship To' : 
                            col_string =col_string+hns.create_cols("shipto_addr","Ship To","Data",'left',100)       
                                
                        if column_array[i] == 'Hns Notes' : 
                            col_string = col_string+hns.create_cols("hns_notes","Hns Notes","Data",'left',150)
                        if column_array[i] == 'Tds Ref' : 
                            col_string = col_string+hns.create_cols("tds_ref_no","Tds Ref","Data",'left',150)
                        
                        if mfilt_doctype == 'Customer' or mfilt_doctype == 'Supplier' :
                            if column_array[i] == 'Total Qty' :
                                col_string = col_string+hns.create_cols("tot_qty","Total Qty","Data",'right',150)
                            if column_array[i] == 'Detail Qty' :
                                col_string = col_string+hns.create_cols("dtl_qty","Detail Qty","Data",'right',150)  
                                
                        if column_array[i] == 'Currency' and mshow_party_currency == 1 : 
                            col_string = col_string+hns.create_cols("currency","Currency","Data",'left',100)
                            
                        if column_array[i] == 'Clearance Date'  :    
                            col_string = col_string+hns.create_cols("payment_clearance_date","Clearance Date","Data",'left',100)                            
                        
                        #---16/03/2026
                        if mshow_cost_center == 1 :
                            if column_array[i] == 'Cost Center' : 
                                col_string = col_string+hns.create_cols("cost_center","Cost Center","Data",'left',120)
                        #===                            
                        #======================== 
                        i=i+1
                    default_col_string = hns_gen_col_str(col_string,'label')
            
            
            
            ### Compact
            ###if filters.filt_repo_type == '2fq755lvma':
            if mfilt_repo_type == 'Compact': 
        
                if mreport_columns and len(mreport_columns) >0  : 
                    column_array = mreport_columns.split(',')
                    tot_columns = len(column_array)
                    i = 0 
                    col_string=[]
                    while i< tot_columns : 
        
                        if column_array[i] == 'Posting Date' : 
                            col_string = col_string + hns.create_cols("posting_date","Posting Date","Data",'left',150)
                        if column_array[i] == 'Account' : 
                            col_string = col_string+hns.create_cols("account","Account","Data",'left',200)
                        if column_array[i] == 'Against' : 
                            col_string = col_string+hns.create_cols("against","Against","Data",'left',300)
                        if column_array[i] == 'Against Vno' : 
                            col_string = col_string+hns.create_cols("against_voucher","Against Vno","Data",'left',150)
                        if column_array[i] == 'Cancell Status' : 
                            col_string = col_string+hns.create_cols("is_cancelled","Cancell Status","Data",'left',150)
                        ###if column_array[i] == 'Date A' : 
                        ###    col_string = col_string+hns.create_cols("dat","Date A","Data",'left',150)
                        if column_array[i] == 'Debit' : 
                            col_string = col_string+hns.create_cols("debit","Debit","Float",'right',150,mdecimal)
                        if column_array[i] == 'Credit' : 
                            col_string =col_string+hns.create_cols("credit","Credit","Float",'right',150,mdecimal)
                        if column_array[i] == 'Party' : 
                            col_string =col_string+hns.create_cols("party","Party","Data",'left',150)
                        if column_array[i] == 'Party Name' : 
                            col_string =col_string+hns.create_cols("party_name","Party Name","Data",'left',200)
                        if column_array[i] == 'Party Type' : 
                            col_string =col_string+hns.create_cols("party_type","Party Type","Data",'left',150)
                        if column_array[i] == 'Remark' : 
                            col_string =col_string+hns.create_cols("remarks","Remark","Data",'left',200)
                        
                        if column_array[i] == 'Voucher No' : 
                            # col_string =col_string+hns.create_cols("voucher_no","Voucher No","Data",'left',100)
                            col_string =col_string+hns.create_cols("voucher_no","Voucher No.","Dynamic Link",'left',150,0,"voucher_type")
                        
                        if column_array[i] == 'Company' : 
                            col_string =col_string+hns.create_cols("company","Company","Data",'left',100)
                        if column_array[i] == 'Report Type' : 
                            col_string =col_string+hns.create_cols("report_type","Report Type","Data",'left',100)
                        if column_array[i] == 'Is Opening' : 
                            col_string =col_string+hns.create_cols("is_opening","Is Opening","Data",'left',100)
                        if column_array[i] == 'Anote' : 
                            col_string =col_string+hns.create_cols("anote","Anote","Data",'left',100)
                        if column_array[i] == 'Tds Rate' : 
                            col_string =col_string+hns.create_cols("tds_rate","Tds Rate","Float",'right',100,mdecimal)
                        if column_array[i] == 'Tds Amount' : 
                            col_string =col_string+hns.create_cols("tds_amt","Tds Amount","Float",'right',100,mdecimal)
                        if column_array[i] == 'Entry Mode' : 
                            col_string =col_string+hns.create_cols("entry_mode","Entry Mode","Data",'left',100)
                        
                        if column_array[i] == 'Transaction Type' : 
                            col_string =col_string+hns.create_cols("sub_voucher_type","Transaction Type","Data",'left',100)
                        if column_array[i] == 'Ref Link' and mno_view_link == 0 : 
                            col_string =col_string+hns.create_cols("ref_link","Ref Link","Data",'left',100)
                        if column_array[i] == 'Total Bill Amt' : 
                            col_string =col_string+hns.create_cols("total_bill_amt","Total Bill Amt","Float",'right',100,mdecimal)  
                        if column_array[i] == 'Running Balance' : 
                            col_string =col_string+hns.create_cols("run_bal","Running Balance","Data",'right',100,mdecimal)
                        if column_array[i] == 'Interest Days' : 
                            col_string =col_string+hns.create_cols("int_days","Interest Days","Int",'right',100)
                        if column_array[i] == 'Interest Amount' : 
                            col_string =col_string+hns.create_cols("int_amt","Interest Amount","Float",'right',100,mdecimal)   
                        if column_array[i] == 'Ref No' : 
                            col_string =col_string+hns.create_cols("ref_no","Ref No","Data",'left',100)
                        if column_array[i] == 'Ref Date' : 
                            col_string =col_string+hns.create_cols("ref_date","Ref date","Data",'left',100)                    
                        
                        if column_array[i] == 'Bill To' : 
                            col_string =col_string+hns.create_cols("billto_addr","Bill To","Data",'left',100)                        
                        if column_array[i] == 'Ship To' : 
                            col_string =col_string+hns.create_cols("shipto_addr","Ship To","Data",'left',100)       
                                
                        if column_array[i] == 'Hns Notes' : 
                            col_string = col_string+hns.create_cols("hns_notes","Hns Notes","Data",'left',150)
                        if column_array[i] == 'Tds Ref' : 
                            col_string = col_string+hns.create_cols("tds_ref_no","Tds Ref","Data",'left',150)
        
                        if mfilt_doctype == 'Customer' or mfilt_doctype == 'Supplier' :
                            if column_array[i] == 'Total Qty' :
                                col_string = col_string+hns.create_cols("tot_qty","Total Qty","Data",'right',150)
                            if column_array[i] == 'Detail Qty' :
                                col_string = col_string+hns.create_cols("dtl_qty","Detail Qty","Data",'right',150)                                  
                        
                        if column_array[i] == 'Currency' and mshow_party_currency == 1 : 
                            col_string = col_string+hns.create_cols("currency","Currency","Data",'left',100)                                                                            
                        
                        if column_array[i] == 'Clearance Date'  :    
                            col_string = col_string+hns.create_cols("payment_clearance_date","Clearance Date","Data",'left',100)   
                            
                                                    
                        #---16/03/2026
                        if mshow_cost_center == 1 :
                            if column_array[i] == 'Cost Center' : 
                                col_string = col_string+hns.create_cols("cost_center","Cost Center","Data",'left',120)
                        #===      
                        #======================== 
                        i=i+1
                    default_col_string = hns_gen_col_str(col_string,'label')
                    
            
        
            ### Standard
            ###if filters.filt_repo_type == '2fq7qgaghi':
            if mreport_columns and mfilt_repo_type == 'Standard':      
                if len(mreport_columns) >0  : 
                    column_array = mreport_columns.split(',')
                    tot_columns = len(column_array)
                    i = 0 
                    col_string=[]
                    while i< tot_columns : 
        
                        if column_array[i] == 'Posting Date' : 
                            col_string = col_string + hns.create_cols("posting_date","Posting Date","Data",'left',150)
                        if column_array[i] == 'Account' : 
                            col_string = col_string+hns.create_cols("account","Account","Data",'left',200)
                        if column_array[i] == 'Against' : 
                            col_string = col_string+hns.create_cols("against","Against","Data",'left',300)
                        if column_array[i] == 'Against Vno' : 
                            col_string = col_string+hns.create_cols("against_voucher","Against Vno","Data",'left',150)
                        if column_array[i] == 'Cancell Status' : 
                            col_string = col_string+hns.create_cols("is_cancelled","Cancell Status","Data",'left',150)
                        ###if column_array[i] == 'Date A' : 
                        ###    col_string = col_string+hns.create_cols("dat","Date A","Data",'left',150)
                        if column_array[i] == 'Debit' : 
                            col_string = col_string+hns.create_cols("debit","Debit","Float",'right',150,mdecimal)
                        if column_array[i] == 'Credit' : 
                            col_string =col_string+hns.create_cols("credit","Credit","Float",'right',150,mdecimal)
                        if column_array[i] == 'Party' : 
                            col_string =col_string+hns.create_cols("party","Party","Data",'left',150)
                        if column_array[i] == 'Party Name' : 
                            col_string =col_string+hns.create_cols("party_name","Party Name","Data",'left',200)
                        if column_array[i] == 'Party Type' : 
                            col_string =col_string+hns.create_cols("party_type","Party Type","Data",'left',150)
                        if column_array[i] == 'Remark' : 
                            col_string =col_string+hns.create_cols("remarks","Remark","Data",'left',200)
                        
                        if column_array[i] == 'Voucher No' : 
                            # col_string =col_string+hns.create_cols("voucher_no","Voucher No","Data",'left',100)
                            col_string =col_string+hns.create_cols("voucher_no","Voucher No.","Dynamic Link",'left',150,0,"voucher_type")
                        
                        if column_array[i] == 'Company' : 
                            col_string =col_string+hns.create_cols("company","Company","Data",'left',100)
                        if column_array[i] == 'Report Type' : 
                            col_string =col_string+hns.create_cols("report_type","Report Type","Data",'left',100)
                        if column_array[i] == 'Is Opening' : 
                            col_string =col_string+hns.create_cols("is_opening","Is Opening","Data",'left',100)
                        if column_array[i] == 'Anote' : 
                            col_string =col_string+hns.create_cols("anote","Anote","Data",'left',100)
                        if column_array[i] == 'Tds Rate' : 
                            col_string =col_string+hns.create_cols("tds_rate","Tds Rate","Float",'right',100,mdecimal)
                        if column_array[i] == 'Tds Amount' : 
                            col_string =col_string+hns.create_cols("tds_amt","Tds Amount","Float",'right',100,mdecimal)
                        if column_array[i] == 'Entry Mode' : 
                            col_string =col_string+hns.create_cols("entry_mode","Entry Mode","Data",'left',100)
                        
                        if column_array[i] == 'Transaction Type' : 
                            col_string =col_string+hns.create_cols("sub_voucher_type","Transaction Type","Data",'left',100)
                        if column_array[i] == 'Ref Link' and mno_view_link == 0 : 
                            col_string =col_string+hns.create_cols("ref_link","Ref Link","Data",'left',100)
                        if column_array[i] == 'Total Bill Amt' : 
                            col_string =col_string+hns.create_cols("total_bill_amt","Total Bill Amt","Float",'right',100,mdecimal)  
                        if column_array[i] == 'Running Balance' : 
                            col_string =col_string+hns.create_cols("run_bal","Running Balance","Data",'right',100,mdecimal)
                        if column_array[i] == 'Interest Days' : 
                            col_string =col_string+hns.create_cols("int_days","Interest Days","Int",'right',100)
                        if column_array[i] == 'Interest Amount' : 
                            col_string =col_string+hns.create_cols("int_amt","Interest Amount","Float",'right',100,mdecimal)   
                        if column_array[i] == 'Ref No' : 
                            col_string =col_string+hns.create_cols("ref_no","Ref No","Data",'left',100)
                        if column_array[i] == 'Ref Date' : 
                            col_string =col_string+hns.create_cols("ref_date","Ref date","Data",'left',100)                    
                        
                        if column_array[i] == 'Bill To' : 
                            col_string =col_string+hns.create_cols("billto_addr","Bill To","Data",'left',100)                        
                        if column_array[i] == 'Ship To' : 
                            col_string =col_string+hns.create_cols("shipto_addr","Ship To","Data",'left',100)       
                                
                        if column_array[i] == 'Hns Notes' : 
                            col_string = col_string+hns.create_cols("hns_notes","Hns Notes","Data",'left',150)
                        if column_array[i] == 'Tds Ref' : 
                            col_string = col_string+hns.create_cols("tds_ref_no","Tds Ref","Data",'left',150)
        
                        if mfilt_doctype == 'Customer' or mfilt_doctype == 'Supplier' :
                            if column_array[i] == 'Total Qty' :
                                col_string = col_string+hns.create_cols("tot_qty","Total Qty","Data",'right',150)
                            if column_array[i] == 'Detail Qty' :
                                col_string = col_string+hns.create_cols("dtl_qty","Detail Qty","Data",'right',150)                                  
                        if column_array[i] == 'Currency' and mshow_party_currency == 1 : 
                            col_string = col_string+hns.create_cols("currency","Currency","Data",'left',100)                                                                            
                        
                        if column_array[i] == 'Clearance Date'  :    
                            col_string = col_string+hns.create_cols("payment_clearance_date","Clearance Date","Data",'left',100)                           
                        
                        #---16/03/2026
                        if mshow_cost_center == 1 :
                            if column_array[i] == 'Cost Center' : 
                                col_string = col_string+hns.create_cols("cost_center","Cost Center","Data",'left',120)
                        #===  
                        #======================== 
                        i=i+1
                    default_col_string = hns_gen_col_str(col_string,'label')
            
            
            
            ### Extended        
            ###if filters.filt_repo_type == '2fq7dpmn7m':
            if mfilt_repo_type == 'Extended':     
                if mreport_columns and len(mreport_columns) >0  : 
                    column_array = mreport_columns.split(',')
                    tot_columns = len(column_array)
                    i = 0 
                    col_string=[]
                    while i< tot_columns : 
        
                        if column_array[i] == 'Posting Date' : 
                            col_string = col_string + hns.create_cols("posting_date","Posting Date","Data",'left',150)
                        if column_array[i] == 'Account' : 
                            col_string = col_string+hns.create_cols("account","Account","Data",'left',200)
                        if column_array[i] == 'Against' : 
                            col_string = col_string+hns.create_cols("against","Against","Data",'left',300)
                        if column_array[i] == 'Against Vno' : 
                            col_string = col_string+hns.create_cols("against_voucher","Against Vno","Data",'left',150)
                        if column_array[i] == 'Cancell Status' : 
                            col_string = col_string+hns.create_cols("is_cancelled","Cancell Status","Data",'left',150)
                        ###if column_array[i] == 'Date A' : 
                        ###    col_string = col_string+hns.create_cols("dat","Date A","Data",'left',150)
                        if column_array[i] == 'Debit' : 
                            col_string = col_string+hns.create_cols("debit","Debit","Float",'right',150,mdecimal)
                        if column_array[i] == 'Credit' : 
                            col_string =col_string+hns.create_cols("credit","Credit","Float",'right',150,mdecimal)
                        if column_array[i] == 'Party' : 
                            col_string =col_string+hns.create_cols("party","Party","Data",'left',150)
                        if column_array[i] == 'Party Name' : 
                            col_string =col_string+hns.create_cols("party_name","Party Name","Data",'left',200)
                        if column_array[i] == 'Party Type' : 
                            col_string =col_string+hns.create_cols("party_type","Party Type","Data",'left',150)
                        if column_array[i] == 'Remark' : 
                            col_string =col_string+hns.create_cols("remarks","Remark","Data",'left',200)
                        
                        if column_array[i] == 'Voucher No' : 
                            # col_string =col_string+hns.create_cols("voucher_no","Voucher No","Data",'left',100)
                            col_string =col_string+hns.create_cols("voucher_no","Voucher No.","Dynamic Link",'left',150,0,"voucher_type")
                        
                        if column_array[i] == 'Company' : 
                            col_string =col_string+hns.create_cols("company","Company","Data",'left',100)
                        if column_array[i] == 'Report Type' : 
                            col_string =col_string+hns.create_cols("report_type","Report Type","Data",'left',100)
                        if column_array[i] == 'Is Opening' : 
                            col_string =col_string+hns.create_cols("is_opening","Is Opening","Data",'left',100)
                        if column_array[i] == 'Anote' : 
                            col_string =col_string+hns.create_cols("anote","Anote","Data",'left',100)
                        if column_array[i] == 'Tds Rate' : 
                            col_string =col_string+hns.create_cols("tds_rate","Tds Rate","Float",'right',100,mdecimal)
                        if column_array[i] == 'Tds Amount' : 
                            col_string =col_string+hns.create_cols("tds_amt","Tds Amount","Float",'right',100,mdecimal)
                        if column_array[i] == 'Entry Mode' : 
                            col_string =col_string+hns.create_cols("entry_mode","Entry Mode","Data",'left',100,mdecimal)
                        
                        if column_array[i] == 'Transaction Type' : 
                            col_string =col_string+hns.create_cols("sub_voucher_type","Transaction Type","Data",'left',100)
                        if column_array[i] == 'Ref Link' and mno_view_link == 0 : 
                            col_string =col_string+hns.create_cols("ref_link","Ref Link","Data",'left',100)
                        if column_array[i] == 'Total Bill Amt' : 
                            col_string =col_string+hns.create_cols("total_bill_amt","Total Bill Amt","Float",'right',100,mdecimal)  
                        if column_array[i] == 'Running Balance' : 
                            col_string =col_string+hns.create_cols("run_bal","Running Balance","Data",'right',100,mdecimal)
                        if column_array[i] == 'Interest Days' : 
                            col_string =col_string+hns.create_cols("int_days","Interest Days","Int",'right',100)
                        if column_array[i] == 'Interest Amount' : 
                            col_string =col_string+hns.create_cols("int_amt","Interest Amount","Float",'right',100,mdecimal)   
                        if column_array[i] == 'Ref No' : 
                            col_string =col_string+hns.create_cols("ref_no","Ref No","Data",'left',100)
                        if column_array[i] == 'Ref Date' : 
                            col_string =col_string+hns.create_cols("ref_date","Ref date","Data",'left',100)                    
                        
                        if column_array[i] == 'Bill To' : 
                            col_string =col_string+hns.create_cols("billto_addr","Bill To","Data",'left',100)                        
                        if column_array[i] == 'Ship To' : 
                            col_string =col_string+hns.create_cols("shipto_addr","Ship To","Data",'left',100)       
        
                        if column_array[i] == 'Hns Notes' : 
                            col_string = col_string+hns.create_cols("hns_notes","Hns Notes","Data",'left',150)
                        if column_array[i] == 'Tds Ref' : 
                            col_string = col_string+hns.create_cols("tds_ref_no","Tds Ref","Data",'left',150)
        
                        if mfilt_doctype == 'Customer' or mfilt_doctype == 'Supplier' :
                            if column_array[i] == 'Total Qty' :
                                col_string = col_string+hns.create_cols("tot_qty","Total Qty","Data",'right',150)
                            if column_array[i] == 'Detail Qty' :
                                col_string = col_string+hns.create_cols("dtl_qty","Detail Qty","Data",'right',150)                                  
                        if column_array[i] == 'Currency' and mshow_party_currency == 1  : 
                            col_string = col_string+hns.create_cols("currency","Currency","Data",'left',100)                                                                            

                        if column_array[i] == 'Clearance Date'  :    
                            col_string = col_string+hns.create_cols("payment_clearance_date","Clearance Date","Data",'left',100)   
                        
                        #---16/03/2026
                        if mshow_cost_center == 1 :
                            if column_array[i] == 'Cost Center' : 
                                col_string = col_string+hns.create_cols("cost_center","Cost Center","Data",'left',120)
                        #===  
                        #======================== 
                        i=i+1
                    default_col_string = hns_gen_col_str(col_string,'label')            
                    
            report_columns = col_string 
            ###=== <<< END Report Choice Utilisation update 10/05/2024 >>> ====================================================
        
        #---04/02/2025
           
            ###--- Sales Invoice  ---
            ###---HEADER---
            info_from_sales_invoice = frappe.db.get_all(
                "Sales Invoice",
                fields=["name","total_qty"],
                filters={"posting_date": ("between",(mfilt_fdat,mfilt_tdat)),"company": mfilt_company,'customer':mfilt_value})
            #---key link with data and final Dictionary creation==================================
            key_sales_invoice = {}
            for i in info_from_sales_invoice:
                if i.name :
                    key_sales_invoice[i.name] = i
            
            
                
            ###---DETAILS---
            sales_invoice_details = dict(frappe.db.sql("""select a.parent,mvalue 
                from (
                SELECT parent, GROUP_CONCAT(round(qty,3) SEPARATOR " + " ) mvalue 
                FROM `tabSales Invoice Item` 
                where docstatus < 3    
                GROUP BY parent
                ) a group by a.parent """, as_list=1))
        
        
            
            
            ###--- Purchase Invoice   
            ###---HEADER---
            info_from_purchase_invoice = frappe.db.get_all(
                "Purchase Invoice",
                fields=["name","total_qty"],
                filters={"posting_date": ("between",(mfilt_fdat,mfilt_tdat)),"company": mfilt_company,'supplier':mfilt_value})
            #---key link with data and final Dictionary creation==================================
            key_purchase_invoice = {}
            
            
            
            for i in info_from_purchase_invoice:
                if i.name :
                    key_purchase_invoice[i.name] = i          
            
            
            
            ###---DETAILS---
            purchase_invoice_details = dict(frappe.db.sql("""select a.parent,mvalue 
                from (
                SELECT parent, GROUP_CONCAT(round(qty,3) SEPARATOR " + " ) mvalue 
                FROM `tabPurchase Invoice Item` 
                where docstatus < 3    
                GROUP BY parent
                ) a group by a.parent """, as_list=1))
            
            
            
                
            mtot_qty = 0
            mdtl_qty = 0
            mtot_qtyp = 0
            mdtl_qtyp = 0
            
            mqty_tot = 0
            
            if mfilt_repo_type == 'Selective Anote' :  
                anote_string='' 
                mvar = ''
                manote = f''        
                manote_variables = frappe.db.get_value('Hns Report Choice Details',{'variant':'Selective Anote'},'report_parameters').lower()           
                mmn = 0
                manote_variables = manote_variables.split('~')
                manote = ''
                mcurrency = frappe.db.get_value('GL Entry',{'voucher_no':row.get('voucher_no'),'voucher_type':row.get('voucher_type'),'party':mfilt_value},'account_currency')
                mcurrency = '' if mcurrency == None else mcurrency
        
            for row in report_data:
                
                #--- 15/04/2025
                if mshow_party_currency == 1 :
                    mcurrency = frappe.db.get_value('GL Entry',{'voucher_no':row.get('voucher_no'),'voucher_type':row.get('voucher_type'),'party':mfilt_value},'account_currency')
                    mcurrency = '' if mcurrency == None else mcurrency
                    
                    row.update({'currency':mcurrency})
                    
                #---   
                #frappe.msgprint(msg=f"data-2779 = {key_sales_invoice}||{row}" )
                
                                              
                if mfilt_doctype == 'Customer':             
                    if row.get('voucher_type') == 'Sales Invoice'  :
                        #frappe.msgprint(msg=f"data-2230 = {key_sales_invoice.get(row.get('voucher_no'))}",title='debug' )
                        if  key_purchase_invoice :  
                            mtot_qty = key_sales_invoice.get(row.get('voucher_no')).total_qty 
                        else :
                            mtot_qty = 0
                        mdtl_qty = sales_invoice_details[row.get('voucher_no')]
        
                    row.update({'tot_qty':mtot_qty,'dtl_qty':mdtl_qty}) 
                    mtot_qty = 0
                    mdtl_qty = 0
        
                                    
                
                    

                if mfilt_doctype == 'Supplier':  
                    if row.get('voucher_type') == 'Purchase Invoice' : 
                        #frappe.msgprint(msg=f"data-0000:2804 = {key_purchase_invoice}",title='debug' )  
                        
                        if  key_purchase_invoice :                      
                            mtot_qtyp = key_purchase_invoice.get(row.get('voucher_no')).total_qty  
                        else :
                            mtot_qtyp = 0
                            
                        #frappe.throw(msg=f"data-1111:2808 = {mfilt_fdat,mfilt_tdat,mfilt_company,mfilt_value}||{mtot_qtyp}",title='debug' )
                        
                        mdtl_qtyp = purchase_invoice_details[row.get('voucher_no')]

                        

                    row.update({'tot_qty':mtot_qtyp,'dtl_qty':mdtl_qtyp})   
                    mtot_qtyp = 0
                    mdtl_qtyp = 0       
                
                
        
        #--- 19/03/2025     ### Selective Anote  
                if mfilt_repo_type == 'Selective Anote' :  
                    if 'ref' in manote_variables and row.get('ref_no') :
                        manote = manote + row.get('ref_no') +'<br>'   
                    if 'ref' in manote_variables and row.get('ref_date') :
                        manote = manote + row.get('ref_date') +'<br>'    
                    if 'remarks' in  manote_variables and row.get('remarks') :
                        manote =manote + row.get('remarks') +'<br>'
                    if row.get('voucher_type') == 'Journal Entry' : 
                        mjvrem = frappe.db.get_value('Journal Entry',row.get('voucher_no'),'remark') 
                        if mjvrem :
                            manote =manote + mjvrem
                    row.update({'anote':manote,'currency':mcurrency})    # for dynamic anote 
            
            #---08/08/25
                if row.get('voucher_type') == 'Purchase Invoice' :
                    mrcm = frappe.db.get_value('Purchase Invoice',row.get('voucher_no'),'is_reverse_charge') 
                    if mrcm == 1 :   
                        mremarks = row.get('remarks')+'~RCM'
                        row.update({'remarks':mremarks}) 
                mmeta = frappe.get_meta("Sales Invoice")

                ###frappe.throw(msg=f" ln-2177:  {mmeta}||{frappe.db.get_value('Sales Invoice',row.get('voucher_no'),'custom_invoice_against_number')}||{row.get('ref_no')}    ",title='Debug !!! ' ) 

                if row.get('voucher_type') == 'Sales Invoice' and mmeta.has_field("custom_invoice_against_number") :
                    #mref = 'Inv against No. '+frappe.db.get_value('Sales Invoice',row.get('voucher_no'),'custom_invoice_against_number')+' '+row.get('ref_no') 
                    magainst = frappe.db.get_value('Sales Invoice',row.get('voucher_no'),'custom_invoice_against_number') if frappe.db.get_value('Sales Invoice',row.get('voucher_no'),'custom_invoice_against_number') else ''
                    mref_no = row.get('ref_no') if row.get('ref_no')  else ''
                    mref = 'Inv against No. '+magainst+' '+mref_no
            #===             

            #---17/06/2025
                if row.get('tot_qty') and 'Totals =>' not in row.get('against') :
                    mqty_tot = mqty_tot+ row.get('tot_qty')
                if row.get('against') and 'Totals =>' in row.get('against') :
                    row.update({'tot_qty':mqty_tot})   
            #---
        
            
        
            #--- START 30/04/2026
            if mshow_voucher_breakup == 1 :
                #--- START 27/06/2025 
                against_summary=[]
                if mfilt_doctype == 'Account' and mledger_summary.lower() == 'yes':
                    against_summary =f" select (case when b.account_name is not null then b.account_name \
                                        when c.supplier_name is not null then c.supplier_name \
                                        when d.customer_name is not null then d.customer_name \
                                        when e.employee_name is not null then e.employee_name \
                                        else a.against end) against,\
                                        sum(a.debit) debit, sum(a.credit) credit \
                                        from `tabGL Entry` a \
                                        left join `tabAccount` b on a.against = b.name \
                                        left join `tabSupplier` c on a.against = c.name \
                                        left join `tabCustomer` d on a.against = d.name \
                                        left join `tabEmployee` e on a.against = e.name \
                                        where a.account = '{mfilt_value}' and a.posting_date >= '{mfilt_fdat}' \
                                        and a.posting_date <= '{mfilt_tdat}' and a.against is not null\
                                            and a.company = '{mfilt_company}' and a.is_cancelled = 'No' \
                                        group by a.against "
                    
                    against_summary = against_summary+ " union all " + f" select '<b>Total Against Summary</b>' against,\
                                        sum(a.debit) debit, sum(a.credit) credit \
                                        from `tabGL Entry` a \
                                        left join `tabAccount` b on a.against = b.name \
                                        left join `tabSupplier` c on a.against = c.name \
                                        left join `tabCustomer` d on a.against = d.name \
                                        left join `tabEmployee` e on a.against = e.name \
                                        where a.account = '{mfilt_value}' and a.posting_date >= '{mfilt_fdat}' \
                                        and a.posting_date <= '{mfilt_tdat}' and a.against is not null\
                                            and a.company = '{mfilt_company}' and a.is_cancelled = 'No'  "
                                        
                    
                    against_summary_data = frappe.db.sql(against_summary,as_dict=1);
                    report_data = report_data+[{}] +[{'against':'<b>** Against Wise Summary **</b>'}]+ against_summary_data     
                    
                
                if mfilt_doctype != 'Account' and mledger_summary.lower() == 'yes' and mfilt_value:
                    against_summary =f" select against,sum(debit) debit, sum(credit) credit \
                                        from `tabGL Entry` \
                                        where party = '{mfilt_value}' and posting_date >= '{mfilt_fdat}' \
                                        and posting_date <= '{mfilt_tdat}' and against is not null\
                                            and company = '{mfilt_company}' and is_cancelled = 'No' \
                                        group by against "
            
                    against_summary = against_summary + " union all " + f" select '<b>Total Against Summary</b>' against,\
                                        sum(debit) debit, sum(credit) credit \
                                        from `tabGL Entry` \
                                        where party = '{mfilt_value}' and posting_date >= '{mfilt_fdat}' \
                                        and posting_date <= '{mfilt_tdat}' and against is not null \
                                            and company = '{mfilt_company}' and is_cancelled = 'No' "
            
                    against_summary_data = frappe.db.sql(against_summary,as_dict=1);
                    report_data = report_data+[{}] +[{'against':'<b>Against Summary</b>'}]+ against_summary_data

            else :
                against_summary=[]
                if mfilt_doctype == 'Account' and mledger_summary.lower() == 'yes':
                    against_summary =f" select (case when b.account_name is not null then b.account_name \
                                        when c.supplier_name is not null then c.supplier_name \
                                        when d.customer_name is not null then d.customer_name \
                                        when e.employee_name is not null then e.employee_name \
                                        else a.against end) against,\
                                    case when sum(debit)- sum(credit)< 0 then abs(sum(debit)- sum(credit)) else 0 end credit, \
                                    case when sum(debit)- sum(credit)> 0 then abs(sum(debit)- sum(credit)) else 0 end as debit \
                                        from `tabGL Entry` a \
                                        left join `tabAccount` b on a.against = b.name \
                                        left join `tabSupplier` c on a.against = c.name \
                                        left join `tabCustomer` d on a.against = d.name \
                                        left join `tabEmployee` e on a.against = e.name \
                                        where a.account = '{mfilt_value}' and a.posting_date >= '{mfilt_fdat}' \
                                        and a.posting_date <= '{mfilt_tdat}' and a.against is not null\
                                            and a.company = '{mfilt_company}' and a.is_cancelled = 'No' \
                                        group by a.against "
                    
                    against_summary = against_summary+ " union all " + f" select '<b>Total Against Summary</b>' against,\
                                    case when sum(debit)- sum(credit)< 0 then abs(sum(debit)- sum(credit)) else 0 end credit, \
                                    case when sum(debit)- sum(credit)> 0 then abs(sum(debit)- sum(credit)) else 0 end as debit \
                                        from `tabGL Entry` a \
                                        left join `tabAccount` b on a.against = b.name \
                                        left join `tabSupplier` c on a.against = c.name \
                                        left join `tabCustomer` d on a.against = d.name \
                                        left join `tabEmployee` e on a.against = e.name \
                                        where a.account = '{mfilt_value}' and a.posting_date >= '{mfilt_fdat}' \
                                        and a.posting_date <= '{mfilt_tdat}' and a.against is not null\
                                            and a.company = '{mfilt_company}' and a.is_cancelled = 'No'  "
                                        
                    
                    against_summary_data = frappe.db.sql(against_summary,as_dict=1);
                    report_data = report_data+[{}] +[{'against':'<b>** Against Wise Summary **</b>'}]+ against_summary_data     
                    
                
                if mfilt_doctype != 'Account' and mledger_summary.lower() == 'yes' and mfilt_value:
                    against_summary =f" select against, \
                                    case when sum(debit)- sum(credit)< 0 then abs(sum(debit)- sum(credit)) else 0 end credit, \
                                    case when sum(debit)- sum(credit)> 0 then abs(sum(debit)- sum(credit)) else 0 end as debit \
                                        from `tabGL Entry` \
                                        where party = '{mfilt_value}' and posting_date >= '{mfilt_fdat}' \
                                        and posting_date <= '{mfilt_tdat}' and against is not null\
                                            and company = '{mfilt_company}' and is_cancelled = 'No' \
                                        group by against "
            
                    against_summary = against_summary + " union all " + f" select '<b>Total Against Summary</b>' against,\
                                    case when sum(debit)- sum(credit)< 0 then abs(sum(debit)- sum(credit)) else 0 end credit, \
                                    case when sum(debit)- sum(credit)> 0 then abs(sum(debit)- sum(credit)) else 0 end as debit \
                                        from `tabGL Entry` \
                                        where party = '{mfilt_value}' and posting_date >= '{mfilt_fdat}' \
                                        and posting_date <= '{mfilt_tdat}' and against is not null \
                                            and company = '{mfilt_company}' and is_cancelled = 'No' "
            
                    against_summary_data = frappe.db.sql(against_summary,as_dict=1);
                    report_data = report_data+[{}] +[{'against':'<b>Against Summary</b>'}]+ against_summary_data


                    
                ###  frappe.msgprint(msg=f"data-2441 = {against_summary}",title='debug' )   
                #===END 27/06/2025
            #--- END 30/04/2026         

            
        
        #---START 12/08/2025
            if (mfilt_doctype == 'Account' or mfilt_doctype == 'Supplier' ) and mshow_rcm_only == 1 :
                report_data_rcm = []
                for row in report_data : 
                    if row.get('remarks') and 'RCM' in row.get('remarks') :    
                        row.update({'run_bal':'N/A'})               
                        report_data_rcm.append(row)             
                            
                        
                report_data = report_data_rcm       
        #---END 12/08/2025
        #---03/03/2026
            mbill_to =''
            mship_to=''
            for row in report_data :
                # frappe.throw(msg=f" tmp : {row} ",title='debug ' )   
                  
                #if row.get('against') and ('Total' in row.get('against') or '=>' in row.get('against'))  :
                #    row.update({'formatter':'bold'})
                    
                if m_bil_ship_addr and row.get('voucher_type') == 'Sales Invoice' :
                    mbill_to = m_bil_ship_addr[0] if m_bil_ship_addr[0] else ''
                    mship_to = m_bil_ship_addr[1] if m_bil_ship_addr[1] else ''
                row.update({'billto_addr':mbill_to,'shipto_addr':mship_to})
                #---09/04/2026
                if row.get('against') and 'Period Totals' in row.get('against') :
                    row.update({'run_bal':''})
                #===    
                #---17/09/2026                
                if row.get('voucher_type') == "Payment Entry" :                    
                    mv_no = row.get('voucher_no')                     
                    m_clearance_date = frappe.db.get_value("Payment Entry",mv_no,"clearance_date")                    
                    m_clearance_date = frappe.utils.formatdate(m_clearance_date, "dd-MMM-YYYY")
                    row.update({'payment_clearance_date':m_clearance_date})
                #===


            # frappe.msgprint(msg=f" chk-3053:0000: {report_data} ",title='debug ' )

            #---11/05/2026 START
            
            maddr = []
            party_address=[]
            maddr_a = ""
            party_sql = ""
            if mshow_address == 1 and (mfilt_doctype == 'Customer' or mfilt_doctype == 'Supplier'):
                if mfilt_doctype == 'Customer' :
                    mparty_name = frappe.db.get_value("Customer",mfilt_value,'customer_name')                       
                
                    #Address
                    party_sql = f"select a.link_name , \
                                            ifnull(concat('{mparty_name}',',',address_line1,',',address_line2,',', \
                                                (case when city is not null then city else ifnull(town,'') end),',', \
                                                state,',',country ),'') addres \
                                        from `tabDynamic Link` a \
                                        left join `tabAddress` b on b.name=a.parent \
                                        where 1=1 and \
                                            link_doctype='Customer' \
                        and link_name='{mfilt_value}' \
                                        group by a.link_doctype ,a.link_name , \
                                            concat(address_line1,',',address_line2,',', \
                                                (case when city is not null then city else ifnull(town,'') end), \
                                                ',',state,',',country \
                                                ) \
                                        order by a.link_name limit 1 "

                elif mfilt_doctype == 'Supplier' :
                    mparty_name = frappe.db.get_value("Supplier",mfilt_value,'supplier_name')                    
                
                    #Address
                    party_sql = f"select a.link_name , \
                                            ifnull(concat('{mparty_name}',',',address_line1,',',address_line2,',', \
                                                (case when city is not null then city else ifnull(town,'') end),',', \
                                                state,',',country ),'') addres \
                                        from `tabDynamic Link` a \
                                        left join `tabAddress` b on b.name=a.parent \
                                        where 1=1 and \
                                            link_doctype='Supplier' \
                        and link_name='{mfilt_value}' \
                                        group by a.link_doctype ,a.link_name , \
                                            concat(address_line1,',',address_line2,',', \
                                                (case when city is not null then city else ifnull(town,'') end), \
                                                ',',state,',',country \
                                                ) \
                                        order by a.link_name limit 1 "
                
                party_address = frappe.db.sql(party_sql, as_list=1)  
                
                if party_address :
                    maddr_a = party_address[0][1]              ###list(party_address.values())[0]
                
                report_header = report_header + maddr_a

                # if maddr_a :
                #   maddr.append({'against':maddr_a})           
                #   report_data = maddr + report_data
                    
            #===11/05/2026 END
            # frappe.msgprint(msg=f" chk-3131: {report_data} ",title='debug ' ) 
            #===                


            


            # report_card_summary = get_summary(filters, report_data)
            chart = None
            report_card_summary = None
            data = report_columns,report_data,report_header,chart,report_card_summary
            
            
            
            
        
            
            ### <<< Update prepared_report field >>> ===================================================
            ## frappe.db.set_value("Report","General Ledger - HnsReport","prepared_report",0)
            #doc = frappe.get_doc("Report",report_name)
            #doc.prepared_report = 0
            #doc.db_update()
            ## print("Line 1364 ",doc.prepared_report)
            #frappe.db.commit() 
            
            
		
        return data

def get_summary(filters, data):
	
	mfilt_period=''
	if filters.filt_fdat == None and filters.filt_tdat == None :
		mfilt_period = 'YTD'
	
	if len(mfilt_period) >0 :
		period_data = frappe.get_doc('Hns Period Master',mfilt_period)
		mfilt_fdat = period_data.from_date
		mfilt_tdat = period_data.upto_date
		mperiod_keyword = period_data.keyword
		if len(mperiod_keyword)>0 : 
			mdates = hns.spl_period(mperiod_keyword)
			mfilt_fdat = mdates[0]
			mfilt_tdat = mdates[1]
	else :
		mfilt_fdat = filters.filt_fdat
		mfilt_tdat = filters.filt_tdat

	mfilt_fdat = frappe.utils.add_days(mfilt_fdat, -1)  # Subtract one day to get the opening balance date  

	opening = get_balance_on(
		account=filters.get("filt_value") if filters.get("filt_doctype") == "Account" else None,
		date=mfilt_fdat,
		party_type=filters.get("filt_doctype") if filters.get("filt_doctype") != "Account" else None,
		party=filters.get("filt_value") if filters.get("filt_doctype") != "Account" else None
	)
	closing = get_balance_on(
		account=filters.get("filt_value") if filters.get("filt_doctype") == "Account" else None,
		date=mfilt_tdat,
		party_type=filters.get("filt_doctype") if filters.get("filt_doctype") != "Account" else None,
		party=filters.get("filt_value") if filters.get("filt_doctype") != "Account" else None
	)

	if data:
		total_debit = sum(d.get("debit", 0) for d in data if d.get("posting_date") )
		total_credit = sum(d.get("credit", 0) for d in data if d.get("posting_date") )
	else:
		total_debit = 0
		total_credit = 0

	return [
		{
			"value": opening,
			"label": "Opening Balance",
			"datatype": "Currency",
			"currency": filters.get("currency", "INR"),
			"color": "blue"
		},
		{
			"value": total_debit,
			"label": "Total Debit",
			"datatype": "Currency",
			"currency": filters.get("currency", "INR"),
			"color": "red"
		},
		{
			"value": total_credit,
			"label": "Total Credit",
			"datatype": "Currency",
			"currency": filters.get("currency", "INR"),
			"color": "green"
		},
		{
			"value": closing,
			"label": "Closing Balance",
			"datatype": "Currency",
			"currency": filters.get("currency", "INR"),
			"color": "orange"
		}
	]