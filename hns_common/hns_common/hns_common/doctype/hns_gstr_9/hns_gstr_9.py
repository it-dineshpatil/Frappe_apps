# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from openpyxl import load_workbook
from frappe.utils.file_manager import save_file
from io import BytesIO
class HnsGSTR9(Document):
    pass
@frappe.whitelist()
def generate_government_excel(company, fiscal_year, docname):

    fy = frappe.get_doc("Fiscal Year", fiscal_year)

    b2c_taxable_value = get_b2c_taxable_value(
        company,
        fy.year_start_date,
        fy.year_end_date
    )

    file_doc = frappe.get_last_doc(
        "File",
        filters={
            "file_name": ["like", "%GSTR-9 Offline Tool%"],
            "is_private": 1
        }
    )

    if not file_doc:
        frappe.throw("Upload Government GSTR-9 Excel first")

    file_path = frappe.get_site_path(file_doc.file_url.lstrip("/"))

    wb = load_workbook(file_path, keep_vba=True)
    sheet = wb["4 Outward"]

    # Write ONLY top-left merged cell
    sheet["F7"].value = round(b2c_taxable_value, 2)

    output = BytesIO()
    wb.save(output)
    output.seek(0)

    new_file = save_file(
        f"GSTR9_Government_{company}.xlsm",
        output.read(),
        "Hns GSTR 9",
        docname,
        is_private=1
    )

    return {
        "file_url": new_file.file_url,
        "b2c_taxable_value": b2c_taxable_value
    }

def get_b2c_taxable_value(company, start_date, end_date):
    result = frappe.db.sql("""
        SELECT
            SUM(sii.taxable_value),
            SUM(sii.cgst_amount),
            SUM(sii.sgst_amount),
            SUM(sii.cess_amount)
        FROM
            `tabSales Invoice` si
        INNER JOIN
            `tabSales Invoice Item` sii ON sii.parent = si.name
        WHERE
            si.company = %s
            AND si.posting_date BETWEEN %s AND %s
            AND si.docstatus = 1
            AND si.gst_category = 'Unregistered'
    """, (company, start_date, end_date))

    value = result[0][0] or 0.0

    frappe.logger().info(f"Computed B2C Value: {value}")

    return float(value)


