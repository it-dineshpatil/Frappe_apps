# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# ver 13 dec 25
# Update of Hns user filter
# update for 7 and 15 days total entries column
# ver 14 dec 24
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
	
    mreport_name = 'Data Table Log iDashboard - DynaRep'
    report_name = mreport_name

    report_columns = None
    report_data  = None
    report_header = report_name
    chart = None
    report_card_summary = None

    mfilt_doc_type ='' if filters.filt_doc_type == None else filters.filt_doc_type
    mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
    mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

    mshow_hns_users = 0 if filters.show_hns_users == None else filters.show_hns_users
    where_users = "" if mshow_hns_users else f" and a.owner not like '%hns.%' and a.owner not like '%hardnsoft.%' and a.owner <> 'Administrator'  " 
    ###frappe.msgprint(msg=f"ln-842 = {mshow_hns_users,where_users}",title='debug' )

    mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
    if mrep_choi :
        mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
    else :
        mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice


    # ... (previous code remains unchanged)

    #========================== START PERFORMANCE LOG 
    # log_report_header = report_name
    # mfilt_user = '' if filters.filt_user == None else filters.filt_user
    # msession_id = frappe.utils.nowtime()[0:5]
    # muser_name = frappe.session.user
    # #where_cond = user_cond+except_cond
    # mstart_time = frappe.utils.now()
    # log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mfilt_repo_choice,\
    #                                         "session_milestone":"00-Start","remark":"period dates thru api","filter_condition":"",\
    #                                         "session_id":msession_id,"user_name":muser_name})
    # log_data.insert()
    # frappe.db.commit() 
    #========================== END  PERFORMANCE LOG 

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
    #=============================================================================================================

    sql_report_data = sql_report_data_a + sql_report_data_b + sql_report_data_c + sql_report_data_d


    ###frappe.msgprint(msg=f"ln-1061 = {sql_report_data}",title='debug' )

    if mfilt_repo_choice ==  "DocType Wise" :        
        sql_data = sql_report_data+' group by xyz.doctype,xyz.owner order by xyz.doctype,xyz.owner '
    if mfilt_repo_choice ==  "User Wise" :        
        sql_data = sql_report_data+' group by xyz.owner,xyz.doctype order by xyz.owner,xyz.doctype '

    ###frappe.msgprint(msg=f"ln-1061 = {sql_data}",title='debug' )
    det_report_data = frappe.db.sql(sql_data, as_dict=True);
    ###frappe.msgprint(msg=f"ln-1061 = {det_report_data}",title='debug' )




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
        result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
    else :
        frappe.throw(msg=f" <b>****</b> = Type User Wise in select report Choice option when you run the report first time<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...",title='Alert...!!! ' ) 


    data = result
    #===

    """ # Start Old version ---------------------------------------------------------------------------------
    hns.gen_default_report_choice(col_string,mreport_name,"DocType Wise")

    #para = hns.get_report_col_list(report_data,mreport_name,filters.filt_repo_choice)
    para = hns.get_report_col_list(report_data,mreport_name,mfilt_repo_choice)


    #frappe.msgprint(para[1])
            
    #**************************
    #Report Choice Flow control
    #**************************
    if mfilt_repo_choice :
        report_data = hns.hns_report_grp_subgrp(para[0],para[1],"","",True)
        
        for row in report_data:
            if  row.get('owner') :
                if 'Grand Total' in row.get('owner'):
                    row.update({'formatter':'bold~large~red'})
                
                elif 'Group Total'  in  row.get('owner'):
                    row.update({'formatter':'bold~green'})
                else :
                    row.update({'formatter':'normal~purple'})
                    
        data = para[2],report_data  
    else :
        frappe.msgprint(msg=f" <b>****</b> = Default Report Choice Generation...<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...",title='Alert...!!! ' ) 

    """ # End Old version ==================================================================================    	
            
    #------------ START PERFORMANCE LOG : at Bottom

    # mfilt_period = mfilt_fdat + ' to ' + mfilt_tdat
    # mend_time = frappe.utils.now()
    # mtime_in_seconds = frappe.utils.time_diff_in_seconds(mend_time,mstart_time)
    # log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mfilt_repo_choice,\
    #                                                         "session_milestone":"99-End","remark":"period dates thru api","filter_condition":mfilt_period,\
    #                                                         "session_id":msession_id,"user_name":muser_name,"time_secs":mtime_in_seconds})
    # log_data.insert()
    # frappe.db.commit() 
    #------------        	
    
 
    return data

