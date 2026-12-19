# from . import __version__ as app_version

app_name = "hns_common"
app_title = "Hns Common"
app_publisher = "hns.alpesh@gmail.com"
app_description = "Hns Common"
app_email = "hns.alpesh@gmail.com"
app_license = "MIT"
hns_web_search = {
    'Google' : "/assets/hns_common/images/google_icon.png",
    'Amazon' : "/assets/hns_common/images/amazon_icon.png",
    'Flipkart' : "/assets/hns_common/images/flipkart_icon.png",
    'JustDial' : "/assets/hns_common/images/justdial_icon.png",
    'IndiaMart' : "/assets/hns_common/images/indiamart_icon.png"
}

# required_apps = ["hrms", "hns_hr"]
app_include_css = [
	"hns.css.bundle.css",
    "/assets/hns_common/hns_theme.css",
    "/assets/hns_common/manifest.json",
    "/assets/hns_common/hns_active_users.css",
    "/assets/hns_common/css/attachments_merge.css",
]

# DocTypes to be ignored while clearing transactions of a Company (For Sunbow Client Dt. 18-03-2026 )
# company_data_to_be_ignored = ["Price List"]

boot_session = ["hns_common.boot.gen_parameter_value"]

app_include_js = [
    "hns_common.bundle.js",
    "/assets/hns_common/js/bulk_operations.js",
    "/assets/hns_common/js/subscribe.js",
    "/assets/hns_common/js/hns_common_fun.js",
    "/assets/hns_common/js/hns_active_users.js",
    "/assets/hns_common/js/dsc_core.js",
    "/assets/hns_common/js/attachments_merge.js",
]

website_route_rules = [
    {"from_route": "/sw.js", "to_route": "sw.js"}
]


# "Sales Invoice": "hns_common.hns_common.overrides.custom_list_query.sales_invoice_query",
permission_query_conditions = {
    "*": "hns_common.hns_common.doctype.hns_access_control_master.hns_access_control_master.get_access_control_master",
    "*": "hns_common.hns_common.doctype.hns_portal_configuration.hns_portal_configuration.get_portal_configuration_master"
}

page_js = {
    "print": "public/js/override/print_page.js",
    "backups": "public/js/backup.js"
}

# on_session_creation = "hns_common.custom_sales_order.get_login_api"