@frappe.whitelist()
def get_data_4():
    query = f"""
        SELECT 
            'B2C' AS type,
            COALESCE(ROUND(SUM(sii.taxable_value),2), 0) AS taxable,
            COALESCE(ROUND(SUM(sii.cgst_amount),2), 0) AS central,
            COALESCE(ROUND(SUM(sii.sgst_amount),2), 0) AS state,
            COALESCE(ROUND(SUM(sii.igst_amount),2), 0) AS integrated,
            COALESCE(ROUND(SUM(sii.cess_amount),2), 0) AS cess
        FROM `tabSales Invoice` si
        INNER JOIN `tabSales Invoice Item` sii ON sii.parent = si.name
        WHERE
            si.docstatus = 1
            AND si.gst_category = 'Unregistered'
            AND si.company='{frappe.defaults.get_user_default("company")}' 
            AND si.posting_date BETWEEN '2025-11-01' AND '2025-11-30'

        UNION ALL

        SELECT 
            'B2B' AS type,
            COALESCE(ROUND(SUM(sii.taxable_value),2), 0),
            COALESCE(ROUND(SUM(sii.cgst_amount),2), 0),
            COALESCE(ROUND(SUM(sii.sgst_amount),2), 0),
            COALESCE(ROUND(SUM(sii.igst_amount),2), 0),
            COALESCE(ROUND(SUM(sii.cess_amount),2), 0)
        FROM `tabSales Invoice` si
        LEFT JOIN `tabCustomer` c ON si.customer = c.name
        INNER JOIN `tabSales Invoice Item` sii ON si.name = sii.parent
        WHERE 
            si.docstatus = 1
            AND si.is_return = 0
            AND si.company='{frappe.defaults.get_user_default("company")}' 
            AND si.custom_hns_sub_transaction_mode = 'Invoice'
            AND si.posting_date BETWEEN '2025-11-01' AND '2025-11-30'
            AND (c.gstin IS NOT NULL AND c.gstin != '')

        UNION ALL

        SELECT 
            'DEEMED' AS type,
            COALESCE(ROUND(SUM(sii.taxable_value),2), 0),
            COALESCE(ROUND(SUM(sii.cgst_amount),2), 0),
            COALESCE(ROUND(SUM(sii.sgst_amount),2), 0),
            COALESCE(ROUND(SUM(sii.igst_amount),2), 0),
            COALESCE(ROUND(SUM(sii.cess_amount),2), 0)
        FROM `tabSales Invoice` si
        INNER JOIN `tabSales Invoice Item` sii ON si.name = sii.parent
        WHERE 
            si.docstatus = 1
            AND si.is_return = 0
            AND si.company='{frappe.defaults.get_user_default("company")}' 
            AND si.custom_hns_sub_transaction_mode = 'Invoice'
            AND si.posting_date BETWEEN '2025-11-01' AND '2025-11-30'
            AND si.gst_category = 'Deemed Export'

        UNION ALL

        SELECT 
            'SEZ' AS type,
            COALESCE(ROUND(SUM(sii.taxable_value),2), 0) AS taxable,
            0 AS central,
            0 AS state,
            COALESCE(ROUND(SUM(sii.igst_amount),2), 0) AS integrated,
            COALESCE(ROUND(SUM(sii.cess_amount),2), 0) AS cess
        FROM `tabSales Invoice` si
        INNER JOIN `tabSales Invoice Item` sii ON si.name = sii.parent
        WHERE 
            si.docstatus = 1
            AND si.is_return = 0
            AND si.company='{frappe.defaults.get_user_default("company")}' 
            AND si.gst_category = 'SEZ'
            AND COALESCE(sii.igst_amount, 0) > 0
            AND si.posting_date BETWEEN '2025-11-01' AND '2025-11-30'
            
        UNION ALL

        SELECT 
            'OVERSEAS_SEZ' AS type,
            COALESCE(ROUND(SUM(sii.taxable_value),2), 0) AS taxable,
            0 AS central,
            0 AS state,
            COALESCE(ROUND(SUM(sii.igst_amount),2), 0) AS integrated,
            COALESCE(ROUND(SUM(sii.cess_amount),2), 0) AS cess
        FROM `tabSales Invoice` si
        INNER JOIN `tabSales Invoice Item` sii ON si.name = sii.parent
        WHERE 
            si.docstatus = 1
            AND si.is_return = 0
            AND si.company='{frappe.defaults.get_user_default("company")}' 
            AND si.gst_category IN ('Overseas', 'SEZ')
            AND COALESCE(sii.igst_amount, 0) > 0
    """
    # print("line 173",query)
    rows = frappe.db.sql(query, as_dict=True)
    # print("line 173",rows)
    credit_debit_query = f"""
        SELECT
            'CREDIT' AS type,
            ROUND(COALESCE(SUM(sii.taxable_value), 0), 2) AS taxable,
            ROUND(COALESCE(SUM(sii.cgst_amount), 0), 2) AS central,
            ROUND(COALESCE(SUM(sii.sgst_amount), 0), 2) AS state,
            ROUND(COALESCE(SUM(sii.igst_amount), 0), 2) AS integrated,
            ROUND(COALESCE(SUM(sii.cess_amount), 0), 2) AS cess,
            count(si.name)
        FROM `tabSales Invoice` si
        INNER JOIN `tabSales Invoice Item` sii ON sii.parent = si.name
        WHERE
            si.docstatus = 1
            AND si.gst_category = 'Registered Regular'
            AND si.is_opening<>'Yes' 
            AND IFNULL(si.billing_address_gstin,'')<>si.`company_gstin` 
            AND si.company='{frappe.defaults.get_user_default("company")}' 
            AND si.is_return = 1
            AND si.custom_hns_sub_transaction_mode IN ('Credit Note', 'Return')
            AND si.posting_date BETWEEN '2025-11-01' AND '2025-11-30'

        UNION ALL

        SELECT
            'DEBIT' AS type,
            ROUND(COALESCE(SUM(sii.taxable_value), 0), 2) AS taxable,
            ROUND(COALESCE(SUM(sii.cgst_amount), 0), 2) AS central,
            ROUND(COALESCE(SUM(sii.sgst_amount), 0), 2) AS state,
            ROUND(COALESCE(SUM(sii.igst_amount), 0), 2) AS integrated,
            ROUND(COALESCE(SUM(sii.cess_amount), 0), 2) AS cess,
            count(si.name)
        FROM `tabSales Invoice` si
        INNER JOIN `tabSales Invoice Item` sii ON sii.parent = si.name
        WHERE
            si.docstatus = 1
            AND si.gst_category = 'Registered Regular'
            AND si.is_opening<>'Yes' 
            AND IFNULL(si.billing_address_gstin,'')<>si.`company_gstin` 
            AND si.company='{frappe.defaults.get_user_default("company")}'
            AND si.is_debit_note = 1
            AND si.custom_hns_sub_transaction_mode IN ('Debit Note')
            AND si.posting_date BETWEEN '2025-11-01' AND '2025-11-30'
    """
    # print("line 208",credit_debit_query)
    credit_debit_rows = frappe.db.sql(credit_debit_query, as_dict=True)
    # print("line 210",credit_debit_rows)
    rcm_query = f"""
        SELECT
            'G' AS type,
            ROUND(COALESCE(SUM(pii.taxable_value), 0), 2) AS taxable,
            ROUND(COALESCE(SUM(pii.cgst_amount), 0), 2) AS central,
            ROUND(COALESCE(SUM(pii.sgst_amount), 0), 2) AS state,
            ROUND(COALESCE(SUM(pii.igst_amount), 0), 2) AS integrated,
            ROUND(COALESCE(SUM(pii.cess_amount), 0), 2) AS cess
        FROM `tabPurchase Invoice` pi
        LEFT JOIN `tabPurchase Invoice Item` pii ON pii.parent = pi.name
        WHERE
            pi.docstatus = 1
            AND pi.is_reverse_charge = 1
            AND pi.posting_date BETWEEN '2025-11-01' AND '2025-11-30'
            AND pi.company='{frappe.defaults.get_user_default("company")}'
    """
    # print("line 226",rcm_query)
    rcm_rows = frappe.db.sql(rcm_query, as_dict=True)
    # print("line 228",rcm_rows)
    result = {
        "B2C": {"taxable": 0, "central": 0, "state": 0, "integrated": 0, "cess": 0},
        "B2B": {"taxable": 0, "central": 0, "state": 0, "integrated": 0, "cess": 0},
        "DEEMED": {"taxable": 0, "central": 0, "state": 0, "integrated": 0, "cess": 0},
        "SEZ": {"taxable": 0, "central": 0, "state": 0, "integrated": 0, "cess": 0},
        "OVERSEAS_SEZ": {"taxable": 0, "central": 0, "state": 0, "integrated": 0, "cess": 0},
        "CREDIT": {"taxable": 0, "central": 0, "state": 0, "integrated": 0, "cess": 0},
        "DEBIT": {"taxable": 0, "central": 0, "state": 0, "integrated": 0, "cess": 0},
        "G": {"taxable": 0, "central": 0, "state": 0, "integrated": 0, "cess": 0},
    }
    # print("line 239",result)
    for r in rows:
        # print("line 241",r)
        result[r.type] = {
            "taxable": r.taxable,
            "central": r.central,
            "state": r.state,
            "integrated": r.integrated,
            "cess": r.cess
        }
        # print("line 249",result[r.type])
    for r in credit_debit_rows + rcm_rows:
        # print("line 251",r)
        result[r.type] = {
            "taxable": r.taxable,
            "central": r.central,
            "state": r.state,
            "integrated": r.integrated,
            "cess": r.cess
        }
        # print("line 259",result[r.type])
    # print("line 260",result)
    return result

