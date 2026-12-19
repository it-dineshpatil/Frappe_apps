import frappe

def execute():

    frappe.db.sql("""ALTER TABLE `tabSales Invoice`
        MODIFY COLUMN custom_hns_company_abbr VARCHAR(10),
        MODIFY COLUMN custom_hns_fiscal VARCHAR(5),
        MODIFY COLUMN custom_hns_sub_transaction_mode VARCHAR(15),	
        MODIFY COLUMN custom_tds_calculation_mode VARCHAR(10),
        MODIFY COLUMN custom_tds_base VARCHAR(30),
        MODIFY COLUMN custom_tds_jv_name VARCHAR(30),
        MODIFY COLUMN custom_tds_section VARCHAR(20),	
        MODIFY COLUMN custom_country_of_origin_of_goods VARCHAR(20),
        MODIFY COLUMN custom_country_of_final_destination VARCHAR(50)
        """)
    frappe.db.commit()
    
    frappe.db.sql("""UPDATE `tabCustom Field` SET length = 10 WHERE dt = 'Sales Invoice' AND fieldname = 'custom_hns_company_abbr'""")
    frappe.db.sql("""UPDATE `tabCustom Field` SET length = 5 WHERE dt = 'Sales Invoice' AND fieldname = 'custom_hns_fiscal'""")
    frappe.db.sql("""UPDATE `tabCustom Field` SET length = 10 WHERE dt = 'Sales Invoice' AND fieldname = 'custom_hns_domain'""")
    frappe.db.sql("""UPDATE `tabCustom Field` SET length = 15 WHERE dt = 'Sales Invoice' AND fieldname = 'custom_hns_sub_transaction_mode'""")
    frappe.db.sql("""UPDATE `tabCustom Field` SET length = 10 WHERE dt = 'Sales Invoice' AND fieldname = 'custom_tds_calculation_mode'""")
    frappe.db.sql("""UPDATE `tabCustom Field` SET length = 30 WHERE dt = 'Sales Invoice' AND fieldname = 'custom_tds_base'""")
    frappe.db.sql("""UPDATE `tabCustom Field` SET length = 30 WHERE dt = 'Sales Invoice' AND fieldname = 'custom_tds_jv_name'""")
    frappe.db.sql("""UPDATE `tabCustom Field` SET length = 20 WHERE dt = 'Sales Invoice' AND fieldname = 'custom_tds_section'""")
    frappe.db.sql("""UPDATE `tabCustom Field` SET length = 20 WHERE dt = 'Sales Invoice' AND fieldname = 'custom_country_of_origin_of_goods'""")
    frappe.db.sql("""UPDATE `tabCustom Field` SET length = 20 WHERE dt = 'Sales Invoice' AND fieldname = 'custom_country_of_final_destination'""")
    frappe.db.commit()
        
    ### Insert Hns Sales Invoice Ext ###
    frappe.db.sql("""INSERT INTO `tabHns Sales Invoice Ext` (
                        name,
                        owner,
                        modified,
                        modified_by,
                        ref_voucher,
                        custom_hns_dim_account,
                        custom_hns_dim_employee,
                        custom_hns_dim_vehicle,
                        custom_hns_dim_premise,
                        custom_hns_dim_department
                    )
                    SELECT
                        CONCAT('Sales Invoice-', si.name) AS name,
                        si.owner,
                        si.modified,
                        si.modified_by,
                        si.name AS ref_voucher,
                        si.custom_hns_dim_account,
                        si.custom_hns_dim_employee,
                        si.custom_hns_dim_vehicle,
                        si.custom_hns_dim_premise,
                        si.custom_hns_dim_department
                    FROM `tabSales Invoice` si
                    WHERE 
                        (
                            (si.custom_hns_dim_account IS NOT NULL AND si.custom_hns_dim_account != '') OR
                            (si.custom_hns_dim_employee IS NOT NULL AND si.custom_hns_dim_employee != '') OR
                            (si.custom_hns_dim_vehicle IS NOT NULL AND si.custom_hns_dim_vehicle != '') OR
                            (si.custom_hns_dim_premise IS NOT NULL AND si.custom_hns_dim_premise != '') OR
                            (si.custom_hns_dim_department IS NOT NULL AND si.custom_hns_dim_department != '') OR
                            (si.custom_hns_dim_department IS NOT NULL AND si.custom_hns_dim_department != '')

                        )
                        AND NOT EXISTS (
                            SELECT 1 
                            FROM `tabHns Sales Invoice Ext` ext 
                            WHERE ext.name = CONCAT('Sales Invoice-', si.name)
                        );
            """)
    
    ### Drop column in sales invoice ###
    frappe.db.commit()
    frappe.db.sql("""ALTER TABLE `tabSales Invoice`
                    DROP COLUMN `custom_hns_dim_account`,
                    DROP COLUMN `custom_hns_dim_employee`,
                    DROP COLUMN `custom_hns_dim_vehicle`,
                    DROP COLUMN `custom_hns_dim_premise`,
                    DROP COLUMN `custom_hns_dim_department`""")
    
    ### Update Sales Invoice Custom Field ###
    frappe.db.sql("""UPDATE `tabCustom Field`
                    SET is_virtual = 1
                    WHERE dt = 'Sales Invoice'
                    AND fieldname IN (
                        'custom_hns_dim_account',
                        'custom_hns_dim_employee',
                        'custom_hns_dim_vehicle',
                        'custom_hns_dim_premise',
                        'custom_hns_dim_department'                        
                    )""")
    frappe.db.commit()
    
    ### Insert Hns Purchase Invoice Ext ###
    frappe.db.sql("""INSERT INTO `tabHns Purchase Invoice Ext` (
                        name,
                        owner,
                        modified,
                        modified_by,
                        ref_voucher,
                        custom_hns_dim_account,
                        custom_hns_dim_employee,
                        custom_hns_dim_vehicle,
                        custom_hns_dim_premise,
                        custom_hns_dim_department
                    )
                    SELECT
                        CONCAT('Purchase Invoice-', si.name) AS name,
                        si.owner,
                        si.modified,
                        si.modified_by,
                        si.name AS ref_voucher,
                        si.custom_hns_dim_account,
                        si.custom_hns_dim_employee,
                        si.custom_hns_dim_vehicle,
                        si.custom_hns_dim_premise,
                        si.custom_hns_dim_department                        
                    FROM `tabPurchase Invoice` si
                    WHERE 
                        (
                            (si.custom_hns_dim_account IS NOT NULL AND si.custom_hns_dim_account != '') OR
                            (si.custom_hns_dim_employee IS NOT NULL AND si.custom_hns_dim_employee != '') OR
                            (si.custom_hns_dim_vehicle IS NOT NULL AND si.custom_hns_dim_vehicle != '') OR
                            (si.custom_hns_dim_premise IS NOT NULL AND si.custom_hns_dim_premise != '') OR
                            (si.custom_hns_dim_department IS NOT NULL AND si.custom_hns_dim_department != '')                            
                        )
                        AND NOT EXISTS (
                            SELECT 1 
                            FROM `tabHns Purchase Invoice Ext` ext 
                            WHERE ext.name = CONCAT('Purchase Invoice-', si.name)
                        )""")
    
    frappe.db.commit()
    
    ### Drop column in Purchase Invoice ###
    frappe.db.sql("""ALTER TABLE `tabPurchase Invoice`
                    DROP COLUMN `custom_hns_dim_account`,
                    DROP COLUMN `custom_hns_dim_employee`,
                    DROP COLUMN `custom_hns_dim_vehicle`,
                    DROP COLUMN `custom_hns_dim_premise`,
                    DROP COLUMN `custom_hns_dim_department`""")
    
    ### Update Purchase Invoice Custom Field ###
    frappe.db.sql("""UPDATE `tabCustom Field`
                    SET is_virtual = 1
                    WHERE dt = 'Purchase Invoice'
                    AND fieldname IN (
                        'custom_hns_dim_account',
                        'custom_hns_dim_employee',
                        'custom_hns_dim_vehicle',
                        'custom_hns_dim_premise',
                        'custom_hns_dim_department'                        
                    )""")
    
    frappe.db.commit()
    
    ### Insert Hns GL Entry Ext ###
    frappe.db.sql("""INSERT INTO `tabHns GL Entry Ext` (
                        name,
                        owner,
                        modified,
                        modified_by,
                        ref_voucher,
                        ref_doctype,
                        custom_hns_dim_account,
                        custom_hns_dim_employee,
                        custom_hns_dim_vehicle,
                        custom_hns_dim_premise,
                        custom_hns_dim_department
                    )
                    SELECT
                        CONCAT('GL Entry-', si.name) AS name,
                        si.owner,
                        si.modified,
                        si.modified_by,
                        si.name AS ref_voucher,
                        si.voucher_type AS ref_doctype,
                        si.custom_hns_dim_account,
                        si.custom_hns_dim_employee,
                        si.custom_hns_dim_vehicle,
                        si.custom_hns_dim_premise,
                        si.custom_hns_dim_department
                    FROM `tabGL Entry` si
                    WHERE 
                        (
                            (si.custom_hns_dim_account IS NOT NULL AND si.custom_hns_dim_account != '') OR
                            (si.custom_hns_dim_employee IS NOT NULL AND si.custom_hns_dim_employee != '') OR
                            (si.custom_hns_dim_vehicle IS NOT NULL AND si.custom_hns_dim_vehicle != '') OR
                            (si.custom_hns_dim_premise IS NOT NULL AND si.custom_hns_dim_premise != '') OR
                            (si.custom_hns_dim_department IS NOT NULL AND si.custom_hns_dim_department != '')
                        )
                        AND NOT EXISTS (
                            SELECT 1 
                            FROM `tabHns GL Entry Ext` ext 
                            WHERE ext.name = CONCAT('GL Entry-', si.name)
                        )""")
    
    frappe.db.commit()
    
    ### Drop column in GL Entry ###
    frappe.db.sql("""ALTER TABLE `tabGL Entry`
                        DROP COLUMN `custom_hns_dim_account`,
                        DROP COLUMN `custom_hns_dim_employee`,
                        DROP COLUMN `custom_hns_dim_vehicle`,
                        DROP COLUMN `custom_hns_dim_premise`,
                        DROP COLUMN `custom_hns_dim_department`""")
    
    ### Update GL Entry Custom Field ###
    frappe.db.sql("""UPDATE `tabCustom Field`
                    SET is_virtual = 1
                    WHERE dt = 'GL Entry'
                    AND fieldname IN (
                        'custom_hns_dim_account',
                        'custom_hns_dim_employee',
                        'custom_hns_dim_vehicle',
                        'custom_hns_dim_premise',
                        'custom_hns_dim_department'
                    )""")
    
    frappe.db.commit()
    
    ### Insert Hns Journal Entry Ext ###
    frappe.db.sql("""INSERT INTO `tabHns Journal Entry Ext` (
                        name,
                        owner,
                        modified,
                        modified_by,
                        ref_voucher,
                        custom_hns_dim_account,
                        custom_hns_dim_employee,
                        custom_hns_dim_vehicle,
                        custom_hns_dim_premise,
                        custom_hns_dim_department
                    )
                    SELECT
                        CONCAT('Journal Entry-', si.name) AS name,
                        si.owner,
                        si.modified,
                        si.modified_by,
                        si.name AS ref_voucher,
                        si.custom_hns_dim_account,
                        si.custom_hns_dim_employee,
                        si.custom_hns_dim_vehicle,
                        si.custom_hns_dim_premise,
                        si.custom_hns_dim_department
                    FROM `tabJournal Entry` si
                    WHERE 
                        (
                            (si.custom_hns_dim_account IS NOT NULL AND si.custom_hns_dim_account != '') OR
                            (si.custom_hns_dim_employee IS NOT NULL AND si.custom_hns_dim_employee != '') OR
                            (si.custom_hns_dim_vehicle IS NOT NULL AND si.custom_hns_dim_vehicle != '') OR
                            (si.custom_hns_dim_premise IS NOT NULL AND si.custom_hns_dim_premise != '') OR
                            (si.custom_hns_dim_department IS NOT NULL AND si.custom_hns_dim_department != '')
                        )
                        AND NOT EXISTS (
                            SELECT 1 
                            FROM `tabHns Journal Entry Ext` ext 
                            WHERE ext.name = CONCAT('Journal Entry-', si.name)
                        )""")
    
    frappe.db.commit()
    
    ### Drop column in Journal Entry ###
    frappe.db.sql("""ALTER TABLE `tabJournal Entry`
                        DROP COLUMN `custom_hns_dim_account`,
                        DROP COLUMN `custom_hns_dim_employee`,
                        DROP COLUMN `custom_hns_dim_vehicle`,
                        DROP COLUMN `custom_hns_dim_premise`,
                        DROP COLUMN `custom_hns_dim_department`""")
    
    ### Update Journal Entry Custom Field ###
    frappe.db.sql("""UPDATE `tabCustom Field`
                    SET is_virtual = 1
                    WHERE dt = 'Journal Entry'
                    AND fieldname IN (
                        'custom_hns_dim_account',
                        'custom_hns_dim_employee',
                        'custom_hns_dim_vehicle',
                        'custom_hns_dim_premise',
                        'custom_hns_dim_department'
                    )""")
    
    frappe.db.commit()