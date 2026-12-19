# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 24 Apr 26
# Report creation startecd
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
    report_header = 'Tool to Diagnose Party Balance Discrepancy - HnsTools'
    mreport_name = 'Tool to Diagnose Party Balance Discrepancy - HnsTools'
    report_name = mreport_name
    chart = None
    report_card_summary = None

    mfilt_doctype = '' if filters.filt_doctype == None else filters.filt_doctype
    mfilt_repo_choice = 'Detail' if filters.filt_repo_choice == None else filters.filt_repo_choice
    mfilt_company = '' if filters.filt_company == None else filters.filt_company
    where_company = f" and gl.company='{mfilt_company}' " if mfilt_company else ""

    mfilt_fdat = '1900-01-01' if filters.filt_fdat == None else filters.filt_fdat
    mfilt_tdat = '2099-12-31' if filters.filt_tdat == None else filters.filt_tdat
    #where_date = 

    mfilt_party = '' if filters.filt_party == None else filters.filt_party
    mfilt_party = ", ".join([f'"{code}"' for code in mfilt_party])
    where_party = f" and gl.party in ({mfilt_party}) "  if mfilt_party else ""

    mall_party = '' if filters.all_party == None else filters.all_party
    where_all_party = " " if mall_party else f" and (ifnull(opn_bal, 0) + ifnull(tot_debit, 0) - ifnull(tot_credit, 0)) != tot_unreco "



    if mfilt_doctype == "Customer" and mfilt_repo_choice == "Summary":
        sql = f" select *,(ifnull(opn_bal,0) +ifnull(tot_debit,0) -ifnull(tot_credit,0)) cl_bal \
                        ,'' typ, '' ENTRY_NO, 0 UNRECONCILE_AMOUNT \
                    from \
                            /*GL Data*/ \
                            (select party,customer_name party_name,sum(opn_bal) opn_bal,sum(tot_debit) tot_debit,sum(tot_credit) tot_credit \
                            from \
                            (select party,customer_name, sum(case when posting_date < '2025-04-01' \
                                then ifnull(debit,0)-ifnull(credit,0) else 0 end) opn_bal,0 tot_debit,0 tot_credit \
                            from `tabGL Entry` a \
                            left join `tabCustomer` b on a.party=b.name \
                            where length(customer_name)>2 and is_cancelled != 1 \
                            group by customer_name \
                            union all \
                            select party,customer_name,0,sum(ifnull(debit,0)) tot_debit,sum(ifnull(credit,0)) tot_credit \
                            from `tabGL Entry` a \
                            left join `tabCustomer` b on a.party=b.name \
                            where length(customer_name)>2  and is_cancelled != 1 \
                                and posting_date>='2025-04-01' and posting_date <= '2026-04-18' \
                            group by customer_name) glakb group by party,customer_name) gl \
                                \
                            left join \
                            \
                            \
                            /*Un-reconcile Data*/ \
                            (select \
                            customer,sum(unc_amt) tot_unreco,sum(case when grp='Invoice Pending' then unc_amt else 0 end) invoice_pending, \
                                sum(case when grp='Journal Unreoncilled' then unc_amt else 0 end) journal_unreco, \
                                sum(case when grp='Payment Unreconciled' then unc_amt else 0 end) payment_unreco \
                            from \
                                ( \
                                select \
                                grp,customer,unc_amt    \
                                from \
                                    ( \
                                    select \
                                    Customer,'Invoice Pending' grp,sum(UNRECONCILE_AMOUNT) unc_amt \
                                    from \
                                        (SELECT pi.name AS ENTRY_NO, \
                                            pi.customer AS Customer, \
                                            pi.outstanding_amount AS UNRECONCILE_AMOUNT \
                                        FROM `tabSales Invoice` AS pi \
                                        WHERE pi.outstanding_amount != 0 AND pi.docstatus = 1) aaa \
                                    group by Customer \
                                    \
                                    UNION ALL \
                                    select Customer,'Journal Unreoncilled' grp,sum(UNRECONCILE_AMOUNT) unc_amt \
                                    from \
                                        (SELECT jea.parent AS ENTRY_NO, \
                                            jea.party AS Customer, \
                                            jea.debit_in_account_currency AS UNRECONCILE_AMOUNT \
                                        from `tabJournal Entry Account` AS jea  \
                                        LEFT JOIN `tabJournal Entry` AS je ON je.name=jea.parent \
                                        WHERE jea.reference_name IS NULL AND jea.reference_type IS NULL \
                                            AND jea.party_type = 'Customer' \
                                            AND jea.debit_in_account_currency != 0 AND je.docstatus = 1 \
                                            AND je.is_system_generated = 0 \
                                            AND jea.debit_in_account_currency != 0   ) bbb \
                                    group by Customer     \
                                    union all \
                                    SELECT Customer,'Payment Unreconciled' grp,SUM(on_account_amount)*-1 \
                                    from \
                                        ( \
                                        SELECT pe.name, pe.party Customer, pe.paid_amount, \
                                            COALESCE(SUM(per.allocated_amount), 0) AS allocated_amount, \
                                            (pe.paid_amount - COALESCE(SUM(per.allocated_amount), 0)) AS on_account_amount \
                                        FROM `tabPayment Entry` pe \
                                        LEFT JOIN `tabPayment Entry Reference` per \
                                            ON per.parent = pe.name \
                                        WHERE pe.docstatus = 1 \
                                        GROUP BY pe.name, pe.party, pe.paid_amount \
                                        HAVING on_account_amount != 0 \
                                        ) ddd \
                                    group by Customer      \
                                    ) xyz \
                                group by customer ,grp \
                                ) unreco \
                            group by customer )  unreco_amount on gl.party=unreco_amount.customer where 1=1 {where_party} {where_all_party} " 
    


    if mfilt_doctype == "Customer" and mfilt_repo_choice == "Detail":
        sql = f" select party_name,ENTRY_NO,typ,UNRECONCILE_AMOUNT,ROW_NUMBER() OVER (PARTITION BY party_name ORDER BY party_name) AS serial_no, \
                        \
                    (case when (ROW_NUMBER() OVER (PARTITION BY party_name ORDER BY party_name)) = 1 then     \
                        (ifnull(opn_bal,0) +ifnull(tot_debit,0) - ifnull(tot_credit,0)) else 0 end) cl_bal \
                    ,(case when (ROW_NUMBER() OVER (PARTITION BY party_name ORDER BY party_name)) = 1 then     \
                        (opn_bal) else 0 end) opn_bal \
                    ,(case when (ROW_NUMBER() OVER (PARTITION BY party_name ORDER BY party_name)) = 1 then     \
                        (tot_debit) else 0 end) tot_debit \
                    ,(case when (ROW_NUMBER() OVER (PARTITION BY party_name ORDER BY party_name)) = 1 then     \
                        (tot_credit) else 0 end) tot_credit \
                    \
                    ,0 tot_unreco, 0 invoice_pending, 0 journal_unreco, 0 payment_unreco \
                    from \
                            /*GL Data*/ \
                            (select party,customer_name party_name,sum(opn_bal) opn_bal,sum(tot_debit) tot_debit,sum(tot_credit) tot_credit \
                            from \
                            (select party,customer_name, sum(case when posting_date < '2025-04-01' \
                                then ifnull(debit,0)-ifnull(credit,0) else 0 end) opn_bal,0 tot_debit,0 tot_credit \
                            from `tabGL Entry` a \
                            left join `tabCustomer` b on a.party=b.name \
                            where length(customer_name)>2 and is_cancelled != 1 \
                            group by customer_name \
                            union all \
                            select party,customer_name,0,sum(ifnull(debit,0)) tot_debit,sum(ifnull(credit,0)) tot_credit \
                            from `tabGL Entry` a \
                            left join `tabCustomer` b on a.party=b.name \
                            where length(customer_name)>2  and is_cancelled != 1 \
                                and posting_date>='2025-04-01' and posting_date <= '2026-04-18' \
                            group by customer_name) glakb group by party,customer_name) gl \
                                \
                            left join \
                            \
                            \
                            /*Un-reconcile Data*/ \
                            ( \
                SELECT 'Unreco Invoice' typ,pi.name AS ENTRY_NO, pi.customer AS Customer, pi.outstanding_amount AS UNRECONCILE_AMOUNT \
                    FROM `tabSales Invoice` AS pi \
                    WHERE pi.outstanding_amount != 0  AND pi.docstatus = 1 \
                UNION ALL \
                    SELECT 'Unreco Journal Entry' typ,jea.parent AS ENTRY_NO, jea.party AS Customer, jea.debit_in_account_currency AS UNRECONCILE_AMOUNT \
                    from `tabJournal Entry Account` AS jea \
                    LEFT JOIN `tabJournal Entry` AS je ON je.name = jea.parent \
                    WHERE jea.reference_name IS NULL AND jea.reference_type IS NULL AND jea.party_type = 'Customer' \
                    AND jea.debit_in_account_currency != 0 AND je.docstatus = 1 AND je.is_system_generated = 0 \
                    AND jea.debit_in_account_currency != 0 \
                union all \
                    SELECT 'Unreco Payment Entry' typ,pe.name, pe.party Customer, \
                    (pe.paid_amount - COALESCE(SUM(per.allocated_amount),0))*(-1) AS on_account_amount \
                    FROM `tabPayment Entry` pe \
                    LEFT JOIN `tabPayment Entry Reference` per ON per.parent = pe.name \
                    WHERE pe.docstatus = 1 \
                    GROUP BY pe.name, pe.party, pe.paid_amount \
                    HAVING on_account_amount != 0   \
                        )  unreco_amount on gl.party=unreco_amount.customer where 1=1 {where_party} " 
        


    #--- Supplier ---55-------------------------------------------------------------------------------------------------------
    if mfilt_doctype == "Supplier" and mfilt_repo_choice == "Summary":
        sql = f" select *,(ifnull(opn_bal,0) +ifnull(tot_debit,0) -ifnull(tot_credit,0)) cl_bal \
                        ,'' typ, '' ENTRY_NO, 0 UNRECONCILE_AMOUNT \
                    from \
                            /*GL Data*/ \
                            (select party,supplier_name party_name,sum(opn_bal) opn_bal,sum(tot_debit) tot_debit,sum(tot_credit) tot_credit \
                            from \
                            (select party,supplier_name, sum(case when posting_date < '2025-04-01' \
                                then ifnull(debit,0)-ifnull(credit,0) else 0 end) opn_bal,0 tot_debit,0 tot_credit \
                            from `tabGL Entry` a \
                            left join `tabSupplier` b on a.party=b.name \
                            where length(supplier_name)>2 and is_cancelled != 1 \
                            group by supplier_name \
                            union all \
                            select party,supplier_name,0,sum(ifnull(debit,0)) tot_debit,sum(ifnull(credit,0)) tot_credit \
                            from `tabGL Entry` a \
                            left join `tabSupplier` b on a.party=b.name \
                            where length(supplier_name)>2  and is_cancelled != 1 \
                                and posting_date>='2025-04-01' and posting_date <= '2026-04-18' \
                            group by supplier_name) glakb group by party,supplier_name) gl \
                                \
                            left join \
                            \
                            \
                            /*Un-reconcile Data*/ \
                            (select \
                            supplier,sum(unc_amt) tot_unreco,sum(case when grp='Invoice Pending' then unc_amt else 0 end) invoice_pending, \
                                sum(case when grp='Journal Unreoncilled' then unc_amt else 0 end) journal_unreco, \
                                sum(case when grp='Payment Unreconciled' then unc_amt else 0 end) payment_unreco \
                            from \
                                ( \
                                select \
                                grp,supplier,unc_amt    \
                                from \
                                    ( \
                                    select \
                                    Supplier,'Invoice Pending' grp,sum(UNRECONCILE_AMOUNT)*(-1) unc_amt \
                                    from \
                                        (SELECT pi.name AS ENTRY_NO, \
                                            pi.supplier AS Supplier, \
                                            pi.outstanding_amount AS UNRECONCILE_AMOUNT \
                                        FROM `tabPurchase Invoice` AS pi \
                                        WHERE pi.outstanding_amount != 0 AND pi.docstatus = 1) aaa \
                                    group by Supplier \
                                    \
                                    UNION ALL \
                                    select Supplier,'Journal Unreoncilled' grp,sum(UNRECONCILE_AMOUNT) unc_amt \
                                    from \
                                        (SELECT jea.parent AS ENTRY_NO, \
                                            jea.party AS Supplier, \
                                            jea.debit_in_account_currency AS UNRECONCILE_AMOUNT \
                                        from `tabJournal Entry Account` AS jea  \
                                        LEFT JOIN `tabJournal Entry` AS je ON je.name=jea.parent \
                                        WHERE jea.reference_name IS NULL AND jea.reference_type IS NULL \
                                            AND jea.party_type = 'Supplier' \
                                            AND jea.debit_in_account_currency != 0 AND je.docstatus = 1 \
                                            AND je.is_system_generated = 0 \
                                            AND jea.debit_in_account_currency != 0   ) bbb \
                                    group by Supplier     \
                                    union all \
                                    SELECT Supplier,'Payment Unreconciled' grp,SUM(on_account_amount) \
                                    from \
                                        ( \
                                        SELECT pe.name, pe.party Supplier, pe.paid_amount, \
                                            COALESCE(SUM(per.allocated_amount), 0) AS allocated_amount, \
                                            (pe.paid_amount - COALESCE(SUM(per.allocated_amount), 0)) AS on_account_amount \
                                        FROM `tabPayment Entry` pe \
                                        LEFT JOIN `tabPayment Entry Reference` per \
                                            ON per.parent = pe.name \
                                        WHERE pe.docstatus = 1 \
                                        GROUP BY pe.name, pe.party, pe.paid_amount \
                                        HAVING on_account_amount != 0 \
                                        ) ddd \
                                    group by Supplier      \
                                    ) xyz \
                                group by supplier ,grp \
                                ) unreco \
                            group by supplier )  unreco_amount on gl.party=unreco_amount.supplier where 1=1 {where_party} {where_all_party} " 
    


    if mfilt_doctype == "Supplier" and mfilt_repo_choice == "Detail":
        sql = f" select party_name,ENTRY_NO,typ,UNRECONCILE_AMOUNT,ROW_NUMBER() OVER (PARTITION BY party_name ORDER BY party_name) AS serial_no, \
                        \
                    (case when (ROW_NUMBER() OVER (PARTITION BY party_name ORDER BY party_name)) = 1 then     \
                        (ifnull(opn_bal,0) +ifnull(tot_debit,0) - ifnull(tot_credit,0)) else 0 end) cl_bal \
                    ,(case when (ROW_NUMBER() OVER (PARTITION BY party_name ORDER BY party_name)) = 1 then     \
                        (opn_bal) else 0 end) opn_bal \
                    ,(case when (ROW_NUMBER() OVER (PARTITION BY party_name ORDER BY party_name)) = 1 then     \
                        (tot_debit) else 0 end) tot_debit \
                    ,(case when (ROW_NUMBER() OVER (PARTITION BY party_name ORDER BY party_name)) = 1 then     \
                        (tot_credit) else 0 end) tot_credit \
                    \
                    ,0 tot_unreco, 0 invoice_pending, 0 journal_unreco, 0 payment_unreco \
                    from \
                            /*GL Data*/ \
                            (select party,supplier_name party_name,sum(opn_bal) opn_bal,sum(tot_debit) tot_debit,sum(tot_credit) tot_credit \
                            from \
                            (select party,supplier_name, sum(case when posting_date < '2025-04-01' \
                                then ifnull(debit,0)-ifnull(credit,0) else 0 end) opn_bal,0 tot_debit,0 tot_credit \
                            from `tabGL Entry` a \
                            left join `tabSupplier` b on a.party=b.name \
                            where length(supplier_name)>2 and is_cancelled != 1 \
                            group by supplier_name \
                            union all \
                            select party,supplier_name,0,sum(ifnull(debit,0)) tot_debit,sum(ifnull(credit,0)) tot_credit \
                            from `tabGL Entry` a \
                            left join `tabSupplier` b on a.party=b.name \
                            where length(supplier_name)>2  and is_cancelled != 1 \
                                and posting_date>='2025-04-01' and posting_date <= '2026-04-18' \
                            group by supplier_name) glakb group by party,supplier_name) gl \
                                \
                            left join \
                            \
                            \
                            /*Un-reconcile Data*/ \
                            ( \
                SELECT 'Unreco Invoice' typ,pi.name AS ENTRY_NO, pi.supplier AS Supplier, pi.outstanding_amount*(-1) AS UNRECONCILE_AMOUNT \
                    FROM `tabPurchase Invoice` AS pi \
                    WHERE pi.outstanding_amount != 0  AND pi.docstatus = 1 \
                UNION ALL \
                    SELECT 'Unreco Journal Entry' typ,jea.parent AS ENTRY_NO, jea.party AS Supplier, jea.debit_in_account_currency AS UNRECONCILE_AMOUNT \
                    from `tabJournal Entry Account` AS jea \
                    LEFT JOIN `tabJournal Entry` AS je ON je.name = jea.parent \
                    WHERE jea.reference_name IS NULL AND jea.reference_type IS NULL AND jea.party_type = 'Supplier' \
                    AND jea.debit_in_account_currency != 0 AND je.docstatus = 1 AND je.is_system_generated = 0 \
                    AND jea.debit_in_account_currency != 0 \
                union all \
                    SELECT 'Unreco Payment Entry' typ,pe.name, pe.party Supplier, \
                    (pe.paid_amount - COALESCE(SUM(per.allocated_amount),0)) AS on_account_amount \
                    FROM `tabPayment Entry` pe \
                    LEFT JOIN `tabPayment Entry Reference` per ON per.parent = pe.name \
                    WHERE pe.docstatus = 1 \
                    GROUP BY pe.name, pe.party, pe.paid_amount \
                    HAVING on_account_amount != 0   \
                        )  unreco_amount on gl.party=unreco_amount.supplier where 1=1 {where_party} " 
    #=======================================================================================================================    
        
    ### frappe.msgprint(msg=f" chk-000:  {sql}      ",title='Debug !!! ' )
    det_report_data = frappe.db.sql(sql, as_dict=True);
    ###frappe.msgprint(msg=f" chk-000:  {det_report_data}      ",title='Debug !!! ' )

    hns.show_report_query(report_name,sql)

    report_data = det_report_data

    col_string = []
    if mfilt_repo_choice == "Summary" and mfilt_doctype == "Customer" :
        col_string = col_string+hns.set_df_column("party_name","Party Name","Data",'left',150)
        col_string = col_string+hns.set_df_column("opn_bal","GL Opening Bal.","Float",'right',150)
        col_string = col_string+hns.set_df_column("tot_debit","GL Period Dr","Float",'right',150)
        col_string = col_string+hns.set_df_column("tot_credit","GL Period Cr","Float",'right',150)
        col_string = col_string+hns.set_df_column("cl_bal","GL Closing","Float",'right',150)
        col_string = col_string+hns.set_df_column("tot_unreco","Total Unreco","Float",'right',150)
        col_string = col_string+hns.set_df_column("invoice_pending","Invoice Pending","Float",'right',150)
        col_string = col_string+hns.set_df_column("journal_unreco","Journal Unreco","Float",'right',150)
        col_string = col_string+hns.set_df_column("payment_unreco","Payment Unreco","Float",'right',150)
        
        col_string = col_string+hns.set_df_column("typ","Entry type","Data",'left',150,0,"",0)
        col_string = col_string+hns.set_df_column("ENTRY_NO","ID","Data",'left',150,0,"",0)
        col_string = col_string+hns.set_df_column("UNRECONCILE_AMOUNT","Unreco Amt","Float",'right',150,0,"",0)
        
        result = hns.gen_report(report_data,report_name,"Summary",col_string)

    if mfilt_repo_choice == "Detail"  and mfilt_doctype == "Customer" :
        col_string = col_string+hns.set_df_column("party_name","Party Name","Data",'left',150,0,"",1,"1")
        col_string = col_string+hns.set_df_column("typ","Entry type","Data",'left',250)
        col_string = col_string+hns.set_df_column("ENTRY_NO","ID","Data",'left',200)
        col_string = col_string+hns.set_df_column("opn_bal","GL Opening Bal.","Float",'right',150,2,"",1,"","1")
        col_string = col_string+hns.set_df_column("tot_debit","GL Period Dr","Float",'right',150,2,"",1,"","1")
        col_string = col_string+hns.set_df_column("tot_credit","GL Period Cr","Float",'right',150,2,"",1,"","1")
        col_string = col_string+hns.set_df_column("cl_bal","GL Closing","Float",'right',150,2,"",1,"","1")
        col_string = col_string+hns.set_df_column("UNRECONCILE_AMOUNT","Unreco Amt","Float",'right',150)
        
        col_string = col_string+hns.set_df_column("tot_unreco","Total Unreco","Float",'right',150,2,"",0)
        col_string = col_string+hns.set_df_column("invoice_pending","Invoice Pending","Float",'right',150,2,"",0)
        col_string = col_string+hns.set_df_column("journal_unreco","Journal Unreco","Float",'right',150,2,"",0)
        col_string = col_string+hns.set_df_column("payment_unreco","Payment Unreco","Float",'right',150,2,"",0)

        result = hns.gen_report(report_data,report_name,"Detail",col_string)

    #--- Supplier ----------------------------------------------------------------------------------
    if mfilt_repo_choice == "Summary" and mfilt_doctype == "Supplier" :
        col_string = col_string+hns.set_df_column("party_name","Party Name","Data",'left',150)
        col_string = col_string+hns.set_df_column("opn_bal","GL Opening Bal.","Float",'right',150)
        col_string = col_string+hns.set_df_column("tot_debit","GL Period Dr","Float",'right',150)
        col_string = col_string+hns.set_df_column("tot_credit","GL Period Cr","Float",'right',150)
        col_string = col_string+hns.set_df_column("cl_bal","GL Closing","Float",'right',150)
        col_string = col_string+hns.set_df_column("tot_unreco","Total Unreco","Float",'right',150)
        col_string = col_string+hns.set_df_column("invoice_pending","Invoice Pending","Float",'right',150)
        col_string = col_string+hns.set_df_column("journal_unreco","Journal Unreco","Float",'right',150)
        col_string = col_string+hns.set_df_column("payment_unreco","Payment Unreco","Float",'right',150)
        
        col_string = col_string+hns.set_df_column("typ","Entry type","Data",'left',150,0,"",0)
        col_string = col_string+hns.set_df_column("ENTRY_NO","ID","Data",'left',150,0,"",0)
        col_string = col_string+hns.set_df_column("UNRECONCILE_AMOUNT","Unreco Amt","Float",'right',150,0,"",0)
        
        result = hns.gen_report(report_data,report_name,"Summary",col_string)

    if mfilt_repo_choice == "Detail"  and mfilt_doctype == "Supplier" :
        col_string = col_string+hns.set_df_column("party_name","Party Name","Data",'left',150,0,"",1,"1")
        col_string = col_string+hns.set_df_column("typ","Entry type","Data",'left',250)
        col_string = col_string+hns.set_df_column("ENTRY_NO","ID","Data",'left',200)
        col_string = col_string+hns.set_df_column("opn_bal","GL Opening Bal.","Float",'right',150,2,"",1,"","1")
        col_string = col_string+hns.set_df_column("tot_debit","GL Period Dr","Float",'right',150,2,"",1,"","1")
        col_string = col_string+hns.set_df_column("tot_credit","GL Period Cr","Float",'right',150,2,"",1,"","1")
        col_string = col_string+hns.set_df_column("cl_bal","GL Closing","Float",'right',150,2,"",1,"","1")
        col_string = col_string+hns.set_df_column("UNRECONCILE_AMOUNT","Unreco Amt","Float",'right',150)
        
        col_string = col_string+hns.set_df_column("tot_unreco","Total Unreco","Float",'right',150,2,"",0)
        col_string = col_string+hns.set_df_column("invoice_pending","Invoice Pending","Float",'right',150,2,"",0)
        col_string = col_string+hns.set_df_column("journal_unreco","Journal Unreco","Float",'right',150,2,"",0)
        col_string = col_string+hns.set_df_column("payment_unreco","Payment Unreco","Float",'right',150,2,"",0)

        result = hns.gen_report(report_data,report_name,"Detail",col_string)

    #===============================================================================================

    data = result
        
    ##frappe.msgprint(msg=f" chk-000:  {len(report_data)}      ",title='Debug !!! ' )    


    return data
