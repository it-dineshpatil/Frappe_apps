# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt


import frappe
from frappe.model.document import Document
from frappe.utils import get_url, getdate, quote

class HnsUrlMaster(Document):
    
    def before_save(self):
        if self.url:
            url_split = self.url.split("/")
            base_url_combo = url_split[0] + "//" + url_split[2]
            base_url = get_url()
            
            if base_url_combo and base_url != base_url_combo:
                self.url = self.url.replace(base_url_combo, base_url, 1)
                
    def validate(self):
        condition =""
        msg = ""
        if self.group:
            condition = condition + f" and a.group = '{self.group}'"
            msg = msg + f" Group : {self.group} <br>"
        if self.s_group:
            condition = condition + f" and a.s_group = '{self.s_group}'"
            msg = msg + f" Sub Group : {self.s_group} <br>"
        if self.label:
            condition = condition + f" and a.label = '{self.label}'" 
            msg = msg + f" Label : {self.label}"
        # print ("line 14", condition)
        sql = f"""select a.group,a.s_group,a.label  
                    from `tabHns Url Master` as a
                    where 1=1 {condition}
                    and a.name !='{self.name}'
                """
        # print("line 38",sql)
        result = frappe.db.sql(sql)
        # print ("line 14", result)
        if result:
            frappe.throw(f"<b>Duplicate Tracking !!<br> {msg}")
        
