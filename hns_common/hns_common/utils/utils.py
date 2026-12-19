from india_compliance.gst_india.utils.gstin_info import _get_address, get_archived_gstin_info, get_formatted_response_for_status
from india_compliance.gst_india.utils import (validate_gstin , titlecase)
from india_compliance.gst_india.api_classes.public import PublicAPI
from india_compliance.exceptions import GSPServerError

import frappe
from datetime import datetime, timedelta
# from frappe import _
from frappe.model import data_fieldtypes
import json
import frappe.utils
from frappe.utils.data import evaluate_filters
from frappe.model.naming import has_custom_parser,determine_consecutive_week_number
from collections import defaultdict
import requests
from erpnext.controllers.queries import get_match_cond,get_fields

from frappe.utils import get_datetime, add_days, now_datetime,nowdate

GST_CATEGORIES = {
    "Regular": "Registered Regular",
    "Input Service Distributor (ISD)": "Input Service Distributor",
    "Composition": "Registered Composition",
    "Tax Deductor": "Tax Deductor",
    "Tax Collector (Electronic Commerce Operator)": "Tax Collector",
    "SEZ Unit": "SEZ",
    "SEZ Developer": "SEZ",
    "United Nation Body": "UIN Holders",
    "Consulate or Embassy of Foreign Country": "UIN Holders",
    "Non-Resident Online Services Provider and/or Non-Resident Online Money Gaming Supplier": "Overseas",
    "URP": "Unregistered",
}

# business types (constitution of business) where trade name is preferred over legal name
TRADE_NAME_BUSINESS_TYPES = frozenset(("Proprietorship", "Hindu Undivided Family"))

@frappe.whitelist()
def get_series(doctype,company=None,doc=None,domain=None):
	data=[]
	user= frappe.session.user
	company_filter = ""
	domain_filter = ""
	if company:
		company_filter = f" and t2.company = '{company}'"
	if domain:
		company_filter = f"""and (t2.hns_domain is null or t2.hns_domain ='' or exists (select 1 from `tabHns Series Controller` t3 where t2.doctype_name='{doctype}' and t3.hns_domain = '{domain}'))"""			

	sql=f"""
            SELECT t2.name,t2.series,t1.default_series,t2.add_days,t2.print_format
			,t1.default_warehouse,t1.warehouse_field
			FROM  `tabHns Series Lock User` t1
            LEFT JOIN `tabHns Series Controller` t2 on t1.parent=t2.name
            WHERE t1.user='{user}'
			and t2.doctype_name='{doctype}'
			{company_filter}
			{domain_filter}
        """
	# print("Line no 58 : ", sql)
	data=frappe.db.sql(sql,as_dict=1)
 
	a_data = []
	if doc and data:
		doc = frappe._dict(json.loads(doc))
		for i in data:
			# print("Line 30",type(i),i)
			ser_doc = frappe.get_doc("Hns Series Controller",i.name)
			safe_doc = frappe._dict(doc.copy())
			for d in ser_doc.conditions:
				if d.condition in ("in", "not in"):
					# print("Line no 70 : ", d.condition)
					val = safe_doc.get(d.field)

					if val is None:
						safe_doc[d.field] = ""

					elif isinstance(val, (dict, list)):
						safe_doc[d.field] = str(val)
			# print("Line no 77 : ", safe_doc)
			# print("Line no 79 : ", ser_doc.conditions)
			if ser_doc.conditions:
				if _match_conditions(safe_doc, doctype, ser_doc.conditions):
					a_data.append(i)
				# if evaluate_filters(
				# 	safe_doc, [(doctype, d.field, d.condition, d.value) for d in ser_doc.conditions]
				# ):
				# 	a_data.append(i)
					# print("line no 85 : ", a_data)
					# for key in list(i.keys()):
					# 	# del i["series"]
					# 	i.pop(key)
			else:
				a_data.append(i)

	# print("Line 46",type(data),data)
	# print("Line 47",type(a_data),a_data)
	return a_data