fixtures=[
    {"dt":"Custom Field", "filters": [["name", "in",(
        "Company-custom_aadhar_udyog_no","Company-custom_enterprise_type","Company-custom_msme_type",
        "Company-custom_short_name","Company-custom_short_abbr",

        
        "Tax Withholding Category-custom_base","Tax Withholding Category-custom_add_deduct_tax",
        "Tax Withholding Category-custom_calculation_type",

        "Address-town","Address-zip_code",

        "Account-short_name","Account-custom_hns_report_sub_type",
        "Account-custom_allow_user","Account-custom_sort_order",

        "Purchase Order-custom_column_break_3cvcl","Purchase Order-custom_section_break_tw70k",
        "Purchase Order-custom_hns_notes","Purchase Order-custom_hns_doc_remarks",
        "Purchase Order-custom_hns_dim_sales_order","Purchase Order-custom_broker",
        "Purchase Order-custom_job_work_order_no",
        "Purchase Order-custom_hns_party_group","Purchase Order-custom_order_type","Purchase Order-custom_hns_domain",

        "Purchase Order Item-custom_hns_logistics_order","Purchase Order Item-custom_item_status",
        "Purchase Order Item-custom_item_status_remark","Purchase Order Item-custom_reason_for_closing",
        "Purchase Order-custom_hns_add_less_detail",

        "Purchase Receipt-custom_section_break_7ziny","Purchase Receipt-custom_column_break_owxur",
        "Purchase Receipt-custom_hns_notes","Purchase Receipt-custom_hns_doc_remarks",
        "Purchase Receipt-custom_hns_dim_sales_order",
        "Purchase Receipt Item-details","Purchase Receipt Item-taka_details",
        "Purchase Receipt-custom_broker","Purchase Receipt-custom_hns_domain",
        "Purchase Receipt-custom_hns_party_group","Purchase Receipt-custom_order_type",
        
        "Purchase Receipt-custom_hns_add_less_detail",

        "Sales Invoice-custom_hns_dimensions","Sales Invoice-custom_hns_dim_account",
        "Sales Invoice-custom_hns_dim_employee","Sales Invoice-custom_hns_dim_department",
        "Sales Invoice-custom_column_break_bqbag","Sales Invoice-custom_hns_dim_vehicle",
        "Sales Invoice-custom_hns_dim_premise","Sales Invoice-custom_hns_dim_sales_order",
        "Sales Invoice-custom_hns_doc_remarks","Sales Invoice-custom_hns_notes",
        "Sales Invoice-custom_hns_credit_note_debit_note","Sales Invoice-custom_broker",
        
        "Sales Invoice-custom_export","Sales Invoice-custom_country_of_origin_of_goods",
        "Sales Invoice-custom_port_of_loading","Sales Invoice-custom_insurance_policy_no",
        "Sales Invoice-custom_vesselflight_no","Sales Invoice-custom_column_break_rchhv",
        "Sales Invoice-custom_country_of_final_destination","Sales Invoice-custom_port_of_discharge",
        "Sales Invoice-custom_terms_of_delivery","Sales Invoice-custom_bill_no",
        "Sales Invoice-custom_hns_add_less_detail","Sales Invoice-custom_hns_sub_transaction_mode",

        "Sales Invoice-custom_tds_deduction","Sales Invoice-custom_column_break_ntgjd",
        "Sales Invoice-custom_tds_calculation_mode","Sales Invoice-custom_tds_base",
        "Sales Invoice-custom_tds_section","Sales Invoice-custom_tds_account",
        "Sales Invoice-custom_tds_jv_name","Sales Invoice-custom_tds_base_amount",
        "Sales Invoice-custom_tds_rate","Sales Invoice-custom_tds_amount",

        "Sales Invoice-custom_section_break_2yq3q","Sales Invoice-custom_debit_qty",
        "Sales Invoice-custom_credit_qty","Sales Invoice-custom_return_qty",
        "Sales Invoice-custom_column_break_pvxxy",
        "Sales Invoice-custom_debit_amount","Sales Invoice-custom_credit_amount",
        "Sales Invoice-custom_return_amount","Sales Invoice-custom_hns_domain",
        "Sales Invoice-custom_is_credit_debit","Sales Invoice-custom_hns_auto_credit_note_no",
        "Sales Invoice-custom_billing_cycle_date",

        "Sales Invoice Item-custom_hns_dimensions","Sales Invoice Item-custom_hns_dim_account",
        "Sales Invoice Item-custom_hns_dim_employee","Sales Invoice Item-custom_hns_dim_department",
        "Sales Invoice Item-custom_column_break_j9qvz","Sales Invoice Item-custom_hns_dim_vehicle",
        "Sales Invoice Item-custom_hns_dim_premise",
        "Sales Invoice Item-custom_return_against_invoice","Sales Invoice Item-custom_return_against_item", 

        "Sales Invoice Item-custom_section_break_eu9dx","Sales Invoice Item-custom_debit_qty",
        "Sales Invoice Item-custom_credit_qty","Sales Invoice Item-custom_return_qty",
        "Sales Invoice Item-custom_column_break_vk3ed",
        "Sales Invoice Item-custom_debit_amount","Sales Invoice Item-custom_credit_amount",
        "Sales Invoice Item-custom_return_amount","Sales Invoice Item-custom_bypass_additional_discount",

        "Purchase Invoice-custom_hns_dimensions","Purchase Invoice-custom_hns_dim_account",
        "Purchase Invoice-custom_hns_dim_employee","Purchase Invoice-custom_hns_dim_department",
        "Purchase Invoice-custom_column_break_asmh9","Purchase Invoice-custom_hns_dim_vehicle",
        "Purchase Invoice-custom_hns_dim_premise",
        "Purchase Invoice-custom_hns_doc_remarks","Purchase Invoice-custom_hns_notes",
        "Purchase Invoice-custom_hns_dim_sales_order",
        "Purchase Invoice-custom_hns_credit_note_debit_note",
        "Purchase Invoice-custom_is_credit_note",
        "Purchase Invoice-custom_broker",
        "Purchase Invoice-custom_order_type",
        "Purchase Invoice-custom_hns_party_group",
        "Purchase Invoice-custom_hns_add_less_detail","Purchase Invoice-custom_hns_sub_transaction_mode",

        "Purchase Invoice-custom_tds_deduction",
        "Purchase Invoice-custom_tds_calculation_mode","Purchase Invoice-custom_tds_base",
        "Purchase Invoice-custom_tds_account","Purchase Invoice-custom_tds_section",
        "Purchase Invoice-custom_column_break_tivrm",
        "Purchase Invoice-custom_tds_jv_name","Purchase Invoice-custom_tds_base_amount",
        "Purchase Invoice-custom_tds_rate","Purchase Invoice-custom_tds_amount",

        "Purchase Invoice-custom_tds_pay_no","Purchase Invoice-custom_tds_pay_date",
        "Purchase Invoice-custom_tds_challan_no","Purchase Invoice-custom_tds_challan_date","Purchase Invoice-custom_bsr_code",

        "Purchase Invoice-custom_addless_info","Purchase Invoice-custom_debit_qty",
        "Purchase Invoice-custom_credit_qty","Purchase Invoice-custom_return_qty",
        "Purchase Invoice-custom_column_break_0rqmi","Purchase Invoice-custom_debit_amount",
        "Purchase Invoice-custom_credit_amount","Purchase Invoice-custom_return_amount","Purchase Invoice-custom_hns_domain",
        "Purchase Invoice-custom_gstr3b_month","Purchase Invoice-custom_gstr3b_year",
        "Purchase Invoice-custom_is_credit_debit",
        

        "Purchase Invoice Item-custom_hns_dimensions","Purchase Invoice Item-custom_hns_dim_account",
        "Purchase Invoice Item-custom_hns_dim_employee","Purchase Invoice Item-custom_hns_dim_department",
        "Purchase Invoice Item-custom_column_break_ptmca","Purchase Invoice Item-custom_hns_dim_vehicle",
        "Purchase Invoice Item-custom_hns_dim_premise","Purchase Invoice Item-custom_return_against_invoice",
        "Purchase Invoice Item-custom_return_against_item",
        
        "Purchase Invoice Item-custom_addless_info","Purchase Invoice Item-custom_debit_qty",
        "Purchase Invoice Item-custom_credit_qty","Purchase Invoice Item-custom_return_qty",
        "Purchase Invoice Item-custom_column_break_1l9o6","Purchase Invoice Item-custom_debit_amount",
        "Purchase Invoice Item-custom_credit_amount","Purchase Invoice Item-custom_return_amount",

        "Journal Entry-custom_hns_dimensions","Journal Entry-custom_hns_dim_account",
        "Journal Entry-custom_hns_dim_employee","Journal Entry-custom_hns_dim_department",
        "Journal Entry-custom_column_break_cqbvb","Journal Entry-custom_hns_dim_vehicle",
        "Journal Entry-custom_hns_dim_premise","Journal Entry-custom_hns_dim_sales_order",
        "Journal Entry-custom_hns_doc_remarks","Journal Entry-custom_hns_notes",
        "Journal Entry-custom_reference_payment_entry","Journal Entry-custom_linked_tds_invoice_type",
        "Journal Entry-custom_linked_tds_invoice","Journal Entry-custom_hns_cheque_no",
        "Journal Entry-custom_tds_pay_no","Journal Entry-custom_tds_pay_date",
        "Journal Entry-custom_bsr_code","Journal Entry-custom_tds_challan_no",
        "Journal Entry-custom_tds_challan_date",

        "Journal Entry Account-custom_tds_base","Journal Entry Account-custom_tds_rate",
        "Journal Entry-custom_auto_je_no","Journal Entry-custom_rbi_id",
        "Journal Entry-custom_gstr3b_month","Journal Entry-custom_gstr3b_year",
        "Journal Entry-custom_reference_doc","Journal Entry-custom_is_confidential",

        "GL Entry-custom_hns_dimensions","GL Entry-custom_hns_dim_account",
        "GL Entry-custom_hns_dim_employee","GL Entry-custom_hns_dim_department",
        "GL Entry-custom_column_break_nsxcl","GL Entry-custom_hns_dim_vehicle",
        "GL Entry-custom_hns_dim_premise","GL Entry-custom_hns_qty","GL Entry-custom_hns_dim_sales_order",        
        "GL Entry-custom_hns_doc_remarks","GL Entry-custom_hns_notes","GL Entry-custom_hns_sub_transaction_mode",
        "GL Entry-custom_hns_domain",

        # "Supplier-custom_supplier_since",
        "Supplier-custom_short_name","Supplier-custom_analytical_fields","Supplier-custom__industry",
        "Supplier-custom_hns_activity_level","Supplier-custom_hns_priority_rating",
        "Supplier-custom_hns_party_size","Supplier-custom_column_break_ksnzn ",
        "Supplier-custom_hns_account_size","Supplier-custom_market_segment ",
        "Supplier-custom_aadhar_udyog_no","Supplier-custom_enterprise_type",
        "Supplier-custom_msme_type","Supplier-custom_hns_party_group","Supplier-custom_party_category",

        "Supplier-custom_hns_state","Supplier-custom_hns_city","Supplier-custom_hns_locality",
        "Supplier-custom_hns_whatsapp","Supplier-custom_hns_email",
        "Supplier-custom_hns_address","Supplier-custom_hns_short_address","Supplier-custom_long_name",
        "Supplier-custom_hns_standing_instruction","Supplier-custom_supplier_category",

        "Supplier-custom_micro_dimensions","Supplier-custom_hns_dim_account","Supplier-custom_hns_dim_employee",
        "Supplier-custom_hns_dim_department","Supplier-custom_column_break_ijhqr",
        "Supplier-custom_hns_dim_vehicle","Supplier-custom_hns_dim_premise",

        "Supplier-custom_section_break_qpxzf","Supplier-custom_block_days",
        "Supplier-custom_column_break_3i9r0","Supplier-custom_over_due_days",
        "Supplier-custom_column_break_jjtrb","Supplier-custom_over_due_limit",
        
        "Supplier-custom_allow_user","Supplier-custom_tan_no",
        
        # 360 Info Field in Supplier
        "Supplier-custom_360_info","Supplier-custom_history",
        "Supplier-custom_section_break_nyvg5","Supplier-custom_purchase_order_history",
        "Supplier-custom_section_break_i0ihk","Supplier-custom_purchase_receipt_history",
        "Supplier-custom_section_break_bclyp","Supplier-custom_purchase_invoice_history",
        "Supplier-custom_section_break_aprje","Supplier-custom_payment_entry_history",
        "Supplier-custom_section_break_v0aqh","Supplier-custom_journal_entry_history",
        
        # "Customer-custom_customer_since",
        "Customer-custom_hns_analytical_fields","Customer-custom_hns_party_group",
        # "Customer-custom_hns_market_segment",
        "Customer-custom_hns_party_since",
        "Customer-custom_hns_activity_status","Customer-custom_column_break_oxt13",
        # "Customer-custom_hns_industry",
        "Customer-custom_hns_priority_rating",
        "Customer-custom_hns_party_size","Customer-custom_hns_account_size",
        "Customer-custom_short_name","Customer-custom_long_name",

        "Customer-custom_hns_state","Customer-custom_hns_city","Customer-custom_hns_locality",
        "Customer-custom_hns_whatsapp","Customer-custom_hns_email",
        "Customer-custom_hns_address","Customer-custom_hns_short_address",
        "Customer-custom_hns_standing_instruction",

        "Customer-custom_micro_dimensions","Customer-custom_hns_dim_account","Customer-custom_hns_dim_employee",
        "Customer-custom_hns_dim_department","Customer-custom_column_break_ltpkh",
        "Customer-custom_hns_dim_vehicle","Customer-custom_hns_dim_premise",

        "Customer-custom_section_break_t16jj","Customer-custom_block_days",
        "Customer-custom_column_break_ve8wo","Customer-custom_over_due_days",
        "Customer-custom_column_break_klfp3","Customer-custom_over_due_limit",

        "Customer-custom_allow_user","Employee-custom_allow_user",
        
        # 360 Info Field in Customer
        "Customer-custom_360_info","Customer-custom_history",
        "Customer-custom_sales_order_history","Customer-custom_top_sales_order",
        "Customer-custom_section_break_niwit","Customer-custom_top_delivery_note",
        "Customer-custom_section_break_cqnw2","Customer-custom_top_sales_invoice",
        "Customer-custom_section_break_bgpwr","Customer-custom_top_payment_entry",
        "Customer-custom_section_break_nbbd6","Customer-custom_top_journal_entry",
        "Customer-custom_customer_discount_detail","Customer-custom_discount_detail",

        "Sales Order Item-custom_section_break_cr5ix","Sales Order Item-custom_hns_plan_qty",
        "Sales Order Item-custom_hns_plan_rate","Sales Order Item-custom_hns_plan_amount",
        "Sales Order Item-custom_column_break_tskny","Sales Order Item-custom_hns_payment_status",
        "Sales Order Item-custom_hns_payment_amount","Sales Order Item-custom_item_status",
        "Sales Order Item-custom_item_status_remark","Sales Order Item-custom_reason_for_closing",

        "Sales Order-custom_column_break_ylppq","Sales Order-custom_hns_lead_source_category",
        "Sales Order-custom_hns_lead_source","Sales Order-custom_hns_lead_source_rmk",
        "Sales Order-custom_hns_planned_completion_date","Sales Order-custom_hns_order_status",
        "Sales Order-custom_hns_order_status_rmk","Sales Order-custom_hns_order_closed",
        "Sales Order-custom_section_break_m0nhv","Sales Order-custom_column_break_gez8d",
        "Sales Order-custom_hns_notes","Sales Order-custom_hns_doc_remarks","Sales Order-custom_hns_domain",
        "Sales Order-custom_hns_add_less_detail",

        "Delivery Note-custom_section_break_am3ao","Delivery Note-custom_column_break_q7e6l",
        "Delivery Note-custom_hns_notes","Delivery Note-custom_hns_doc_remarks",
        "Delivery Note-custom_hns_dim_sales_order","Delivery Note-custom_hns_domain",
        "Delivery Note-custom_hns_add_less_detail","Delivery Note-custom_sales_invoice_series",

        "Payment Entry-custom_hns_dimensions","Payment Entry-custom_column_break_ujboi",
        "Payment Entry-custom_account_dimensions","Payment Entry-custom_employee_dimensions",
        "Payment Entry-custom_department_dimensions","Payment Entry-custom_premise_dimensions",
        "Payment Entry-custom_vehical_dimensions","Payment Entry-custom_hns_dim_sales_order",
        "Payment Entry-custom_hns_notes","Payment Entry-custom_hns_doc_remarks",
        "Payment Entry-custom_tds_account","Payment Entry-custom_hns_cheque_no",
        "Payment Entry-custom_hns_whatsapp","Payment Entry-custom_total_tds_amount",
        "Payment Entry-custom_edit_hns_notes",

        "Payment Entry-custom_hns_total_bill_amount","Payment Entry-custom_hns_total_outstanding_amount",

        "Payment Entry Reference-custom_gross_amount","Payment Entry Reference-custom_hns_net_outstanding_amt",
        "Payment Entry Reference-custom_tds_amount","Payment Entry Reference-custom_tds_rate",

        "Production Plan-custom_rm_al_planned_qty","Production Plan-custom_get_actual_request_qty",

        "Production Plan Item-custom_al_planned_qty",

        "Material Request Plan Item-custom_bom_qty","Material Request Plan Item-custom_sales_order",
        
        "Material Request-custom_total_quantity",
        "Material Request-custom_hns_auto_warehouse_stock_reorder_ref",

        "Material Request Item-custom_reference_id",
        
        #9/6/2024
        "Timesheet Detail-custom_reference_doctype","Timesheet Detail-custom_reference_doc_number",

        "Subcontracting Order-custom_job_work_order_no",

        "Stock Entry-custom_total_qty","Stock Entry-custom_reference_document",

        "Stock Entry-custom_column_break_ufivg","Stock Entry-custom_fg_returned_qty",

        "Item-custom_short_name","Item-custom_include_item_in_hns_crdr_item",
        "Item-custom_hns_item_group","Item-custom_is_hns_item_group",
        "Item-custom_is_freight","Item-custom_width",
        "Item-custom_over_transfer_allowance",
        "Item-custom_hns_avg_net_sale_rate","Item-custom_hns_avg_sale_rate",
        "Item-custom_hns_avg_net_purchase_rate","Item-custom_hns_avg_purchase_rate",
        "Item-custom_hns_avg_net_cost","Item-custom_hns_avg_cost",
        "Item-custom_stock_planning","Item-custom_auto_stock_planning",
        "Item-custom_stock_detail","Item-custom_is_cash_discount",
        
        "Item Variant Attribute-custom_short_name",
        # "Item Attribute-custom_show_name",

        "ToDo-custom_mobile_no","ToDo-custom_allocated_to_full_name",
        "Employee-custom_short_name","Employee-custom_tax_withholding_category",
        "Employee-custom_hns_state","Employee-custom_hns_city","Employee-custom_hns_locality",
        "Contact-custom_short_name",

        "Bank Clearance Detail-custom_against_account_name",
        "Lead-custom_lead_date",

        "Communication-custom_hns_seen",
        "Fiscal Year-custom_hns_fiscal",        

        "Bank Clearance Detail-custom_debit","Bank Clearance Detail-custom_credit",
        "Payment Reconciliation Invoice-custom_reference_no","Payment Reconciliation Payment-custom_reference_no",

        "BOM-custom_reference_document",

        "Item-custom_hns_item_analytics","Item-custom_hns_group","Item-custom_column_break_14zlv",
        "Item-custom_hns_subgroup","Item-custom_column_break_jrfmn","Item-custom_hns_category",

        "Integration Request-custom_company","Integration Request-custom_export_document_type",
        "Integration Request-custom_export_document_name","Integration Request-custom_export",
        "Integration Request-custom_column_break_fa7td","Integration Request-custom_import_document_type",
        # ,"Purchase Invoice-custom_doc_remark","Purchase Invoice-custom_doc_analysis","Purchase Invoice-custom_doc_hashtag"
        # ,"Sales Invoice-custom_doc_remark","Sales Invoice-custom_doc_analysis","Sales Invoice-custom_doc_hashtag"
        # ,"Payment Entry-custom_doc_remark","Payment Entry-custom_doc_analysis","Payment Entry-custom_doc_hashtag"

        "Packed Item-custom_so_item_id",
        
        "Material Request Item-custom_so_item_id","Material Request Item-custom_item_status",
        "Material Request Item-custom_item_status_remark","Material Request Item-custom_reason_for_closing",

        "Pricing Rule-custom_column_break_3ddie","Pricing Rule-custom_bulk_pricing_rule",
        "Pricing Rule-custom_bulk_pricing_rule_id",

        "File-custom_user_signature",

        "Quality Inspection-custom_target_warehouse","Quality Inspection-custom_qty",

        "Bill of Entry-custom_disable_rounded_total","Bill of Entry-custom_rounding_adjustment",
        "Bill of Entry-custom_rounded_total",
        "Bill of Entry-custom_gstr3b_month","Bill of Entry-custom_gstr3b_year",

        "Bank Account-custom_is_gl_account","Bank Account-custom_gl_account",
        "Bank Account-custom_upi_id",

        "Payment Entry-custom_rbi_id",
        
        
        "Task-custom_section_break_iahoa","Task-custom_task_resource",
        "Task-custom_total_amount",

        "Notification-custom_hns_mutli_print_format",
        
        "Quotation-custom_tender_no","Quotation Item-custom_special_discount","Quotation Item-custom_discount","Quotation Item-custom_maximum_discount",
        
        "Customer-custom_msme_type","Customer-custom_associate_customer_1","Customer-custom_associate_customer_2",
        
        "Supplier-custom_associate_supplier_1","Supplier-custom_associate_supplier_2",
        
        "Quotation-custom_section_break_tkmrj","Quotation-custom_template_group","Quotation-custom_template_remark",
        
        "Quotation Item-custom_against_quotation",
        
        "Purchase Order-custom_template_group","Purchase Order-custom_template_remark",
        
        "Purchase Order Item-custom_against_porder",
        
        "Delivery Note-custom_trial_basis",
        "Purchase Invoice-custom_invoice_amount",
        "Payment Entry-custom_tds_amount","Payment Entry-custom_tds_remark",
        
        "GST Inward Supply-custom_hns_export",
        
        "Request for Quotation-custom_section_break_sd560","Request for Quotation-custom_delivery_terms",
        "Request for Quotation-custom_delivery_terms_",
        
        "Supplier Quotation-custom_section_break_lnncm","Supplier Quotation-custom_delivery_terms",
        "Supplier Quotation-custom_terms_detail",
        
        "Purchase Order-custom_section_break_lw18n","Purchase Order-custom_delivery_terms",
        "Purchase Order-custom_terms_details",
        
        "Item-custom_hns_markup_rate",
        
        
        
        # 360 Info Field in Item
        "Item-custom_360_info","Item-custom_history","Item-custom_top_sales_order",
        "Item-custom_top_delivery_note","Item-custom_top_sales_invoice","Item-custom_top_purchase_order",
        "Item-custom_top_purchase_receipt_","Item-custom_top_purchase_invoice",
        "Item-custom_top_stock_entry",
        
        "Supplier Quotation-custom_is_approve","Supplier Quotation-custom_section_break_xigyg",
        "Supplier Quotation-custom_taxes_details",
        
        "Request for Quotation-custom_subject","Request for Quotation-custom_note",
        
        "Supplier Quotation Item-custom_negotiated_rate",
        
        "Supplier Quotation-custom_supplier_quotation_comparison_url",
        
        "Warehouse-custom_default_bin",
        
        "Asset-custom_put_to_use_date","Asset-custom_column_break_uh2mf","Asset-custom_income_tax_act","Asset-custom_company_act",
        
        "Account-custom_int_rate",
        "Customer-custom_int_rate",
        "Supplier-custom_int_rate",
        
        "Supplier Quotation-custom_payment_terms_template",
        
        "Issue-custom_source",
        
        "Quotation-custom_hns_add_less_detail",
        
        "Subcontracting Receipt-custom_bom_item_details",
        
        "Custom HTML Block-custom_is_standard",
        
        "Quotation-custom_vno","Purchase Invoice-custom_vno","Sales Order-custom_vno","Sales Invoice-custom_vno",
        "Purchase Order-custom_vno","Delivery Note-custom_vno","Purchase Receipt-custom_vno","Journal Entry-custom_vno",
        
        "GL Entry-custom_clearance_date",
        "Designation-custom_is_seniority_group",
        "Web Form-custom_list_script",
        "Stock Entry-custom_is_system_generated","Payment Entry Reference-custom_write_off_amount","Payment Entry-custom_write_off_account",
        "Notification-custom_cron_display","Notification-custom_cron_format","Notification-custom_cron_notification_query","Notification-custom_cron_query",
        
        "Workflow-custom_remark_client_script","Workflow-custom_enable_remark_popup","Workflow Action-custom_workflow_remark","Workflow Transition-custom_bypass_remark_popup",
        
        "Stock Entry-custom_reference_doc_name",
        
        "File-custom_file_id","File-custom_google_file_url"
        )
    ]]},

    {"dt":"DocType Link", "filters": [["parent","=","Hns Print Format Setting"]]},
    {"dt":"Hns Analytics Master", "filters": [["is_standard","=","1"]]},
    # {"dt":"Hns Url Master", "filters": [["is_standard","=","1"]]},
    {"dt":"Custom HTML Block", "filters": [["custom_is_standard","=","1"]]},
    # {"dt":"Hns Report Setting", "filters": [["name","in",["Trial Balance - HnsReport","General Ledger - HnsReport","Financial Reporting iDashboard - HnsReport"]]]},

    # {"dt":"HNS Info Display", "filters": [["is_standard","=","1"]]},
    # {"dt":"Series", "filters": [["name","=","Info-"]]},

    # {"dt":"Custom DocPerm", "filters": [["parent","=","Hns Doctype Configuration"],["role","=","ALL"]]}    

]



# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/hns_common/css/hns_common.css"
# app_include_js = ["/assets/hns_common/js/override/pur_invoice_get_item_button.js"]



# include js, css files in header of web template
# web_include_css = "/assets/hns_common/css/hns_common.css"
# web_include_js = "/assets/hns_common/js/hns_common.js"
web_include_js = [
    "assets/hns_common/js/web_form_bundle.js",
    "/assets/hns_common/js/dsc_core.js"
]
# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "hns_common/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views

doctype_js = {
    "Company" : "public/js/custom_company.js",
    "Journal Entry" : "public/js/custom_journal_entry.js",
    "Report" : "public/js/report.js",
    # "Fiscal Year" : "public/js/custom_fiscal_year.js",
    "GST HSN Code" : "public/js/custom_gst_hsn_code.js",
    "Item" : [
        "public/js/custom_item.js",
        "public/js/dynamic_info.js"
    ],
    "Supplier" : [
        "public/js/custom_supplier.js",
        "public/js/utils.js",
        "public/js/dynamic_info.js"
    ],    
    "Customer" : [
        "public/js/custom_customer.js",
        "public/js/utils.js",
        "public/js/dynamic_info.js"
    ],
    "Address" : [
        "public/js/address.js",
        "public/js/utils.js"
    ],
    "Account" : "public/js/custom_account.js",
    "Purchase Order" : "public/js/custom_porder.js",
    "Purchase Receipt" : "public/js/custom_preceipt.js",
    "Material Request":"public/js/custom_material_request.js",
    "Purchase Invoice" : [
        "public/js/custom_pinvoice.js",
        "public/js/hns_add_less.js"
        ],
    "Bill of Entry" : "public/js/custom_bill_of_entry.js",
    "Sales Order" : [
        "public/js/custom_salesorder.js",
        "public/js/utils.js"
        ],
    "Delivery Note" : [
        "public/js/custom_deliverynote.js",        
        "public/js/hns_add_less.js",
        "public/js/utils.js"
        ],
    "Sales Invoice" : [
        "public/js/custom_sinvoice.js",
        "public/js/hns_add_less.js",
        "public/js/utils.js"
    ],
    # 19-06-2025 Rajeev Uncomment Payment Entry Path For TDS Not Calculate in Payment Entry 
    "Payment Entry" : "public/js/custom_payment_entry.js",
    "Payment Reconciliation" : "public/js/custom_payment_reconciliation.js",
    "Production Plan" : "public/js/custom_production_plan.js",
    "Work Order" : "public/js/custom_work_order.js",
    "Stock Entry" : "public/js/custom_stock_entry.js",
    "Subcontracting Receipt" : "public/js/custom_subcontracting_receipt.js",
    "Notification" : "public/js/custom_notification.js",
    "Communication" : "public/js/custom_communication.js",
    "Role" : "public/js/custom_role.js",
    "Workspace" : "public/js/custom_workspace.js",
    "Integration Request":"public/js/integration_request.js",
    "Bank Clearance":"public/js/custom_bank_clearance.js",
    "Bank Account": "public/js/custom_bank_account.js",
    "Tax Withholding Category": "public/js/tax_withholding_category.js",
    "Quotation": "public/js/quotation.js",
    "GSTR-1 Beta": "public/js/gstr_1_beta.js",
    "Purchase Reconciliation Tool": "public/js/override/gstr-3b.js",
    # "Quality Inspection":"public/js/custom_quality_inspection.js"
    
    "Request for Quotation" : "public/js/custom_req_for_quotation.js",
    "Supplier Quotation" : "public/js/custom_supplier_quotation.js",
    "Warehouse": "public/js/warehouse.js",
    "Print Format": "public/js/print_format.js",
    "Gate Pass InOut": [
        "public/js/hns_e_waybill_applicability.js",
        "public/js/hns_e_waybill_actions.js"
    ],
    "Google Drive": "public/js/custom_google_drive.js",
    "Contact": "public/js/ai_document_contact.js",
    "File": "public/js/ai_document_file.js",
}

