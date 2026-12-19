import frappe
import re
import json

@frappe.whitelist()
def ask_ai_query(ask_ai):
    from hns_common.ai.groq import GroqClient
    groq_client = GroqClient()
    sql = groq_client.groq_ai(ask_ai)    
    return sql
    
@frappe.whitelist()
def execute_query(query):
    # print("line 555555555", query)

    if not query or not query.strip().lower().startswith("select"):
        frappe.throw("Only SELECT queries are allowed")
        return []

    ai_flag = False
    if frappe.db.exists("DocType", "Hns AI Setting"):
        # Get the Hns AI Setting document
        if frappe.db.exists("Hns AI Setting", "Groq"):
            try:
                from hns_common.ai.groq import GroqClient
                groq_client = GroqClient()                
                # Access the field metadata from the AI setting
                sql = groq_client.get_field_metadata(query)
                sql = sql.split(";")
                sql_query = sql[0].strip()
                field_dict = json.loads(sql[1].strip())
                fin_query = f"""SELECT ifnull(parent,SUBSTRING(c.TABLE_NAME,4)) as parent,ifnull(fieldname,COLUMN_NAME) as fieldname,ifnull(fieldtype,"Data") as fieldtype,options,label
                    from ({sql_query}) c
                    inner join (
                    select parent,fieldname,fieldtype,options,label from `tabDocField`
                    union all
                    select dt as parent,fieldname,fieldtype,options,label from `tabCustom Field`
                    ) a on a.fieldname=c.COLUMN_NAME and c.TABLE_NAME=concat('tab',a.parent)
                """           
                q_field = frappe.db.sql(fin_query,as_dict=1)
                # frappe.log_error(f"AI Metadata Extraction Query: 41", f"{field_dict}\n{q_field}")
                mDict = {}
                for i in q_field:
                    if field_dict.get(i.get("fieldname")):
                        i["q_field"] = field_dict.get(i.get("fieldname"))
                        mDict[i.get("q_field")] = i
                        print(mDict)    
                columns = []
                for k, v in field_dict.items():
                    if mDict.get(v):
                        field_det = mDict.get(v)
                        columns.append({
                            "show": 0,
                            "is_filter": 0,
                            "label": field_det.get('label') or v,                     
                            "field": field_det.get('q_field') or v,
                            "field_type": field_det.get('fieldtype') or "Data",
                            "option": field_det.get('options') or "",
                            "doctype":field_det.get('options') if field_det.get('fieldtype')=="Link" else "",
                            "width":100,
                            "precision" :0 if field_det.get('fieldtype') not in ['Float','Int','Currency'] else 2
                        })
                    else:
                        columns.append({
                            "show": 0,
                            "is_filter": 0,
                            "label": v,                     
                            "field": v,
                            "field_type": "Data",
                            "option": "",
                            "doctype":"",
                            "width":100,
                            "precision" :0
                        })
                ai_flag = True
                return columns
            except Exception as e:
                frappe.log_error("AI Metadata Extraction Error",frappe.get_traceback())
                frappe.msgprint(f"AI Metadata Extraction Error: {str(e)}")
                columns = []
            # return columns
    
    if not ai_flag:        
        columns = []
        
        data = frappe.db.sql(query, as_dict=True)                
        col = list(data[0].keys()) if data else []
        
        for i in col:
            columns.append({
                "show": 0,
                "is_filter": 0,
                "label": i,                     
                "field": i,
                "field_type": "Data",
                "option": "",
                "doctype":"",
                "width":100,
                "precision" :0
            })
        # print("line 11", columns)
        return columns
  