def _match_conditions(safe_doc, doctype, conditions):
    grouped = defaultdict(list)
    for d in conditions:
        grouped[d.field].append((doctype, d.field, d.condition, d.value))

    # AND across fields, OR within the same field
    for field, filters in grouped.items():
        if not any(evaluate_filters(safe_doc, [f]) for f in filters):
            return False
    return True

@frappe.whitelist()
def series_lock(transaction_date,naming_series,doctype):
		series_str = doctype+"-"+str(naming_series)
		if  frappe.db.exists("Hns Series Controller", series_str):
			# frappe.throw(f"The series {series_str} does not exist.")
			add_days = frappe.db.get_value("Hns Series Controller",series_str,['add_days'])
			back_days = frappe.db.get_value("Hns Series Controller",series_str,['back_days'])
			today = nowdate() #datetime.now()
			future_date = today + timedelta(days=add_days)
			past_date = today - timedelta(days=back_days)
			if str(transaction_date) < str(past_date.strftime("%Y-%m-%d")) or str(transaction_date) > str(future_date.strftime("%Y-%m-%d")):					
				frappe.throw(f"Invalid Date for this series <b>`{naming_series}`</b><br/>Please Enter date between <b>{past_date.strftime('%d-%m-%Y')}</b> and <b>{future_date.strftime('%d-%m-%Y')}</b>")


# def add_doctype_field(doc_name,field_name,field_type,field_lable,insert_after):
def add_doctype_field(doc_name,args):
	# example add_doctype_field("Bank Clearance",{"fieldname": "balance_o","fieldtype": "Data","label": "Balance","read_only": 1,"insert_after":"include_pos_transactions"})

	if not args:
		return
	
	if args.get("fieldname"):
		field_name = args.get("fieldname")
	else:
		return
	
	if args.get("fieldtype"):
		field_type = args.get("fieldtype")
	else:
		return

	if args.get("label"): 
		field_lable = args.get("label")
	else:
		if field_type in data_fieldtypes:
			return
	
	insert_after = None
	if args.get("insert_after"):
		insert_after = args.get("insert_after")

	
	if not field_name and field_lable:
		field_name = frappe.scrub(field_lable)

	# if field_type in data_fieldtypes:
	if not frappe.db.exists("DocField", {"parent": doc_name, "fieldname": field_name}):
			try:
				dic= args
				meta = frappe.get_meta(doc_name, cached=False)
				# meta = frappe.get_doc("DocType",doc_name)
				fieldnames = [df.fieldname for df in meta.get("fields")]
				#print("Line 72 ",insert_after,fieldnames)
				if insert_after and insert_after in fieldnames:
					midx = fieldnames.index(insert_after) + 1
					#print("Line 53 ",midx)
					dic["idx"] = midx

				doc = frappe.get_doc("DocType",doc_name)
				doc.append("fields",dic)
				doc.save()
				# print("Line 81 ",insert_after)
				# Index Change
				if insert_after:
					doc = frappe.get_doc("DocType",doc_name)
					midx = 1
					for i in doc.fields:
						i.idx = midx
						midx = midx+1
					doc.save()
			except frappe.exceptions.DuplicateEntryError:
				pass

@frappe.whitelist()
def get_def_print_format(doctype):
	return frappe.db.get_value("Hns Series Controller",{ "doctype_name": doctype },"print_format")			

@frappe.whitelist()
def get_hns_list(doctype,fields,order_by):
	return frappe.db.get_list(doctype,fields=fields,order_by=order_by)

