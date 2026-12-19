# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
# import frappe
#==========================================
# 04 Apr 26
# Quotation doctype added
# Report choice auto generation or copy paste info added
# Sales and Purchase reconcilliation name changed
# 09 Dec 25
# external doctype join function added
# ver 07 dec 24
# fields updated for null value bug
# ver 15 nov 24 akb
# 12 Jul 25 
# Opening Entry added in Journal Entry report
# ver 28 jun 25
# Week day added for Sunday to mention holiday.
# ver 26 jun 25
# Raj Group: Live site entry not showing
# To add day in column "Last 5 Entries" e.g. 5 may 2025 , Mon
# To add quantity for Repack entries in Manufacture
# All quantity info rows will be at top of Manufature group
# In case of Repack the "Purpose" will also show along with quantity 
# ver 12 jun 25
# Stock entry lock for 10 min changed to 1 day
# Stock Entry Manufacturing and Stock Entry Receipt (if target warehouse available)...
# ... Quantity included in report
# Bank reconcilliation logic updated i.e. based on sales purchase Paid status.
# Draft entry count included.
# Live sale i.e. Same day creation and posting sales entry count added.
# ver 16 may 25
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
    report_columns = None
    report_data  = None
    report_header = 'Doctype Wise Manual Entry - iDashboard'
    mreport_name ='Doctype Wise Manual Entry - iDashboard'
    report_name = mreport_name
    chart = None
    report_card_summary = None
    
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
        repo_choices = 'Creation Date,Journal Entry Analysis'            
        #-------          
        mreport_choice_details = hns.hns_update_report_choice(mreport_name,repo_choices)    
    #--
    

    report_header =  '<b>'+report_header+'</b> <br>'+ mfilt_repo_choice
    mfilt_repo_choice = mfilt_repo_choice.lower()

   


    sql_report_data = None

    if mfilt_repo_choice == 'creation date' :
        sql_report_data_a =f" with base_data as \
                            ( \
                                Select row_number() over(partition by rep_grp,doctyp order by dat desc) id ,t0.* \
                                from (select 'C-1.PURCHASE' rep_grp,'Purchase Order' doctyp,date(creation) dat,count(name) cnt,\
                                    0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt \
                                    from `tabPurchase Order` \
                                    where docstatus<2 and date(creation) <= curdate() \
                                    group by doctyp,date(creation) \
                                    union all \
                                    select 'C-2.PURCHASE' rep_grp,'Purchase Receipt' doctyp,date(creation) dat,count(name) cnt ,\
                                    0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt \
                                    from `tabPurchase Receipt` \
                                    where docstatus<2 and date(creation) <= curdate() \
                                    group by doctyp,date(creation) \
                                    union all \
                                    select 'C-3.PURCHASE' rep_grp,'Purchase Invoice' doctyp,date(creation) dat, \
                                    sum(  case when is_opening != 'Yes' then 1 else 0 end  ) cnt, \
                                    sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
                                    ,sum(case when docstatus=0 then 1 else 0 end) draft_cnt \
                                    from `tabPurchase Invoice` \
                                    where docstatus<2 and date(creation) <= curdate() \
                                    group by doctyp,date(creation) \
                                    union all \
                                    select 'A-1.SALES' rep_grp,'Sales Order' doctyp,date(creation) dat, \
                                    count(name) cnt,0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt  \
                                    from `tabSales Order` \
                                    where docstatus<2 and date(creation) <= curdate() \
                                    group by doctyp,date(creation) \
                                    union all \
                                    select 'A-2.SALES' rep_grp,'Delivery Note' doctyp,date(creation) dat,\
                                    count(name) cnt,0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt  \
                                    from `tabDelivery Note` \
                                    where docstatus<2 and date(creation) <= curdate() \
                                    group by doctyp,date(creation) \
                                    union all \
                                    select 'A-3.SALES' rep_grp,'Sales Invoice' doctyp,date(creation) dat, \
                                    sum(  case when is_opening != 'Yes' then 1 else 0 end  ) cnt, \
                                    sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
                                    ,sum(case when docstatus=0 then 1 else 0 end) draft_cnt  \
                                    from `tabSales Invoice` \
                                    where docstatus<2 and date(creation) <= curdate() \
                                    group by doctyp,date(creation) \
                                        \
                                    union all \
                                    select 'A-3.SALES' rep_grp,'Live Sales Invoice' doctyp,date(creation) dat, \
                                    sum(  case when is_opening != 'Yes' then 1 else 0 end  ) cnt, \
                                    sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
                                    ,sum(case when docstatus=0 then 1 else 0 end) draft_cnt  \
                                    from `tabSales Invoice` \
                                    where docstatus<2 and date(creation) = date(posting_date) \
                                    group by doctyp,date(creation) \
                                        \
                                    union all \
                                    select 'A-4.SALES' rep_grp,'e-Invoice' doctyp,date(creation) dat, \
                                    sum(  case when is_opening != 'Yes' then 1 else 0 end  ) cnt, \
                                    sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
                                    ,sum(case when docstatus=0 then 1 else 0 end) draft_cnt \
                                    from `tabSales Invoice` \
                                    where docstatus<2 and irn is not null and date(creation) <= curdate() \
                                    group by doctyp,date(creation) \
                                    union all \
                                    \
                                    select 'A-4.SALES' rep_grp,'e-Invoice (Qty)' doctyp,date(a.creation) dat, \
                                    sum(  case when a.is_opening != 'Yes' then b.qty else 0 end  ) cnt, \
                                    sum(  case when ifnull(a.is_opening,'') = 'Yes' then b.qty else 0 end) is_opening_cnt \
                                    ,sum(case when a.docstatus=0 then b.qty else 0 end) draft_cnt   \
                                    from `tabSales Invoice` a \
                                    left join `tabSales Invoice Item` b on a.name=b.parent \
                                    where a.docstatus<2 and a.irn is not null and date(a.creation) <= curdate() \
                                    group by doctyp,date(a.creation)    \
                                    union all \
                                    select 'D-1.ACCOUNTS' rep_grp,'Payment : Pay' doctyp,date(creation) dat,  \
                                    sum(  case when is_opening != 'Yes' then 1 else 0 end   ) cnt, \
                                    sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
                                    ,sum(case when docstatus=0 then 1 else 0 end) draft_cnt \
                                    from `tabPayment Entry` \
                                    where docstatus<2 and date(creation) <= curdate() and payment_type = 'Pay' \
                                    group by doctyp,date(creation) \
                                    union all \
                                    select 'D-2.ACCOUNTS' rep_grp,'Payment : Receive' doctyp,date(creation) dat, \
                                    sum(  case when is_opening != 'Yes' then 1 else 0 end  ) cnt, \
                                    sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
                                    ,sum(case when docstatus=0 then 1 else 0 end) draft_cnt \
                                    from `tabPayment Entry` \
                                    where docstatus<2 and date(creation) <= curdate() and payment_type = 'Receive' \
                                    group by doctyp,date(creation) \
                                    union all \
                                    select 'D-3.ACCOUNTS' rep_grp,'Journal Entry' doctyp,date(creation) dat, \
                                    sum( case when is_opening != 'Yes' then 1 else 0 end ) cnt, \
                                    sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
                                    ,sum(case when docstatus=0 then 1 else 0 end) draft_cnt \
                                    from `tabJournal Entry` \
                                    where docstatus<2 and date(creation) <= curdate() and is_system_generated = 0 \
                                    group by doctyp,date(creation) \
                                        \
                                    union all \
                                    select 'D-4.ACCOUNTS' rep_grp,'Purchase Invoice Reconcilliation' doctyp,date(creation) dat, \
                                    sum(  case when is_opening != 'Yes' then 1 else 0 end  ) cnt, \
                                    sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
                                    ,sum(case when docstatus=0 then 1 else 0 end) draft_cnt \
                                    from `tabPurchase Invoice` \
                                    where docstatus<2 and date(creation) <= curdate() and status = 'Paid' \
                                    group by doctyp,date(creation) \
                                    union all \
                                        select 'D-4.ACCOUNTS' rep_grp,'Sales Invoice Reconcilliation' doctyp,date(creation) dat, \
                                    sum(  case when is_opening != 'Yes' then 1 else 0 end  ) cnt, \
                                    sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
                                    ,sum(case when docstatus=0 then 1 else 0 end) draft_cnt \
                                    from `tabSales Invoice` \
                                    where docstatus<2 and date(creation) <= curdate() and status = 'Paid' \
                                    group by doctyp,date(creation) \
                                    \
                                    union all \
                                    select 'D-5.ACCOUNTS' rep_grp,'Payment Reconcilliation' doctyp,date(creation) dat, \
                                    count(name) cnt, \
                                    0 is_opening_cnt,sum(case when docstatus=0 then 1 else 0 end) draft_cnt  \
                                    from `tabHns Payment Reconciliation Print` \
                                    where docstatus=1 and date(creation) <= curdate()  \
                                    group by doctyp,date(creation) \
                                    union all \
                                    select 'B-1.MANUFACTURING' rep_grp,'Stock Entry - Manufacture' doctyp,date(creation) dat,\
                                    sum( case when is_opening != 'Yes' then 1 else 0 end ) cnt, \
                                    sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
                                    ,sum(case when docstatus=0 then 1 else 0 end) draft_cnt \
                                    from `tabStock Entry` \
                                    where docstatus<2 and date(creation) <= curdate() and stock_entry_type='Manufacture' \
                                        and DATEDIFF(date(creation),posting_date)=0 \
                                    group by doctyp,date(creation) \
                                    \
                                    union all \
                                    select 'B-0.MANUFACTURING' rep_grp,'Stock Entry - Manufacture: Detail (Qty)' doctyp,date(b.creation) dat,\
                                    sum( case when is_opening != 'Yes' then qty else 0 end ) cnt, \
                                    sum(  case when ifnull(is_opening,'') = 'Yes' then qty else 0 end) is_opening_cnt \
                                    ,sum(case when b.docstatus=0 then a.qty else 0 end) draft_cnt   \
                                    from `tabStock Entry Detail` a\
                                    left join `tabStock Entry` b on a.parent=b.name \
                                    where b.docstatus<2 and date(b.creation) <= curdate() and stock_entry_type='Manufacture' \
                                        and DATEDIFF(date(b.creation),posting_date)=0 and t_warehouse is not null\
                                    group by doctyp,date(b.creation) \
                                    union all \
                                    select 'B-0.MANUFACTURING' rep_grp, \
                                    concat('Stock Entry - Repack',' - ',c.purpose,' (Qty)' ) doctyp, \
                                    date(b.creation) dat, \
                                    sum( case when b.is_opening != 'Yes' then Qty else 0 end ) cnt, \
                                    sum(  case when ifnull(b.is_opening,'') = 'Yes' then a.Qty else 0 end) is_opening_cnt \
                                    ,sum(case when b.docstatus=0 then 1 else 0 end) draft_cnt   \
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
                                    ,sum(case when docstatus=0 then 1 else 0 end) draft_cnt \
                                    from `tabStock Entry` \
                                    where docstatus<2 and date(creation) <= curdate() and stock_entry_type='Material Issue' \
                                        and DATEDIFF(date(creation),posting_date)=0 \
                                    group by doctyp,date(creation) \
                                    \
                                    union all \
                                    select 'B-3.MANUFACTURING' rep_grp,'Stock Entry - Material Receipt' doctyp,date(creation) dat,\
                                    sum( case when is_opening != 'Yes' then 1 else 0 end ) cnt, \
                                    sum(  case when ifnull(is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
                                    ,sum(case when docstatus=0 then 1 else 0 end) draft_cnt \
                                    from `tabStock Entry` \
                                    where docstatus<2 and date(creation) <= curdate() and stock_entry_type='Material Receipt' \
                                        and DATEDIFF(date(creation),posting_date)=0 \
                                    group by doctyp,date(creation) \
                                    \
                                    union all \
                                    select 'B-0.MANUFACTURING' rep_grp,'Stock Entry - Material Receipt: Detail (Qty)' doctyp,date(b.creation) dat,\
                                    sum( case when is_opening != 'Yes' then qty else 0 end ) cnt, \
                                    sum(  case when ifnull(is_opening,'') = 'Yes' then qty else 0 end) is_opening_cnt \
                                    ,sum(case when b.docstatus=0 then a.qty else 0 end) draft_cnt   \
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
                                    ,sum(case when docstatus=0 then 1 else 0 end) draft_cnt \
                                    from `tabStock Entry` \
                                    where docstatus<2 and date(creation) <= curdate() and stock_entry_type='Material Transfer' \
                                        and DATEDIFF(date(creation),posting_date)=0 \
                                    group by doctyp,date(creation) \
                                    union all \
                                    select 'B-5.MANUFACTURING' rep_grp,concat('Stock Entry - Repack',' - ',b.purpose ) doctyp,date(a.creation) dat,\
                                    sum( case when a.is_opening != 'Yes' then 1 else 0 end ) cnt, \
                                    sum(  case when ifnull(a.is_opening,'') = 'Yes' then 1 else 0 end) is_opening_cnt \
                                    ,sum(case when a.docstatus=0 then 1 else 0 end) draft_cnt   \
                                    from `tabStock Entry` a left join `tabStock Entry Type` b on a.stock_entry_type = b.name \
                                    where a.docstatus<2 and date(a.creation) <= curdate() and b.purpose='Repack' \
                                        and DATEDIFF(date(a.creation),a.posting_date)=0 \
                                    group by doctyp,date(creation) \
                                    \
            union all \
            select 'E-1.QUOTATION' rep_grp,concat('Quotation') doctyp,date(a.creation) dat,\
            sum(1) cnt, \
            sum(0) is_opening_cnt \
            ,sum(case when a.docstatus=0 then 1 else 0 end) draft_cnt   \
            from `tabQuotation` a \
            where a.docstatus<2 and date(a.creation) <= curdate()  \
                and DATEDIFF(date(a.creation),a.transaction_date)=0 \
            group by doctyp,date(creation) \
                                    ) t0 ) \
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
                                from (select 'Purchase Order' doctyp,date(transaction_date) dat,count(name) cnt \
                                    from `tabPurchase Order` \
                                    where docstatus<2 and date(transaction_date) <= curdate() \
                                    group by doctyp,date(transaction_date) \
                                    union all \
                                    select 'Purchase Receipt' doctyp,date(posting_date) dat,count(name) cnt \
                                    from `tabPurchase Receipt` \
                                    where docstatus<2 and date(posting_date) <= curdate() \
                                    group by doctyp,date(posting_date)  \
                                    union all \
                                    select 'Purchase Invoice' doctyp,date(posting_date) dat,count(name) cnt \
                                    from `tabPurchase Invoice` \
                                    where docstatus<2 and date(posting_date) <= curdate() \
                                    group by doctyp,date(posting_date) \
                                    union all \
                                    select 'Sales Order' doctyp,date(transaction_date) dat,count(name) cnt \
                                    from `tabSales Order` \
                                    where docstatus<2 and date(transaction_date) <= curdate() \
                                    group by doctyp,date(transaction_date) \
                                    union all \
                                    select 'Delivery Note' doctyp,date(posting_date) dat,count(name) cnt \
                                    from `tabDelivery Note` \
                                    where docstatus<2 and date(posting_date) <= curdate() \
                                    group by doctyp,date(posting_date) \
                                    union all \
                                    select 'Sales Invoice' doctyp,date(posting_date) dat,count(name) cnt \
                                    from `tabSales Invoice` \
                                    where docstatus<2 and date(posting_date) <= curdate() \
                                    group by doctyp,date(posting_date) \
                                    \
                                    union all \
                                    select 'Live Sales Invoice' doctyp,date(posting_date) dat,count(name) cnt \
                                    from `tabSales Invoice` \
                                    where docstatus<2 and date(creation) = date(posting_date) \
                                    group by doctyp,date(posting_date) \
                                    union all \
                                    select 'e-Invoice' doctyp,date(posting_date) dat,count(name) cnt \
                                    from `tabSales Invoice` \
                                    where docstatus<2 and date(posting_date) <= curdate() and irn is not null  \
                                    group by doctyp,date(posting_date) \
                                        \
                                    union all \
                                    select 'e-Invoice (Qty)' doctyp,date(a.posting_date) dat,sum(b.qty) cnt \
                                    from `tabSales Invoice` a \
                                    left join `tabSales Invoice Item` b on a.name=b.parent \
                                    where a.docstatus<2 and date(a.posting_date) <= curdate() and a.irn is not null  \
                                    group by doctyp,date(a.posting_date) \
                                    union all \
                                    select 'Payment : Pay' doctyp,date(posting_date) dat,count(name) cnt \
                                    from `tabPayment Entry` \
                                    where docstatus<2 and date(posting_date) <= curdate() and payment_type = 'Pay' \
                                    group by doctyp,date(posting_date) \
                                    union all \
                                    select 'Payment : Receive' doctyp,date(posting_date) dat,count(name) cnt \
                                    from `tabPayment Entry` \
                                    where docstatus<2 and date(posting_date) <= curdate() and payment_type = 'Receive' \
                                    group by doctyp,date(posting_date) \
                                    union all \
                                    select 'Journal Entry' doctyp,date(posting_date) dat,count(name) cnt \
                                    from `tabJournal Entry` \
                                    where docstatus<2 and date(posting_date) <= curdate()  \
                                    group by doctyp,date(posting_date) \
                                    union all \
                                    select 'Stock Entry - Manufacture' doctyp,date(posting_date) dat,count(name) cnt \
                                    from `tabStock Entry` \
                                    where docstatus<2 and date(posting_date) <= curdate() and stock_entry_type='Manufacture' \
                                    group by doctyp,date(posting_date) \
                                            \
                                    union all \
                                    select 'Stock Entry - Manufacture: Detail (Qty)' doctyp,date(b.posting_date) dat,sum(a.qty) cnt \
                                    from `tabStock Entry Detail` a left join `tabStock Entry` b on a.parent=b.name \
                                    where b.docstatus<2 and date(b.posting_date) <= curdate() and stock_entry_type='Manufacture' \
                                        and t_warehouse is not null \
                                    group by doctyp,date(b.posting_date) \
                                            \
                                    union all \
                                    select 'Stock Entry - Material Issue' doctyp,date(posting_date) dat,count(name) cnt \
                                    from `tabStock Entry` \
                                    where docstatus<2 and date(posting_date) <= curdate() and stock_entry_type='Material Issue' \
                                        and DATEDIFF(date(creation),posting_date)=0 \
                                    group by doctyp,date(posting_date) \
                                    union all \
                                    select 'Stock Entry - Material Transfer' doctyp,date(posting_date) dat,count(name) cnt \
                                    from `tabStock Entry` \
                                    where docstatus<2 and date(posting_date) <= curdate() and stock_entry_type='Material Transfer' \
                                        and DATEDIFF(date(creation),posting_date)=0 \
                                    group by doctyp,date(posting_date) \
                                    union all \
                                    select 'Stock Entry - Material Receipt' doctyp,date(posting_date) dat,count(name) cnt \
                                    from `tabStock Entry` \
                                    where docstatus<2 and date(posting_date) <= curdate() and stock_entry_type='Material Receipt' \
                                    group by doctyp,date(posting_date)  \
                                    union all \
                                    select 'Stock Entry - Material Receipt: Detail (Qty)' doctyp,date(b.posting_date) dat,sum(a.qty) cnt \
                                    from `tabStock Entry Detail` a left join `tabStock Entry` b on a.parent=b.name \
                                    where b.docstatus<2 and date(b.posting_date) <= curdate() and stock_entry_type='Material Receipt' \
                                        and t_warehouse is not null \
                                    group by doctyp,date(b.posting_date) \
                                            \
                                    union all    \
                                    select concat('Stock Entry - Repack',' - ',b.purpose ) doctyp,date(a.posting_date) dat,count(a.name) cnt \
                                    from `tabStock Entry` a left join `tabStock Entry Type` b on a.stock_entry_type = b.name  \
                                    where a.docstatus<2 and date(a.posting_date) <= curdate()  \
                                        and DATEDIFF(date(a.creation),a.posting_date)=0 and b.purpose='Repack' \
                                    group by doctyp,date(a.posting_date) \
                                    union all    \
                                    select concat('Stock Entry - Repack',' - ',b.purpose,' (Qty)' ) doctyp,date(a.posting_date) dat,sum(c.qty) cnt \
                                    from `tabStock Entry` a left join `tabStock Entry Type` b on a.stock_entry_type = b.name  \
                                    left join `tabStock Entry Detail` c on a.name=c.parent \
                                    where a.docstatus<2 and date(a.posting_date) <= curdate()  \
                                        and DATEDIFF(date(a.creation),a.posting_date)=0 and b.purpose='Repack' \
                                        and t_warehouse is not null \
                                    group by doctyp,date(a.posting_date) \
                                    union all \
                                    select 'Stock Entry - Material Receipt' doctyp,date(posting_date) dat,count(name) cnt \
                                    from `tabStock Entry` \
                                    where docstatus<2 and date(posting_date) <= curdate() and stock_entry_type='Repack' \
                                    group by doctyp,date(posting_date) \
                                    union all \
                                    select 'Purchase Invoice Reconcilliation' doctyp,date(posting_date) dat,count(name) cnt \
                                    from `tabPurchase Invoice` \
                                    where docstatus<2 and date(posting_date) <= curdate() and status = 'Paid' \
                                    group by doctyp,date(posting_date) \
                                        \
                                    union all \
                                    select 'Sales Invoice Reconcilliation' doctyp,date(posting_date) dat,count(name) cnt \
                                    from `tabSales Invoice` \
                                    where docstatus<2 and date(posting_date) <= curdate()  and status = 'Paid'  \
                                    group by doctyp,date(posting_date) \
                                        \
                                    union all \
                                    select 'Payment Reconcilliation' doctyp,date(creation) dat,count(name) cnt \
                                    from `tabHns Payment Reconciliation Print` \
                                    where docstatus=1 and date(creation) <= curdate() \
                                    group by doctyp,date(creation) \
            union all \
            select 'Quotation' doctyp,date(creation) dat,count(name) cnt \
            from `tabQuotation` \
            where docstatus=1 and date(creation) <= curdate() \
            group by doctyp,date(creation) \
                                    ) t0 order by doctyp,dat desc) \
                                    \
                            select doctyp,group_concat(date_format(dat,'%d-%b-%y,%a'),' : ',cast(cnt as int) order by dat desc separator ',<br>') dates\
                            from base_data where id<=5 group by doctyp \
                            order by doctyp,dat desc     "
                            
                            #select doctyp,dat last_date ,cnt last_day_count \
                            #from base_data \
                            #where id=1  "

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

    if mfilt_repo_choice == 'creation date':                        
         
        det_report_data_a = frappe.db.sql(sql_report_data_a, as_dict=True);
        
        det_report_data_b = frappe.db.sql(sql_report_data_b, as_dict=True);
        

    det_report_data = ''    
    if mfilt_repo_choice == 'journal entry analysis' : 
         
        det_report_data = frappe.db.sql(sql_report_data, as_dict=True);
        

    if mfilt_repo_choice == 'creation date': 
        report_data = det_report_data_a
    else :
        report_data = det_report_data  
        

        
    col_string = []
    if mfilt_repo_choice == 'creation date' :
        col_string = col_string+hns.create_cols("doctyp","Document Type","Data",'left',200,0,"")
        #col_string = col_string+hns.create_cols("last_7_days","Last 7 Days","Int",'right',100,0)
        #col_string = col_string+hns.create_cols("last_15_days","Last 15 Days","Int",'right',100,0)
        
        col_string = col_string+hns.create_cols("dynamic_info","7days(%)/15days(%)/Total [Draft]","Data",'left',250,0,"")
        col_string = col_string+hns.create_cols("opn_entry","Opening Entries","Int",'right',100,0)
        col_string = col_string+hns.create_cols("dates","Last 5 dates of Entry","Data",'left',150,0,"")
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
            if row.get('doctyp') == 'Payment Reconcilliation' :
                payment_recon = 'y' 
                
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
        if payment_recon == 'n' :
            report_data.append({'doctyp':'Payment Reconcilliation','rep_grp':'D-5.ACCOUNTS'})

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

            ###frappe.msgprint(msg=f"data-63 = {live_sales_invoice}||{row}",title='debug' )
                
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
        
        
    #frappe.throw(msg=f"data-000 = {report_data}",title='debug' )   
    if mfilt_repo_choice == 'creation date' :
        for row in report_data :
            if  row.get('dates') :
                row.update({'dates':row.dates.replace('Mon','')})
                row.update({'dates':row.dates.replace('Tue','')})
                row.update({'dates':row.dates.replace('Wed','')})
                row.update({'dates':row.dates.replace('Thu','')})
                row.update({'dates':row.dates.replace('Fri','')})
                row.update({'dates':row.dates.replace('Sat','')})
            
    #**************************
    #Report Choice Flow control
    #**************************
    if mfilt_repo_choice  :
        data = col_string,report_data ,report_header 
    else :
        frappe.msgprint(msg=f" <b>****</b> = Default Report Choice Generation...<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...and Party or Account...",title='Alert...!!! ' ) 
            
            
 
    return  data