# doctype_js = {"doctype" : "public/js/doctype.js"}

# "public/js/custom_default_sesstion_list.js"
doctype_list_js = {
    "Sales Invoice" : [
        "public/js/list/custom_salesinvoice_list.js",
        # "public/js/utils.js"
    ],
    "Delivery Note" : "public/js/list/custom_delivery_note_list.js",
    "Purchase Order" : "public/js/list/purchase_order.js",
    "Hns Cheque Book Register" : "public/js/custom_hns_cheque_book_list.js",
    "File" : "public/js/list/custom_files_list.js",
    "Hns Default Data" : "public/js/list/custom_default_data.js",
    # "Delivery Note":"public/js/custom_default_sesstion_list.js"
    "Task" : "public/js/custom_task.js",
}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
#	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
#	"methods": "hns_common.utils.jinja_methods",
#	"filters": "hns_common.utils.jinja_filters"
# }

jinja = {
    "methods": [        
        "hns_common.utils.jinja.get_hns_qrcode",
        "hns_common.utils.jinja.get_hns_barcode",
        "hns_common.utils.jinja.get_hns_ean13_barcode",
        "hns_common.utils.jinja.get_hns_barcode_class",        
        "hns_common.utils.jinja.get_pty_ageing",
        "hns_common.utils.jinja.get_pty_ageing_detail",
        "hns_common.utils.jinja.get_ledger_entry",
        "hns_common.utils.jinja.get_ledger_return_entry",
        "hns_common.utils.jinja.get_accounting_ledger",
        "hns_common.utils.jinja.gen_upi_link_qrcode",        
        "hns_common.utils.jinja.get_apd",
        "hns_common.utils.jinja.get_apd_purchase",
        "hns_common.utils.jinja.get_debit_note_amount",
        "hns_common.utils.jinja.get_cn_dn_amount",
        "hns_common.utils.jinja.get_total_paid_amount",
        "hns_common.utils.jinja.unique_item_wise_field_Total",         
        "hns_common.utils.jinja.textwrap_fill",
        "hns_common.utils.jinja.hns_account_balance"
    ],
}