def copy_hns_attachment(doc,method):
	if doc.items:
		previous_entries = []
		for item in doc.items:
			if(item.sales_order):
				if item.sales_order not in previous_entries:
					previous_entries.append(item.sales_order)
			if(item.delivery_note):
				if item.delivery_note not in previous_entries:
					previous_entries.append(item.delivery_note)

		if len(previous_entries) > 0:
			doc_list = tuple(previous_entries)
			query = f"""SELECT document
					FROM `tabHns Attachment Details`
					WHERE 1=1 and carry_forward = 1
					and parenttype in ("Sales Order", "Delivery Note")
					and parent in {doc_list}
					"""
			sql = frappe.db.sql(query,as_dict=1)
			if sql:
				for d in sql:
					if not any(ds.document == d.document for ds in doc.custom_hns_attachment_details):
						doc.append("custom_hns_attachment_details",{
							"document" : d.document
						})

@frappe.whitelist()
def reconcile(doc,party_type,party,payments,invoices,allocation):
	# print("Line no 167 : ", allocation)
	import json
	doc = json.loads(doc)
	pay_doc=frappe.new_doc("Hns Payment Reconciliation Print")
	pay_doc.party_type=party_type
	pay_doc.party=party
	pay_doc.company=doc.get("company")
	pay_doc.transaction_date=json.loads(allocation)[0].get("gain_loss_posting_date")
	invoice_total=0
	payment_total=0
	for i in json.loads(allocation):
		invoice_total+=i.get("allocated_amount")
		bill_no=frappe.db.get_value("Journal Entry",i.get("invoice_number"),"cheque_no")
		pay_doc.append("items",{			
            "reference_type":i.get("invoice_type"),
            #"reference_date":i.get("invoice_date"),
            "reference_no":i.get("invoice_number"),
            "outstanding_amount":i.get("allocated_amount"),
			"bill_no":bill_no			
        })
	for i in json.loads(payments):
		payment_total+=i.get("amount")
		pay_doc.append("items",{			
            "reference_type":i.get("reference_type"),
            "reference_date":i.get("posting_date"),
            "reference_no":i.get("reference_name"),
            "outstanding_amount":-i.get("amount"),
			"bill_no":i.get("custom_reference_no")
        })
	pay_doc.total_allocated=payment_total
	pay_doc.total_outstanding=invoice_total
	pay_doc.save()
	pay_doc.submit()
	recon=pay_doc.name	
	return recon 


#### Missing Voucher No ####
@frappe.whitelist()
def get_missing_lot(doc, series):
	from frappe.utils.data import evaluate_filters
	data = json.loads(doc)
	gdoc = frappe.db.get_all(data['doctype'], {"naming_series": series}, order_by='name asc', page_length=0, pluck="name")

	# print("Line no 250 : ", frappe.utils.nowtime())

	n_gdoc = []
	if frappe.db.exists("Document Naming Rule",{"document_type":data['doctype'],"disabled":0}):
		doc_rule = frappe.db.get_all("Document Naming Rule",{"document_type":data['doctype'],"disabled":0})		
		# print("Line no 256 : ", doc_rule)
		for a in gdoc:
			sdoc = frappe.get_doc(data['doctype'],a)
			# print("Line no 259 : ", sdoc)
			for dr in doc_rule:
				drdoc = frappe.get_doc("Document Naming Rule",dr.name)
				# print("Line no 261 : ", drdoc.conditions)
				if drdoc.conditions:
					if not evaluate_filters(
						sdoc, [(drdoc.document_type, d.field, d.condition, d.value) for d in drdoc.conditions]
					):
						n_gdoc.append(a)
	else:
		n_gdoc = gdoc

	# print("Line No 264 : ",n_gdoc)
	# print("Line no 250 : ", frappe.utils.nowtime())
	lst = series.split('-')
	index_of_sr = next((i for i, item in enumerate(lst) if '#' in item), -1)
	# numeric_values = sorted(set([int(''.join(filter(str.isdigit, num.split('-')[index_of_sr]))) for num in n_gdoc]))
	# numeric_values = sorted(set([
	# 	int(''.join(filter(str.isdigit, parts[index_of_sr])))
	# 	for num in n_gdoc
	# 	if (parts := num.split('-')) and len(parts) > index_of_sr
	# ]))
	numeric_values = sorted(set([
		int(filtered)  # Convert to integer only if 'filtered' is not empty
		for num in n_gdoc
		if (parts := num.split('-')) and len(parts) > index_of_sr  # Ensure 'index_of_sr' exists
		and (filtered := ''.join(filter(str.isdigit, parts[index_of_sr])))  # Extract numeric part
		and filtered
	]))
	# print("Line no 252 : ", numeric_values)

	if numeric_values:
		full_range = set(range(min(numeric_values), max(numeric_values) + 1))
		# print("Line no 256 : ", full_range)
		missing_numbers = sorted(full_range - set(numeric_values))
		# print("Line no 258 : ", missing_numbers)
		series_format = get_series_number(data, series)
		# print("Line no 260 : ", series_format)

		converted_series = convert_to_series(missing_numbers, series_format, series)

		html = "<table class='table table-bordered'>"
		for item in converted_series:
			html += f"<tr><td>{item}</td></tr>"
		html += "</table>"
		
		return html


