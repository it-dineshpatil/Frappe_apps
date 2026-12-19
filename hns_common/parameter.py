import frappe
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import add_parameter

@frappe.whitelist()
def add_para():
    add_parameter("HNS TDS System","TDS System","hns_tds_system","False","If this parameter is true then TDS Calculation will be Done as per our System instead of Standard TDS System")
    add_parameter("HNS TDS System","TDS Apply On Gross Amount","TDS Apply On Gross Amount","False","True : TDS Apply On Gross Amount / False : TDS Apply On Net Amount")    
    add_parameter("HNS Sales TDS System","Sales TDS System","hns_sales_tds_system","False","If this parameter is true then Sales TDS Calculation will be Done as per our System instead of Standard TDS System")
    ##### checking if only invoice time tds calculate #####
    add_parameter("HNS Sales TDS System","Sales TDS System","TDS bypass in cr dr return in Sales Invoice","False","Bypass TDS Calculation in Debit Note, Credit Note and Return In Sales Invoice")
    
    add_parameter("Hns Credit Note Debit Note","Hns Credit Note Debit Note","auto_create_batch","True","While doing Goods Return in Hns Credit Note Debit Note if Item is 'Has Batch' then if this Parameter is True then Batch will be created Automatically")
    add_parameter("Hns Credit Note Debit Note","Hns Credit Note Debit Note","hns_textile_qc","True","While doing Goods Return in Hns Credit Note Debit Note if Hns Textile QC DocType Exicts then it will only show that Item which have Issue Status 'Flase'")
    
    
    add_parameter("Payment Entry","","tds_account_based_on_company","False","If this parameter is True then you have to set 'tds_account' without Company Abbr this will auto fetch abbr based on company.")
    add_parameter("Payment Entry","","tds_account","","Please Add TDS Account in Parameter value which will be use in Payment Entry Deduction")
    add_parameter("Payment Entry","","Payment Time QC Check","False","Payment Time QC Check")
    
    add_parameter("Stock Entry","Parameter for Stock Entry","BOM_Quantity_Validate","True","Material to Supplier Entry time Quantity Validation")
    add_parameter("Stock Entry","Parameter for Stock Entry","WO_Transfer_Qty_Validation","False","When this parameter is True then while creating Material Transfer For Manufacturing Entry if Work Order Exists then it will validate Work Order Qty with it")
    
    add_parameter("Taxwithholding Upper Round Off Parameter","","upper_roundoff_for_taxwithholding","False","When this Parameter in True then while creating Purchase Invoice if Taxwithholding category has Enabled Round Off Tax Amount then it will Upper Round the tax amount")    
    
    add_parameter("Purchase Order","","Supplier_validation","False","When this parameter is 'True' Supplier Validation will be Override for Purchase Receipt and Purchase Invoice")
    
    add_parameter("Purchase Receipt","","purchase_receipt_no_uniqueness","True","When this parameter to then it will check each Purchase Receipt has a unique value in Supplier Delivery Note field within a particular fiscal year")
    
    add_parameter("Payment Reconciliation","","Dynamic_Comment","True","When this Parameter is True then it will show Comment Container for Various Amounts")    
    add_parameter("Payment Reconciliation","","FIFO Wise Reconcile","False","FIFO Wise Reconcile")    
    
    add_parameter("Company Abbr","Compnay Abbr Show in Navbar Show","show_company_abbr","False","Compnay Abbr Show in Navbar Show")
    
    add_parameter("Fiscal Year","Fiscal Year Base From and To Date Check","from_to_date_validate_check","True","Fiscal Year Base From and To Date Check")

    add_parameter("Purchase Receipt","","Bypass Quality Inspection In PR","False","Bypass Quality Inspection In PR")
    add_parameter("Purchase Invoice","","Purchase Invoice Amount Check","False","Purchase Invoice Amount Check")


    add_parameter("Workspace Auto Refresh","Workspace Auto Refresh Every 1 Minute","Workspace_Auto_Refresh","0","")

    add_parameter("Purchase Receipt","Order Item Validation ByPass","order_item_validation_bypass","False","Order Item Validation ByPass")
    
    add_parameter("Hns Item Warehouse Master","","Set Queue Limit",0,"Set Queue Limit")
    
    add_parameter("Purchase Invoice","","Auto GST Expense Entry","False","Auto GST Expense Entry")

    add_parameter("Production Plan","","Default Bin Item and material request Item qty Bypass","False","Default Bin Item and material request Item qty Bypass In Production Plan")
    
    add_parameter("Hns Registration Form","","Insert After Auto Submit","False","Insert After Auto Submit")
    # add_parameter("Sales Invoice","","Print Copy","","Print Copy")
    
    add_parameter("Hns Url Master","","Wiki Url","https://hns-docs.frappe.cloud","Wiki Url")
    
    add_parameter("Hns Auto Credit Note", "", "Auto Credit Note Post", "True", "Auto Credit Note Post")

    add_parameter("Hns Credit Note Debit Note","","Auto Approve System","True","Auto Approve System")
    add_parameter("Hns Salary JE Posting","","Party Name Save In JE Posting","False","Party Name Save In JE Posting")
    
    # Global Parameters  
    add_parameter("Attachment Remove Lock on Submit","Transaction Submit after Attachment not Remove","attach_remove_lock","False","Transaction Submit after Attachment not Remove",False)
    add_parameter("Group Subgroup Totals Format","Used in reports formatted with Report_Group_Subgroup function as Global Default for all Reports","default_grand_total_format","red~big","",False)
    add_parameter("Group Subgroup Totals Format","Used in reports formatted with Report_Group_Subgroup function as Global Default for all Reports","default_group_total_format","green","",False)
    add_parameter("Group Subgroup Totals Format","Used in reports formatted with Report_Group_Subgroup function as Global Default for all Reports","default_subgroup_total_format","blue","",False)
    add_parameter("Group Subgroup Totals Format","Used in reports formatted with Report_Group_Subgroup function as Global Default for all Reports","default_row_format","normal","",False)
    add_parameter("Group Subgroup Totals Format","Used in reports formatted with Report_Group_Subgroup function as Global Default for all Reports","default_group_header_format","green","",False)
    add_parameter("Group Subgroup Totals Format","Used in reports formatted with Report_Group_Subgroup function as Global Default for all Reports","compact_group_total_name","yes","",False)
    add_parameter("Group Subgroup Totals Format","Used in reports formatted with Report_Group_Subgroup function as Global Default for all Reports","default_std_label","True","",False)
    add_parameter("Apply Text Transform in Form","Use Text Transform in below code\nuppercase\nlowercase\ncapitalize","Text Transform","","Apply Text Transform in all form",False)
    add_parameter("Apply Text Transform in Form","Use Text Transform in below code\nuppercase\nlowercase\ncapitalize","Apply Doctype","Customer,Supplier,Employee,Item","Apply Text Transform in Specific Form",False)
    add_parameter("Enqueue Base Hns Print Format","Hns Print Format Generate in enqueue","Enqueue Base Hns Print Format","False","Hns Print Format Generate in enqueue",False)
    add_parameter("Multi Select Dialog", "Multi Select Dialog Page Length", "Multi Select Dialog Page Length", "20", "Multi Select Dialog Page Length", False)
    add_parameter("Attachment removal is controlled based on role permissions","If a role has delete permission, the user can delete attachments","attach_delete_lock","","If a role has delete permission, the user can delete attachments")
    add_parameter("Add Hns GSTR3B Filters", "Add Hns GSTR3B Filters", "Add Hns GSTR3B Filters", "False", "Add Hns GSTR3B Filters", False)
    add_parameter("Upload Local Attachments Through Google Drive", "Upload Local Attachments Through Google Drive", "Upload Local Attachments Through Google Drive", "False", "Upload Local Attachments Through Google Drive", False)
    add_parameter("Upload Local Attachments Through Google Drive", "Upload Local Attachments Through Google Drive", "By Pass Doctype for File Transfer from Local to Google Drive", "Prepared Report,Repost Item Valuation,Website Settings,Data Import,Navbar Settings,GST Return Log", "By Pass Doctype for File Transfer from Local to Google Drive", False)
    add_parameter("scan_enabled", "Enable Scan Fields", "scan_enabled", "True", "Enable Scan Fields", False)
    add_parameter("Company Changed after Auto Refresh Tab", "Enable Company Changed after Auto Refresh Tab", "company_changed_after_auto_refresh_tab", "False", "Enable Company Changed after Auto Refresh Tab", False)
    add_parameter("Get Print Copy", "Get Print Copy", "Print Copy", "Original,Duplicate,Extra Copy,Triplicate", "Print Format Copy", False)
    add_parameter("Set Time Range For File Transfer from Local to Google Drive", "Set Time Range For File Transfer from Local to Google Drive", "Set Time Range For File Transfer from Local to Google Drive", "", "Set Time Range For File Transfer from Local to Google Drive", False)
    add_parameter("Check Google Drive Remaining Storage", "Check Google Drive Remaining Storage", "Check Google Drive Remaining Storage", 2, "Check Google Drive Remaining Storage", False)
    add_parameter("Allow User For Download Backup", "Allow User For Download Backup", "Allow User For Download Backup", "", "Allow User For Download Backup", False)

    add_parameter("Gate Pass InOut","","Purchase Auto Invoice Generate","True","Purchase Auto Invoice Generate")
    add_parameter("Print Copy Default", "Print Copy Default", "Print Copy Default", "Original,Duplicate,Extra Copy,Triplicate", "Default Print Format Copy", False)
    
    
    
                
                
                
                