# Installation
# ------------

# before_install = "hns_common.install.before_install"
# after_install = "hns_common.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "hns_common.uninstall.before_uninstall"
# after_uninstall = "hns_common.uninstall.after_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "hns_common.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
#	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
#	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

override_doctype_class = {
    "Purchase Receipt": "hns_common.hns_common.overrides.custom_purchase.PurchaseReceipt",
    "Purchase Invoice": "hns_common.hns_common.overrides.custom_pinvoice.PurchaseInvoice",
    "Delivery Note": "hns_common.hns_common.overrides.custom_delivery_note.DeliveryNote",
    # "Serial and Batch Bundle": "hns_common.hns_common.overrides.custom_purchase.SerialandBatchBundle",
	"Transaction Deletion Record": "hns_common.hns_common.overrides.custom_transaction_deletion_record.TransactionDeletionRecord",
    "Bank Clearance": "hns_common.hns_common.overrides.custom_bank_clearance.BankClearance",
    "Payment Request": "hns_common.hns_common.overrides.custom_payment_request.PaymentRequest",
    "DocType": "hns_common.hns_common.overrides.custom_doctype.DocType",
    "Payment Reconciliation": "hns_common.hns_common.overrides.custom_payment_reconciliation.PaymentReconciliation",
    "Work Order": "hns_common.hns_common.overrides.custom_work_order.WorkOrder",
    "Promotional Scheme": "hns_common.hns_common.overrides.promotional_scheme.PromotionalScheme",
    "Blanket Order": "hns_common.hns_common.overrides.custom_blanket_order.BlanketOrder",
    "Notification": "hns_common.hns_common.overrides.custom_notification.Notification",
    "Item": "hns_common.hns_common.overrides.custom_item.Item",
    "Landed Cost Voucher": "hns_common.hns_common.overrides.landed_cost_voucher.LandedCostVoucher",
    "Email Queue": "hns_common.hns_common.overrides.email_queue.EmailQueue",
    "Server Script": "hns_common.hns_common.overrides.custom_server_script.ServerScript",
    "File": "hns_common.hns_common.overrides.custom_file.File"
}