@frappe.whitelist()
def get_data_17():
    query = f"""SELECT 
                t.gst_hsn_code AS hsn,
                hsn.description AS description,
                t.uom AS uqc,
                t.gst_rate AS rateoftax,
                'No' AS suprateoftax,
                'ADD' AS action,
                SUM(t.qty)               AS totalqty,
                SUM(t.taxable_value)     AS taxval,
                SUM(t.cgst_amount)       AS ctax,
                SUM(t.sgst_amount)       AS state,
                SUM(t.igst_amount)       AS itax,
                SUM(t.cess_amount + t.cess_non_advol_amount) AS cess,
                SUM(
                    t.taxable_value +
                    t.cgst_amount +
                    t.sgst_amount +
                    t.igst_amount +
                    t.cess_amount +
                    t.cess_non_advol_amount
                ) AS sval,
                SUM(
                    t.cgst_amount +
                    t.sgst_amount +
                    t.igst_amount +
                    t.cess_amount +
                    t.cess_non_advol_amount
                ) AS gstval

            FROM (

                SELECT
                    sii.gst_hsn_code,
                    sii.uom,
                    sii.qty,
                    sii.taxable_value,
                    sii.cgst_amount,
                    sii.sgst_amount,
                    sii.igst_amount,
                    sii.cess_amount,
                    sii.cess_non_advol_amount,
                    sii.cgst_rate + sii.sgst_rate + sii.igst_rate AS gst_rate,

                    CASE
                        WHEN si.is_return = 1
                            AND IFNULL(si.billing_address_gstin,'') <> ''
                            THEN 'Credit/Debit Notes (Registered)'

                        WHEN si.is_return = 1
                            THEN 'Credit/Debit Notes (Unregistered)'

                        WHEN si.gst_category = 'SEZ'
                            AND si.is_export_with_gst = 1
                            THEN 'SEZ With Payment of Tax'

                        WHEN si.gst_category = 'SEZ'
                            THEN 'SEZ Without Payment of Tax'

                        WHEN si.gst_category = 'Deemed Export'
                            THEN 'Deemed Exports'

                        WHEN si.gst_category = 'Export'
                            AND si.is_export_with_gst = 1
                            THEN 'Export With Payment of Tax'

                        WHEN si.gst_category = 'Export'
                            THEN 'Export Without Payment of Tax'

                        WHEN IFNULL(si.billing_address_gstin,'') <> ''
                            AND si.is_reverse_charge = 1
                            THEN 'B2B Reverse Charge'

                        WHEN IFNULL(si.billing_address_gstin,'') <> ''
                            THEN 'B2B Regular'

                        WHEN IFNULL(si.billing_address_gstin,'') = ''
                            AND IFNULL(
                                IF(si.base_rounded_total <> 0,
                                    si.base_rounded_total,
                                    si.base_grand_total),
                                0
                            ) > 250000
                            THEN 'B2C (Large)'

                        ELSE 'B2C (Others)'
                    END AS subcat

                FROM `tabSales Invoice` si
                JOIN `tabSales Invoice Item` sii
                    ON si.name = sii.parent

                WHERE
                    si.docstatus = 1
                    AND si.is_opening <> 'Yes'
                    AND si.company = '{frappe.defaults.get_user_default("company")}'
                    AND si.posting_date BETWEEN '2025-12-01' AND '2025-12-31'

            ) t

            LEFT JOIN `tabGST HSN Code` hsn
                ON hsn.name = t.gst_hsn_code

            GROUP BY
                t.gst_hsn_code,
                hsn.description,
                t.uom,
                t.gst_rate

            ORDER BY
                t.gst_hsn_code,
                t.uom"""
    return frappe.db.sql(query, as_dict=True)

