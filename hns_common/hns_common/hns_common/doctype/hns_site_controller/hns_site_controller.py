# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import requests
import frappe
from frappe.model.document import Document
import json

from frappe.utils import get_url

API_KEY = frappe.conf.get("key")
API_SECRET = frappe.conf.get("secret")
TEAM = frappe.conf.get("team")

BASE_URL = "https://cloud.frappe.io/api/method"

HEADERS = {
	'Authorization': f"token {API_KEY}:{API_SECRET}",
	'X-Press-Team': frappe.conf.get("team"),
	'Content-Type': 'application/json'
}

class HnsSiteController(Document):
	pass

@frappe.whitelist(allow_guest=True)
def get_client_details(site_url=frappe.utils.get_url()):
	site_url = site_url or frappe.form_dict.get("site_url")
	if not site_url:
		frappe.throw("Missing site_url")
    
	site_exists = frappe.db.exists("Hns Site Controller", {"site_url": site_url})
	if not site_exists:
		return []

	client_detail = frappe.db.sql("""
					SELECT
						a.action_mode,a.activation_date,a.message_1,a.delay_1
						,a.message_2,a.delay_2,a.message_3,a.delay_3,a.action_remark
						,a.status,DATEDIFF(CURDATE(), a.activation_date) AS days
						,case when DATEDIFF(CURDATE(), a.activation_date) BETWEEN 0 AND a.delay_1 THEN a.message_1
							when DATEDIFF(CURDATE(), a.activation_date) > a.delay_1 AND DATEDIFF(CURDATE(), a.activation_date) <= a.delay_2 THEN a.message_2
							when DATEDIFF(CURDATE(), a.activation_date) > a.delay_2 THEN a.message_3
							else null end as current_message
						,case when a.action_mode = 'Display' then 'blue'
							when a.action_mode = 'Warn' then 'red'
							when a.action_mode = 'Block' then 'orange'
							else null end as color
					FROM `tabHns Site Controller Details` a
					inner join `tabHns Site Controller` b on b.name = a.parent
					where b.site_url = %s and b.disable = 0
					and a.status = 'Active' and a.activation_date <= CURDATE()
				""",(site_url,),as_dict=True)
	# frappe.log_error("40",client_detail)
	return client_detail

@frappe.whitelist(allow_guest=True)
def get_module(user=frappe.session.user,site_url=frappe.utils.get_url()):
    
	site_url = site_url or frappe.form_dict.get("site_url")
	if not site_url:
		frappe.throw("Missing site_url")
    
	site_exists = frappe.db.exists("Hns Site Controller", {"site_url": site_url})
	if not site_exists:
		return {}

	module_det = dict(frappe.db.sql("""
		select d.module,case when d.start_date <= CURDATE() and d.end_date >= CURDATE() then d.licence_no else "expired" end as licence_no
  		from `tabHns Site Controller` s
		inner join `tabHns Site Module Controller Details` d on s.name=d.parent
		where s.site_url = %s 
		and d.user = %s
  		and s.disable = 0
    """,(site_url,user),as_dict=False))
	return module_det or {}


@frappe.whitelist(allow_guest=True)
def get_doctype_module_permission():
    
	site_url = frappe.utils.get_url()
	data = dict(frappe.db.sql("""
		select d.doc_type data, d.message
		from `tabHns Site Controller` s
		inner join `tabHns Site Controller Permission` d on s.name=d.parent
		where s.site_url = %s
		and d.doc_type is not null

		union all

		select d.module data, d.message
		from `tabHns Site Controller` s
		inner join `tabHns Site Controller Permission` d on s.name=d.parent
		where s.site_url = %s
		and d.doc_type is null 
		and d.module is not null
	""",(site_url, site_url),as_dict=False))
	
	return data or {}


def check_api_credential():
	if not API_KEY or not API_SECRET:
		frappe.msgprint("Api Key Not Found,  Add API Key")

	if not TEAM:
		frappe.msgprint("Team not found,  Add team")
  