# page_renderer = "hns_common.hns_common.overrides.hns_wiki_renderer.WikiPageRenderer"


# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
#	"*": {
#		"on_update": "method",
#		"on_cancel": "method",
#		"on_trash": "method"
#	}
# }




doc_events = {
    "*": {        
        "on_change" : "hns_common.hns_common.doctype.hns_print_format_setting.hns_print_format_setting.generate_print_format",
        # "before_save": "hns_common.hns_common.doctype.hns_print_format_setting.hns_print_format_setting.generate_print_format",
        "before_insert" : "hns_common.dynamic_info.before_insert",
        
        "before_save" : [
                            "hns_common.default_page_title.on_doctype_event",
                            "hns_common.dynamic_info.before_save",
                            "hns_common.hns_common.doctype.hns_data_interchange_tool.hns_data_interchange_tool.update_export_detail",
                            "hns_common.hns_common.doctype.hns_table_extension_master.hns_table_extension_master.ext_field_value_save"
                        ],
        "validate" : ["hns_common.hns_common.doctype.hns_series_controller.hns_series_controller.series_lock",
                      "hns_common.dynamic_info.validate",
                      "hns_common.monkey_patches.base_document.extend_base_document",
                      "hns_common.hns_common.doctype.hns_draft_controller.hns_draft_controller.draft_entry_check"],
        "before_submit" : [
                "hns_common.dynamic_info.before_submit",
                "hns_common.hns_common.doctype.hns_table_extension_master.hns_table_extension_master.ext_field_value_save",
                "hns_common.monkey_patches.base_document.extend_base_document",
                
            ],
        "before_cancel" : [
                                "hns_common.dynamic_info.before_cancel",
                                "hns_common.hns_common.doctype.hns_data_interchange_tool.hns_data_interchange_tool.update_export_detail"
                          ],
        "before_delete" : "hns_common.dynamic_info.before_delete",
        "after_insert" : "hns_common.hns_common.doctype.hns_data_interchange_tool.hns_data_interchange_tool.generate_export_data",
        "on_submit" : "hns_common.hns_common.doctype.hns_data_interchange_tool.hns_data_interchange_tool.generate_export_data",
        "on_trash": [
            "hns_common.hns_common.doctype.hns_data_interchange_tool.hns_data_interchange_tool.update_export_detail",
            "hns_common.hns_common.doctype.hns_table_extension_master.hns_table_extension_master.ext_field_data_delete"
        ],
        "onload":["hns_common.hns_common.doctype.hns_table_extension_master.hns_table_extension_master.add_ext_field_value_onload",
                    "hns_common.monkey_patches.base_document.extend_base_document"],
        "on_cancel": "hns_common.utils.utils.on_sales_invoice_cancel",
        "on_update_after_submit": "hns_common.hns_common.doctype.hns_table_extension_master.hns_table_extension_master.ext_field_value_save"
    },
    "Fiscal Year":{
        "before_insert": "hns_common.hns_common.overrides.fiscal_year_validate_date.before_insert",
    },
    "Company":{
        "before_insert": "hns_common.hns_common.overrides.company.before_insert",
    },
    "Customer":{
        "before_save": "hns_common.custom_customer.before_save",
    },
    "Supplier":{
        "before_save": "hns_common.custom_supplier.before_save",
    },
    "Address":{
        "before_save": "hns_common.custom_address.before_save",
    },
    "Payment Entry": {
        "validate" : "hns_common.custom_payment_entry.validate",
        "before_save": "hns_common.custom_payment_entry.hns_notes",
        "on_submit": "hns_common.custom_payment_entry.on_submit",
        "on_cancel": "hns_common.custom_payment_entry.on_cancel"
    },

    "Material Request": {
        "before_save": "hns_common.custom_material_request.before_save"
    },

    "Purchase Order": {
        "validate": "hns_common.custom_purchase_order.validate",
        "on_submit": "hns_common.custom_purchase_order.on_submit",
        "on_cancel": "hns_common.custom_purchase_order.on_cancel",
        "before_save": "hns_common.custom_default_entry.before_save"
    },

    "Purchase Receipt": {
        "validate": "hns_common.custom_purchase_receipt.validate",
        "on_submit": "hns_common.custom_purchase_receipt.on_submit",
        "before_save": "hns_common.custom_default_entry.before_save",
        "on_cancel": "hns_common.custom_purchase_receipt.on_cancel",
    },

    "Purchase Invoice": {
        "before_save": ["hns_common.custom_purchser_invoice.before_save","hns_common.custom_default_entry.before_save"],
        "before_submit": ["hns_common.custom_purchser_invoice.before_save","hns_common.custom_purchser_invoice.before_submit"],
        "on_submit": "hns_common.custom_purchser_invoice.on_submit",
        "on_change": "hns_common.custom_purchser_invoice.on_change",
        "validate": ["hns_common.custom_purchser_invoice.validate"],
        "before_validate": ["hns_common.custom_purchser_invoice.before_validate"],
        "before_cancel":"hns_common.custom_purchser_invoice.before_cancel",
    },

    "Bill of Entry": {
        "on_submit": "hns_common.custom_bill_of_entry.on_submit"
    },
    
    "Quotation": {
        "on_submit": "hns_common.quotation.on_submit",
        "before_save": "hns_common.custom_default_entry.before_save"
    },

    "Sales Order": {
        "on_update": "hns_common.custom_sales_order.on_update",
        "before_update_after_submit": "hns_common.custom_sales_order.on_update",
        "on_submit": "hns_common.quotation.on_submit",
        "before_save": "hns_common.custom_default_entry.before_save",
    },

    "Delivery Note": {
        "validate": "hns_common.custom_delivery_note.validate",
        "on_submit": ["hns_common.custom_delivery_note.on_submit", "hns_common.quotation.on_submit"],
        "before_save": "hns_common.custom_default_entry.before_save"
    },

    "Sales Invoice": {
        "on_submit": ["hns_common.custom_sales_invoice.on_submit", "hns_common.quotation.on_submit"],
        "on_change": "hns_common.custom_sales_invoice.on_change",
        "before_save":["hns_common.custom_sales_invoice.before_save","hns_common.custom_default_entry.before_save"],
        # "before_naming":["hns_common.hns_common.overrides.custom_naming_series.docs_before_naming","hns_common.custom_sales_invoice.before_naming"],
        "before_naming":["hns_common.hns_common.overrides.custom_naming_series.docs_before_naming"],
        "before_submit":"hns_common.custom_sales_invoice.before_submit",
        "before_cancel":"hns_common.custom_sales_invoice.before_cancel",
        "validate": "hns_common.custom_sales_invoice.validate"
        
    },

    "Journal Entry": {
        "on_submit": "hns_common.custom_journal_entry.on_submit",
        "on_cancel": "hns_common.custom_journal_entry.on_cancel",
        "before_save": "hns_common.custom_default_entry.before_save"
    },

    "Stock Entry": {
        "before_save": "hns_common.custom_stock_entry.before_save",
        "validate": "hns_common.custom_stock_entry.validate",
        "before_submit": "hns_common.custom_stock_entry.before_submit",
        "on_submit": "hns_common.custom_stock_entry.on_submit",
        "on_cancel": "hns_common.custom_stock_entry.on_cancel"
    },

    "Subcontracting Receipt": {
        # "on_submit": "hns_common.custom_subcontracting_receipt.on_submit",
        "before_save": "hns_common.custom_subcontracting_receipt.before_save",
    },

    # "Quality Inspection": {
    #     "on_submit":"hns_common.custom_quality_inspection.on_submit",
    #     "before_cancel":"hns_common.custom_quality_inspection.before_cancel"
	# },
 
    "File": {
        "before_insert": "hns_common.custom_file.before_insert",  
        "validate": "hns_common.custom_file.validate",
        "on_trash": "hns_common.hns_ai_document_process.merge_pdf.reset_merged_images_on_pdf_delete",
    },
    "Workflow":{
        "before_save": "hns_common.workflow.before_save",
        "on_trash": "hns_common.workflow.on_trash"
    },
    "Item":{
        "before_save": "hns_common.custom_item.variant_short_name"
    },
    "BOM":{
        "before_save": "hns_common.custom_bom.before_save",
        "before_submit": "hns_common.custom_bom.before_submit",
        "on_trash": "hns_common.custom_bom.on_trash"
    },
    "Communication": {
        "after_insert": "hns_common.custom_communication.get_notification"        
    },
    (
        "Purchase Order",
        "Purchase Invoice",
        "Purchase Receipt",
        "Payment Request",
        "Payment Entry",
        "Journal Entry",
        "Material Request",        
        "Work Order",
        "Production Plan",
        "Stock Entry",
        "Quotation",
        "Sales Order",
        "Delivery Note",    
        "Packing Slip",
        "Sales Invoice",
        "Blanket Order",
        "Bill of Entry",
        "Gate Pass InOut",
    ): {
        "before_naming": "hns_common.hns_common.overrides.custom_naming_series.docs_before_naming",
    },
    (
        "Purchase Order",
        "Purchase Invoice"                
    ): {
        "before_save": "hns_common.hns_common.overrides.custom_tax_withholding.upper_roundoff_tds_cal",
        "before_submit": "hns_common.hns_common.overrides.custom_tax_withholding.upper_roundoff_tds_cal"
    },
    # (       
    #     "Purchase Order",
    #     "Purchase Invoice",
    #     "Purchase Receipt",
    #     "Payment Entry", 
    #     "Journal Entry",
    #     "Stock Entry",
    #     "Sales Order",
    #     "Delivery Note",
    #     "Packing Slip",
    #     "Sales Invoice", 
    #     "Hns Payment Reconciliation Print"               
    # ): {
    #     "validate": "hns_common.hns_common.overrides.fiscal_year_validate_date.fy_date_validate",    
    # },
    "Raven Message": {"after_insert" : "hns_common.ravan_message.after_insert"},
    "Inventory Dimension" : {
        "before_save" : "hns_common.inventory_dimension.before_save",
        "on_update" : "hns_common.inventory_dimension.on_update",
    },
    "Notification": {
        "validate": "hns_common.hns_common.overrides.custom_notification.validate",
        "on_update": "hns_common.hns_common.overrides.custom_notification.on_update",
        "on_trash": "hns_common.hns_common.overrides.custom_notification.on_trash"
    },
    
    "Contact": {
        "before_validate": [
            "hns_common.ai.api.auto_extract_contact",
            "hns_common.hns_ai_document_process.api.auto_extract_contact",
        ]
    },
}