@frappe.whitelist()
def get_data_18():
    query = f"""SELECT 
            `tabPurchase Invoice Item`.`gst_hsn_code` `hsn`,
            `tabPurchase Invoice Item`.`uom` `uqc`,
            `tabGST HSN Code`.`description` `description`,
            sum(`tabPurchase Invoice Item`.`qty`) `totalqty`,
            sum(`tabPurchase Invoice Item`.`taxable_value`) `taxval`,
            'No' AS suprateoftax,
            max(`tabPurchase Invoice Item`.`cgst_rate`+`tabPurchase Invoice Item`.`sgst_rate`+`tabPurchase Invoice Item`.`igst_rate`) `rateoftax`,
            sum(`tabPurchase Invoice Item`.`igst_amount`) `itax`,
            sum(`tabPurchase Invoice Item`.`cgst_amount`) `ctax`,
            sum(`tabPurchase Invoice Item`.`sgst_amount`) `state`,
            sum(`tabPurchase Invoice Item`.`cess_amount`+`tabPurchase Invoice Item`.`cess_non_advol_amount`) `cess`,
            'ADD' AS action,
            sum(`tabPurchase Invoice Item`.`cgst_amount`+`tabPurchase Invoice Item`.`sgst_amount`+`tabPurchase Invoice Item`.`igst_amount`+`tabPurchase Invoice Item`.`cess_amount`+`tabPurchase Invoice Item`.`cess_non_advol_amount`) `gstval`,
            sum(`tabPurchase Invoice Item`.`taxable_value`+`tabPurchase Invoice Item`.`cgst_amount`+`tabPurchase Invoice Item`.`sgst_amount`+`tabPurchase Invoice Item`.`igst_amount`+`tabPurchase Invoice Item`.`cess_amount`+`tabPurchase Invoice Item`.`cess_non_advol_amount`) `sval` 
        FROM `tabPurchase Invoice` 
        JOIN `tabPurchase Invoice Item` ON `tabPurchase Invoice Item`.`parent`=`tabPurchase Invoice`.`name`
        JOIN `tabGST HSN Code` ON `tabGST HSN Code`.name = `tabPurchase Invoice Item`.gst_hsn_code
        WHERE `tabPurchase Invoice`.`is_opening`='No' 
        AND `tabPurchase Invoice`.`company_gstin`<>IFNULL(`tabPurchase Invoice`.`supplier_gstin`,'') 
        AND IFNULL(`tabPurchase Invoice`.`itc_classification`,'')<>'Import Of Goods' 
        AND `tabPurchase Invoice`.`docstatus`=1 
        AND `tabPurchase Invoice`.`posting_date` BETWEEN '2025-12-01' AND '2025-12-31' 
        AND `tabPurchase Invoice`.`company`='{frappe.defaults.get_user_default("company")}'
        GROUP BY
            `tabPurchase Invoice Item`.`gst_hsn_code`,
            `tabPurchase Invoice Item`.`uom`
        ORDER BY
            `tabPurchase Invoice Item`.`gst_hsn_code`,
            `tabPurchase Invoice Item`.`uom`"""
    return frappe.db.sql(query, as_dict=True)

