# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
import csv
from io import StringIO

from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter

class HnsSalaryJEPosting(Document):
	pass
	@frappe.whitelist()
	def get_series(self):
		return frappe.get_meta("Journal Entry").get_field("naming_series").options		

	@frappe.whitelist()
	def get_salary_from_excel(self):
		file_path=self.attach
		if "private" in file_path:
			file_path = frappe.get_site_path() + file_path
		else:
			file_path = frappe.get_site_path() + "/public" + file_path
					
		data=[]
		with open(file_path, "r", encoding="utf-8") as f:
			reader = csv.DictReader(f)
			data = list(reader)	
		self.items.clear()
		if data:
			for i in data:
				self.append("items",{
					"employee":i["employee code"],
					"employee_name":i["employee name"],
					"salary":i["payable salary"],
					"tds":i["tds"],
					"other_deduction":i["other deductions"],
					"loan":i["loans"],
					"net_paid":i["net paid"],
     
					"add1":i["add1"],
					"add2":i["add2"],
					"add3":i["add3"],
					"add4":i["add4"],
					"add5":i["add5"],
					"deduct1":i["deduct1"],
					"deduct2":i["deduct2"],
					"deduct3":i["deduct3"],
					"deduct4":i["deduct4"],
					"deduct5":i["deduct5"],
					"remark":i["remark"],
					"cost_center":i["cost center"]
				})						
	
	def on_submit(self):		
		meta = frappe.get_meta("Hns Salary Entry Posting Item")
		# fieldnames = {df.fieldname for df in meta.fields if df.fieldtype == "Float"}
		fieldnames = [df.fieldname for df in meta.fields if df.fieldtype == "Float"]
		jv_type = "Journal Entry"
		employee_account = self.employee_gl_account		
  
		for row in self.items:
			for col in fieldnames:
				if col != "net_paid":
					value = row.get(col)
					if value and value > 0:
						account = frappe.db.get_value("Salary Component Account", {"Parent": col,"company": self.company}, "account")
						validate_account(account, col,row.employee)
						componenet_type = frappe.get_cached_value("Salary Component", col, "type")
						if col == 'salary':
							# Company pays salary -> credit salary_account, debit employee
							if account != employee_account:
								# jv_type = "Journal Entry"
								jv_type = "Salary Entry"
								self.create_journal_entry(jv_type, account, employee_account, value, row.employee, row.remark, row.cost_center)
							else:
								frappe.throw("Employee GL Account and Salary Account cannot be the same. Please select different accounts.")
						else:
							# Deductions or additions -> credit employee, debit component account
							if componenet_type == "Earning":
								# jv_type = "Journal Entry"
								jv_type = "Salary Entry"
								self.create_journal_entry(jv_type, account, employee_account, value, row.employee, row.remark, row.cost_center)
							elif componenet_type == "Deduction":
								if col == 'tds':
									jv_type = "Debit Note"
									self.create_journal_entry(jv_type, employee_account, account, value, row.employee, row.remark, row.cost_center)
								else:
									# jv_type = "Journal Entry"
									jv_type = "Salary Entry"
									self.create_journal_entry(jv_type, employee_account, account, value, row.employee, row.remark, row.cost_center)

			if row.net_paid > 0 and self.bank_account:
				self.create_journal_entry("Bank Entry", employee_account, self.bank_account, row.net_paid, row.employee, row.remark, row.cost_center)      

	def on_cancel(self):		
		doc_list=frappe.get_list("Journal Entry",{"custom_auto_je_no":self.name,"docstatus":1})
		for i in doc_list:				
			frappe.get_doc("Journal Entry",i.name).cancel()

	def create_journal_entry(self,type,dr_account,cr_account,amount,party,remark,cost_center):
		drparty=drparty_type=crparty=crparty_type=""
  
		dr_account_type=frappe.db.get_value("Account",dr_account,"account_type")		
		if dr_account_type=="Payable":
			drparty_type=self.party_type
			drparty=party	
		cr_account_type=frappe.db.get_value("Account",cr_account,"account_type")		
		if cr_account_type=="Payable":
			crparty_type=self.party_type
			crparty=party

		gstin=frappe.db.get_value("Company",self.company,"gstin")	
		doc=frappe.new_doc("Journal Entry")
		doc.voucher_type=type
		doc.is_system_generated=1
		doc.custom_is_confidential=1
		doc.naming_series=self.je_series
		doc.company=self.company
		doc.custom_hns_dim_department=self.department
		if type == "Debit Note":
			tax_with_holding = frappe.get_cached_value("Employee", party, "custom_tax_withholding_category")
			if tax_with_holding:
				doc.apply_tds = 1
				doc.tax_withholding_category = tax_with_holding
		if gstin :
			doc.company_gstin = gstin
		doc.posting_date=self.transaction_date		
  		
		doc.append("accounts",{
			"account":dr_account			
			,"debit_in_account_currency":amount
			,"party_type":drparty_type
			,"party":drparty
			,"cost_center":cost_center
		})
		doc.append("accounts",{
			"account":cr_account			
			,"credit_in_account_currency":amount
			,"party_type":crparty_type
			,"party":crparty
			,"cost_center":cost_center
		})
		if type=="Bank Entry":
			doc.cheque_no=1
			doc.cheque_date=self.transaction_date
		doc.total_debit=amount
		doc.total_credit=amount
		doc.custom_auto_je_no=self.name
		doc.remark=remark
		doc.save()
		doc.submit()											 

	@frappe.whitelist()
	def download_csv_template(self):
		# Define CSV headers
		headers = ['employee code', 'employee name', 'payable salary', 'tds', 'other deductions',
					'loans', 'net paid', 'add1', 'add2', 'add3', 'add4', 'add5',
					'deduct1', 'deduct2', 'deduct3', 'deduct4', 'deduct5', 'remark','cost center']

		# Create in-memory CSV content
		buffer = StringIO()
		writer = csv.writer(buffer)
		writer.writerow(headers)  # Write headers				
		# writer.writerow([""] * len(headers))

		# Get the CSV content
		csv_content = buffer.getvalue()

		# Save as a File in Frappe
		file_name = f"Salary_JE_Template.csv"
		saved_file = frappe.get_doc({
			"doctype": "File",
			"file_name": file_name,
			"is_private": 0,
			"content": csv_content,
		})
		saved_file.save(ignore_permissions=True)
		return saved_file.file_url

def validate_account(account, column_name, employee):
    if not account:
        doctype_name = "Salary Component"
        list_link = f'<a href="/app/list/{doctype_name}" target="_blank">{doctype_name}</a>'
        frappe.throw(
            f"Account must be defined in <b>{list_link}</b> for column <b>{column_name} - {employee}</b> . "
        )