after_migrate = [
    "hns_common.parameter.add_para",
    "hns_common.setup.migrate.after_migrate",
    "hns_common.default_entry.add_default_entry",
    "hns_common.mdefault_entry.alter_view_default_entry.add_default_entry",
    "hns_common.mdefault_entry.canel_popup_default_entry.add_default_entry",
    "hns_common.mdefault_entry.customer_360_info.add_default_entry",
    "hns_common.mdefault_entry.document_summary_tooltip.add_default_entry",
    "hns_common.mdefault_entry.hns_ratio_default_entry.add_default_entry",
    "hns_common.mdefault_entry.hns_table_extension_dentry.add_default_entry",
    "hns_common.mdefault_entry.item_360_info.add_default_entry",
    "hns_common.mdefault_entry.report_default_entry.add_default_entry",
    "hns_common.mdefault_entry.supplier_360_info.add_default_entry",
    "hns_common.mdefault_entry.url_master_default_entry.add_default_entry",
    "hns_common.hns_custom_fields.setup_fields"
]

on_session_creation = [
	"hns_common.hns_common.doctype.hns_site_controller.hns_site_controller.get_client_details"
]

# after_migrate = "hns_common.custom_default_entry.default_entry"

# doc_events = {
# 	# "Purchase Receipt": {        
#     #     "validate": "hns_common.hns_common.purchase_receipt_details.validate_batch",        
#     #     "before_save": "hns_common.hns_common.purchase_receipt_details.set_batch",        
# 	# }
# }