def convert_to_series(numbers, series_format, series):
	result = []
	
	# print("Line no 299 : ", series)
	# print("Line no 300 : ", series_format)
	# print("Line no 301 : ", numbers)
	if "#" in series:
		num_hashes = series.count('#')  
	else:
		num_hashes = 5
	# print("Line No 300 : ", num_hashes)
	for num in numbers:
		formatted_number = str(num).zfill(num_hashes)
		if "#" in series_format:
			hash_string = '#' * num_hashes
			final_series = series_format.replace(hash_string, formatted_number)
			result.append(final_series)
		else:
			result.append(series_format + formatted_number)

	return result

def get_series_number(doc, series):
	series_name=""
	_sentinel = object()    
	naming_series = series
	parts=naming_series.split('.')     
	today = frappe.utils.now_datetime()    

	for e in parts:
		# print("Line No 322 : ", doc)
		if not e:
			continue
		
		if e == "YY":
			series_name += today.strftime("%y")
		elif e == "MM":
			series_name += today.strftime("%m")
		elif e == "DD":
			series_name += today.strftime("%d")
		elif e == "YYYY":
			series_name += today.strftime("%Y")
		elif e == "WW":
			series_name += determine_consecutive_week_number(today)
		elif e == "timestamp":
			series_name += str(today)
		elif doc and (e.startswith("{") or doc.get(e, _sentinel) is not _sentinel):
			e = e.replace("{", "").replace("}", "")
			# print("Line No 308 :",e)
			# print("Line No 309 : ",doc.get(e))
			if doc.get(e):
				series_name += doc.get(e)
		elif method := has_custom_parser(e):
			series_name += frappe.get_attr(method[0])(doc, e)
		elif not e.startswith("#"):
			series_name += e
		elif e.startswith("#"):
			series_name += e

	# print("Line no 349 : ", series_name)
	return series_name
	#### Missing Voucher No ####

# @frappe.whitelist()
# def get_hns_parameters(doctype_name, global_mode = False):
# 	if doctype_name:

# 		# hns_parameters = frappe.db.get_all("Hns Parameters",filters={"doctype_name":doctype_name},fields=["name"],pluck="name")
# 		hns_parameters = frappe.db.get_all("Hns Parameters",or_filters={"doctype_name":doctype_name, "mode": "Global"},fields=["name"],pluck="name")
# 		grouped_result = frappe.db.get_all("Hns Parameters Item",filters={"parent":["in",hns_parameters]},fields=["name","parent as hns_parameters_name","parameter_name","parameter_value","description"])
# 		return  grouped_result
# 	else:
# 		return  {"error": "Invalid or missing doctype_name"}