@frappe.whitelist()
def get_client_details_list(site_url):
	api_url = "https://hnsacc.frappe.cloud/api/method/hns_common.hns_common.doctype.hns_site_controller.hns_site_controller.get_client_details"
	response = requests.get(api_url, params={"site_url": site_url},timeout=5)
 
	if response.status_code != 200:
		frappe.log_error(f"Error in get_client_details_list API", f"Status Code: {response.status_code}\n Response: {response.text}")
		return {"message": [], "error": f"Error in get_client_details_list API: {response.status_code}\n{response.text}"}
  
	return response.json()

def site_access(site_url):
	status_code,response_text = action("login",site_url)
	if status_code:
		return json.loads(response_text).get("message").get("sid")
	else:
		return ""

def local_cloud(doc,user):
	base_url = doc.site_url
	url = f"{base_url}/api/method/login"
	payload = {"usr": doc.user_name, "pwd": doc.get_password("password")}
	session = requests.Session()
	response = session.post(url, data=payload)
	if response.status_code == 200:
		payload = {
			"enabled": 0,    			
		}       
		url = f"{doc.site_url}/api/resource/User/{user}"
		res = session.put(url, json=payload)
		return res
	
	else:
		frappe.msgprint(f"{response.status_code}:{response.text}","Login failed:") 
		return ""

def frappe_cloud(site_url,user):
	base_url = site_url

	base_url = base_url.replace("https://","").replace("http://","")
 
	sid = site_access(base_url)

	if not sid: return ""

	cookies = {
		"sid": sid,
	}

	payload = {
		"enabled": 0,
	}
	url = f"{site_url}/api/resource/User/{user}"
	return requests.put(url, json=payload,cookies=cookies)    
 
@frappe.whitelist()
def disabled_user(site_list,user):
	success = []	
	unsuccess = []	
	
	if isinstance(site_list,str):
		site_list = json.loads(site_list)
	
	total_site = len(site_list) 
	# for i in site_list:     
	for index, i in enumerate(site_list, start=1):     
		doc = frappe.get_doc("Hns Site Controller",i)
		frappe.publish_progress(index / total_site * 100, title=("Disable User"),description=doc.site_url)
		# print("Line 129 ",doc.site_url)
		if not doc.user_name:
			res = frappe_cloud(doc.site_url,user)
		else:
			res = local_cloud(doc,user)
   
		# print("Line 134",res.status_code)
		if not res:
			unsuccess.append(doc.site_url)
		elif res.status_code == 200:
			success.append(doc.site_url)
		elif res.status_code != 200:
			frappe.log_error(f"Site Controler:{doc.site_url}",f"{res.status_code}:\n{str(res.json())}","Hns Site Controller",doc.name)
			unsuccess.append(doc.site_url)
		else:
			unsuccess.append(doc.site_url)
	# print("139",success,unsuccess)
	return f"Successfully disabled:\n<b>{success}</b><br>Failed to disabled:\n<b>{unsuccess}</b>"

def action(method,site_url):
    
	check_api_credential()
 
	url = f"{BASE_URL}/press.api.site.{method}"
	payload = json.dumps({
		"name": site_url
	})	

	response = requests.post(url, headers=HEADERS, data=payload)
	if response.status_code == 200:
		return True,response.text
	else:
		frappe.log_error("Frappe Cloud Error",f"URL : {url}\nSite : {site_url}\nError : \n{response.status_code}:{response.text}")
		return False,{}


@frappe.whitelist()
def check_active_site(site_url):    
	
	status_code,response_text = action("get",site_url) 	

	if status_code:
		if json.loads(response_text).get("message").get("status") == "Active":
			return True
		else:
			return False
	else:
		return False

@frappe.whitelist()
def action_site(method,site_url):
    
	status_code,response = action(method.lower(),site_url)
	if status_code:
		frappe.msgprint(f"{method} Site Successfully","Success",indicator="green")
		return True
	else:
		frappe.msgprint(f"Error in {method} Site Api","Error",indicator="read")
		return False