# Scheduled Tasks
# ---------------

# scheduler_events = {
#	"all": [
#		"hns_common.tasks.all"
#	],
#	"daily": [
#		"hns_common.tasks.daily"
#	],
#	"hourly": [
#		"hns_common.tasks.hourly"
#	],
#	"weekly": [
#		"hns_common.tasks.weekly"
#	],
#	"monthly": [
#		"hns_common.tasks.monthly"
#	],
# }

scheduler_events = {
    "cron": {
        "* * * * *": [
            "hns_common.custom_scheduler_job.cron_custom_scheduler_job",
            "hns_common.custom_scheduler_job.cron_custom_scheduler_pull_job",            
            "hns_common.hns_common.overrides.custom_integration_request.make_pay_entry",
            "hns_common.hns_common.doctype.hns_print_format_setting.hns_print_format_setting.generate_print_format_schedule"
        ],
        "*/2 * * * *": [
            "hns_common.utils.file_transfer.transfer_local_files_to_drive"
        ],        
    },
    
    "weekly": [
		"hns_common.custom_scheduler_job.cron_hns_custom_hns_clear_log",
        "hns_common.custom_scheduler_job.weekly_backup_scheduler"
	],
    "hourly": [		
        "hns_common.hns_common.hns_api.data_transfer_map_export",
        "hns_common.hns_common.doctype.hns_data_transfer_map.hns_data_transfer_map.import_map_data"
	],
    "monthly": [
        "hns_common.custom_scheduler_job.monthly_backup_scheduler"
	],
}




# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
#	"frappe.desk.doctype.event.event.get_events": "hns_common.event.get_events"
# }

override_whitelisted_methods = {
    "frappe.desk.query_report.get_script": "hns_common.query_report.get_script",
    "frappe.desk.query_report.run": "hns_common.query_report.run",    
    "erpnext.selling.doctype.sales_order.sales_order.make_material_request": "hns_common.hns_common.overrides.custom_sales_order.make_material_request",
    "erpnext.selling.doctype.sales_order.sales_order.make_delivery_note": "hns_common.hns_common.overrides.custom_sales_order.make_delivery_note",
    "erpnext.selling.doctype.sales_order.sales_order.make_sales_invoice": "hns_common.hns_common.overrides.custom_sales_order.make_sales_invoice",
    "erpnext.stock.doctype.delivery_note.delivery_note.make_sales_invoice": "hns_common.hns_common.overrides.custom_dnote.make_sales_invoice",
    "frappe.website.doctype.portal_settings.portal_settings.switch_theme":"hns_common.hns_common.overrides.switch_theme.switch_theme",
    "frappe.utils.print_format.download_pdf": "hns_common.hns_common.overrides.print_format.download_pdf",
    "frappe.utils.print_format.download_multi_pdf": "hns_common.hns_common.overrides.print_format.download_multi_pdf",
    "frappe.utils.print_format.download_multi_pdf_async": "hns_common.hns_common.overrides.print_format.download_multi_pdf_async",
    "erpnext.accounts.doctype.unreconcile_payment.unreconcile_payment.create_unreconcile_doc_for_selection": "hns_common.hns_common.overrides.unreconcile_payment.create_unreconcile_doc_for_selection"
    # "frappe.website.doctype.web_form.web_form.accept": "hns_common.hns_common.overrides.web_form.accept"

}



# "erpnext.stock.doctype.serial_and_batch_bundle.serial_and_batch_bundle.is_serial_batch_no_exists": "hns_common.hns_common.overrides.custom_serial_and_batch_bundle.is_serial_batch_no_exists"


# override_doctype_class = {
#     "Serial and Batch Bundle": (        
#         "hns_common.hns_common.overrides.custom_serial_and_batch_bundle.SerialandBatchBundle"
#     )
# }


# 

#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
#	"Task": "hns_common.task.get_dashboard_data"
# }

override_doctype_dashboards = {
	"Sales Order": "hns_common.dashboard.sales_order.get_dashboard_data",
    "Delivery Note": "hns_common.dashboard.delivery_note.get_dashboard_data",
    "Sales Invoice": "hns_common.dashboard.sales_invoice.get_dashboard_data",
    "Purchase Order": "hns_common.dashboard.purchase_order.get_dashboard_data",
    "Purchase Receipt": "hns_common.dashboard.purchase_receipt.get_dashboard_data",
    "Purchase Invoice": "hns_common.dashboard.purchase_invoice.get_dashboard_data",
    "Material Request": "hns_common.dashboard.material_request.get_dashboard_data",
    "Stock Entry": "hns_common.dashboard.stock_entry.get_dashboard_data",
    "Hns UI Template Masters" : "hns_common.dashboard.hns_ui_template_masters.get_dashboard_data",
    "Hns Delivery Plan" : "hns_common.dashboard.hns_delivery_plan.get_dashboard_data"
}

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

ignore_links_on_delete = ["Hns Print Format Log"]
on_print_pdf = "hns_common.utils.bulk_print.multi_copy_pdf"

# Request Events
# ----------------
# before_request = ["hns_common.utils.before_request"]
# after_request = ["hns_common.utils.after_request"]
before_request = ["hns_common.hns_dsc_integration.utils.login.check_mac_before_login"]
extend_bootinfo = ["hns_common.hns_dsc_integration.utils.boot.extend_bootinfo"]

# Job Events
# ----------
# before_job = ["hns_common.utils.before_job"]
# after_job = ["hns_common.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
#	{
#		"doctype": "{doctype_1}",
#		"filter_by": "{filter_by}",
#		"redact_fields": ["{field_1}", "{field_2}"],
#		"partial": 1,
#	},
#	{
#		"doctype": "{doctype_2}",
#		"filter_by": "{filter_by}",
#		"partial": 1,
#	},
#	{
#		"doctype": "{doctype_3}",
#		"strict": False,
#	},
#	{
#		"doctype": "{doctype_4}"
#	}
# ]

# Authentication and authorization
# --------------------------------
# auth_hooks = [    
#     "hns_common.monkey_patches.monkey_patches.apply_monkey_patches"
# ]