@frappe.whitelist()
def get_url_master(user_name,group="",sub_group=""):
    name = user_name
    or_filters = []
    # filters = {}
    users = frappe.get_all(
        "User",
        filters={"enabled": 1},
        fields=["name", "email"]
    )
    privileged_users = {user["name"] for user in users if user["email"].startswith("hns.") or user["email"].startswith("erp.") or user["email"].startswith("admin")}
    
    filters = {"disable": 0}
        
    if name not in privileged_users:
        user_roles = frappe.get_roles()
        # or_filters = {
        #     "allowed_user_data": ["like", f"%{name}%"],
        #     "allow_role_data": ["in", f"%{user_roles}%"]
        # }
        or_filters.append(["allowed_user_data", "like", f"%{name}%"])
        for role in user_roles:
            or_filters.append(["allow_role_data", "like", f"%{role}%"])
    
    # print("line 40",filters)
    # print("line 41",or_filters)
    if group:
        if isinstance(group, list):
            filters["group"] = ["in", group]
        else:
            filters["group"] = group
        
    if sub_group:
        if isinstance(sub_group, list):
            filters["s_group"] = ["in", sub_group]
        else:
            filters["s_group"] = sub_group
    
    
    url_data = frappe.get_all(
        "Hns Url Master",
        filters=filters,
        or_filters=or_filters,
        fields=["url", "allowed_user_data", "label", "sub_group_name", "group_name", "attach", "description", "creation", "order","link_to","link_doctype"],
        order_by="`order` asc, creation asc"
    )
    # frappe.log_error(message=f"Data : {url_data} - Filters: {filters} - OR Filters: {or_filters}", title="URL Master Data")
    sub_group_details = {
            row["label"]: row for row in frappe.get_all(
                "Hns Url Sub Group Master",
                fields=["label", "sequence", "colors"]
            )
        }
    
    # for row in url_data:
    #     row.creation = getdate(row.creation)  

    # url_data.sort(key=lambda x: x.creation)  # Sort by date

    grouped_data = {}

    for row in url_data:
        grouped_data.setdefault(row.group_name, {}).setdefault(row.sub_group_name, []).append(row)
    html_links = ""
    first_group = True

    for group_name, sub_groups in grouped_data.items():
        # print("Line 51",sub_groups)

        html_links += '<div class="ce-block col-xs-12">'
        if not first_group:
            html_links += "<hr style='border-top: 2px solid #ccc; margin: 20px 0;'>"
        first_group = False  
        html_links += f"""
            <div class="ce-block__content">
                <div class="ce-header" data-placeholder="" style = "padding-bottom:10px;">
                    <span class="h4"><b>{group_name}</b></span>
                </div>
            </div>
            <div style="display: flex; flex-wrap: wrap; flex-direction: row;">"""
        sorted_sub_groups = sorted(
            sub_groups.items(),
            key=lambda item: sub_group_details.get(item[0], {}).get("sequence", float("inf"))
        )
        # max_labels = max(len(records) for records in sub_groups.values())
        max_labels = max(len(records) for _, records in sorted_sub_groups)

        for sub_group_name, records in sorted_sub_groups:
            is_multiple_records = len(records) > 1
            subgroup_class = "multiple-entries" if is_multiple_records else ""
            sub_group_color = sub_group_details.get(sub_group_name, {}).get("colors", "default")                
            color_mapping = {
                "green": "custom-green-bg",
                "purple": "custom-purple-bg",
                "yellow": "custom-yellow-bg",
                "pink": "custom-pink-bg",
                "default": "custom-default-bg"
            }

            if sub_group_color == "Auto":
                widget_class_map = {
                    "pending": "custom-pink-bg",
                    "sales": "custom-green-bg",
                    "purchase": "custom-purple-bg",
                    "stock": "custom-yellow-bg"
                }

                widget_class = next((cls for key, cls in widget_class_map.items() if key in sub_group_name.lower()), "default")
            elif sub_group_color == "Default":
                widget_class = "default"
            else:
                widget_class = color_mapping.get(sub_group_color.lower(), "default")

            background_mapping = {
                "custom-green-bg": "green-default",
                "custom-purple-bg": "purple-default",
                "custom-yellow-bg": "yellow-default",
                "custom-pink-bg": "pink-default",
                "default": "default"
            }
            widget_class_back = background_mapping.get(widget_class, "")

            widget_class_txt_clr = "text-white"
            if widget_class == "custom-pink-bg":
                widget_class_back = "pink-default"

            if widget_class == "custom-yellow-bg":
                widget_class_back = "yellow-default"

            if widget_class == "custom-purple-bg":
                widget_class_back = "purple-default"

            if widget_class == "custom-green-bg":
                widget_class_back = "green-default"

            if widget_class == "default":
                widget_class_back = "custom-default-bg" if widget_class == "default" else ""

            widget_class_txt_clr = "text-white"

            html_links += f"""
                <div class="ce-block col-xs-12 col-sm-6 col-md-4 {subgroup_class}" style="padding:0">
                    <div class="ce-block__content1" style="padding-right: 10px;padding-bottom: 15px;">
                        <div card_name="{sub_group_name}" class="box">
                            <div class="widget links-widget-box {widget_class}">
                                <div class="widget-head {widget_class_back} default1" style="display:block!important;">
                                    <div class="widget-label">
                                        <div class="widget-title" style = "display:block!important;padding: 5px;">
                                            <span class="ellipsis {widget_class_txt_clr}" title="{sub_group_name}" >{sub_group_name}</span>
                                        </div>
                                    </div>
                                </div>
                                <div class="widget-body" style ="padding-top: 10px;">"""

            for record in records:
                description = record.description if record.description else ""
                base_url = get_url()
                url = record.url
                if not url and record.link_doctype == "Report" and record.link_to:
                    url = f"{base_url}/app/query-report/{quote(str(record.link_to))}"
                html_links += f"""
                        <a href="{url}" class="link-item ellipsis onboard-spotlight " type="Link"
                        title="{description}" data-toggle="tooltip" target="_blank">
                            <span class="link-content ellipsis">
                                <span class="link-text" style = "color:black;"><b>{record.label}</b></span>
                                    <svg style="display: none;">
                                        <symbol id="es-line-arrow-up-right" viewBox="0 0 20 20">
                                            <path d="M5 19L19 5M19 5H9M19 5V15" stroke="black" stroke-width=1"/>
                                        </symbol>
                                    </svg>
                                    <svg width="10" height="10">
                                        <use href="#es-line-arrow-up-right"></use>
                                    </svg>
                            </span>
                        </a>"""

            for _ in range(max_labels - len(records)):
                html_links += f"""
                        <a class="link-item ellipsis onboard-spotlight {widget_class} empty-placeholder" style="visibility:hidden;">
                            <span class="link-content ellipsis">
                                <span class="link-text">&nbsp;</span>
                            </span>
                        </a>"""

            html_links += """</div>
                                <div class="widget-footer"></div>
                            </div>
                        </div>
                    </div>
                </div>"""

        html_links += """
                </div>
            </div>
        """ 

    return html_links
