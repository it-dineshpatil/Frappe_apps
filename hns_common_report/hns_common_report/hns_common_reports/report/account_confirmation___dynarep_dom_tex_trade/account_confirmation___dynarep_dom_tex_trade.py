# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 2 Jun 26
# is_system_generated is filtered from JV
# 8 Apr 26
# Dynarep new functions implemented.
# 04 Feb 26
# Opening balance not effecting running balance bug rectified.
# 27 Jan 26
# Closing balance with total or in separate line option included
# 09 Dec 25
# external doctype join function added
# ver 02 Dec 25
# Multiple opening bug rectified.
# ver 27 Sep 25
# Cencelled filtere bug corrected
# # ver 27 mar 25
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


frappe.db.set_value("Report","Account Confirmation - DynaRep Dom Tex Trade","prepared_report",0)



def execute(filters=None):
    report_name = "Account Confirmation - DynaRep Dom Tex Trade"
   
    report_columns = None
    report_data  = None
    report_header = report_name
    mreport_name = report_name
    chart = None
    report_card_summary = None

    mfilt_repo_type = filters.filt_repo_type
    mfilt_period = filters.filt_period
    mfilt_fdat = filters.from_date
    mfilt_tdat = filters.to_date
    mfilt_doctype = filters.filt_doctype
    mfilt_value= filters.filt_value
    mcompany = '' if filters.company == None else filters.company
    where_company = f" and x.company = '{mcompany}' " if mcompany else ""

    mfilt_balance_in_separate_line = 0 if filters.filt_balance_in_separate_line == None else filters.filt_balance_in_separate_line

    if mfilt_fdat and mfilt_tdat and mfilt_tdat >= mfilt_fdat :

        mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
        if mrep_choi :
            mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
        else :
            mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice

        fromdatevalue =  f" '{mfilt_fdat}'"
        
        fromdatefilter =  f" and a.posting_date >= '{mfilt_fdat}'" if mfilt_fdat else ""
        todatefilter =  f" and a.posting_date  <= '{mfilt_tdat}'" if mfilt_tdat else ""
        
        ##customer = ", ".join([f"'{code}'" for code in mfilt_customer])
        ###partyfilter =  f" and  party IN ({customer})" if mfilt_customer else ""
        
        ##partyfilter =  f" and  party = '{mfilt_customer}'" if mfilt_customer else "" 
        
        partyfilter = f""
        if mfilt_doctype == "Customer" :
            partyfilter = f" and  a.party_type='Customer' and a.party = '{mfilt_value}'" if mfilt_value else ""
        
        elif mfilt_doctype == "Supplier" :
            partyfilter = f" and  a.party_type='Supplier' and a.party = '{mfilt_value}'" if mfilt_value else ""
        
        else:
            partyfilter = f" and a.account = '{mfilt_value}'" if mfilt_value else ""
            
        sql = None 
        
        
        # ... (previous code remains unchanged) date_format(a.transaction_date,'%d-%b-%y')
        


        sql = f"With accconf as \
                    ( \
                        Select  \
                            row_number() over(partition by account order by account,dat) id ,T0.* \
                        From  \
                            ( \
                                Select a.company, \
                                    '' account \
                                    ,'' against \
                                    ,case when sum(a.debit-a.credit)<0 then abs(sum(a.debit-a.credit)) else 0 end credit   \
                                    ,case when sum(a.debit-a.credit)>0 then abs(sum(a.debit-a.credit)) else 0 end debit \
                                    ,"+ fromdatevalue +" dat,0 voucher_no, 'Opening' voucher_subtype \
                            "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+f" \
                                From `tabGL Entry` a\
                                left join `tabJournal Entry` b on a.voucher_no=b.name "\
                            +hns.add_join_table(filters.filt_repo_choice)+ f" \
                                Where ifnull(b.is_system_generated,0) = 0 and  a.docstatus=1  and a.is_cancelled = 0 and a.posting_date < "+ fromdatevalue + partyfilter +" \
                                union all \
                                Select  a.company,\
                                    a.account ,a.against,a.credit,a.debit \
                                    ,a.posting_date dat,a.voucher_no,a.voucher_subtype  \
                            "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+f" \
                                From `tabGL Entry` a \
                                left join `tabJournal Entry` b on a.voucher_no=b.name " \
                            +hns.add_join_table(filters.filt_repo_choice)+ f" \
                                Where ifnull(b.is_system_generated,0) = 0  and a.docstatus=1 and \
                                    a.is_cancelled = 0 "+ fromdatefilter + todatefilter + partyfilter \
                                        +f" \
                            ) T0 \
                    ) \
                Select (case when aa.name is not null then aa.name when bb.name is not null \
                        then bb.customer_name \
                    when cc.name is not null then cc.supplier_name when dd.name is not null \
                        then dd.employee_name \
                    else '' end) party_ac_name,\
                    x.company,\
                    x.dat 01dat, \
                    x.voucher_subtype 02voucher_subtype, \
                    x.voucher_no 03voucher_no, \
                    x.against 04descr, \
                    x.debit 05debit, \
                    x.credit 06credit, \
                    ( \
                        Select  \
                            sum(debit-credit)  \
                        from accconf  \
                        where account=x.account and id<=x.id  \
                    ) 07balance \
                        "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+f" \
                    From accconf x \
                    Left Join accconf y ON y.account=x.account and x.id = y.id - 1 \
                    Left Join `tabAccount` aa ON aa.name=x.against \
                    Left Join `tabCustomer` bb ON bb.name=x.against \
                    Left Join `tabSupplier` cc ON cc.name=x.against \
                    Left Join `tabEmployee` dd ON dd.name=x.against  \
                    where 1=1 "+ where_company + hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
                        hns.add_custom_filters(report_name,filters)+ f" \
                    order by 01dat,03voucher_no "

                    
        # frappe.msgprint(msg=f" chk-000:  {sql}      ",title='Debug !!! ' )
        det_report_data = frappe.db.sql(sql, as_dict=True);
        # frappe.msgprint(msg=f" chk-000:  {det_report_data}      ",title='Debug !!! ' )
        
        hns.show_report_query(report_name,sql)
        
        report_data = det_report_data

    #---05/02/2026    
        mtot_dr = 0
        mtot_cr = 0
        mrun_bal = 0
        mcnt = 0 
        for row in report_data:
            #if row.get('02voucher_subtype') == 'Opening' :
            if mcnt == 0 :
                mrun_bal =row.get('05debit')-row.get('06credit')
            else :
                mtot_dr = mtot_dr + row.get('05debit')
                mtot_cr = mtot_cr + row.get('06credit')
                mrun_bal =  mrun_bal + mtot_dr - mtot_cr
                mtot_dr = 0
                mtot_cr = 0
            mcnt = mcnt+1
            row.update({'07balance':mrun_bal})    
    #===        
            
        
            
        col_string = []
        col_string = hns.set_df_column("01dat","Date","Date",'left',200)
        col_string = col_string+hns.set_df_column("02voucher_subtype","Voucher Type","Data",'left',200)
        col_string = col_string+hns.set_df_column("03voucher_no","Vocuher No","Data",'left',200)
        col_string = col_string+hns.set_df_column("04descr","Against","Data",'left',200)
        col_string = col_string+hns.set_df_column("05debit","Debit","Float",'right',200,0,"",1,"","1")
        col_string = col_string+hns.set_df_column("06credit","Credit","Float",'right',120,0,"",1,"","1")
        col_string = col_string+hns.set_df_column("07balance","Balance","Float",'left',150)
        #col_string = col_string+hns.set_df_column("referance","Referance","Data",'left',150)
        col_string = col_string+hns.set_df_column("party_ac_name","Party/AC Name","Data",'left',250,0,"",1)
        
        result = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
        ###data = result[0],result[1]
        
        dr_bal = 0
        cr_bal = 0
        for row in result[1] :            
            xmv = row.get('02voucher_subtype') or ''+row.get('01dat') or ''+row.get('03voucher_no') or ''+row.get('04descr') or ''+row.get('party_ac_name') or ''
            # frappe.msgprint(msg=f" chk-02/10/2026 -000:  {xmv}      ",title='Debug !!! ' )
            
            if mfilt_balance_in_separate_line == 1 :
                # if 'Grand Total' in row.get('02voucher_subtype') :
                if 'Grand Total' in xmv :
                    row.update({'07balance':0,'01dat':'','02voucher_subtype':'Total'})
                    dr_bal = row.get('05debit')
                    cr_bal = row.get('06credit')                    
            else :
                # if 'Grand Total' in row.get('02voucher_subtype') :
                if 'Grand Total' in xmv :
                    row.update({'01dat':'','02voucher_subtype':'Total','07balance':abs(row.get('05debit')-row.get('06credit'))})
            
            # frappe.msgprint(msg=f" chk-02/10/2026 -111:  {xmv}     ",title='Debug !!! ' )
            
        if len(result[1]) == 0 :
            frappe.throw(msg=f" No data found:  {len(result[1])}      ",title='Alert !!! ' )
        
        if mfilt_balance_in_separate_line == 1 :
            if dr_bal > cr_bal :
                result[1].append({'02voucher_subtype':'Balance','05debit':dr_bal-cr_bal,'formatter':'blue~bold'})
            if cr_bal > dr_bal :
                result[1].append({'02voucher_subtype':'Balance','06credit':cr_bal-dr_bal,'formatter':'blue~bold'})  
                        

        data = result
 
    return data