@frappe.whitelist()
def generate_report(table_data, report_name="Dynamic Report"):
    filters = []
    table_data = frappe.parse_json(table_data)

    for row in table_data:
        if row.get("is_filter") == 1:
            fieldname = row.get("field") or row.get("fieldname")
            label = row.get("label") or fieldname
            fieldtype = row.get("field_type") or row.get("fieldtype") or "Data"

            filt = {
                "fieldname": fieldname,
                "label": label,
                "fieldtype": fieldtype,
            }

            # default value
            if row.get("default") is not None:
                filt["default"] = row.get("default")

            # Link and MultiSelectList type
            if fieldtype in ["Link", "MultiSelectList"]:
                doctype = row.get("doctype") or row.get("option")

                if doctype:
                    filt["options"] = doctype

                    if fieldtype == "MultiSelectList":
                        filt["get_data"] = f"frappe.db.get_link_options('{doctype}', txt)"


            # Select type
            if fieldtype == "Select" and row.get("option"):
                filt["options"] = row.get("option").split("\n")

            filters.append(filt)

    filters.append({
        "fieldname": "filt_repo_choice",
        "label": "Select Grouping For Chart",
        "fieldtype": "Autocomplete",
        "options": "hns.report.get_report_choice_options()",
        "reqd": 1
    })

    js_filters = []
    for f in filters:
        # print("line 179",f.items())
        parts = []
        for k, v in f.items():
            if k == "label":
                parts.append(f'            {k}: __("{v}")')

            elif k == "get_data":
                parts.append(
                    f'''            {k}: function (txt) {{
                return {v};           
            }}'''
                )

            elif k == "options" and isinstance(v, str) and v.startswith("hns.report."):
                parts.append(f'            {k}: {v}')

            elif isinstance(v, list):
                opts = ", ".join([f'"{opt}"' for opt in v])
                parts.append(f'            {k}: [{opts}]')

            else:
                parts.append(f'            {k}: "{v}"')

        js_filters.append("{\n" + ",\n".join(parts) + "\n        }")

    # final JS code string
    js_code = '''
        frappe.query_reports["{report_name}"] = {{
            "filters": [
                {filters}
            ],
            onload: function (report) {{
                hns.report.report_choice(report,"filt_repo_choice");
            }},
            formatter: function(value, row, column, data, default_formatter) {{
                return hns.report.default_formatter(value, row, column, data, default_formatter);
            }}
        }};
    '''.format(
        report_name=report_name,
        filters=",\n        ".join(js_filters)
    )


    return js_code