@frappe.whitelist()
def five_outward():
    query = f"""
        SELECT
            'D' AS index_code,
            'Exempted' AS description,
            COALESCE(SUM(sii.base_net_amount), 0) AS taxable_value,
            COALESCE(SUM(sii.cgst_amount), 0) AS central_tax,
            COALESCE(SUM(sii.sgst_amount), 0) AS state_tax,
            COALESCE(SUM(sii.igst_amount), 0) AS integrated_tax,
            COALESCE(SUM(sii.cess_amount), 0) AS cess_amount
        FROM `tabSales Invoice` si
        INNER JOIN `tabSales Invoice Item` sii ON sii.parent = si.name
        WHERE si.docstatus = 1 AND sii.gst_treatment = 'Exempted'
        AND si.posting_date BETWEEN '2025-11-01' AND '2025-11-30'
        AND si.company='{frappe.defaults.get_user_default("company")}'

        UNION ALL

        SELECT
            'E' AS index_code,
            'Nil Rated' AS description,
            COALESCE(SUM(sii.base_net_amount), 0) AS taxable_value,
            COALESCE(SUM(sii.cgst_amount), 0) AS central_tax,
            COALESCE(SUM(sii.sgst_amount), 0) AS state_tax,
            COALESCE(SUM(sii.igst_amount), 0) AS integrated_tax,
            COALESCE(SUM(sii.cess_amount), 0) AS cess_amount
        FROM `tabSales Invoice` si
        INNER JOIN `tabSales Invoice Item` sii ON sii.parent = si.name
        WHERE si.docstatus = 1 AND sii.gst_treatment = 'Nil-Rated'
        AND si.posting_date BETWEEN '2025-11-01' AND '2025-11-30'
        And si.company = '{frappe.defaults.get_user_default("company")}'
    """
    # print("line 358",query)
    result = frappe.db.sql(query, as_dict=True)
    return result

