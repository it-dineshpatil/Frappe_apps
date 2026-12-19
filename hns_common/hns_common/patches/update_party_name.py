import frappe

def execute(): 

    query = """
        UPDATE `tabHns Payment Reconciliation Print` AS t1
        LEFT JOIN `tabCustomer` AS cust ON t1.party_type = 'Customer' AND t1.party = cust.name
        LEFT JOIN `tabSupplier` AS supp ON t1.party_type = 'Supplier' AND t1.party = supp.name
        SET t1.party_name = CASE 
            WHEN t1.party_type = 'Customer' THEN cust.customer_name
            WHEN t1.party_type = 'Supplier' THEN supp.supplier_name
        END
        WHERE (t1.party_name IS NULL OR t1.party_name = '')
          AND (cust.customer_name IS NOT NULL OR supp.supplier_name IS NOT NULL)
    """   
    frappe.db.sql(query)