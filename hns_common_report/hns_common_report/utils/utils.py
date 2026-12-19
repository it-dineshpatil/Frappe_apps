import frappe
from frappe.utils import add_days, today,time_diff_in_seconds,get_datetime
from frappe.utils import get_url

@frappe.whitelist()
def get_dashboard_master(dashboard_name,dashboard_type,name= "",dashboard_id=None,dashboard_detail_id=None):

	if name:
		dashboard_name = frappe.get_value("Hns Dashboard Master",name,["dashboard_name"])
		dashboard_name = "'"+dashboard_name +"'"

	conditions = ""
	if dashboard_id:
		conditions += f" and h.name='{dashboard_id}'"
	if dashboard_detail_id:
		conditions += f" and d.name='{dashboard_detail_id}'"

	sql = f"""
		select h.*,d.*,c.css_text,
		row_number() over (partition by h.name order by h.sort_order,d.idx) as row_idx 
			from `tabHns Dashboard Master` h
				inner join `tabHns Dashboard Master Details` d on h.name=d.parent
				left join `tabHns CSS Master` c on c.name=d.css
			where h.dashboard_name in ({dashboard_name})
				and h.dashboard_type = '{dashboard_type}'
				and h.inactive = 0
				{conditions}
		order by h.sort_order,d.idx
	""".format(conditions = conditions)
	print("Line No 30 : ", sql)
	# frappe.msgprint(sql)
	dashboard_master_data = frappe.db.sql(sql, as_dict=True)
	print("Line No 32 : ", dashboard_master_data)
	#frappe.msgprint(msg=f"data-32 = {dashboard_master_data}",title='debug' )
	return dashboard_master_data


def user_daily_entry_time_analysis():	
	
	where_date =  f" and  left(creation,10) = '{add_days(today(), -1)}' and name not in (select document_number from `tabHns Data Entry Timing Log`) "

	final_sql = ''
	final_sql = final_sql+  " select 'Delivery Note' doctype,'' as document_sub_type,name, creation, owner, custom_total_pcs,total_qty \
							from `tabDelivery Note` where 1=1 " +where_date
	final_sql = final_sql+   " union all select 'Sales Invoice' doctype,'' as document_sub_type,name, creation, owner, custom_total_pcs,total_qty \
							from `tabSales Invoice` where 1=1 " +where_date
	final_sql = final_sql+   " union all select 'Purchase Receipt' doctype,'' as document_sub_type,name, creation, owner,0 as custom_total_pcs, total_qty \
							from `tabPurchase Receipt` where 1=1 " +where_date
	final_sql = final_sql+   " union all select 'Purchase Invoice' doctype,'' as document_sub_type,name, creation, owner,0 as custom_total_pcs,  total_qty \
							from `tabPurchase Invoice` where 1=1 " +where_date
	final_sql = final_sql+   " union all select 'Payment Entry' doctype,payment_type as document_sub_type,name, creation, owner,0 as custom_total_pcs,0 as  total_qty \
							from `tabPayment Entry` where 1=1  " +where_date
	final_sql = final_sql+   " union all select 'JV : '+voucher_type as  doctype,'' as document_sub_type,name, creation, owner,0 as custom_total_pcs,0 as  total_qty \
							from `tabJournal Entry` where 1=1  " +where_date

	final_sql = final_sql+ " order by owner,creation,doctype "
							
	#----------- New Doctype Add here 2 of 2
	det_report_data = frappe.db.sql(final_sql, as_dict=True)

	ln=0
	nxtm=''
	for row in det_report_data :
		if ln>0 :
			row.update({'next_creation':nxtm})
		else :
			row.update({'next_creation':row.get('creation')})

		time_diff= row.get('creation')-row.get('next_creation')
		start_time = get_datetime(row.get('next_creation')).strftime("%H:%M:%S")
		end_time = get_datetime(row.get('creation')).strftime("%H:%M:%S")

		t_d_s = time_diff_in_seconds(row.get('creation'),row.get('next_creation'))
		t_d_m = t_d_s/60 if t_d_s else 0
		row.update({'td_secs':t_d_s})  
		row.update({'td_mins':t_d_m})  

		row.update({'start_time':start_time})    
		row.update({'end_time':end_time})

		mcreation_date = row.get('creation')
		row.update({'tm_diff':time_diff,'creation_date':mcreation_date})		
											
		nxtm=row.get('creation')    
		ln=ln+1
		
	report_data = det_report_data	
	
	mdoctype = "Hns Data Entry Timing Log"
	for row in report_data :
		user = '' if not row.get('owner') else row.get('owner')
		if user != '' :
			attn_doc = frappe.get_doc({
					"doctype": mdoctype,    
					"document_type":row.get('doctype'),
					"document_sub_type":row.get('document_sub_type'),
					"document_number":row.get('name'), 
					"total_qty":row.get('total_qty'),
					"total_pcs":row.get('custom_total_pcs'),
					"time_diff_hms":row.get('tm_diff'), 
					"start_time":row.get('start_time'), 
					"end_time":row.get('end_time'), 
					"previous_entry":row.get('next_creation'), 
					"this_entry":row.get('creation'),
					"creation_date": row.get('creation'),
					"user_id":row.get('owner'), 
					"time_diff_seconds":row.get('td_secs'),
					"time_diff_minutes":row.get('td_mins'),
				})
			###attn_doc.insert()
			attn_doc.save()