@frappe.whitelist()
def nine_outward():
    query = f"""
        SELECT
            'A' AS `index`,
            'Integrated Tax' AS description,
            ROUND(COALESCE(SUM(gis.igst), 0), 2) AS tax,
            0 AS paid,
            0 AS central,
            0 AS state,
            ROUND(COALESCE(SUM(gis.igst), 0), 2) AS integrated,
            0 AS cess,
            ROUND(COALESCE(SUM(gis.igst), 0), 2) AS taxpaid,
            ROUND(COALESCE(SUM(gis.igst), 0), 2) AS taxandpaid
        FROM `tabGST Inward Supply` gis
        WHERE gis.gstr_1_filled = 1
        AND gis.gstr_1_filing_date BETWEEN '2024-04-01' AND '2025-03-31'
        And gis.company = '{frappe.defaults.get_user_default("company")}'

        UNION ALL

        SELECT
            'B' AS `index`,
            'Central Tax' AS description,
            ROUND(COALESCE(SUM(gis.cgst), 0), 2) AS tax,
            0 AS paid,
            ROUND(COALESCE(SUM(gis.cgst), 0), 2) AS central,
            0 AS state,
            0 AS integrated,
            0 AS cess,
            ROUND(COALESCE(SUM(gis.cgst), 0), 2) AS taxpaid,
            ROUND(COALESCE(SUM(gis.cgst), 0), 2) AS taxandpaid
        FROM `tabGST Inward Supply` gis
        WHERE gis.gstr_1_filled = 1
        AND gis.gstr_1_filing_date BETWEEN '2024-04-01' AND '2025-03-31'
        And gis.company = '{frappe.defaults.get_user_default("company")}'

        UNION ALL

        SELECT
            'C' AS `index`,
            'State / UT Tax' AS description,
            ROUND(COALESCE(SUM(gis.sgst), 0), 2) AS tax,
            0 AS paid,
            0 AS central,
            ROUND(COALESCE(SUM(gis.sgst), 0), 2) AS state,
            0 AS integrated,
            0 AS cess,
            ROUND(COALESCE(SUM(gis.sgst), 0), 2) AS taxpaid,
            ROUND(COALESCE(SUM(gis.sgst), 0), 2) AS taxandpaid
        FROM `tabGST Inward Supply` gis
        WHERE gis.gstr_1_filled = 1
        AND gis.gstr_1_filing_date BETWEEN '2024-04-01' AND '2025-03-31'
        And gis.company = '{frappe.defaults.get_user_default("company")}'

        UNION ALL

        SELECT
            'D' AS `index`,
            'Cess' AS description,
            ROUND(COALESCE(SUM(gis.cess), 0), 2) AS tax,
            0 AS paid,
            0 AS central,
            0 AS state,
            0 AS integrated,
            ROUND(COALESCE(SUM(gis.cess), 0), 2) AS cess,
            ROUND(COALESCE(SUM(gis.cess), 0), 2) AS taxpaid,
            ROUND(COALESCE(SUM(gis.cess), 0), 2) AS taxandpaid
        FROM `tabGST Inward Supply` gis
        WHERE gis.gstr_1_filled = 1
        AND gis.gstr_1_filing_date BETWEEN '2024-04-01' AND '2025-03-31'
        And gis.company = '{frappe.defaults.get_user_default("company")}'
    """
    return frappe.db.sql(query, as_dict=True)