@frappe.whitelist()
def generate_py_report(query, table_data):
    table_data = frappe.parse_json(table_data)
    # query = query.replace("limit 1","")
    from hns_common.ai.groq import GroqClient
    groq_client = GroqClient()                
    # Access the field metadata from the AI setting
    ai_sql = None
    if groq_client.ai_setting:
        ai_sql = groq_client.hns_func_add_in_query(query)
    # frappe.log_error(message=ai_sql, title="AI Modified SQL")
    extra_filter = f"""
{"".join([f"{{whr_{row.get('field') or row.get('fieldname')}}}" for row in table_data if row.get("is_filter") == 1])}
{{preset_filters}} 
{{custom_filters}}
    """
    if ai_sql:      
        ai_sql = ai_sql.replace("{select_block}","{hns.set_additional_fields(filters.filt_repo_choice,frappe.form_dict.report_name)}")                      
        ai_sql = ai_sql.replace("{where_block}",extra_filter)
        sql_query = f"""
{ai_sql}
        """                   
    else:
        frappe.log_error(message=f"{extra_filter}", title="AI Modified SQL Inside If 229")
        sql_query = f"""
{query}
WHERE 1=1 
{extra_filter}
        """      
        
    def extract_sql_alias_map(sql):
        field_alias_map = {}

        select_match = re.search(
            r"select\s+(.*?)\s+from",
            sql,
            re.IGNORECASE | re.DOTALL
        )

        if not select_match:
            return field_alias_map

        select_part = select_match.group(1)

        for col in select_part.split(","):
            col = col.strip()

            col = re.split(r"\s+as\s+", col, flags=re.IGNORECASE)[0]

            if "." in col:
                alias, field = col.split(".", 1)
                field_alias_map[field.strip()] = alias.strip()

        return field_alias_map

    table_alias_map = extract_sql_alias_map(query)

    # print("line 264",table_alias_map)
    # print("line 265",field_alias_map)
    whr_blocks = []
    for row in table_data:
        if row.get("is_filter") == 1:
            fieldname = row.get("field") or row.get("fieldname")
            fieldtype = row.get("field_type") or "Data"
            
            alias = table_alias_map.get(fieldname)
            # print("line 290",alias)
            sql_field = f"{alias}.{fieldname}" if alias else fieldname
            # print("line 292",sql_field)
            
            # MultiSelect / List
            if fieldtype in ["MultiSelectList", "MultiSelect"]:
                whr_blocks.append(f"""
mfilt_{fieldname} = filters.{fieldname}
whr_{fieldname} = ""
if mfilt_{fieldname}:
    vals = ", ".join([f"'{{v}}'" for v in mfilt_{fieldname}])
    whr_{fieldname} = f" and {sql_field} IN ({{vals}})"
                """)
            # Date
            elif fieldtype == "Date":
                whr_blocks.append(f"""
mfilt_{fieldname} = filters.{fieldname}
whr_{fieldname} = f" and {sql_field} = '{{mfilt_{fieldname}}}'" if mfilt_{fieldname} else ""
                """)

            # Normal fields (Data, Link, Select, etc.)
            else:
                whr_blocks.append(f"""
mfilt_{fieldname} = filters.{fieldname}
whr_{fieldname} = f" and {sql_field} = '{{mfilt_{fieldname}}}'" if mfilt_{fieldname} else ""
                """)

    whr_block = "\n".join(whr_blocks)
    
    col_defs = []
    for col in table_data:

        label = col.get("label") or col.get("field")
        fieldname = col.get("field")
        fieldtype = col.get("field_type") or "Data"
        if fieldtype in ["MultiSelectList", "Select"]:
            fieldtype = "Data"
            
        width_arg = f",width='{col.get('width')}'" if col.get("width") else ""
        # align = "right" if fieldtype in ["Int", "Float", "Currency"] else "left"
        align_arg = ",align='right'" if fieldtype in ["Int", "Float", "Currency"] else ""
        show_arg = ",show_column=0" if not col.get("show") else ""
        # precision_arg = ",precision=0" if not col.get("precision") else ""
        if col.get("precision") is not None:
            precision_arg = f",precision={col.get('precision')}"
        elif fieldtype in ["Float", "Currency"]:
            precision_arg = ",precision=2"
        # else:
        #     precision_arg = ",precision=0"
        option_arg = f",options='{col.get('option')}'" if fieldtype == "Link" else ""
        col_defs.append(
            f"col_string = col_string + hns.set_df_column("
            f"fieldname='{fieldname}',label='{label}',fieldtype='{fieldtype}'"
            f"{align_arg}{width_arg}{precision_arg}{option_arg}{show_arg})"
        )

    col_block = "col_string = []\n" +"\n".join(col_defs)

    py_code = f'''
{whr_block}

preset_filters = hns.set_preset_filters(
    filters.filt_repo_choice,
    frappe.form_dict.report_name
)

custom_filters = hns.add_custom_filters(
    frappe.form_dict.report_name,
    filters
)

# ----------------- SQL Query -----------------
sql =  f"""
{sql_query} 
"""

report_data = frappe.db.sql(sql, filters, as_dict=True)
hns.show_report_query(frappe.form_dict.report_name,sql)
# ----------------- Columns -------------------
{col_block}

result  = hns.gen_report(report_data,frappe.form_dict.report_name,filters.filt_repo_choice,col_string)

data = result
    '''
    return py_code


# WHERE 1=1 
# {"".join([f"{{whr_{row.get('field') or row.get('fieldname')}}}" for row in table_data if row.get("is_filter") == 1])}
# {{preset_filters}} 
# {{custom_filters}} 