@frappe.whitelist()
def report_execute_query(sql):
    # from hns_common.ai.groq import GroqClient
	# groq_client = GroqClient()
 
	report_data = frappe.db.sql(sql, as_dict=True)
	return report_data

@frappe.whitelist()
def get_password():
	admin_password = "terabap"
	return admin_password

@frappe.whitelist()
def data_trim_password():
	admin_password = "terabap"
	return admin_password


@frappe.whitelist()
def auto_disable():
	email_account = frappe.db.get_all("Email Account", or_filters={"default_outgoing": 1, "default_incoming": 1}, fields=["name","enable_incoming","default_incoming","enable_outgoing","default_outgoing"])
	frappe.db.set_single_value("GST Settings","sandbox_mode", 1)
	frappe.db.set_single_value("Google Drive", "enable", 0)
 
	if email_account:
		for email in email_account:
			if email["enable_incoming"] == 0 and email["default_incoming"] == 0 and email["enable_outgoing"] == 0 and email["default_outgoing"] == 0:
				continue
			frappe.db.set_value("Email Account", email["name"], {"enable_incoming": 0,"default_incoming": 0,"enable_outgoing": 0,"default_outgoing": 0})
 
	info_robot = frappe.db.get_all("Hns Info Robot",{"enabled":1},["name"])
	if info_robot:
		for data in info_robot:
			doc = frappe.get_doc("Hns Info Robot",data["name"])
			doc.enabled = 0
			doc.save(ignore_permissions=True)
   
   
	notifications = frappe.db.get_all("Notification",{"enabled":1},["name"])
	if notifications:
		for data in notifications:
			doc = frappe.get_doc("Notification",data["name"])
			doc.enabled = 0
			doc.save(ignore_permissions=True)
   
	if "HNS Whatsapp" in frappe.get_installed_apps():
		whatsappData = frappe.db.get_all("HNS Whatsapp Message Rule",{"enable":1},["name"])
		if whatsappData:
			for data in whatsappData:
				frappe.db.set_value("HNS Whatsapp Message Rule",data["name"],"enable",0)
	frappe.msgprint("Validate HSN/SAC Code in Sales Items and Transactions Enabled In GST Setting And Email Account Disabled successfully")
  
  
frappe.whitelist()
def disable_automations():
	if frappe.db.table_exists("Hns System Parameter"):
		system_parameter = frappe.db.get_single_value("Hns System Parameter", "live_site")

		current_site = get_url().rstrip("/")

		if system_parameter and current_site != system_parameter:
			auto_disable()