@frappe.whitelist()
def get_hns_parameters(doctype_name, global_mode=False):
	if doctype_name:
		filters = {}
		if global_mode == "true" or global_mode is True:
			filters["mode"] = ['in',["Global","Doctype"]]
			# filters["mode"] = "Global"
			filters["doctype_name"] = ['in',["",doctype_name]]
		else:
			filters["doctype_name"] = doctype_name
		
		hns_parameters = frappe.db.get_all("Hns Parameters", filters=filters, fields=["name"], pluck="name")
		
		if not hns_parameters:
			return []
		grouped_result = frappe.db.get_all(
            "Hns Parameters Item",
            filters={"parent": ["in", hns_parameters]},
            fields=["name", "parent as hns_parameters_name", "parameter_name", "parameter_value", "description"]
        )
		return grouped_result
	else:
		return {"error": "Invalid or missing doctype_name"}

@frappe.whitelist()
def save_hns_parameters(child_tb):
	if isinstance(child_tb,str):
		child_tb = json.loads(child_tb)
	
	if child_tb:
		item_dict = defaultdict(list)
		
		for item in child_tb:
			item_dict[item.get("hns_parameters_name")].append({
				"name":item.get("name"),
				"parameter_value":item.get("parameter_value")
			})
  
		for i, j in item_dict.items():
			pdoc = frappe.get_doc("Hns Parameters", i)
			for k in pdoc.parameters:
				for m in j:
					if k.name == m.get('name') and str(k.parameter_value) != str(m.get('parameter_value')):
						k.parameter_value = m.get('parameter_value')
			pdoc.save()
			# 	print("Line No 350 : ", k.get('name'))
			# 	frappe.db.set_value("Hns Parameters Item",k.get('name'),"parameter_value",k.get("parameter_value"))
		return True
	else:
		return False
	

def get_accounting_ledger_preview(doc, filters):
	from erpnext.accounts.report.general_ledger.general_ledger import get_columns as get_gl_columns
	from erpnext.controllers.stock_controller import get_gl_entries_for_preview,get_columns,get_data
	gl_columns, gl_data = [], []
	fields = [
		"posting_date",
		"account",
		"debit",
		"credit",
		"against",
		"party_type",
		"party",
		"cost_center",
		"against_voucher_type",
		"against_voucher",
	]

	if doc.docstatus == 0:
		doc.docstatus = 1

		if doc.get("update_stock") or doc.doctype in ("Purchase Receipt", "Delivery Note"):
			doc.update_stock_ledger()
	
		doc.make_gl_entries()

	columns = get_gl_columns(filters)
	gl_entries = get_gl_entries_for_preview(doc.doctype, doc.name, fields)

	gl_columns = get_columns(columns, fields)
	gl_data = get_data(fields, gl_entries)

	return gl_columns, gl_data


@frappe.whitelist()
def get_hns_help_link():
	
	try:

		base_url = "https://hns-docs.frappe.cloud"
		api_login = f"{base_url}/api/method/login"
		payload = {"usr": "Administrator", "pwd": "hnsok@1234"}
		session = requests.Session()
		response = session.post(api_login, data=payload)
		data = []
		if response.status_code == 200:
			url = f'{base_url}/api/resource/Hns Documentation Index?fields=["name","document_link","extra_doctype","extra_report","show_in_doctypes","show_in_reports"]&amp;filters=[["disabled","=","0"]]'
			response = session.get(url)
			res_data = response.json()			
			if res_data:
				res_data = res_data.get("data")
				data = get_help_link_data(res_data)
			
		session.close()
		return data		
        
	except Exception:
		return []
	

