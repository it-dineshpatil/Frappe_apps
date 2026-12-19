import frappe

@frappe.whitelist()
def create_bins(warehouse, suffix, count):
    suffix = suffix
    count = int(count)
    
    result = frappe.db.sql(
        f"""
        SELECT MAX(CAST(SUBSTRING(bin_code, LENGTH(%s) + 1) AS UNSIGNED))
        FROM `tabHns Bin Location Master`
        WHERE bin_code LIKE %s
        """,
        (suffix, f"{suffix}%"),
    )
    max_no = result[0][0] or 0 
    created = 0
    first_bin_code = None

    for i in range(1, count + 1):
        next_no = max_no + i
        bin_code = f"{suffix}{str(next_no).zfill(3)}"


        doc = frappe.get_doc({
            "doctype": "Hns Bin Location Master",
            "bin_code": bin_code,
            "bin_name": bin_code,
            "bin_suffix": suffix,
            "warehouse": warehouse,
        })

        doc.insert(ignore_permissions=True)
        created += 1
        if not first_bin_code:
            first_bin_code = bin_code
    warehouse_doc = frappe.get_doc("Warehouse", warehouse)
    if not warehouse_doc.custom_default_bin and first_bin_code:
        warehouse_doc.custom_default_bin = first_bin_code
        warehouse_doc.save(ignore_permissions=True)
    return created
