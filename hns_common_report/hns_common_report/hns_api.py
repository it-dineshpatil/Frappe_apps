import frappe
import requests

@frappe.whitelist()
def generate_merge_trial_balance(company,from_date,to_date):
    doc = frappe.get_doc("Hns Merge Company Setting",company)
    print("Line No 7 : ", doc.get_password('api_secret'))
    token = f"token {doc.api_key}:{doc.get_password('api_secret')}"				
    web_usr = doc.site_url if doc.site_url[-1] == "/" else doc.site_url + '/'
    print("Line no 9 : ", web_usr)
    url = f"{web_usr}api/method/hns_common_report.hns_api.get_trial_balance_data"
    print("Line no 11 : ", url)
    try:        
        headers = {
            'Authorization': token,
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }

        params = {
            'company': company,
            'from_date': from_date,
            'to_date': to_date
        }
        # ,timeout=2500
        response = requests.get(url, headers=headers, params=params)
        print("Sent Request to:", response.url)
        print("Status Code:", response.status_code)
        if response.status_code == 200:
            try:
                response_data = response.json()
            except Exception:
                response_data = response.text

            return {"status": "True", "output": response_data}
        else:
            return {"status": "False", "output": response.text}
    except Exception as e:
        import traceback
        return {
            "status": "False",
            "message": f"{str(e)}",
            "traceback": traceback.format_exc()
        }


@frappe.whitelist()
def get_trial_balance_data(company,from_date,to_date):
    # report = frappe.get_doc("Report", "Trial Balance - HnsReport")
    # filters = {}
    # filters["filt_company"] = company
    # filters["filt_mode"] = "GL Account"
    # filters["filt_fdat"] = from_date
    # filters["filt_tdat"] = to_date
    # filters['filt_sort'] = "Group Wise"
    # filters["save_trbal_data"] = 1

    # columns, data = report.get_data(
    #     # limit=self.no_of_rows or 100,
    #     # user=self.user,
    #     filters=filters,
    #     as_dict=True,
    #     ignore_prepared_report=True,
    #     are_default_filters=False,
	# )
 
    # try:
    #     columns, data = report.get_data(
    #         filters=filters,
    #         as_dict=True,
    #         are_default_filters=False,
    #     )
    # except Exception as e:
    #     frappe.log_error(frappe.get_traceback(), "Error in get_trial_balance_data")
    #     return {"status": "False", "message": f"Error while fetching report data: {str(e)}", "data": None}

    trialdoc = frappe.db.get_value("Hns Trial Balance",{"company":company,"from_date":from_date,"upto_date":to_date},"name")
    # print("Line no 53 : ", trialdoc)
    trial_doc = frappe.get_doc("Hns Trial Balance",trialdoc)
    # print("Line no 55 : ", trial_doc)

    return {"status": "True","message":"Successfully Get Data","data":trial_doc}