def get_help_link_data(documentation_list):

	result = []
	for row in documentation_list:
		document_link = row.get("document_link", "")
		name = row.get("name", "")
		show_doctype = row.get("show_in_doctypes", "")
		if row.get("extra_doctype", ""):
			if row.get("extra_doctype", "").startswith(','):
				show_doctype = show_doctype + row.get("extra_doctype", "")
			else:
				show_doctype = show_doctype +','+ row.get("extra_doctype", "") if show_doctype else row.get("extra_doctype", "")
				
		doctypes = show_doctype.split(",") if show_doctype else []
		for doctype in doctypes:
			doctype = doctype.strip()
			if doctype:
				result.append({
					"url": document_link,
					"label": name,
					"link_doctypes": f"Form/{doctype}"
					})
					
					
		show_report = row.get("show_in_reports", "")
		if row.get("extra_report", ""):
			if row.get("extra_report", "").startswith(','):
				show_report = show_report + row.get("extra_report", "")
			else:
				show_report = show_report +','+ row.get("extra_report", "") if show_report else  row.get("extra_report", "") 
				
		reports = show_report.split(",") if show_report else []
		for report in reports:
			report = report.strip()
			if report:
				result.append({
					"url": document_link,
					"label": name,
					"link_doctypes": f"query-report/{report}"
					})
	# print("Line 502",result)
	return result

####Add Audit Detail#####
@frappe.whitelist()
def audit_system_update(reference_doctype,audit_type,audit_remark,audit_status,vno,action_remark=""):
    hns_audit_system = frappe.new_doc("Hns Audit System")
    hns_audit_system.reference_doctype = reference_doctype
    hns_audit_system.vno = vno
    hns_audit_system.audit_type = audit_type
    hns_audit_system.audit_remark = audit_remark
    hns_audit_system.action_remark = action_remark
    hns_audit_system.audit_status = audit_status

    hns_audit_system.insert()
    hns_audit_system.save()


@frappe.whitelist()
def print_format_attach_on_save(doctype,docname,print_format=None,letter_head=None):	

	if not print_format:
		print_format = "Standard"	

	print_format = print_format.split(",")

	for i in print_format:
		save_print_format(doctype,docname,i,letter_head)		
	
def save_print_format(doctype,docname,print_format,letter_head):
	try:
		
		if not (doctype and docname):
			return True
		
		pdf_content = frappe.get_print(doctype, docname, print_format,letterhead=letter_head, as_pdf=True)
			
		file_name = f"{print_format}_{doctype}_{docname}.pdf"
		file_name = frappe.scrub(file_name)
		
		existing_files = frappe.get_all("File",
            filters={
                "attached_to_doctype": doctype,
                "attached_to_name": docname,
                "file_name": file_name
            },fields=["name"])
			
		if existing_files:
			for file_doc in existing_files:
				frappe.delete_doc("File", file_doc.name, force=True)

		file_doc = frappe.get_doc({
       		"doctype": "File",
       		"file_name": file_name,
       		"attached_to_doctype": doctype,
       		"attached_to_name": docname,
       		"content": pdf_content,
       		"is_private": 0
   		})


		file_doc.save(ignore_permissions=True)		
			
		return True
	except Exception as e:
		frappe.throw(f"Error generating PDF: {str(e)}")
		return False	

@frappe.whitelist()
def wiki_login(usr, pwd):
	if frappe.db.exists("Hns WiKi User", usr):
		wdoc = frappe.get_doc("Hns WiKi User", usr)
		if pwd == wdoc.get_password("Password") and wdoc.disabled == 0:
			return True

##### 06-08-2025 : Hns Print Format Map in set Doctype filter #####
@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def set_doctype_filter(doctype, txt, searchfield, start, page_len, filters):
	doctype = "DocType"

	searchfields = frappe.get_meta(doctype).get_search_fields()
	searchfields = " or ".join(field + " like %(txt)s" for field in searchfields)
	
	return frappe.db.sql(
		"""select d.name 
			from `tabDocType` as d
			left join `tabDocField` as f on d.name=f.parent
			where f.fieldname='company' and f.options='Company'
			and d.istable=0
			and d.issingle=0	

			and ({key} like %(txt)s
				or {scond})
			{mcond}
			order by d.name		
		
		limit %(page_len)s offset %(start)s""".format(
			**{
				"key": f"d.{searchfield}",
				"scond": f"d.{searchfield}",
				"mcond": get_match_cond(doctype),
			}
		),
		{"txt": "%s%%" % txt, "_txt": txt.replace("%", ""), "start": start, "page_len": page_len},
	)

