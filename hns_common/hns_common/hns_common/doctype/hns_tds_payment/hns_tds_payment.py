# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from erpnext.accounts.utils import get_fiscal_year

class HnsTDSPayment(Document):
	@frappe.whitelist()
	def get_tds_challan(self):
		new_doc = frappe.get_single("Hns TDS Challan Updation")
		new_doc.tds_payment_no = self.name
		new_doc.company = self.company
		return new_doc.as_dict()
  
	@frappe.whitelist()
	def get_naming_series_section(self):		
		section = frappe.get_meta("Tax Withholding Category").get_field("tds_section").options or ""		
		entity = frappe.get_meta("Tax Withholding Category").get_field("entity_type").options or ""		
		naming_series= frappe.get_meta("Journal Entry").get_naming_series_options()
  
		acc_field = frappe.get_meta("Account").get_field("account_type")
		acc_type = acc_field.options.split("\n") if acc_field and acc_field.options else []
	
		return {
			"naming_series_options": naming_series,
			"tds_section": section,
			"tds_entity": entity,
			"acc_type": acc_type
    	}
	
	@frappe.whitelist()
	def set_account_filter(self):
		sql=f"""
					select distinct account 
					from `tabTax Withholding Category` a
					left join `tabTax Withholding Account` b on a.name=b.parent
					where tds_section='{self.tds_section}'					
					"""
		tds_account=frappe.db.sql(sql,as_dict=1)
		acc_list = []
		for i in tds_account:
			acc_list.append(i.account)
		return acc_list

	@frappe.whitelist()
	def acc_filter(self,account_type):
		sql = f"""
			SELECT name FROM `tabAccount`
			WHERE account_type = '{account_type}' AND is_group = 0
		"""
		account = frappe.db.sql(sql, as_dict=True)
		if account:
			return [row['name'] for row in account]
	
	@frappe.whitelist()
	def add_items(self):
		fiscal_year = get_fiscal_year(self.from_date, company=self.company, as_dict=True)
		# print("Line no 36 : ", fiscal_year)
		self.items.clear()
		
		# sql=f"""
		# select 
  		# 	supplier,
     	# 	supplier_name,
       	# 	bill_no,
        #  	bill_date,
        #   	rounded_total,
        #    	custom_tds_base,
        #     custom_tds_rate,
        #     custom_tds_amount,
        #     a.name,
        #     custom_tds_base_amount,
        #     'Purchase Invoice' type
		# from `tabPurchase Invoice` a
		# left join `tabTax Withholding Category` b on a.tax_withholding_category=b.name
		# where posting_date between '{self.from_date}' and '{self.upto_date}' 
		# and a.docstatus=1 and custom_tds_amount>0
		# AND (custom_tds_pay_no IS NULL OR custom_tds_pay_no = '') and a.company='{self.company}'
		# """
  
		# if self.tds_section:
		# 	sql +=f"""and b.tds_section='{self.tds_section}'"""
   
		# sql+=f"""
		# 	union all
		# 	select 
   		# 		a.supplier,
   		# 		a.supplier_name,
       	# 		a.bill_no,
        #   		a.bill_date,
        #     	a.rounded_total,
		# 		'' custom_tds_base,case when pt.rate = 0 Then b.tax_withholding_rate ELSE pt.rate END custom_tds_rate,
   		# 		pt.tax_amount custom_tds_amount,
       	# 		a.name,
        #   		a.net_total custom_tds_base_amount,
        #     	'Purchase Invoice' type
		# 	from `tabPurchase Invoice` a
		# 	LEFT JOIN(SELECT t1.name , t2.tax_withholding_rate 
		# 		FROM `tabTax Withholding Category` AS t1 
		# 		LEFT JOIN `tabTax Withholding Rate` AS t2 ON t2.parent = t1.name
		# 		WHERE t2.from_date = '{fiscal_year.year_start_date}' and t2.to_date= '{fiscal_year.year_end_date}'
    	# 		GROUP BY t1.name) as b ON b.name = a.tax_withholding_category
       	# 	left join `tabPurchase Taxes and Charges` pt on pt.parent=a.name and pt.is_tax_withholding_account=1
		# 	where a.posting_date between '{self.from_date}' and '{self.upto_date}' 
		# 	and a.docstatus=1 and pt.tax_amount>0
		# 	AND (a.custom_tds_pay_no IS NULL OR a.custom_tds_pay_no = '') and a.company='{self.company}'
		# """
  
		# if self.account:
		# 	sql += f"""
		# 			union all

		# 			select 
		# 				against_account,
      	# 				supplier_name,
        #    				bill_no,
        #        			bill_date,
        #           		total_amount,
        #             	'' custom_tds_base,
        #              	custom_tds_rate,
        #               	total_amount,
        #                	b.name,
        #                 custom_tds_base custom_tds_base_amount,
        #                 'Journal Entry' type
		# 			from `tabJournal Entry Account` a
		# 			left join `tabJournal Entry` b on a.parent=b.name
		# 			left join `tabSupplier` c on c.name=a.against_account
		# 			where posting_date between '{self.from_date}' and '{self.upto_date}' 
		# 			and a.docstatus=1 and custom_tds_rate>0
		# 			and (custom_tds_pay_no IS NULL OR custom_tds_pay_no = '')
		# 			and account='{self.account}' and b.company='{self.company}'  
		# 			"""
		#### 24-05-2025 Nisha : AS per discuss with Bhomik Sir ####
		# sql = f"""SELECT 
		# 			IFNULL(p.tax_withholding_category, '') tax_withholding_category, 
		# 			IFNULL(p.supplier, '') supplier, 
		# 			IFNULL(p.custom_tds_account, '') account,
		# 			p.posting_date as date, 
		# 			IFNULL(p.bill_no, '') bill_no, 
		# 			IFNULL(p.bill_date, '') bill_date, 
		# 			p.name invoiceNo,
		# 			IFNULL('Purchase Invoice','') voucher_type,
		# 			p.custom_tds_base,
		# 			IFNULL(p.custom_tds_base_amount, 0) custom_tds_base_amount, 
		# 			case when p.custom_tds_rate = 0 Then IFNULL(tw.tax_withholding_rate, 0) ELSE IFNULL(p.custom_tds_rate, 0) END custom_tds_rate, 
		# 			IFNULL(p.custom_tds_amount, 0) custom_tds_amount,
		# 			IFNULL(p.rounded_total, 0) as invoice_amt,
		# 			p.company as company, 
		# 			'' as purchase_invoice, 
		# 			IFNULL(p.supplier_name, '') as supp_name, 
		# 			IFNULL(tw.tds_section, '') AS tds_section, 
		# 			IFNULL(tw.entity_type, '') AS tds_entity_type 
		# 		FROM 
		# 			`tabPurchase Invoice` p 
		# 		LEFT JOIN `tabSupplier` s on s.name = p.supplier 
		# 		LEFT JOIN(
		# 			SELECT 
		# 				t1.name, 
		# 				t2.tax_withholding_rate, 
		# 				t1.tds_section, 
		# 				t1.entity_type 
		# 			FROM 
		# 				`tabTax Withholding Category` AS t1 
		# 				LEFT JOIN `tabTax Withholding Rate` AS t2 ON t2.parent = t1.name 
		# 			WHERE 
		# 				t2.from_date = '{fiscal_year.year_start_date}' and t2.to_date= '{fiscal_year.year_end_date}'
		# 			GROUP BY 
		# 				t1.name
		# 		) as tw ON tw.name = s.tax_withholding_category 
		# 		Where 
		# 			p.posting_date between '{self.from_date}' and '{self.upto_date}'
		# 			AND p.docstatus = 1 
		# 			AND IFNULL(p.custom_tds_amount, 0)> 0
		# 			AND (p.custom_tds_pay_no IS NULL OR p.custom_tds_pay_no = '')
		# 			AND p.company='{self.company}'
		# 		"""
		# if self.tds_section:
		# 	sql += f" AND tw.tds_section = '{self.tds_section}'"
   
		# if self.tds_entity:
		# 	sql += f" AND tw.entity_type = '{self.tds_entity}'"
   
		# sql += f"""
		# 		UNION ALL
    
    	# 		SELECT  
		# 			IFNULL(p.tax_withholding_category, '') tax_withholding_category,
		# 			IFNULL(p.supplier, '') supplier, 
		# 			IFNULL(t2.account_head, '') account,
		# 			p.posting_date as date, 
		# 			IFNULL(p.bill_no, '') bill_no, 
		# 			IFNULL(p.bill_date, '') bill_date, 
		# 			p.name invoiceNo, 
		# 			IFNULL('Purchase Invoice','') voucher_type,
		# 			'' custom_tds_base,
		# 			IFNULL(p.net_total, 0) custom_tds_base_amount, 
		# 			case when t2.rate = 0 Then IFNULL(tw.tax_withholding_rate, 0) ELSE IFNULL(t2.rate, 0) END custom_tds_rate, 
		# 			IFNULL(t2.tax_amount, 0) custom_tds_amount, 
		# 			IFNULL(p.rounded_total, 0) as invoice_amt ,
		# 			p.company as company,
		# 			'' as purchase_invoice, 
		# 			IFNULL(p.supplier_name, '') as supp_name, 
		# 			IFNULL(tw.tds_section, '') AS tds_section, 
		# 			IFNULL(tw.entity_type, '') AS tds_entity_type 
		# 		FROM 
		# 			`tabPurchase Invoice` p 
		# 		LEFT JOIN `tabPurchase Taxes and Charges` t2 on t2.parent = p.name 
		# 		LEFT JOIN `tabSupplier` s on s.name = p.supplier 
		# 		LEFT JOIN(
		# 			SELECT 
		# 			t1.name, 
		# 			t2.tax_withholding_rate, 
		# 			t1.tds_section, 
		# 			t1.entity_type 
		# 			FROM 
		# 			`tabTax Withholding Category` AS t1 
		# 			LEFT JOIN `tabTax Withholding Rate` AS t2 ON t2.parent = t1.name 
		# 			WHERE 
		# 				t2.from_date = '{fiscal_year.year_start_date}' and t2.to_date= '{fiscal_year.year_end_date}'
		# 			GROUP BY 
		# 			t1.name
		# 		) as tw ON tw.name = p.tax_withholding_category 
		# 		WHERE 
		# 			p.posting_date between '{self.from_date}' and '{self.upto_date}'
		# 			AND p.docstatus = 1 
		# 			AND t2.account_head like '%tds%' 
		# 			AND t2.tax_amount > 0
		# 			AND (p.custom_tds_pay_no IS NULL OR p.custom_tds_pay_no = '')
		# 			AND p.company='{self.company}'
		# 		"""
		# if self.tds_section:
		# 	sql += f" AND tw.tds_section = '{self.tds_section}'"
   
		# if self.tds_entity:
		# 	sql += f" AND tw.entity_type = '{self.tds_entity}'"
   
		# if self.account:
		# 	sql += f"""
		# 			UNION ALL
    
		# 			SELECT 
		# 				IFNULL(t3.tax_withholding_category, '') tax_withholding_category, 
		# 				COALESCE(t3.name, '') supplier, 
		# 				IFNULL(t1.account, '') account,
		# 				t2.posting_date as date, 
		# 				IFNULL(je.bill_no, '') bill_no, 
		# 				IFNULL(je.bill_date, '') bill_date, 
		# 				IFNULL(t2.name, '') invoiceNo, 
		# 				IFNULL(t2.voucher_type,'') voucher_type,
		# 				'' custom_tds_base,
		# 				IFNULL(t1.custom_tds_base, 0) custom_tds_base_amount, 
		# 				IFNULL(t1.custom_tds_rate, 0) custom_tds_rate, 
		# 				IFNULL(t1.credit, 0) custom_tds_amount, 
		# 				IFNULL(je.rounded_total, 0) as invoice_amt , 
		# 				t2.company as company,
		# 				IFNULL(ht.purchase_invoice, '') AS purchase_invoice, 
		# 				IFNULL(t3.supplier_name, '') as supp_name, 
		# 				IFNULL(tw.tds_section, '') AS tds_section, 
		# 				IFNULL(tw.entity_type, '') AS tds_entity_type 
		# 			FROM 
		# 				`tabJournal Entry Account` t1 
		# 			INNER JOIN `tabJournal Entry` t2 on t1.parent = t2.name 
		# 			LEFT JOIN `tabSupplier` t3 on t3.supplier_name = t2.pay_to_recd_from 
		# 			LEFT JOIN(
		# 				SELECT 
		# 				t1.name, 
		# 				t2.tax_withholding_rate, 
		# 				t1.tds_section, 
		# 				t1.entity_type 
		# 				FROM 
		# 				`tabTax Withholding Category` AS t1 
		# 				LEFT JOIN `tabTax Withholding Rate` AS t2 ON t2.parent = t1.name 
		# 				WHERE 
		# 					t2.from_date = '{fiscal_year.year_start_date}' and t2.to_date= '{fiscal_year.year_end_date}'
		# 				GROUP BY 
		# 				t1.name
		# 			) as tw ON tw.name = t3.tax_withholding_category 
		# 			LEFT JOIN(
		# 				SELECT 
		# 				b.purchase_invoice 
		# 				FROM 
		# 				`tabHns TDS Payment` as a 
		# 				left join `tabHns TDS Payment Item` as b on b.parent = a.name 
		# 				where 
		# 				a.docstatus = 1
		# 			) as ht on ht.purchase_invoice = t2.name 
		# 			LEFT JOIN (
		# 				SELECT 
		# 				t2.name, 
		# 				t1.account_type, 
		# 				t1.party_type, 
		# 				t1.party, 
		# 				t1.reference_type, 
		# 				t1.reference_name, 
		# 				t1.against_account, 
		# 				p.bill_no, 
		# 				p.bill_date , 
		# 				p.rounded_total 
		# 				FROM 
		# 				`tabJournal Entry Account` t1 
		# 				INNER JOIN `tabJournal Entry` t2 ON t1.parent = t2.name 
		# 				left join `tabPurchase Invoice` as p on p.name = t1.reference_name 
		# 				where 
		# 				t1.account_type = 'Payable'
		# 			) AS je ON je.name = t2.name 
		# 			WHERE 
		# 				t2.posting_date between '{self.from_date}' and '{self.upto_date}' 
		# 				AND t2.docstatus = 1
		# 				AND t2.is_system_generated = 0 
		# 				AND t1.docstatus = 1 
		# 				AND t1.account = '{self.account}'
		# 				AND t2.voucher_type != 'Bank Entry' 
		# 				AND t1.account like '%TDS%' 
		# 				AND t1.account not like '%TDS Rec%' 
		# 				AND t1.account not like '%TDS On Sales%'
		# 				AND t1.custom_tds_rate > 0
		# 				AND t2.company = '{self.company}'
		# 				AND (t2.custom_tds_pay_no IS NULL OR t2.custom_tds_pay_no = '')
   		# 			"""
		# 	if self.tds_section:
		# 		sql += f" AND tw.tds_section = '{self.tds_section}'"
	
		# 	if self.tds_entity:
		# 		sql += f" AND tw.entity_type = '{self.tds_entity}'"
		#### 24-05-2025 Nisha : AS per discuss with Bhomik Sir END ####
  
		#### 22-07-2025 Nisha : AS per discuss with Bhomik Sir and Sai Sir Query Change ####
		condition = ""
		if self.tds_section:
			condition += f" AND x.tds_section = '{self.tds_section}'"
		if self.tds_sections:
			sections = tuple(s.strip() for s in self.tds_sections.split(','))
			placeholders = ', '.join(f"'{s}'" for s in sections)
			condition += f" AND x.tds_section IN ({placeholders})"
		if self.account:
			condition += f" AND x.account = '{self.account}'"
		if self.tds_entity:
			condition += f" AND x.tds_entity_type = '{self.tds_entity}'"
		sql = f"""SELECT
					x.12supplier AS supplier, 
					x.supp_name,
					x.15bill_no AS bill_no,
					x.16bill_date AS bill_date,
					x.invoice_amt,
					x.20custom_tds_amount AS custom_tds_amount,
					x.18custom_tds_base_amount AS custom_tds_base_amount,
					x.17invoiceNo AS invoiceNo,
					x.voucher_type,
					x.custom_tds_base,
					x.19custom_tds_rate AS custom_tds_rate
				FROM
					(
						SELECT
							IFNULL(t3.tax_withholding_category, '') 11tax_withholding_category,
							COALESCE(t3.name, t4.name) 12supplier,
							IFNULL(t1.account, '') account,
							t2.posting_date AS date,
							CASE WHEN je.bill_no IS NOT NULL THEN IFNULL(je.bill_no, '') ELSE IFNULL(t2.cheque_no, '') END 15bill_no,
							CASE WHEN je.bill_date IS NOT NULL THEN IFNULL(je.bill_date, '') ELSE IFNULL(t2.cheque_date, '') END 16bill_date,
							IFNULL(t2.name, '') 17invoiceNo,
							IFNULL(t2.voucher_type,'') voucher_type,
							'' custom_tds_base,
							IFNULL(t1.custom_tds_base, 0) 18custom_tds_base_amount,
							IFNULL(t1.custom_tds_rate, 0) 19custom_tds_rate,
							IFNULL(t1.credit, 0) 20custom_tds_amount,
							COALESCE(je.rounded_total, 0) AS invoice_amt,
							IFNULL(t2.custom_tds_pay_no, '') as tdspen,
							t2.company AS company,
							IFNULL(t3.supplier_name, t4.first_name) AS supp_name,
							IFNULL(tw.tds_section, '') AS tds_section,
							IFNULL(tw.entity_type, '') AS tds_entity_type
						FROM
							`tabJournal Entry Account` t1
						INNER JOIN `tabJournal Entry` t2 ON t1.parent = t2.name
						LEFT JOIN `tabSupplier` t3 ON t3.supplier_name = t2.pay_to_recd_from
						LEFT JOIN `tabEmployee` t4 ON t4.employee_name = t2.pay_to_recd_from
						LEFT JOIN(
							SELECT
								t1.name,
								t2.tax_withholding_rate,
								t1.tds_section,
								t1.entity_type
							FROM
								`tabTax Withholding Category` AS t1
							LEFT JOIN `tabTax Withholding Rate` AS t2 ON t2.parent = t1.name
							WHERE
								t2.from_date = '{fiscal_year.year_start_date}' AND t2.to_date= '{fiscal_year.year_end_date}'
							GROUP BY t1.name
						) AS tw ON tw.name = t3.tax_withholding_category
						LEFT JOIN(
							SELECT
								b.purchase_invoice
							FROM
								`tabHns TDS Payment` AS a
							LEFT JOIN `tabHns TDS Payment Item` AS b ON b.parent = a.name
							WHERE
								a.docstatus = 1
						) AS ht ON ht.purchase_invoice = t2.name
						LEFT JOIN (
							SELECT
								t2.name,
								t1.account_type,
								t1.party_type,
								t1.party,
								t1.reference_type,
								t1.reference_name,
								t1.against_account,
								p.bill_no,
								p.bill_date,
								p.rounded_total 
							FROM
								`tabJournal Entry Account` t1
							INNER JOIN `tabJournal Entry` t2 ON t1.parent = t2.name
							LEFT JOIN `tabPurchase Invoice` AS p on p.name = t1.reference_name
							WHERE
								t1.account_type = 'Payable'
						) AS je ON je.name = t2.name
						WHERE
							t2.is_system_generated = 0
							AND t1.docstatus = 1
							AND t2.voucher_type != 'Bank Entry'
							AND t1.account LIKE '%TDS%'
							AND t1.account NOT LIKE '%Tds On Sales%'
							AND t1.account NOT LIKE '%TDS Rec%'

					UNION ALL

						SELECT
							IFNULL(p.tax_withholding_category, '') 11tax_withholding_category,
							IFNULL(p.supplier, '') 12supplier,
							IFNULL(t2.account_head, '') account,
							p.posting_date AS date,
							IFNULL(p.bill_no, '') 15bill_no,
							IFNULL(p.bill_date, '') 16bill_date,
							p.name 17invoiceNo,
							IFNULL('Purchase Invoice','') voucher_type,
							'' custom_tds_base,
							IFNULL(p.net_total, 0) 18custom_tds_base_amount,
							CASE WHEN t2.rate = 0 THEN IFNULL(tw.tax_withholding_rate, 0) ELSE IFNULL(t2.rate, 0) END 19custom_tds_rate,
							IFNULL(t2.tax_amount, 0) 20custom_tds_amount,
							IFNULL(p.rounded_total, 0) AS invoice_amt,
							IFNULL(p.custom_tds_pay_no, '') AS tdspen,
							p.company AS company,
							IFNULL(p.supplier_name, '') AS supp_name,
							IFNULL(tw.tds_section, '') AS tds_section,
							IFNULL(tw.entity_type, '') AS tds_entity_type
						FROM
							`tabPurchase Invoice` p
						LEFT JOIN `tabPurchase Taxes and Charges` t2 ON t2.parent = p.name
						LEFT JOIN `tabSupplier` s ON s.name = p.supplier
						LEFT JOIN(
							SELECT
								t1.name,
								t2.tax_withholding_rate,
								t1.tds_section,
								t1.entity_type
							FROM
								`tabTax Withholding Category` AS t1
							LEFT JOIN `tabTax Withholding Rate` AS t2 ON t2.parent = t1.name
							WHERE
								t2.from_date = '{fiscal_year.year_start_date}' AND t2.to_date= '{fiscal_year.year_end_date}'
							GROUP BY t1.name
						) AS tw ON tw.name = s.tax_withholding_category
						WHERE
							t2.account_head LIKE '%tds%'
							AND p.docstatus = 1

					UNION ALL

						SELECT
							IFNULL(p.tax_withholding_category, '') 11tax_withholding_category,
							IFNULL(p.supplier, '') 12supplier,
							IFNULL(p.custom_tds_account, '') account,
							p.posting_date AS date,
							IFNULL(p.bill_no, '') 15bill_no,
							IFNULL(p.bill_date, '') 16bill_date,
							p.name 17invoiceNo,
							IFNULL('Purchase Invoice','') voucher_type,
							p.custom_tds_base,
							IFNULL(p.custom_tds_base_amount, 0) 18custom_tds_base_amount,
							CASE WHEN p.custom_tds_rate = 0 THEN IFNULL(tw.tax_withholding_rate, 0) ELSE IFNULL(p.custom_tds_rate, 0) END 19custom_tds_rate,
							IFNULL(p.custom_tds_amount, 0) 20custom_tds_amount,
							IFNULL(p.rounded_total, 0) AS invoice_amt,
							IFNULL(p.custom_tds_pay_no, '') AS tdspen,
							p.company AS company,
							IFNULL(p.supplier_name, '') AS supp_name,
							IFNULL(tw.tds_section, '') AS tds_section,
							IFNULL(tw.entity_type, '') AS tds_entity_type
						FROM
							`tabPurchase Invoice` p
						LEFT JOIN `tabSupplier` s ON s.name = p.supplier
						LEFT JOIN(
							SELECT
								t1.name,
								t2.tax_withholding_rate,
								t1.tds_section,
								t1.entity_type
							FROM
								`tabTax Withholding Category` AS t1
							LEFT JOIN `tabTax Withholding Rate` AS t2 ON t2.parent = t1.name
							WHERE
								t2.from_date = '{fiscal_year.year_start_date}' AND t2.to_date= '{fiscal_year.year_end_date}'
							GROUP BY t1.name
						) AS tw ON tw.name = s.tax_withholding_category
						WHERE
							p.docstatus = 1
							AND ifnull(p.custom_tds_amount, 0)> 0
					) x
				WHERE
					x.date BETWEEN '{self.from_date}' AND '{self.upto_date}'
					AND x.company = "{self.company}"
					AND (x.tdspen IS NULL OR x.tdspen = '')
					{condition}"""
    	#### 22-07-2025 Nisha : AS per discuss with Bhomik Sir and Sai Sir Query Change END ####
		# print("Line no 293 : ", sql)
		data=frappe.db.sql(sql,as_dict=1)		
		total_tds_amt=0
		if data:				
			for i in data:
				total_tds_amt=total_tds_amt+i.custom_tds_amount
				self.append("items",{				
					"supplier":i.supplier,
					"supplier_name":i.supp_name,
					"supplier_invoice_no":i.bill_no,
					"supplier_invoice_date":i.bill_date,
					"invoice_amt":i.invoice_amt,
					"tds_base":i.custom_tds_base,
					"tds_rate":i.custom_tds_rate,
					"tds_amt":i.custom_tds_amount,
					"actual_tds":i.custom_tds_amount,
					"purchase_invoice":i.invoiceNo,
					"tds_base_amt":i.custom_tds_base_amount,
					"type":i.voucher_type
				})
			self.total_tds_amt=total_tds_amt
		else:
			frappe.msgprint("Data Not Found")

	def on_submit(self):				
		doc=frappe.new_doc("Journal Entry")
		# doc.voucher_type='Journal Entry'
		#### 24-05-2025 Nisha : AS per discuss with Bhomik Sir and Rajesh Sir ####
		doc.voucher_type='Bank Entry'
		doc.cheque_no = self.cheque_no
		doc.cheque_date = self.cheque_date
		doc.is_system_generated=1
		doc.naming_series=self.je_series
		doc.company=self.company
		doc.posting_date=self.transaction_date
		if self.bsr_code :
			doc.custom_bsr_code = self.bsr_code
		if self.tds_challan_no :
			doc.custom_tds_challan_no = self.tds_challan_no
		if self.tds_challan_date :
			doc.custom_tds_challan_date = self.tds_challan_date
  
		doc.append("accounts",{
			"account":self.account,	
			"debit_in_account_currency":self.total_tds_amt
		})
  
		if self.interest_account:
			doc.append("accounts", {
				"account":self.interest_account,		
				"debit_in_account_currency":self.interest_amount
			})

		if self.interest_amount > 0:
			total = self.total_tds_amt + self.interest_amount
		else:
			total = self.total_tds_amt

		doc.append("accounts",{
			"account":self.bank,		
			"credit_in_account_currency":total
		})

		doc.total_debit=total
		doc.total_credit=total
		doc.save()
		doc.submit()	
		self.db_set("document_no",doc.name)
  
		tds_challan_date = None
		tds_challan_no = ''
		bsr_code = ''
  
		if self.bsr_code :
			bsr_code = self.bsr_code
		if self.tds_challan_no :
			tds_challan_no = self.tds_challan_no
		if self.tds_challan_date :
			tds_challan_date = self.tds_challan_date
   
		invoice_data={	"custom_tds_pay_no":doc.name,"custom_tds_pay_date":self.transaction_date,
						"custom_bsr_code":bsr_code,"custom_tds_challan_no":tds_challan_no,
						"custom_tds_challan_date":tds_challan_date }
  
		for i in self.items:				
			frappe.db.set_value(i.type,i.purchase_invoice,invoice_data)

	def on_cancel(self):
		frappe.get_doc("Journal Entry",self.document_no).cancel()
		invoice_data={"custom_tds_pay_no":"","custom_tds_pay_date":None,
                		"custom_bsr_code":"","custom_tds_challan_no":"",
						"custom_tds_challan_date":None}
		for i in self.items:
			frappe.db.set_value(i.type,i.purchase_invoice,invoice_data)