@frappe.whitelist()
def six_itc():
    query_b = f"""
        SELECT
            CASE 
                WHEN i.is_stock_item = 1 THEN 'B'
                WHEN i.is_stock_item IS NULL THEN 'B1'
                WHEN i.is_stock_item = 0 THEN 'B2'
            END AS `index`,
            ROUND(COALESCE(SUM(pii.taxable_value), 0), 2) AS taxable,
            ROUND(COALESCE(SUM(pii.cgst_amount), 0), 2) AS central,
            ROUND(COALESCE(SUM(pii.sgst_amount), 0), 2) AS state,
            ROUND(COALESCE(SUM(pii.igst_amount), 0), 2) AS integrated,
            ROUND(COALESCE(SUM(pii.cess_amount), 0), 2) AS cess
        FROM `tabPurchase Invoice` pi
        INNER JOIN `tabPurchase Invoice Item` pii ON pii.parent = pi.name
        INNER JOIN `tabItem` i ON i.name = pii.item_code
        WHERE
            pi.docstatus = 1
            AND pi.is_reverse_charge = 0
            AND (pi.gst_category IS NULL OR pi.gst_category NOT IN ('Overseas'))
            AND pi.supplier_gstin IS NOT NULL
            AND pi.supplier_gstin != ''
            AND pi.posting_date BETWEEN '2025-11-01' AND '2025-11-30'
            And pi.company = '{frappe.defaults.get_user_default("company")}'
        GROUP BY i.is_stock_item 

    """
    result_b = frappe.db.sql(query_b, as_dict=True)
    query_c = f"""
        SELECT
            CASE 
                WHEN i.is_stock_item = 1 THEN 'C'
                WHEN i.is_stock_item IS NULL THEN 'C1'
                WHEN i.is_stock_item = 0 THEN 'C2'
            END AS `index`,
            ROUND(COALESCE(SUM(pii.taxable_value),0),2) AS taxable,
            ROUND(COALESCE(SUM(pii.cgst_amount),0),2) AS central,
            ROUND(COALESCE(SUM(pii.sgst_amount),0),2) AS state,
            ROUND(COALESCE(SUM(pii.igst_amount),0),2) AS integrated,
            ROUND(COALESCE(SUM(pii.cess_amount),0),2) AS cess
        FROM `tabPurchase Invoice` pi
        LEFT JOIN `tabPurchase Invoice Item` pii ON pii.parent = pi.name
        LEFT JOIN `tabItem` i ON i.name = pii.item_code
        WHERE pi.docstatus = 1
          AND pi.is_reverse_charge = 1
          AND (pi.gst_category='Overseas' OR pi.supplier_gstin IS NULL OR pi.supplier_gstin='')
          And pi.company = '{frappe.defaults.get_user_default("company")}'
        GROUP BY i.is_stock_item
    """
    result_c = frappe.db.sql(query_c, as_dict=True)
    query_d = f"""
        SELECT
            CASE 
                WHEN i.is_stock_item = 1 THEN 'D'
                WHEN i.is_stock_item IS NULL THEN 'D1'
                WHEN i.is_stock_item = 0 THEN 'D2'
            END AS idx,
            ROUND(COALESCE(SUM(pii.taxable_value),0),2) AS taxable,
            ROUND(COALESCE(SUM(pii.cgst_amount),0),2) AS central,
            ROUND(COALESCE(SUM(pii.sgst_amount),0),2) AS state,
            ROUND(COALESCE(SUM(pii.igst_amount),0),2) AS integrated,
            ROUND(COALESCE(SUM(pii.cess_amount),0),2) AS cess
        FROM `tabPurchase Invoice` pi
        LEFT JOIN `tabPurchase Invoice Item` pii ON pii.parent = pi.name
        LEFT JOIN `tabItem` i ON i.name = pii.item_code
        WHERE pi.docstatus = 1
        AND pi.is_reverse_charge = 1
        AND pi.gst_category='Register Regular'
        And pi.company = '{frappe.defaults.get_user_default("company")}'
        GROUP BY i.is_stock_item 
    """
    result_d = frappe.db.sql(query_d, as_dict=True)
    query_e = f"""
        SELECT
            CASE 
                WHEN i.is_stock_item = 1 THEN 'E'
                WHEN i.is_stock_item IS NULL THEN 'E1'
            END AS idx,
            ROUND(COALESCE(SUM(pii.taxable_value),0),2) AS taxable,
            ROUND(COALESCE(SUM(pii.cgst_amount),0),2) AS central,
            ROUND(COALESCE(SUM(pii.sgst_amount),0),2) AS state,
            ROUND(COALESCE(SUM(pii.igst_amount),0),2) AS integrated,
            ROUND(COALESCE(SUM(pii.cess_amount),0),2) AS cess
        FROM `tabPurchase Invoice` pi
        LEFT JOIN `tabPurchase Invoice Item` pii ON pii.parent = pi.name
        LEFT JOIN `tabItem` i ON i.name = pii.item_code
        WHERE pi.docstatus = 1
        AND pi.is_reverse_charge = 0
        AND i.is_stock_item = 1
        AND pi.gst_category = 'Overseas'
        And pi.company = '{frappe.defaults.get_user_default("company")}'
        GROUP BY i.is_stock_item
    """
    result_e = frappe.db.sql(query_e, as_dict=True)
    query_f = f"""
        SELECT
            'F' AS idx,
            ROUND(COALESCE(SUM(pii.taxable_value), 0), 2) AS taxable,
            ROUND(COALESCE(SUM(pii.cgst_amount), 0), 2) AS central,
            ROUND(COALESCE(SUM(pii.sgst_amount), 0), 2) AS state,
            ROUND(COALESCE(SUM(pii.igst_amount), 0), 2) AS integrated,
            ROUND(COALESCE(SUM(pii.cess_amount), 0), 2) AS cess
        FROM `tabPurchase Invoice` pi
        LEFT JOIN `tabPurchase Invoice Item` pii ON pii.parent = pi.name
        LEFT JOIN `tabItem` i ON i.name = pii.item_code
        WHERE
            pi.docstatus = 1
            AND pi.is_reverse_charge = 0
            AND pi.gst_category = 'Overseas'
            And pi.company = '{frappe.defaults.get_user_default("company")}'
            AND i.is_stock_item = 0
    """
    result_f = frappe.db.sql(query_f, as_dict=True)
    return {"B_group": result_b, "C_group": result_c,"D_group":result_d,"E_group":result_e,"F_group":result_f}