##### 06-08-2025 : Hns Print Format Map in set Doctype filter End #####

@frappe.whitelist()
def get_report_choice_names(mreport_name):
	filters = {
		"report_name": mreport_name,
		"enabled": 1
	}

	or_filters = []

	user = frappe.session.user
	user_doc = frappe.get_doc("User",user)
	user_role = [d.role for d in user_doc.roles]

	if not (
		user.startswith("hns.") or 
		user.startswith("hardnsoft.") or 
		user.startswith("client.admin") or 
		user.startswith("Administrator") or   
  		"System Manager" in frappe.get_roles() ## As per Discussion with SK sir dt. 17-04-2026 02:43 PM
	):
		or_filters.append(["allowed_user_list", "like", f"%{user}%"])
		role_filters = []
		for role in user_role:
			role_filters.append(['allowed_role_list', 'like', f'%{role}%'])
		
		or_filters.extend(role_filters)

	result = frappe.db.get_list(
		"Hns Report Choice Details",
		filters=filters,
		or_filters=or_filters,
		fields=["name", "report_name", "report_choice", "variant", "report_list_separator"],
		order_by="sort_order, variant",
		limit=0
	)
	return result


def is_irn_cancellable(doc):
	e_invoice_info = frappe.db.get_value(
		"e-Invoice Log",
		doc.irn,
		("is_generated_in_sandbox_mode", "acknowledged_on"),
		as_dict=True,
	)
	# convert string/datetime to python datetime
	if e_invoice_info:
		ack_dt = get_datetime(e_invoice_info.acknowledged_on)

		# add 1 day
		ack_plus_one_day = add_days(ack_dt, 1)

		# compare with now
		
		if ack_plus_one_day < now_datetime():
			return False
    
	return True

@frappe.whitelist()
def store_cancel_reason(doctype, name, reason):
    frappe.cache().set_value(
        f"cancel_reason::{doctype}::{name}",
        reason,
        expires_in_sec=300
    )
    
def on_sales_invoice_cancel(doc, method):
    key = f"cancel_reason::{doc.doctype}::{doc.name}"
    reason = frappe.cache().get_value(key)

    if reason:
        frappe.db.set_value(
            doc.doctype,
            doc.name,
            "custom_cancel_reason",
            reason,
            update_modified=False
        )
        frappe.cache().delete_value(key)

@frappe.whitelist()
def _get_gstin_info(gstin, *, doc=None, throw_error=True):
    gstin = validate_gstin(gstin)
    if not gstin:
        return frappe._dict()

    response = get_archived_gstin_info(gstin)

    if not response:
        try:
            if frappe.cache.get_value("gst_server_error"):
                return frappe._dict()

            response = PublicAPI(doc).get_gstin_info(gstin)
            frappe.enqueue(
                "india_compliance.gst_india.doctype.gstin.gstin.create_or_update_gstin_status",
                queue="long",
                response=get_formatted_response_for_status(response),
            )

        except Exception as exc:
            if isinstance(exc, GSPServerError):
                frappe.cache.set_value("gst_server_error", True, expires_in_sec=60)

            if throw_error:
                raise exc

            frappe.log_error(title="Failed to Fetch GSTIN Info", message=exc)
            frappe.clear_last_message()
            return frappe._dict()

    business_name = response.lgnm
    if response.ctb in TRADE_NAME_BUSINESS_TYPES and response.tradeNam:
        business_name = response.tradeNam

    gstin_info = frappe._dict(
        gstin=response.gstin,
        business_name=titlecase(business_name or ""),
        gst_category=GST_CATEGORIES.get(response.dty, ""),
        status=response.sts,
    )

    if permanent_address := response.get("pradr"):
        # permanent address will be at the first position
        all_addresses = [permanent_address, *response.get("adadr", [])]
        gstin_info.all_addresses = list(map(_get_address, all_addresses))
        gstin_info.permanent_address = gstin_info.all_addresses[0]

    return gstin_info