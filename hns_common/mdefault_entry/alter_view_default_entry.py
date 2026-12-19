import frappe
from hns_common.custom_default_entry import default_entry

@frappe.whitelist()
def add_default_entry():
    # Hns Alter View and SP Default Entry
    view_sp_pi = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Purchase Invoice",
        "idx": 0,
        "is_standard": 1,
        "mode": "View",
        "name": "HnsView_purchase_invoice_Hdr",
        "query": "SELECT\r\n    t1.name AS Voucher\r\n    ,t1.naming_series 'Series'\r\n    ,t1.supplier 'Supplier Code'\r\n    ,t1.supplier_name as 'Supplier Name'\r\n    ,t1.posting_date 'Date'\r\n    \r\n    ,t1.status Status\r\n    ,t1.base_grand_total 'Grand Total'\r\n    ,t1.base_net_total 'Net Total'\r\n    ,t1.base_total\r\n    ,t1.custom_order_type 'Order Type'\r\n    ,t1.company\r\n    ,t1.company_gstin 'Company GstNo'\r\n    ,t1.total_qty\r\n    ,t1.total_taxes_and_charges\r\n    ,t1.rounding_adjustment\r\n    ,t1.rounded_total\r\n    ,t1.supplier_gstin 'Supplier GstNo'\r\n    ,t1.gst_category 'Gst Category'\r\n    ,t1.place_of_supply 'Place of Supply'\r\n    ,t1.tax_category 'Tax Category'\r\n    ,t1.set_warehouse Warehouse\r\n    ,t3.address_type 'Supplier Address Type'\r\n    ,t3.address_line1 'Supplier Address Line 1'\r\n    ,t3.address_line2 'Supplier Address Line 2'\r\n    ,t3.town 'Supplier Town'\r\n    ,t3.city 'Supplier city'\r\n    ,t3.pincode 'Supplier Pincode'\r\n    ,t3.state 'Supplier State'\r\n    ,t3.gst_state_number 'Supplier State Code'\r\n    ,t3.phone 'Supplier Phone'\r\n    ,t3.email_id 'Supplier Email'\r\n    FROM `tabPurchase Invoice` t1\r\n    Inner Join `tabSupplier` t2 on t1.supplier=t2.name\r\n    Left Join `tabAddress` t3 on t1.supplier_address=t3.name\r\nWHERE t1.docstatus = 1\r\n",
        "view_sp_name": "HnsView_purchase_invoice_Hdr"
        }"""
    default_entry("Hns Alter View and SP", view_sp_pi, {"name":"HnsView_purchase_invoice_Hdr"})

    view_sp_poi = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Purchase Order Item",
        "idx": 0,
        "is_standard": 1,
        "mode": "View",
        "name": "HnsView_purchase_order_item_Det",
        "query": "SELECT\r\n    t1.name AS Voucher\r\n    ,t1.naming_series 'Series'\r\n    ,t1.customer 'Supplier Code'\r\n    ,t1.customer_name as 'Supplier Name'\r\n    ,t1.transaction_date Date\r\n    ,t1.status Status\r\n    ,t1.base_grand_total 'Grand Total'\r\n    ,t1.base_net_total 'Net Total'\r\n    ,t1.base_total 'Total'\r\n    ,t1.advance_paid 'Advance'\r\n    ,t1.company\r\n    ,t1.company_gstin 'Company GstNo'\r\n    ,t1.total_qty 'Total Qty'\r\n    ,t1.total_taxes_and_charges 'Total Tax'\r\n    ,t1.rounding_adjustment 'Round Diff'\r\n    ,t1.rounded_total 'Rounded Total'\r\n    ,t1.supplier_gstin 'Supplier GstNo'\r\n    ,t1.gst_category 'Gst Category'\r\n    ,t1.place_of_supply 'Place of Supply'\r\n    \r\n    ,t1.tax_category 'Tax Category'\r\n    \r\n    ,t2.item_code 'Item Code'\r\n    ,t2.item_name 'Item_name'\r\n    ,t2.description 'Description'\r\n    ,t2.schedule_date 'Due Date'\r\n    ,t2.gst_hsn_code 'Hsn Code'\r\n    ,t2.qty 'Qty'\r\n    ,t2.uom 'UOM'\r\n    ,t2.price_list_rate 'Price List Rate'\r\n    ,t2.discount_percentage 'Dis %'\r\n    ,t2.discount_amount 'Dis Amt'\r\n    ,t2.rate Rate\r\n    ,t2.amount Amount\r\n    ,t2.item_tax_template 'Item Tax Template'\r\n    ,t2.gst_treatment 'Gst Treatment'\r\n    ,t2.taxable_value 'Taxable'\r\n    ,t2.igst_rate 'Igst Rate'\r\n    ,t2.igst_amount 'Igst Amt'\r\n    ,t2.sgst_rate 'Sgst Rate'\r\n    ,t2.sgst_amount 'Sgst Amt'\r\n    ,t2.cgst_rate 'Cgst Rate'\r\n    ,t2.cgst_amount 'Cgst Amt'\r\n    ,t2.cess_rate 'Cess Rate'\r\n    ,t2.cess_amount 'Cess Amt'\r\n    ,t2.weight_per_unit 'Weight Per Unit'\r\n    ,t2.total_weight 'total_weight'\r\n    ,t2.warehouse 'Item Warehouse'\r\n    ,t2.cost_center 'Cost Center'\r\n    ,t2.project 'Project'\r\n    ,t2.warehouse 'Warehouse'\r\n    ,t4.address_type 'Supplier Address Type'\r\n    ,t4.address_line1 'Supplier Address Line 1'\r\n    ,t4.address_line2 'Supplier Address Line 2'\r\n    ,t4.town 'Supplier Town'\r\n    ,t4.city 'Supplier city'\r\n    ,t4.pincode 'Supplier Pincode'\r\n    ,t4.state 'Supplier State'\r\n    ,t4.gst_state_number 'Supplier State Code'\r\n    ,t4.phone 'Supplier Phone'\r\n    ,t4.email_id 'Supplier Email'\r\n    FROM `tabPurchase Order` t1\r\n    Inner Join `tabPurchase Order Item` t2 on t2.parent=t1.name\r\n    Inner Join `tabSupplier` t3 on t1.supplier=t3.name\r\n    Left Join `tabAddress` t4 on t1.supplier_address=t4.name\r\nWHERE t1.docstatus = 1",
        "view_sp_name": "HnsView_purchase_order_item_Det"
        }"""
    default_entry("Hns Alter View and SP", view_sp_poi, {"name":"HnsView_purchase_order_item_Det"})

    view_sp_pri = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Purchase Receipt Item",
        "idx": 0,
        "is_standard": 1,
        "mode": "View",
        "name": "HnsView_purchase_receipt_item_Det",
        "query": "SELECT\r\n    t1.name AS Voucher\r\n    ,t1.naming_series 'Series'\r\n    ,t1.supplier 'Supplier Code'\r\n    ,t1.supplier_name as 'Supplier Name'\r\n    ,t1.posting_date Date\r\n    ,t1.status Status\r\n    ,t1.base_grand_total 'Grand Total'\r\n    ,t1.base_net_total 'Net Total'\r\n    ,t1.base_total 'Total'\r\n    ,t1.company\r\n    ,t1.company_gstin 'Company GstNo'\r\n    ,t1.total_qty 'Total Qty'\r\n    ,t1.total_taxes_and_charges 'Total Tax'\r\n    ,t1.rounding_adjustment 'Round Diff'\r\n    ,t1.rounded_total 'Rounded Total'\r\n    ,t1.supplier_gstin 'Supplier GstNo'\r\n    ,t1.gst_category 'Gst Category'\r\n    ,t1.place_of_supply 'Place of Supply'\r\n    ,t1.tax_category 'Tax Category'\r\n    ,t2.item_code 'Item Code'\r\n    ,t2.item_name 'Item_name'\r\n    ,t2.description 'Description'\r\n    ,t2.schedule_date 'Due Date'\r\n    ,t2.gst_hsn_code 'Hsn Code'\r\n    ,t2.qty 'Qty'\r\n    ,t2.uom 'UOM'\r\n    ,t2.price_list_rate 'Price List Rate'\r\n    ,t2.discount_percentage 'Dis %'\r\n    ,t2.discount_amount 'Dis Amt'\r\n    ,t2.rate Rate\r\n    ,t2.amount Amount\r\n    ,t2.item_tax_template 'Item Tax Template'\r\n    ,t2.gst_treatment 'Gst Treatment'\r\n    ,t2.taxable_value 'Taxable'\r\n    ,t2.igst_rate 'Igst Rate'\r\n    ,t2.igst_amount 'Igst Amt'\r\n    ,t2.sgst_rate 'Sgst Rate'\r\n    ,t2.sgst_amount 'Sgst Amt'\r\n    ,t2.cgst_rate 'Cgst Rate'\r\n    ,t2.cgst_amount 'Cgst Amt'\r\n    ,t2.cess_rate 'Cess Rate'\r\n    ,t2.cess_amount 'Cess Amt'\r\n    ,t2.weight_per_unit 'Weight Per Unit'\r\n    ,t2.total_weight 'total_weight'\r\n    ,t2.warehouse 'Item Warehouse'\r\n    ,t2.cost_center 'Cost Center'\r\n    ,t2.project 'Project'\r\n    ,t2.warehouse 'Warehouse'\r\n    ,t4.address_type 'Supplier Address Type'\r\n    ,t4.address_line1 'Supplier Address Line 1'\r\n    ,t4.address_line2 'Supplier Address Line 2'\r\n    ,t4.town 'Supplier Town'\r\n    ,t4.city 'Supplier city'\r\n    ,t4.pincode 'Supplier Pincode'\r\n    ,t4.state 'Supplier State'\r\n    ,t4.gst_state_number 'Supplier State Code'\r\n    ,t4.phone 'Supplier Phone'\r\n    ,t4.email_id 'Supplier Email'\r\n    FROM `tabPurchase Receipt` t1\r\n    Inner Join `tabPurchase Receipt Item` t2 on t2.parent=t1.name\r\n    Inner Join `tabSupplier` t3 on t1.supplier=t3.name\r\n    Left Join `tabAddress` t4 on t1.supplier_address=t4.name\r\nWHERE t1.docstatus = 1",
        "view_sp_name": "HnsView_purchase_receipt_item_Det"
        }"""
    default_entry("Hns Alter View and SP", view_sp_pri, {"name":"HnsView_purchase_receipt_item_Det"})

    view_sp_stk_entry = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Stock Entry",
        "idx": 0,
        "is_standard": 1,
        "mode": "View",
        "name": "HnsView_stock_entry_Hdr",
        "query": "select \r\nt1.stock_entry_type 'Vno'\r\n,t1.posting_date 'Date'\r\n,t1.total_incoming_value\r\n,t1.work_order 'Work Order'\r\n,t1.remarks 'Remark'\r\nfrom `tabStock Entry` t1\r\nwhere 1=1",
        "view_sp_name": "HnsView_stock_entry_Hdr"
        }"""
    default_entry("Hns Alter View and SP", view_sp_stk_entry, {"name":"HnsView_stock_entry_Hdr"})

    view_sp_quotation = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Quotation",
        "idx": 0,
        "is_standard": 1,
        "mode": "View",
        "name": "HnsView_quotation_Lay",
        "query": "SELECT\r\n    ad.address_title AS address_title,\r\n    ad.address_line1 AS address_line1,\r\n    ad.address_line2 AS address_line2,\r\n    ad.town AS town,\r\n    ad.city AS city,\r\n    ad.state AS state,\r\n    ad.country AS country,\r\n    ad.gstin AS add_gst_no,\r\n    ad.email_id AS add_email,\r\n    ad.phone AS add_phone,\r\n\r\n    qt.company AS company,\r\n    qt.name AS quotation,\r\n    qt.transaction_date AS quotation_date,\r\n    qt.valid_till AS valid_till,\r\n    qt.party_name AS customer,\r\n    qt.customer_name AS customer_name,\r\n    qt.status AS status,\r\n    qt.total_qty AS total_qty,\r\n    qt.total_taxes_and_charges AS total_taxes_and_charges,\r\n    qt.rounding_adjustment AS rounding_adjustment,\r\n    qt.rounded_total AS round_total,\r\n    qt.in_words AS in_words,\r\n    qt.terms AS quotation_terms,\r\n    qt.opportunity AS opportunity,\r\n\r\n    qti.idx AS item_index,\r\n    qti.item_code AS item_code,\r\n    qti.item_name AS item_name,\r\n    qti.description AS description,\r\n    qti.gst_hsn_code AS hsn_code,\r\n    qti.qty AS qty,\r\n    qti.uom AS uom,\r\n    qti.rate AS rate,\r\n    qti.amount AS amount,\r\n    qti.taxable_value AS taxable_value,\r\n    qti.cgst_rate AS cgst_rate,\r\n    qti.sgst_rate AS sgst_rate,\r\n    qti.igst_rate AS igst_rate,\r\n    qti.cgst_amount AS cgst_amount,\r\n    qti.sgst_amount AS sgst_amount,\r\n    qti.igst_amount AS igst_amount,\r\n    qti.net_amount AS net_amount\r\n\r\nFROM\r\n    `tabQuotation` qt\r\nINNER JOIN `tabQuotation Item` qti ON qti.parent = qt.name\r\nLEFT JOIN `tabAddress` ad ON qt.customer_address = ad.name\r\nINNER JOIN `tabCompany` cm ON cm.name = qt.company\r\n\r\nWHERE\r\n    1=1\r\n",
        "view_sp_name": "HnsView_quotation_Lay"
        }"""
    default_entry("Hns Alter View and SP", view_sp_quotation, {"name":"HnsView_quotation_Lay"})

    view_sp_stk_en_dtl = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Stock Entry Detail",
        "idx": 0,
        "is_standard": 1,
        "mode": "View",
        "name": "HnsView_stock_entry_detail_Det",
        "query": "select \nt1.stock_entry_type 'Entry Type'\n,t1.posting_date 'Entry Date'\n,t1.total_incoming_value\n,t1.work_order 'Work Order'\n,t1.remarks 'Remark'\n,t2.s_warehouse 'Source Warehouse'\n,t2.t_warehouse 'Target Warehouse'\n,t2.item_code 'Item Code'\n,t2.item_name 'Item Name'\n,t2.qty 'Qty'\n,t2.uom 'Uom'\n,t2.basic_rate 'Basic Rate'\n,t2.basic_amount 'Basic Amount'\n,t2.additional_cost \n,t2.valuation_rate\n,t2.amount 'Amount'\n,t2.taxable_value 'Taxable Value'\n,t2.igst_rate 'Igast rate'\n,t2.cgst_rate 'Cgast Rate'\n,t2.sgst_rate 'Sgast Rate'\n,t2.cess_rate 'Cess rate'\n,t2.cess_non_advol_rate \n,t2.igst_amount 'Igst Amount'\n,t2.cgst_amount 'Cgst Amount'\n,t2.sgst_amount 'Sgst Rate'\n,t2.cess_amount 'Cess Amount'\n,t2.cess_non_advol_amount\n,t2.gst_treatment\n,t2.actual_qty 'Acutal Qty'\n,t2.transferred_qty 'Transferd Qty'\nfrom `tabStock Entry` t1\nleft join `tabStock Entry Detail` t2 on t1.name=t2.parent\nwhere t1.docstatus=1",
        "view_sp_name": "HnsView_stock_entry_detail_Det"
        }"""
    default_entry("Hns Alter View and SP", view_sp_stk_en_dtl, {"name":"HnsView_stock_entry_detail_Det"})

    view_sp_stk_ldgr_en_Det = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Stock Ledger Entry",
        "idx": 0,
        "is_standard": 1,
        "mode": "View",
        "name": "HnsView_stock_ledger_entry_Det",
        "query": "  SELECT si.name AS invoice_id, si.posting_date, si.grand_total, si.outstanding_amount, c.customer_name, c.customer_group\r\n      FROM `tabSales Invoice` si\r\n      JOIN `tabCustomer` c ON si.customer = c.name\r\n      WHERE si.docstatus = 1",
        "view_sp_name": "HnsView_stock_ledger_entry_Det"
        }"""
    default_entry("Hns Alter View and SP", view_sp_stk_ldgr_en_Det, {"name":"HnsView_stock_ledger_entry_Det"})

    view_sp_pii = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Purchase Invoice Item",
        "idx": 0,
        "is_standard": 1,
        "mode": "View",
        "name": "HnsView_purchase_invoice_item_Det",
        "query": "SELECT\r\n    t1.name AS Voucher\r\n    ,t1.naming_series 'Series'\r\n    ,t1.supplier 'Supplier Code'\r\n    ,t1.supplier_name as 'Supplier Name'\r\n    ,t1.posting_date Date\r\n    ,t1.status Status\r\n    ,t1.base_grand_total 'Grand Total'\r\n    ,t1.base_net_total 'Net Total'\r\n    ,t1.base_total 'Total'\r\n    ,t1.company\r\n    ,t1.company_gstin 'Company GstNo'\r\n    ,t1.total_qty 'Total Qty'\r\n    ,t1.total_taxes_and_charges 'Total Tax'\r\n    ,t1.rounding_adjustment 'Round Diff'\r\n    ,t1.rounded_total 'Rounded Total'\r\n    ,t1.supplier_gstin 'Supplier GstNo'\r\n    ,t1.gst_category 'Gst Category'\r\n    ,t1.place_of_supply 'Place of Supply'\r\n    ,t1.tax_category 'Tax Category'\r\n    ,t2.item_code 'Item Code'\r\n    ,t2.item_name 'Item_name'\r\n    ,t2.description 'Description'\r\n    ,t2.gst_hsn_code 'Hsn Code'\r\n    ,t2.qty 'Qty'\r\n    ,t2.uom 'UOM'\r\n    ,t2.price_list_rate 'Price List Rate'\r\n    ,t2.discount_percentage 'Dis %'\r\n    ,t2.discount_amount 'Dis Amt'\r\n    ,t2.rate Rate\r\n    ,t2.amount Amount\r\n    ,t2.item_tax_template 'Item Tax Template'\r\n    ,t2.gst_treatment 'Gst Treatment'\r\n    ,t2.taxable_value 'Taxable'\r\n    ,t2.igst_rate 'Igst Rate'\r\n    ,t2.igst_amount 'Igst Amt'\r\n    ,t2.sgst_rate 'Sgst Rate'\r\n    ,t2.sgst_amount 'Sgst Amt'\r\n    ,t2.cgst_rate 'Cgst Rate'\r\n    ,t2.cgst_amount 'Cgst Amt'\r\n    ,t2.cess_rate 'Cess Rate'\r\n    ,t2.cess_amount 'Cess Amt'\r\n    ,t2.weight_per_unit 'Weight Per Unit'\r\n    ,t2.total_weight 'total_weight'\r\n    ,t2.warehouse 'Item Warehouse'\r\n    ,t2.cost_center 'Cost Center'\r\n    ,t2.project 'Project'\r\n    ,t2.warehouse 'Warehouse'\r\n    ,t4.address_type 'Supplier Address Type'\r\n    ,t4.address_line1 'Supplier Address Line 1'\r\n    ,t4.address_line2 'Supplier Address Line 2'\r\n    ,t4.town 'Supplier Town'\r\n    ,t4.city 'Supplier city'\r\n    ,t4.pincode 'Supplier Pincode'\r\n    ,t4.state 'Supplier State'\r\n    ,t4.gst_state_number 'Supplier State Code'\r\n    ,t4.phone 'Supplier Phone'\r\n    ,t4.email_id 'Supplier Email'\r\n    FROM `tabPurchase Invoice` t1\r\n    Inner Join `tabPurchase Invoice Item` t2 on t2.parent=t1.name\r\n    Inner Join `tabSupplier` t3 on t1.supplier=t3.name\r\n    Left Join `tabAddress` t4 on t1.supplier_address=t4.name\r\nWHERE t1.docstatus = 1",
        "view_sp_name": "HnsView_purchase_invoice_item_Det"
        }"""
    default_entry("Hns Alter View and SP", view_sp_pii, {"name":"HnsView_purchase_invoice_item_Det"})

    view_sp_po = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Purchase Order",
        "idx": 0,
        "is_standard": 1,
        "mode": "View",
        "name": "HnsView_purchase_order_Lay",
        "query": "SELECT\n#t1.custom_transporter as Custom_transpoter,\n#t1.custom_booking_at as Custom_booking,\nt1.name as Name,\nt1.transaction_date as Transaction_date,\nt1.schedule_date as Schedual_date,\nt1.supplier as Supplier,\nt1.rounded_total as Rounded_total,\nt1.total_taxes_and_charges as total_tax,\nt1.rounding_adjustment as Rounded_adjustment,\nt1.total as Total,\nt1.terms as Terms,\nt1.company as Company,\nt2.idx as Sr_No,\nt2.item_code as Item_code,\nt2.item_name as Item_name,\nt2.gst_hsn_code as HSN_code,\nt2.qty as Qty,\nt2.uom as UOM,\nt2.rate as Rate,\nt2.taxable_value as Taxable_value,\nt2.cgst_rate as CGST_rate,\nt2.cgst_amount as CGST_Amount,\nt2.sgst_rate as SGST_rate,\nt2.sgst_amount as SGST_Amount,\nt2.qty - t2.rate as Sum,\nt2.sgst_amount + t2.cgst_amount as Total_GST_amount,\nt4.address_title as Bill_add,\nt4.address_line1 as Bill_add1,\nt4.address_line2 as Bill_add2,\nt4.city as Bill_city,\nt4.state as Bill_state,\nt4.phone as Bill_Phone,\nt4.email_id as Bill_mail,\nt4.gstin as Bill_gstin,\nt4.pincode as Bill_pin,\nt4.gst_state_number as Bill_state_no,\nt5.address_title as Supp_add,\nt5.address_line1 as Supp_add1,\nt5.address_line2 as Supp_add2,\nt5.city as Supp_city,\nt5.state as Supp_state,\nt5.phone as Supp_Phone,\nt5.email_id as Supp_mail,\nt5.gstin as Supp_gstin,\nt5.pincode as Supp_pin,\nt5.gst_state_number as Supp_state_no,\nt6.address_title as Ship_add,\nt6.address_line1 as Ship_add1,\nt6.address_line2 as Ship_add2,\nt6.city as Ship_city,\nt6.state as Ship_state,\nt6.phone as Ship_Phone,\nt6.email_id as Ship_mail,\nt6.gstin as Ship_gstin,\nt6.pincode as Ship_pin,\nt6.gst_state_number as Ship_state_no,\nt7.payment_term\nFROM `tabPurchase Order` as t1\nleft join`tabPurchase Order Item` as t2 on t1.name = t2.parent\nleft join`tabSupplier` as t3 on t1.supplier_name = t3.name\nleft join`tabAddress` as t4 on t1.billing_address = t4.name\nleft join`tabAddress` as t5 on t1.supplier_address = t5.name\nleft join`tabAddress` as t6 on t1.shipping_address = t6.name\nleft join`tabPayment Schedule` as t7 on t1.name = t7.parent\nwhere 1=1",
        "view_sp_name": "HnsView_purchase_order_Lay"
        }"""
    default_entry("Hns Alter View and SP", view_sp_po, {"name":"HnsView_purchase_order_Lay"})

    view_sp_si = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Sales Invoice",
        "idx": 0,
        "is_standard": 1,
        "mode": "SP",
        "name": "HnsSp_HnsSp_sales_invoice_sp",
        "query": "CREATE PROCEDURE HnsSp_HnsSp_sales_invoice_sp(\r\n    IN cust_name VARCHAR(255),\r\n    IN from_date DATE,\r\n    IN to_date DATE\r\n)\r\nBEGIN\r\n    DROP TEMPORARY TABLE IF EXISTS temp_invoice;\r\n\r\n    CREATE TEMPORARY TABLE temp_invoice AS\r\n    SELECT \r\n        si.name AS invoice_id,\r\n        si.posting_date,\r\n        si.grand_total,\r\n        si.outstanding_amount,\r\n        si.status\r\n    FROM `tabSales Invoice` si\r\n    WHERE si.customer = cust_name\r\n      AND si.posting_date BETWEEN from_date AND to_date\r\n      AND si.docstatus = 2;\r\n\r\n    SELECT * FROM temp_invoice;\r\nEND",
        "view_sp_name": "HnsSp_HnsSp_sales_invoice_sp"
        }"""
    default_entry("Hns Alter View and SP", view_sp_si, {"name":"HnsSp_HnsSp_sales_invoice_sp"})

    view_sp_pr = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Purchase Receipt",
        "idx": 0,
        "is_standard": 1,
        "mode": "View",
        "name": "HnsView_purchase_receipt_Lay",
        "query": "SELECT\n#t1.custom_transporter as Custom_transpoter,\n#t1.custom_booking_at as Custom_booking,\nt1.name as pur_receiptid,\nt1.posting_date,\nt1.supplier as Supplier,\nt1.rounded_total as Rounded_total,\nt1.total_taxes_and_charges as total_tax,\nt1.rounding_adjustment as Rounded_adjustment,\nt1.total as Total,\nt1.terms as Terms,\nt1.company as Company,\nt2.idx as Sr_No,\nt2.item_code as Item_code,\nt2.item_name as Item_name,\nt2.gst_hsn_code as HSN_code,\nt2.qty as Qty,\nt2.uom as UOM,\nt2.rate as Rate,\nt2.taxable_value as Taxable_value,\nt2.cgst_rate as CGST_rate,\nt2.cgst_amount as CGST_Amount,\nt2.sgst_rate as SGST_rate,\nt2.sgst_amount as SGST_Amount,\nt2.qty - t2.rate as Sum,\nt2.sgst_amount + t2.cgst_amount as Total_GST_amount,\nt4.address_title as Bill_add,\nt4.address_line1 as Bill_add1,\nt4.address_line2 as Bill_add2,\nt4.city as Bill_city,\nt4.state as Bill_state,\nt4.phone as Bill_Phone,\nt4.email_id as Bill_mail,\nt4.gstin as Bill_gstin,\nt4.pincode as Bill_pin,\nt4.gst_state_number as Bill_state_no,\nt5.address_title as Supp_add,\nt5.address_line1 as Supp_add1,\nt5.address_line2 as Supp_add2,\nt5.city as Supp_city,\nt5.state as Supp_state,\nt5.phone as Supp_Phone,\nt5.email_id as Supp_mail,\nt5.gstin as Supp_gstin,\nt5.pincode as Supp_pin,\nt5.gst_state_number as Supp_state_no,\nt6.address_title as Ship_add,\nt6.address_line1 as Ship_add1,\nt6.address_line2 as Ship_add2,\nt6.city as Ship_city,\nt6.state as Ship_state,\nt6.phone as Ship_Phone,\nt6.email_id as Ship_mail,\nt6.gstin as Ship_gstin,\nt6.pincode as Ship_pin,\nt6.gst_state_number as Ship_state_no,\nt7.payment_term\nFROM `tabPurchase Receipt` as t1\nleft join`tabPurchase Receipt Item` as t2 on t1.name = t2.parent\nleft join`tabSupplier` as t3 on t1.supplier_name = t3.name\nleft join`tabAddress` as t4 on t1.billing_address = t4.name\nleft join`tabAddress` as t5 on t1.supplier_address = t5.name\nleft join`tabAddress` as t6 on t1.shipping_address = t6.name\nleft join`tabPayment Schedule` as t7 on t1.name = t7.parent\nwhere 1=1",
        "view_sp_name": "HnsView_purchase_receipt_Lay"
        }"""
    default_entry("Hns Alter View and SP", view_sp_pr, {"name":"HnsView_purchase_receipt_Lay"})

    view_sp_pi_lay = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Purchase Invoice",
        "idx": 0,
        "is_standard": 1,
        "mode": "View",
        "name": "HnsView_purchase_invoice_Lay",
        "query": "SELECT\r\n    ad.address_title AS address_title,\r\n    ad.address_line1 AS address_line1,\r\n    ad.address_line2 AS address_line2,\r\n    ad.city AS city,\r\n    ad.state AS state,\r\n    ad.country AS country,\r\n    ad.gstin AS add_gst_no,\r\n    ad.email_id AS add_email,\r\n    ad.phone AS add_phone,\r\n\r\n    pi.company AS company,\r\n    pi.bill_no AS bill_no,\r\n    pi.name AS purchase_invoice,\r\n    pi.posting_date AS invoice_date,\r\n    pi.supplier AS supplier,\r\n    pi.supplier_name AS supplier_name,\r\n    pi.total_qty AS total_qty,\r\n    pi.total_taxes_and_charges AS total_taxes_and_charges,\r\n    pi.rounding_adjustment AS rounding_adjustment,\r\n    pi.rounded_total AS round_total,\r\n    pi.in_words AS in_words,\r\n    pi.terms AS invoice_terms,\r\n    pi.custom_broker AS custom_broker,\r\n\r\n    pii.idx AS item_index,\r\n    pii.item_code AS item_code,\r\n    pii.item_name AS item_name,\r\n    pii.gst_hsn_code AS hsn_code,\r\n    pii.qty AS qty,\r\n    pii.uom AS uom,\r\n    pii.rate AS rate,\r\n    pii.amount AS amount,\r\n    pii.taxable_value AS taxable_value,\r\n    pii.cgst_rate AS cgst_rate,\r\n    pii.sgst_rate AS sgst_rate,\r\n    pii.igst_rate AS igst_rate,\r\n    pii.cgst_amount AS cgst_amount,\r\n    pii.sgst_amount AS sgst_amount,\r\n    pii.igst_amount AS igst_amount,\r\n    pii.net_amount AS net_amount,\r\n\r\n    po.name AS purchase_order,\r\n    po.transaction_date AS po_date\r\n\r\n\r\nFROM\r\n    `tabPurchase Invoice` pi\r\nINNER JOIN `tabPurchase Invoice Item` pii ON pii.parent = pi.name\r\nLEFT JOIN `tabPurchase Order` po ON pii.purchase_order = po.name\r\nLEFT JOIN `tabAddress` ad ON pi.supplier_address = ad.name\r\nINNER JOIN `tabCompany` cm ON cm.name = pi.company\r\n\r\nWHERE\r\n    1=1\r\nORDER BY\r\n    pii.idx;\r\n",
        "view_sp_name": "HnsView_purchase_invoice_Lay"
        }"""
    default_entry("Hns Alter View and SP", view_sp_pi_lay, {"name":"HnsView_purchase_invoice_Lay"})

    view_sp_dn = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Delivery Note",
        "idx": 0,
        "is_standard": 1,
        "mode": "View",
        "name": "HnsView_delivery_note_Lay",
        "query": "SELECT\r\n    ad.address_title AS address_title,\r\n    ad.address_line1 AS address_line1,\r\n    ad.address_line2 AS address_line2,\r\n    ad.town AS town,\r\n    ad.city AS city,\r\n    ad.state AS state,\r\n    ad.country AS country,\r\n    ad.gstin AS add_gst_no,\r\n    ad.email_id AS add_email,\r\n    ad.phone AS add_phone,\r\n\r\n    dn.company AS company,\r\n    dn.name AS delivery_note,\r\n    dn.posting_date AS delivery_date,\r\n    dn.customer AS customer,\r\n    dn.customer_name AS customer_name,\r\n    dn.lr_no AS lr_no,\r\n    dn.transporter AS transporter,\r\n    dn.vehicle_no AS vehicle_no,\r\n    dn.total_qty AS total_qty,\r\n    dn.total_taxes_and_charges AS total_taxes_and_charges,\r\n    dn.rounding_adjustment AS rounding_adjustment,\r\n    dn.rounded_total AS round_total,\r\n    dn.in_words AS in_words,\r\n    dn.terms AS delivery_terms,\r\n\r\n    dni.idx AS item_index,\r\n    dni.item_code AS item_code,\r\n    dni.item_name AS item_name,\r\n    dni.description AS description,\r\n    dni.gst_hsn_code AS hsn_code,\r\n    dni.qty AS qty,\r\n    dni.uom AS uom,\r\n    dni.rate AS rate,\r\n    dni.amount AS amount,\r\n    dni.taxable_value AS taxable_value,\r\n    dni.cgst_rate AS cgst_rate,\r\n    dni.sgst_rate AS sgst_rate,\r\n    dni.igst_rate AS igst_rate,\r\n    dni.cgst_amount AS cgst_amount,\r\n    dni.sgst_amount AS sgst_amount,\r\n    dni.igst_amount AS igst_amount,\r\n    dni.net_amount AS net_amount,\r\n\r\n    so.name AS sales_order,\r\n    so.transaction_date AS so_date,\r\n\r\n    si.name AS sales_invoice,\r\n    si.posting_date AS invoice_date\r\n\r\nFROM\r\n    `tabDelivery Note` dn\r\nINNER JOIN `tabDelivery Note Item` dni ON dni.parent = dn.name\r\nLEFT JOIN `tabSales Order` so ON dni.against_sales_order = so.name\r\nLEFT JOIN `tabSales Invoice Item` sii ON sii.delivery_note = dn.name AND sii.item_code = dni.item_code\r\nLEFT JOIN `tabSales Invoice` si ON si.name = sii.parent\r\nLEFT JOIN `tabAddress` ad ON dn.customer_address = ad.name\r\nINNER JOIN `tabCompany` cm ON cm.name = dn.company\r\n\r\nWHERE\r\n    1=1\r\n    ",
        "view_sp_name": "HnsView_delivery_note_Lay"
        }"""
    default_entry("Hns Alter View and SP", view_sp_dn, {"name":"HnsView_delivery_note_Lay"})

    view_sp_so_lay = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Sales Order",
        "idx": 0,
        "is_standard": 1,
        "mode": "View",
        "name": "HnsView_sales_order_Lay",
        "query": "SELECT\r\n    ad.address_title AS address_title,\r\n    ad.address_line1 AS address_line1,\r\n    ad.address_line2 AS address_line2,\r\n    ad.town AS town,\r\n    ad.city AS city,\r\n    ad.state AS state,\r\n    ad.country AS country,\r\n    ad.gstin AS add_gst_no,\r\n    ad.email_id AS add_email,\r\n    ad.phone AS add_phone,\r\n    so.company AS company,\r\n    so.name AS sales_order,\r\n    so.transaction_date AS order_date,\r\n    so.delivery_date AS delivery_date,\r\n    so.customer AS customer,\r\n    so.customer_name AS customer_name,\r\n    so.total_qty AS total_qty,\r\n    so.total_taxes_and_charges AS total_taxes_and_charges,\r\n    so.rounding_adjustment AS rounding_adjustment,\r\n    so.rounded_total AS round_total,\r\n    so.in_words AS in_words,\r\n    so.terms AS so_terms,\r\n  soi.idx AS item_index,\r\n    soi.item_code AS item_code,\r\n    soi.item_name AS item_name,\r\n    soi.gst_hsn_code AS hsn_code,\r\n    soi.qty AS qty,\r\n    soi.uom AS uom,\r\n    soi.rate AS rate,\r\n    soi.amount AS amount,\r\n    soi.taxable_value AS taxable_value,\r\n    soi.cgst_rate AS cgst_rate,\r\n    soi.sgst_rate AS sgst_rate,\r\n    soi.igst_rate AS igst_rate,\r\n    soi.cgst_amount AS cgst_amount,\r\n    soi.sgst_amount AS sgst_amount,\r\n    soi.igst_amount AS igst_amount,\r\n    soi.net_amount AS net_amount,\r\n\r\n    dn.name AS delivery_note,\r\n    dn.posting_date AS delivery_posting_date,\r\n    dni.qty AS delivered_qty,\r\n    dni.against_sales_order AS against_sales_order\r\n\r\nFROM\r\n    `tabSales Order` so\r\nINNER JOIN `tabSales Order Item` soi ON soi.parent = so.name\r\nLEFT JOIN `tabAddress` ad ON so.customer_address = ad.name\r\nLEFT JOIN `tabDelivery Note Item` dni ON dni.against_sales_order = so.name AND dni.item_code = soi.item_code\r\nLEFT JOIN `tabDelivery Note` dn ON dn.name = dni.parent\r\nINNER JOIN `tabCompany` cm ON cm.name = so.company\r\n\r\nWHERE\r\n    1=1\r\n     \r\nORDER BY\r\n    soi.idx",
        "view_sp_name": "HnsView_sales_order_Lay"
        }"""
    default_entry("Hns Alter View and SP", view_sp_so_lay, {"name":"HnsView_sales_order_Lay"})

    view_sp_si_lay = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Sales Invoice",
        "idx": 0,
        "is_standard": 1,
        "mode": "View",
        "name": "HnsView_sales_invoice_Lay",
        "query": "SELECT\r\n    ad.address_title AS address_title,\r\n    ad.address_line1 AS address_line1,\r\n    ad.address_line2 AS address_line2,\r\n    ad.town AS town,\r\n    ad.city AS city,\r\n    ad.state AS state,\r\n    ad.country AS country,\r\n    ad.gstin AS add_gst_no,\r\n    ad.email_id AS add_email,\r\n    ad.phone AS add_phone,\r\n\r\n    si.company AS company,\r\n    si.custom_bill_no AS bill_no,\r\n    si.name AS sales_invoice,\r\n    si.posting_date AS invoice_date,\r\n    si.return_against AS return_against,\r\n    si.ewaybill AS ewaybill,\r\n    si.lr_no AS lr_no,\r\n    si.transporter AS transporter,\r\n    si.vehicle_no AS vehicle_no,\r\n    si.customer AS customer,\r\n    si.total_qty AS total_qty,\r\n    si.custom_broker AS custom_broker,\r\n    si.total_taxes_and_charges AS total_taxes_and_charges,\r\n    si.rounding_adjustment AS rounding_adjustment,\r\n    si.rounded_total AS round_total,\r\n    si.in_words AS in_words,\r\n    si.company AS si_company,\r\n    si.name AS invoice_name,\r\n    si.terms AS invoice_terms,\r\n\r\n    sii.idx AS item_index,\r\n    sii.item_code AS item_code,\r\n    sii.item_name AS item_name,\r\n    sii.gst_hsn_code AS hsn_code,\r\n    sii.qty AS qty,\r\n    sii.uom AS uom,\r\n    sii.rate AS rate,\r\n    sii.amount AS amount,\r\n    sii.taxable_value AS taxable_value,\r\n    sii.cgst_rate AS cgst_rate,\r\n    sii.sgst_rate AS sgst_rate,\r\n    sii.igst_rate AS igst_rate,\r\n    sii.cgst_amount AS cgst_amount,\r\n    sii.sgst_amount AS sgst_amount,\r\n    sii.igst_amount AS igst_amount,\r\n    sii.net_amount AS net_amount,\r\n\r\n    so.name AS sales_order,\r\n    so.transaction_date AS so_date,\r\n\r\n    dn.name AS delivery_note,\r\n    dn.posting_date AS delivery_date,\r\n    dni.against_sales_invoice AS against_sales_invoice,\r\n    dni.qty AS delivered_qty\r\n\r\nFROM\r\n    `tabSales Invoice` si\r\nINNER JOIN `tabSales Invoice Item` sii ON sii.parent = si.name\r\nLEFT JOIN `tabSales Order` so ON sii.sales_order = so.name\r\nLEFT JOIN `tabAddress` ad ON si.customer_address = ad.name\r\nINNER JOIN `tabCompany` cm ON cm.name = si.company\r\nLEFT JOIN `tabDelivery Note Item` dni ON dni.against_sales_invoice = si.name AND dni.item_code = sii.item_code\r\nLEFT JOIN `tabDelivery Note` dn ON dn.name = dni.parent\r\n\r\nWHERE\r\n    1=1\r\nORDER BY\r\n    sii.idx",
        "view_sp_name": "HnsView_sales_invoice_Lay"
        }"""
    default_entry("Hns Alter View and SP", view_sp_si_lay, {"name":"HnsView_sales_invoice_Lay"})

    view_sp_p_entry_lay = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Payment Entry",
        "idx": 0,
        "is_standard": 1,
        "mode": "View",
        "name": "HnsView_payment_entry_Lay",
        "query": "SELECT \r\n    d.name AS Company,\r\n    d.tax_id AS CINNo,\r\n    d.pan AS CompanyPan,\r\n    d.custom_aadhar_udyog_no AS UdhyogAadhar,\r\n    c.address_line1 AS CompanyAddress1,\r\n    c.address_line2 AS CompanyAddress2,\r\n    c.city AS CompanyCity,\r\n    c.state AS CompanyState,\r\n    c.pincode AS CompanyPinCode,\r\n    c.gstin AS CompanyGstIn,\r\n    c.gst_state_number AS CompanyStateCode,\r\n    a.name AS PaymentEntryNo,\r\n    a.posting_date AS PaymentEntryDate,\r\n    a.payment_type AS ModeOFPayment,\r\n    a.bank AS BankName,\r\n    a.reference_no AS ChequeRefNo,\r\n    a.reference_date AS ChequeRefDate,\r\n    CASE \r\n        WHEN a.payment_type = 'Pay' THEN e.supplier_name\r\n        ELSE f.customer_name\r\n    END AS Party,\r\n    CASE WHEN a.payment_type = 'Pay' THEN i.address_line1 ELSE h.address_line1 END AS PartyAddress1,\r\n    CASE WHEN a.payment_type = 'Pay' THEN i.address_line2 ELSE h.address_line2 END AS PartyAddress2,\r\n    CASE WHEN a.payment_type = 'Pay' THEN i.city          ELSE h.city          END AS PartyCity,\r\n    CASE WHEN a.payment_type = 'Pay' THEN i.state         ELSE h.state         END AS PartyState,\r\n    CASE WHEN a.payment_type = 'Pay' THEN i.email_id      ELSE h.email_id      END AS PartyEmail,\r\n    CASE WHEN a.payment_type = 'Pay' THEN i.phone         ELSE h.phone         END AS PartyPhone,\r\n    b.idx as Srno,\r\n    b.reference_name as InvoiceNo,\r\n    b.bill_no as PartyInvoiceNo,\r\n    b.due_date as InvocieDate,\r\n    DATEDIFF(b.due_date, CURRENT_DATE) AS OutstandingDays,\r\n    Case When b.reference_doctype = 'Purchase Invoice' then (b.total_amount + j.custom_tds_base_amount) else (b.total_amount + k.taxes_and_charges_deducted) end as BillAmount,\r\n    j.discount_amount as DiscountAmount,\r\n    Case When b.reference_doctype = 'Purchase Invoice' then ( j.custom_tds_base_amount) else ( k.taxes_and_charges_deducted) end as TdsAmount,\r\n    l.rounded_total as ReturnAmount,\r\n    b.total_amount as GrandTotal,\r\n    b.allocated_amount as AllocatedAmount,\r\n    b.outstanding_amount as OutstandingAmount,\r\n    Concat(a.reference_no ,a.reference_date ) as TrasRefNo\r\nFROM `tabPayment Entry` AS a \r\nLEFT JOIN `tabPayment Entry Reference` AS b ON a.name = b.parent\r\nLEFT JOIN `tabAddress` AS c ON a.company_address = c.name\r\nLEFT JOIN `tabCompany` AS d ON c.address_title = d.name\r\nLEFT JOIN `tabSupplier` AS e ON a.party = e.name AND a.payment_type = 'Pay'\r\nLEFT JOIN `tabCustomer` AS f ON a.party = f.name AND a.payment_type = 'Receive'\r\nLeft Join (\r\n            Select \r\n                a.link_doctype,\r\n                a.link_name,\r\n                a.parenttype,\r\n                b.address_line1,\r\n                b.address_line2,\r\n                b.city,\r\n                b.state,\r\n                b.email_id,\r\n                b.phone\r\n            From `tabDynamic Link` as a\r\n            Left Join `tabAddress` as b on b.name = a.parent\r\n            Where a.parenttype = 'Address' and a.link_doctype = 'Customer' \r\n            Group By b.name\r\n            Limit 1\r\n            )as h on h.link_name=a.party  and  a.payment_type = 'Receive'\r\nLeft Join (\r\n            Select \r\n                a.link_doctype,\r\n                a.link_name,\r\n                a.parenttype,\r\n                b.address_line1,\r\n                b.address_line2,\r\n                b.city,\r\n                b.state,\r\n                b.email_id,\r\n                b.phone\r\n            From `tabDynamic Link` as a\r\n            Left Join `tabAddress` as b on b.name = a.parent\r\n            Where a.parenttype = 'Address' and a.link_doctype = 'Supplier' \r\n            Group By b.name\r\n            Limit 1\r\n            )as i on i.link_name=a.party  and  a.payment_type = 'Pay'\r\nLeft Join `tabPurchase Invoice`  as j On b.reference_name = j.name and a.payment_type = 'Pay'\r\nLeft Join `tabPurchase Order`  as k On b.reference_name = k.name and a.payment_type = 'Pay'\r\nLeft Join `tabPurchase Invoice`  as l On b.reference_name = l.return_against and a.payment_type = 'Pay'\r\nWhere 1=1 \r\n\r\n",
        "view_sp_name": "HnsView_payment_entry_Lay"
        }"""
    default_entry("Hns Alter View and SP", view_sp_p_entry_lay, {"name":"HnsView_payment_entry_Lay"})

    view_sp_j_en_lay = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Journal Entry",
        "idx": 0,
        "is_standard": 1,
        "mode": "View",
        "name": "HnsView_journal_entry_Lay",
        "query": "SELECT \r\n    a.Company,\r\n    a.name AS PaymentEntryNo,\r\n    a.posting_date AS PaymentEntryDate,\r\n    a.voucher_type AS ModeOFPayment\r\n    ,aa.address_line1 AS CompanyAddress1,\r\n    aa.address_line2 AS CompanyAddress2,\r\n    aa.city AS CompanyCity,\r\n    aa.state AS CompanyState,\r\n    aa.pincode AS CompanyPinCode,\r\n    aa.gstin AS CompanyGstIn,\r\n    aa.gst_state_number AS CompanyStateCode   \r\n    ,(CASE WHEN a.voucher_type = 'Pay' THEN e.supplier_name ELSE f.customer_name END) AS Party\r\n    ,CASE WHEN b.party_type = 'Supplier' THEN i.address_line1 ELSE h.address_line1 END AS PartyAddress1,\r\n    CASE WHEN b.party_type = 'Supplier' THEN i.address_line2 ELSE h.address_line2 END AS PartyAddress2,\r\n    CASE WHEN b.party_type = 'Supplier' THEN i.city          ELSE h.city          END AS PartyCity,\r\n    CASE WHEN b.party_type = 'Supplier' THEN i.state         ELSE h.state         END AS PartyState,\r\n    CASE WHEN b.party_type = 'Supplier' THEN i.email_id      ELSE h.email_id      END AS PartyEmail,\r\n    CASE WHEN b.party_type = 'Supplier' THEN i.phone         ELSE h.phone         END AS PartyPhone,\r\n    Concat(a.cheque_no,' : ' ,a.cheque_date ) as TrasRefNo\r\n    # ,d.tax_id AS CINNo,\r\n    # d.pan AS CompanyPan,\r\n    # d.custom_aadhar_udyog_no AS UdhyogAadhar\r\nFROM `tabJournal Entry` AS a \r\nLEFT JOIN `tabJournal Entry Account` AS b ON a.name = b.parent\r\n\r\nleft join (select a.link_name,b.* \r\n            From `tabDynamic Link` as a\r\n            Left Join `tabAddress` as b on b.name = a.parent) aa on a.company = aa.link_name\r\n\r\nLEFT JOIN `tabCompany` AS d ON a.company = d.name\r\nLEFT JOIN `tabSupplier` AS e ON b.party = e.name AND b.party_type = 'Supplier'\r\nLEFT JOIN `tabCustomer` AS f ON b.party = f.name AND b.party_type = 'Customer'\r\nLeft Join (\r\n            Select \r\n                a.link_doctype,\r\n                a.link_name,\r\n                a.parenttype,\r\n                b.address_line1,\r\n                b.address_line2,\r\n                b.city,\r\n                b.state,\r\n                b.email_id,\r\n                b.phone\r\n            From `tabDynamic Link` as a\r\n            Left Join `tabAddress` as b on b.name = a.parent\r\n            Where a.parenttype = 'Address' and a.link_doctype = 'Customer' \r\n            Group By b.name\r\n            Limit 1\r\n            )as h on h.link_name=b.party  and  b.party_type = 'Customer'\r\nLeft Join (\r\n            Select \r\n                a.link_doctype,\r\n                a.link_name,\r\n                a.parenttype,\r\n                b.address_line1,\r\n                b.address_line2,\r\n                b.city,\r\n                b.state,\r\n                b.email_id,\r\n                b.phone\r\n            From `tabDynamic Link` as a\r\n            Left Join `tabAddress` as b on b.name = a.parent\r\n            Where a.parenttype = 'Address' and a.link_doctype = 'Supplier' \r\n            Group By b.name\r\n            Limit 1\r\n            )as i on i.link_name=b.party  and  b.party_type = 'Supplier'\r\nWhere 1=1 ",
        "view_sp_name": "HnsView_journal_entry_Lay"
        }"""
    default_entry("Hns Alter View and SP", view_sp_j_en_lay, {"name":"HnsView_journal_entry_Lay"})

    view_sp_pr_hdr = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Purchase Receipt",
        "idx": 0,
        "is_standard": 0,
        "mode": "View",
        "name": "HnsView_purchase_receipt_Hdr",
        "query": "SELECT\r\n    t1.name AS Voucher\r\n    ,t1.naming_series 'Series'\r\n    ,t1.supplier 'Supplier Code'\r\n    ,t1.supplier_name as 'Supplier Name'\r\n    ,t1.posting_date 'Date'\r\n    ,t1.status Status\r\n    ,t1.base_grand_total 'Grand Total'\r\n    ,t1.base_net_total 'Net Total'\r\n    ,t1.base_total\r\n    ,t1.custom_order_type 'Order Type'\r\n    ,t1.company\r\n    ,t1.company_gstin 'Company GstNo'\r\n    ,t1.total_qty\r\n    ,t1.total_taxes_and_charges\r\n    ,t1.rounding_adjustment\r\n    ,t1.rounded_total\r\n    ,t1.supplier_gstin 'Supplier GstNo'\r\n    ,t1.gst_category 'Gst Category'\r\n    ,t1.place_of_supply 'Place of Supply'\r\n    ,t1.tax_category 'Tax Category'\r\n    ,t1.set_warehouse Warehouse\r\n    ,t3.address_type 'Supplier Address Type'\r\n    ,t3.address_line1 'Supplier Address Line 1'\r\n    ,t3.address_line2 'Supplier Address Line 2'\r\n    ,t3.town 'Supplier Town'\r\n    ,t3.city 'Supplier city'\r\n    ,t3.pincode 'Supplier Pincode'\r\n    ,t3.state 'Supplier State'\r\n    ,t3.gst_state_number 'Supplier State Code'\r\n    ,t3.phone 'Supplier Phone'\r\n    ,t3.email_id 'Supplier Email'\r\n    FROM `tabPurchase Receipt` t1\r\n    Inner Join `tabSupplier` t2 on t1.supplier=t2.name\r\n    Left Join `tabAddress` t3 on t1.supplier_address=t3.name\r\nWHERE t1.docstatus = 1\r\n",
        "view_sp_name": "HnsView_purchase_receipt_Hdr"
        }"""
    default_entry("Hns Alter View and SP", view_sp_pr_hdr, {"name":"HnsView_purchase_receipt_Hdr"})

    view_sp_po_hdr = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Purchase Order",
        "idx": 0,
        "is_standard": 0,
        "mode": "View",
        "name": "HnsView_purchase_order_Hdr",
        "query": "SELECT\r\n    t1.name AS Voucher\r\n    ,t1.naming_series 'Series'\r\n    ,t1.supplier 'Supplier Code'\r\n    ,t1.supplier_name as 'Supplier Name'\r\n    ,t1.transaction_date Date\r\n    ,t1.schedule_date 'Delivery Date'\r\n    ,t1.status Status\r\n    ,t1.base_grand_total 'Grand Total'\r\n    ,t1.base_net_total 'Net Total'\r\n    ,t1.base_total\r\n    ,t1.custom_order_type 'Order Type'\r\n    ,t1.company\r\n    ,t1.company_gstin 'Company GstNo'\r\n    ,t1.total_qty\r\n    ,t1.total_taxes_and_charges\r\n    ,t1.rounding_adjustment\r\n    ,t1.rounded_total\r\n    ,t1.supplier_gstin 'Supplier GstNo'\r\n    ,t1.gst_category 'Gst Category'\r\n    ,t1.place_of_supply 'Place of Supply'\r\n    ,t1.tax_category 'Tax Category'\r\n    ,t1.advance_paid 'Advance Paid'\r\n    ,t1.payment_terms_template 'Terms Template'\r\n    ,t1.set_warehouse Warehouse\r\n    ,t3.address_type 'Supplier Address Type'\r\n    ,t3.address_line1 'Supplier Address Line 1'\r\n    ,t3.address_line2 'Supplier Address Line 2'\r\n    ,t3.town 'Supplier Town'\r\n    ,t3.city 'Supplier city'\r\n    ,t3.pincode 'Supplier Pincode'\r\n    ,t3.state 'Supplier State'\r\n    ,t3.gst_state_number 'Supplier State Code'\r\n    ,t3.phone 'Supplier Phone'\r\n    ,t3.email_id 'Supplier Email'\r\n    FROM `tabPurchase Order` t1\r\n    Inner Join `tabSupplier` t2 on t1.supplier=t2.name\r\n    Left Join `tabAddress` t3 on t1.supplier_address=t3.name\r\nWHERE t1.docstatus = 1\r\n",
        "view_sp_name": "HnsView_purchase_order_Hdr"
        }"""
    default_entry("Hns Alter View and SP", view_sp_po_hdr, {"name":"HnsView_purchase_order_Hdr"})

    view_sp_dni = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Delivery Note Item",
        "idx": 0,
        "is_standard": 0,
        "mode": "View",
        "name": "HnsView_delivery_note_item_Det",
        "query": "SELECT\r\n    t1.name AS Voucher\r\n    ,t1.naming_series 'Series'\r\n    ,t1.customer 'Customer Code'\r\n    ,t1.customer_name as 'Customer Name'\r\n    ,t1.posting_date Date\r\n    ,t1.status Status\r\n    ,t1.base_grand_total 'Grand Total'\r\n    ,t1.base_net_total 'Net Total'\r\n    ,t1.base_total 'Total'\r\n    ,t1.company\r\n    ,t1.company_gstin 'Company GstNo'\r\n    ,t1.total_qty 'Total Qty'\r\n    ,t1.total_taxes_and_charges 'Total Tax'\r\n    ,t1.rounding_adjustment 'Round Diff'\r\n    ,t1.rounded_total 'Rounded Total'\r\n    ,t1.billing_address_gstin 'Customer GstNo'\r\n    ,t1.gst_category 'Gst Category'\r\n    ,t1.place_of_supply 'Place of Supply'\r\n    ,t1.po_no 'Customer Po No'\r\n    ,t1.po_date 'Customer Po Date'\r\n    ,t1.tax_category 'Tax Category'\r\n    ,t1.transporter 'Transporter Code'\r\n    ,t1.transporter_name 'Transporter Name'\r\n    ,t1.vehicle_no 'Vehicle No'\r\n    ,t1.distance 'Distance'\r\n    ,t1.mode_of_transport 'Mode of Transport'\r\n    ,t1.gst_vehicle_type 'Gst Vehicle Type'\r\n    ,t1.lr_date 'LR Date'\r\n    ,t1.lr_no 'LR No'\r\n    ,t1.is_return 'Is Return'\r\n    ,t1.return_against 'Return Against'\r\n    ,t1.sales_partner 'Sales Partner'\r\n    ,t2.item_code 'Item Code'\r\n    ,t2.item_name 'Item_name'\r\n    ,t2.description 'Description'\r\n    ,t2.gst_hsn_code 'Hsn Code'\r\n    ,t2.qty 'Qty'\r\n    ,t2.uom 'UOM'\r\n    ,t2.price_list_rate 'Price List Rate'\r\n    ,t2.discount_percentage 'Dis %'\r\n    ,t2.discount_amount 'Dis Amt'\r\n    ,t2.rate Rate\r\n    ,t2.amount Amount\r\n    ,t2.item_tax_template 'Item Tax Template'\r\n    ,t2.gst_treatment 'Gst Treatment'\r\n    ,t2.taxable_value 'Taxable'\r\n    ,t2.igst_rate 'Igst Rate'\r\n    ,t2.igst_amount 'Igst Amt'\r\n    ,t2.sgst_rate 'Sgst Rate'\r\n    ,t2.sgst_amount 'Sgst Amt'\r\n    ,t2.cgst_rate 'Cgst Rate'\r\n    ,t2.cgst_amount 'Cgst Amt'\r\n    ,t2.cess_rate 'Cess Rate'\r\n    ,t2.cess_amount 'Cess Amt'\r\n    ,t2.weight_per_unit 'Weight Per Unit'\r\n    ,t2.total_weight 'total_weight'\r\n    ,t2.warehouse 'Item Warehouse'\r\n    ,t2.incoming_rate 'Incoming Rate'\r\n    ,t2.against_sales_order 'Sales Order'\r\n    ,t2.cost_center 'Cost Center'\r\n    ,t2.project 'Project'\r\n    ,t2.warehouse 'Warehouse'\r\n    ,t4.address_type 'Customer Address Type'\r\n    ,t4.address_line1 'Customer Address Line 1'\r\n    ,t4.address_line2 'Customer Address Line 2'\r\n    ,t4.town 'Customer Town'\r\n    ,t4.city 'Customer city'\r\n    ,t4.pincode 'Customer Pincode'\r\n    ,t4.state 'Customer State'\r\n    ,t4.gst_state_number 'Customer State Code'\r\n    ,t4.phone 'Customer Phone'\r\n    ,t4.email_id 'Customer Email'\r\n    FROM `tabDelivery Note` t1\r\n    Inner Join `tabDelivery Note Item` t2 on t2.parent=t1.name\r\n    Inner Join `tabCustomer` t3 on t1.customer=t3.name\r\n    Left Join `tabAddress` t4 on t1.customer_address=t4.name\r\nWHERE t1.docstatus = 1",
        "view_sp_name": "HnsView_delivery_note_item_Det"
        }"""
    default_entry("Hns Alter View and SP", view_sp_dni, {"name":"HnsView_delivery_note_item_Det"}) 

    view_sp_dn_hdr = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Delivery Note",
        "idx": 0,
        "is_standard": 0,
        "mode": "View",
        "name": "HnsView_delivery_note_Hdr",
        "query": "SELECT\r\n    t1.name AS Voucher\r\n    ,t1.naming_series 'Series'\r\n    ,t1.customer 'Customer Code'\r\n    ,t1.customer_name as 'Customer Name'\r\n    ,t1.posting_date Date\r\n    ,t1.status Status\r\n    ,t1.base_grand_total 'Grand Total'\r\n    ,t1.base_net_total 'Net Total'\r\n    ,t1.base_total\r\n    ,t1.company\r\n    ,t1.company_gstin 'Company GstNo'\r\n    ,t1.total_qty\r\n    ,t1.total_taxes_and_charges\r\n    ,t1.rounding_adjustment\r\n    ,t1.rounded_total\r\n    ,t1.billing_address_gstin 'Customer GstNo'\r\n    ,t1.gst_category 'Gst Category'\r\n    ,t1.place_of_supply 'Place of Supply'\r\n    ,t1.po_no 'Customer Po No'\r\n    ,t1.po_date 'Customer Po Date'\r\n    ,t1.tax_category 'Tax Category'\r\n    ,t1.set_warehouse Warehouse\r\n    ,t1.transporter 'Transporter Code'\r\n    ,t1.transporter_name 'Transporter Name'\r\n    ,t1.vehicle_no 'Vehicle No'\r\n    ,t1.distance 'Distance'\r\n    ,t1.mode_of_transport 'Mode of Transport'\r\n    ,t1.gst_vehicle_type 'Gst Vehicle Type'\r\n    ,t1.lr_date 'LR Date'\r\n    ,t1.lr_no 'LR No'\r\n    ,t1.is_return 'Is Return'\r\n    ,t3.address_type 'Customer Address Type'\r\n    ,t3.address_line1 'Customer Address Line 1'\r\n    ,t3.address_line2 'Customer Address Line 2'\r\n    ,t3.town 'Customer Town'\r\n    ,t3.city 'Customer city'\r\n    ,t3.pincode 'Customer Pincode'\r\n    ,t3.state 'Customer State'\r\n    ,t3.gst_state_number 'Customer State Code'\r\n    ,t3.phone 'Customer Phone'\r\n    ,t3.email_id 'Customer Email'\r\n    FROM `tabDelivery Note` t1\r\n    Inner Join `tabCustomer` t2 on t1.customer=t2.name\r\n    Left Join `tabAddress` t3 on t1.customer_address=t3.name\r\nWHERE t1.docstatus = 1",
        "view_sp_name": "HnsView_delivery_note_Hdr"
        }"""
    default_entry("Hns Alter View and SP", view_sp_dn_hdr, {"name":"HnsView_delivery_note_Hdr"})

    view_sp_sii = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Sales Invoice Item",
        "idx": 0,
        "is_standard": 0,
        "mode": "View",
        "name": "HnsView_sales_invoice_item_Det",
        "query": "SELECT\r\n    t1.name AS Voucher\r\n    ,t1.naming_series 'Series'\r\n    ,t1.custom_hns_sub_transaction_mode 'Sub Transaction Mode'\r\n    ,t1.customer 'Customer Code'\r\n    ,t1.customer_name as 'Customer Name'\r\n    ,t1.posting_date Date\r\n    ,t1.due_date 'Due Date'\r\n    ,t1.custom_bill_no 'Bill No'\r\n    ,t1.status Status\r\n    ,t1.base_grand_total 'Grand Total'\r\n    ,t1.base_net_total 'Net Total'\r\n    ,t1.base_total 'Total'\r\n    ,t1.total_advance 'Advance'\r\n    ,t1.company\r\n    ,t1.company_gstin 'Company GstNo'\r\n    ,t1.total_qty 'Total Qty'\r\n    ,t1.total_taxes_and_charges 'Total Tax'\r\n    ,t1.rounding_adjustment 'Round Diff'\r\n    ,t1.rounded_total 'Rounded Total'\r\n    ,t1.outstanding_amount 'Outstanding_amount'\r\n    ,t1.billing_address_gstin 'Customer GstNo'\r\n    ,t1.gst_category 'Gst Category'\r\n    ,t1.place_of_supply 'Place of Supply'\r\n    ,t1.po_no 'Customer Po No'\r\n    ,t1.po_date 'Customer Po Date'\r\n    ,t1.tax_category 'Tax Category'\r\n    ,t1.transporter 'Transporter Code'\r\n    ,t1.transporter_name 'Transporter Name'\r\n    ,t1.vehicle_no 'Vehicle No'\r\n    ,t1.distance 'Distance'\r\n    ,t1.mode_of_transport 'Mode of Transport'\r\n    ,t1.gst_vehicle_type 'Gst Vehicle Type'\r\n    ,t1.lr_date 'LR Date'\r\n    ,t1.lr_no 'LR No'\r\n    ,t1.is_return 'Is Return'\r\n    ,t1.return_against 'Return Against'\r\n    ,t1.update_stock 'Update Stock'\r\n    ,t1.debit_to 'Debit To'\r\n    ,t1.is_opening 'Is Opening'\r\n    ,t1.sales_partner 'Sales Partner'\r\n    ,t2.item_code 'Item Code'\r\n    ,t2.item_name 'Item_name'\r\n    ,t2.description 'Description'\r\n    ,t2.gst_hsn_code 'Hsn Code'\r\n    ,t2.qty 'Qty'\r\n    ,t2.uom 'UOM'\r\n    ,t2.price_list_rate 'Price List Rate'\r\n    ,t2.discount_percentage 'Dis %'\r\n    ,t2.discount_amount 'Dis Amt'\r\n    ,t2.rate Rate\r\n    ,t2.amount Amount\r\n    ,t2.item_tax_template 'Item Tax Template'\r\n    ,t2.gst_treatment 'Gst Treatment'\r\n    ,t2.taxable_value 'Taxable'\r\n    ,t2.igst_rate 'Igst Rate'\r\n    ,t2.igst_amount 'Igst Amt'\r\n    ,t2.sgst_rate 'Sgst Rate'\r\n    ,t2.sgst_amount 'Sgst Amt'\r\n    ,t2.cgst_rate 'Cgst Rate'\r\n    ,t2.cgst_amount 'Cgst Amt'\r\n    ,t2.cess_rate 'Cess Rate'\r\n    ,t2.cess_amount 'Cess Amt'\r\n    ,t2.income_account 'Income Account'\r\n    ,t2.weight_per_unit 'Weight Per Unit'\r\n    ,t2.total_weight 'total_weight'\r\n    ,t2.warehouse 'Item Warehouse'\r\n    ,t2.incoming_rate 'Incoming Rate'\r\n    ,t2.sales_order 'Sales Order'\r\n    ,t2.delivery_note 'Delivery Note'\r\n    ,t2.cost_center 'Cost Center'\r\n    ,t2.project 'Project'\r\n    ,t2.warehouse 'Warehouse'\r\n    ,t4.address_type 'Customer Address Type'\r\n    ,t4.address_line1 'Customer Address Line 1'\r\n    ,t4.address_line2 'Customer Address Line 2'\r\n    ,t4.town 'Customer Town'\r\n    ,t4.city 'Customer city'\r\n    ,t4.pincode 'Customer Pincode'\r\n    ,t4.state 'Customer State'\r\n    ,t4.gst_state_number 'Customer State Code'\r\n    ,t4.phone 'Customer Phone'\r\n    ,t4.email_id 'Customer Email'\r\n    FROM `tabSales Invoice` t1\r\n    Inner Join `tabSales Invoice Item` t2 on t2.parent=t1.name\r\n    Inner Join `tabCustomer` t3 on t1.customer=t3.name\r\n    Left Join `tabAddress` t4 on t1.customer_address=t4.name\r\nWHERE t1.docstatus = 1\r\n",
        "view_sp_name": "HnsView_sales_invoice_item_Det"
        }"""
    default_entry("Hns Alter View and SP", view_sp_sii, {"name":"HnsView_sales_invoice_item_Det"})

    view_sp_si_hdr = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Sales Invoice",
        "idx": 0,
        "is_standard": 0,
        "mode": "View",
        "name": "HnsView_sales_invoice_Hdr",
        "query": "SELECT\r\n    t1.name AS Voucher\r\n    ,t1.naming_series 'Series'\r\n    ,t1.custom_hns_sub_transaction_mode 'Sub Transaction Mode'\r\n    ,t1.customer 'Customer Code'\r\n    ,t1.customer_name as 'Customer Name'\r\n    ,t1.posting_date Date\r\n    ,t1.due_date 'Due Date'\r\n    ,t1.custom_bill_no 'Bill No'\r\n    ,t1.status Status\r\n    ,t1.base_grand_total 'Grand Total'\r\n    ,t1.base_net_total 'Net Total'\r\n    ,t1.base_total 'Total'\r\n    ,t1.total_advance 'Advance'\r\n    ,t1.company\r\n    ,t1.company_gstin 'Company GstNo'\r\n    ,t1.total_qty 'Qty'\r\n    ,t1.total_taxes_and_charges 'Total Tax'\r\n    ,t1.rounding_adjustment 'Round Diff'\r\n    ,t1.rounded_total 'Rounded Total'\r\n    ,t1.outstanding_amount 'Outstanding_amount'\r\n    ,t1.billing_address_gstin 'Customer GstNo'\r\n    ,t1.gst_category 'Gst Category'\r\n    ,t1.place_of_supply 'Place of Supply'\r\n    ,t1.po_no 'Customer Po No'\r\n    ,t1.po_date 'Customer Po Date'\r\n    ,t1.tax_category 'Tax Category'\r\n    ,t1.set_warehouse Warehouse\r\n    ,t1.transporter 'Transporter Code'\r\n    ,t1.transporter_name 'Transporter Name'\r\n    ,t1.vehicle_no 'Vehicle No'\r\n    ,t1.distance 'Distance'\r\n    ,t1.mode_of_transport 'Mode of Transport'\r\n    ,t1.gst_vehicle_type 'Gst Vehicle Type'\r\n    ,t1.lr_date 'LR Date'\r\n    ,t1.lr_no 'LR No'\r\n    ,t1.is_return 'Is Return'\r\n    ,t1.return_against 'Return Against'\r\n    ,t1.cost_center 'Cost Center'\r\n    ,t1.project 'Project'\r\n    ,t1.update_stock 'Update Stock'\r\n    ,t1.debit_to 'Debit To'\r\n    ,t1.is_opening 'Is Opening'\r\n    ,t1.sales_partner 'Sales Partner'\r\n    ,t3.address_type 'Customer Address Type'\r\n    ,t3.address_line1 'Customer Address Line 1'\r\n    ,t3.address_line2 'Customer Address Line 2'\r\n    ,t3.town 'Customer Town'\r\n    ,t3.city 'Customer city'\r\n    ,t3.pincode 'Customer Pincode'\r\n    ,t3.state 'Customer State'\r\n    ,t3.gst_state_number 'Customer State Code'\r\n    ,t3.phone 'Customer Phone'\r\n    ,t3.email_id 'Customer Email'\r\n    FROM `tabSales Invoice` t1\r\n    Inner Join `tabCustomer` t2 on t1.customer=t2.name\r\n    Left Join `tabAddress` t3 on t1.customer_address=t3.name\r\nWHERE t1.docstatus = 1",
        "view_sp_name": "HnsView_sales_invoice_Hdr"
        }"""
    default_entry("Hns Alter View and SP", view_sp_si_hdr, {"name":"HnsView_sales_invoice_Hdr"})

    view_sp_soi = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Sales Order Item",
        "idx": 0,
        "is_standard": 0,
        "mode": "View",
        "name": "HnsView_sales_order_item_Det",
        "query": "SELECT\r\n    t1.name AS Voucher\r\n    ,t1.naming_series 'Series'\r\n    ,t1.customer 'Customer Code'\r\n    ,t1.customer_name as 'Customer Name'\r\n    ,t1.transaction_date Date\r\n    ,t1.status Status\r\n    ,t1.base_grand_total 'Grand Total'\r\n    ,t1.base_net_total 'Net Total'\r\n    ,t1.base_total 'Total'\r\n    ,t1.advance_paid 'Advance'\r\n    ,t1.company\r\n    ,t1.company_gstin 'Company GstNo'\r\n    ,t1.total_qty 'Total Qty'\r\n    ,t1.total_taxes_and_charges 'Total Tax'\r\n    ,t1.rounding_adjustment 'Round Diff'\r\n    ,t1.rounded_total 'Rounded Total'\r\n    ,t1.billing_address_gstin 'Customer GstNo'\r\n    ,t1.gst_category 'Gst Category'\r\n    ,t1.place_of_supply 'Place of Supply'\r\n    ,t1.po_no 'Customer Po No'\r\n    ,t1.po_date 'Customer Po Date'\r\n    ,t1.tax_category 'Tax Category'\r\n    ,t1.sales_partner 'Sales Partner'\r\n    ,t2.item_code 'Item Code'\r\n    ,t2.item_name 'Item_name'\r\n    ,t2.description 'Description'\r\n    ,t2.delivery_date 'Due Date'\r\n    ,t2.gst_hsn_code 'Hsn Code'\r\n    ,t2.qty 'Qty'\r\n    ,t2.uom 'UOM'\r\n    ,t2.price_list_rate 'Price List Rate'\r\n    ,t2.discount_percentage 'Dis %'\r\n    ,t2.discount_amount 'Dis Amt'\r\n    ,t2.rate Rate\r\n    ,t2.amount Amount\r\n    ,t2.item_tax_template 'Item Tax Template'\r\n    ,t2.gst_treatment 'Gst Treatment'\r\n    ,t2.taxable_value 'Taxable'\r\n    ,t2.igst_rate 'Igst Rate'\r\n    ,t2.igst_amount 'Igst Amt'\r\n    ,t2.sgst_rate 'Sgst Rate'\r\n    ,t2.sgst_amount 'Sgst Amt'\r\n    ,t2.cgst_rate 'Cgst Rate'\r\n    ,t2.cgst_amount 'Cgst Amt'\r\n    ,t2.cess_rate 'Cess Rate'\r\n    ,t2.cess_amount 'Cess Amt'\r\n    ,t2.weight_per_unit 'Weight Per Unit'\r\n    ,t2.total_weight 'total_weight'\r\n    ,t2.warehouse 'Item Warehouse'\r\n    ,t2.cost_center 'Cost Center'\r\n    ,t2.project 'Project'\r\n    ,t2.warehouse 'Warehouse'\r\n    ,t4.address_type 'Customer Address Type'\r\n    ,t4.address_line1 'Customer Address Line 1'\r\n    ,t4.address_line2 'Customer Address Line 2'\r\n    ,t4.town 'Customer Town'\r\n    ,t4.city 'Customer city'\r\n    ,t4.pincode 'Customer Pincode'\r\n    ,t4.state 'Customer State'\r\n    ,t4.gst_state_number 'Customer State Code'\r\n    ,t4.phone 'Customer Phone'\r\n    ,t4.email_id 'Customer Email'\r\n    FROM `tabSales Order` t1\r\n    Inner Join `tabSales Order Item` t2 on t2.parent=t1.name\r\n    Inner Join `tabCustomer` t3 on t1.customer=t3.name\r\n    Left Join `tabAddress` t4 on t1.customer_address=t4.name\r\nWHERE t1.docstatus = 1",
        "view_sp_name": "HnsView_sales_order_item_Det"
        }"""
    default_entry("Hns Alter View and SP", view_sp_soi, {"name":"HnsView_sales_order_item_Det"})

    view_sp_so_hdr = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Sales Order",
        "idx": 0,
        "is_standard": 0,
        "mode": "View",
        "name": "HnsView_sales_order_Hdr",
        "query": "SELECT\r\n    t1.name AS Voucher\r\n    ,t1.naming_series 'Series'\r\n    ,t1.customer 'Customer Code'\r\n    ,t1.customer_name as 'Customer Name'\r\n    ,t1.transaction_date Date\r\n    ,t1.delivery_date 'Delivery Date'\r\n    ,t1.status Status\r\n    ,t1.base_grand_total 'Grand Total'\r\n    ,t1.base_net_total 'Net Total'\r\n    ,t1.base_total\r\n    ,t1.order_type 'Order Type'\r\n    ,t1.company\r\n    ,t1.company_gstin 'Company GstNo'\r\n    ,t1.total_qty\r\n    ,t1.total_taxes_and_charges\r\n    ,t1.rounding_adjustment\r\n    ,t1.rounded_total\r\n    ,t1.billing_address_gstin 'Customer GstNo'\r\n    ,t1.gst_category 'Gst Category'\r\n    ,t1.place_of_supply 'Place of Supply'\r\n    ,t1.po_no 'Customer Po No'\r\n    ,t1.po_date 'Customer Po Date'\r\n    ,t1.tax_category 'Tax Category'\r\n    ,t1.advance_paid 'Advance Paid'\r\n    ,t1.payment_terms_template 'Terms Template'\r\n    ,t1.set_warehouse Warehouse\r\n    ,t3.address_type 'Customer Address Type'\r\n    ,t3.address_line1 'Customer Address Line 1'\r\n    ,t3.address_line2 'Customer Address Line 2'\r\n    ,t3.town 'Customer Town'\r\n    ,t3.city 'Customer city'\r\n    ,t3.pincode 'Customer Pincode'\r\n    ,t3.state 'Customer State'\r\n    ,t3.gst_state_number 'Customer State Code'\r\n    ,t3.phone 'Customer Phone'\r\n    ,t3.email_id 'Customer Email'\r\n    FROM `tabSales Order` t1\r\n    Inner Join `tabCustomer` t2 on t1.customer=t2.name\r\n    Left Join `tabAddress` t3 on t1.customer_address=t3.name\r\nWHERE t1.docstatus = 1\r\n",
        "view_sp_name": "HnsView_sales_order_Hdr"
        }"""
    default_entry("Hns Alter View and SP", view_sp_so_hdr, {"name":"HnsView_sales_order_Hdr"})

    view_sp_j_en_acc = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Journal Entry Account",
        "idx": 0,
        "is_standard": 0,
        "mode": "View",
        "name": "HnsView_journal_entry_account_Det",
        "query": "SELECT si.name AS invoice_id, si.posting_date, si.grand_total, si.outstanding_amount, c.customer_name, c.customer_group\r\n      FROM `tabSales Invoice` si\r\n      JOIN `tabCustomer` c ON si.customer = c.name\r\n      WHERE si.docstatus = 1",
        "view_sp_name": "HnsView_journal_entry_account_Det"
        }"""
    default_entry("Hns Alter View and SP", view_sp_j_en_acc, {"name":"HnsView_journal_entry_account_Det"})

    view_sp_j_en_hdr = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Journal Entry",
        "idx": 0,
        "is_standard": 0,
        "mode": "View",
        "name": "HnsView_journal_entry_Hdr",
        "query": "SELECT si.name AS invoice_id, si.posting_date, si.grand_total, si.outstanding_amount, c.customer_name, c.customer_group\r\n      FROM `tabSales Invoice` si\r\n      JOIN `tabCustomer` c ON si.customer = c.name\r\n      WHERE si.docstatus = 1",
        "view_sp_name": "HnsView_journal_entry_Hdr"
        }"""
    default_entry("Hns Alter View and SP", view_sp_j_en_hdr, {"name":"HnsView_journal_entry_Hdr"})

    view_sp_mri = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Material Request Item",
        "idx": 0,
        "is_standard": 0,
        "mode": "View",
        "name": "HnsView_material_request_item_Det",
        "query": "SELECT si.name AS invoice_id, si.posting_date, si.grand_total, si.outstanding_amount, c.customer_name, c.customer_group\r\n      FROM `tabSales Invoice` si\r\n      JOIN `tabCustomer` c ON si.customer = c.name\r\n      WHERE si.docstatus = 1    ",
        "view_sp_name": "HnsView_material_request_item_Det"
        }"""
    default_entry("Hns Alter View and SP", view_sp_mri, {"name":"HnsView_material_request_item_Det"})

    view_sp_mr_hdr = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Material Request",
        "idx": 0,
        "is_standard": 0,
        "mode": "View",
        "name": "HnsView_material_request_Hdr",
        "query": "SELECT si.name AS invoice_id, si.posting_date, si.grand_total, si.outstanding_amount, c.customer_name, c.customer_group\r\n      FROM `tabSales Invoice` si\r\n      JOIN `tabCustomer` c ON si.customer = c.name\r\n      WHERE si.docstatus = 1    ",
        "view_sp_name": "HnsView_material_request_Hdr"
        }"""
    default_entry("Hns Alter View and SP", view_sp_mr_hdr, {"name":"HnsView_material_request_Hdr"})

    view_sp_p_en_hdr = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Payment Entry",
        "idx": 0,
        "is_standard": 0,
        "mode": "View",
        "name": "HnsView_payment_entry_Hdr",
        "query": "SELECT si.name AS invoice_id, si.posting_date, si.grand_total, si.outstanding_amount, c.customer_name, c.customer_group\r\n      FROM `tabSales Invoice` si\r\n      JOIN `tabCustomer` c ON si.customer = c.name\r\n      WHERE si.docstatus = 1                ",
        "view_sp_name": "HnsView_payment_entry_Hdr"
        }"""
    default_entry("Hns Alter View and SP", view_sp_p_en_hdr, {"name":"HnsView_payment_entry_Hdr"})

    view_sp_po_ref = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Payment Order Reference",
        "idx": 0,
        "is_standard": 0,
        "mode": "View",
        "name": "HnsView_payment_order_reference_Det",
        "query": "SELECT si.name AS invoice_id, si.posting_date, si.grand_total, si.outstanding_amount, c.customer_name, c.customer_group\r\n      FROM `tabSales Invoice` si\r\n      JOIN `tabCustomer` c ON si.customer = c.name\r\n      WHERE si.docstatus = 1                ",
        "view_sp_name": "HnsView_payment_order_reference_Det"
        }"""
    default_entry("Hns Alter View and SP", view_sp_po_ref, {"name":"HnsView_payment_order_reference_Det"})

    view_sp_bo_lay = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Blanket Order",
        "idx": 0,
        "is_standard": 0,
        "mode": "View",
        "name": "HnsView_blanket_order_Lay",
        "query": "SELECT si.name AS invoice_id, si.posting_date, si.grand_total, si.outstanding_amount, c.customer_name, c.customer_group\r\n      FROM `tabSales Invoice` si\r\n      JOIN `tabCustomer` c ON si.customer = c.name\r\n      WHERE si.docstatus = 1    ",
        "view_sp_name": "HnsView_blanket_order_Lay"
        }"""
    default_entry("Hns Alter View and SP", view_sp_bo_lay, {"name":"HnsView_blanket_order_Lay"})

    view_sp_mr_lay = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Material Request",
        "idx": 0,
        "is_standard": 0,
        "mode": "View",
        "name": "HnsView_material_request_Lay",
        "query": "SELECT si.name AS invoice_id, si.posting_date, si.grand_total, si.outstanding_amount, c.customer_name, c.customer_group\r\n      FROM `tabSales Invoice` si\r\n      JOIN `tabCustomer` c ON si.customer = c.name\r\n      WHERE si.docstatus = 1    ",
        "view_sp_name": "HnsView_material_request_Lay"
        }"""
    default_entry("Hns Alter View and SP", view_sp_mr_lay, {"name":"HnsView_material_request_Lay"})

    view_sp_stk_entry_lay = r"""{
        "docstatus": 0,
        "doctype": "Hns Alter View and SP",
        "doctypes": "Stock Entry",
        "idx": 0,
        "is_standard": 0,
        "mode": "View",
        "name": "HnsView_stock_entry_Lay",
        "query": "SELECT si.name AS invoice_id, si.posting_date, si.grand_total, si.outstanding_amount, c.customer_name, c.customer_group\r\n      FROM `tabSales Invoice` si\r\n      JOIN `tabCustomer` c ON si.customer = c.name\r\n      WHERE si.docstatus = 1",
        "view_sp_name": "HnsView_stock_entry_Lay"
        }"""
    default_entry("Hns Alter View and SP", view_sp_stk_entry_lay, {"name":"HnsView_stock_entry_Lay"})
    