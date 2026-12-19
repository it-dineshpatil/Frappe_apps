import frappe
# from frappe.model.document import Document
import json

@frappe.whitelist()
def getcustdetail(info_name, data_query,customer,font,color,background,margs=None):
    # print("Line No 7 : ",frappe.session.user)
    role_doc = frappe.get_all("Has Role", {"parent":frappe.session.user, "parenttype":"User"}, ["role"], pluck="role")
    # print("Line no 09 : ", role_doc)

    results = ""
    if "%s" in data_query and margs is None:
        cust_name = customer
        cust_name = f'%{cust_name}%'
        # print("Line No 12 : ", data_query, cust_name)
        results = frappe.db.sql(data_query, (cust_name), as_dict=True)
    elif "%s" in data_query and margs is not None:
        cust_name = customer
        cust_name = f'%{cust_name}%'
        margs = json.loads(margs)
        for key,value in margs.items():
            mfld = "{"+key+"}"
            data_query = data_query.replace(mfld,str(value))
        # print("Line No 21 : ", data_query, cust_name)
        results = frappe.db.sql(data_query, (cust_name), as_dict=True)
    elif margs is not None:
        margs = json.loads(margs)        
        for key,value in margs.items():
            mfld = "{"+key+"}"
            data_query = data_query.replace(mfld,str(value))
            # print("Line No 28 : ",data_query)
        results = frappe.db.sql(data_query, as_dict=True)
    else:
        # print("Line No 31 : ",data_query)
        results = frappe.db.sql(data_query, as_dict=True)
    # print("Line No 33 : ",  results)
    # if margs is None:
    #     if "%s" in data_query:
    #         cust_name = customer
    #         cust_name = f'%{cust_name}%'
    #         # print("Line No 12 : ", data_query, cust_name)
    #         results = frappe.db.sql(data_query, (cust_name), as_dict=True)
    #     else:
    #         results = frappe.db.sql(data_query, as_dict=True)
    # else:
    #     if "%s" in data_query:
    #         cust_name = customer
    #         cust_name = f'%{cust_name}%'
    #         # print("Line No 21 : ", data_query, cust_name)
    #         results = frappe.db.sql(data_query, (cust_name), as_dict=True)
    #     else:
    #         margs = json.loads(margs)        
    #         for key,value in margs.items():
    #             mfld = "{"+key+"}"
    #             data_query = data_query.replace(mfld,str(value))
    #             print("Line No 28 : ",data_query)
    #         results = frappe.db.sql(data_query, as_dict=True)
    
    # width:fit-content; height: 50vh; overflow-y: scroll; display: block; overflow-x: scroll;
    return create_info_html(info_name,results,font,color,background)
    
@frappe.whitelist()
def create_info_html(info_name,results,font,color,background):
    role_doc = frappe.get_all("Has Role", {"parent":frappe.session.user, "parenttype":"User"}, ["role"], pluck="role")
    if isinstance(results, str):
        results = json.loads(results)
    if results:
        css = ""
        link_url = "/app/hns-info-display/"+info_name
        # print("Line no 60 : ",link_url)
        if len(results) > 10:
            css = "height: 50vh; overflow-y: scroll; display: block; width:fit-content;"
        else:
            css = "width:auto;"
        
        # data = """<table style='padding:5px; font-size:{}px; color:{}; background-color:{}; border-radius: 8px; border-style: hidden; box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; margin-bottom: 15px; {}'>""".format(font, color, background, css)
        # <div style="display:flex;">
        #     <div style="display:flex;">
        data = """<table style='padding:5px; font-size:{}px; color:{}; background-color:{}; {}'>""".format(font, color, background, css)

        data += """<thead>"""
        for index, row in enumerate(results):
            if index == 0:
                data += """<tr class="hrow-"""+str(index)+"""">"""
                sr_no = 0
                for row_index, item in enumerate(row):
                    sr_no += 1
                    if row_index == len(row) - 1:
                        if "System Manager" in role_doc:
                            data += """<th class="hcol-"""+str(sr_no)+"""" style="display:flex; border: 0px !important;">""" + item + """<a href='"""+link_url+"""' target="_blank" class="showicon"><i class="fa fa-share-square-o ficon"></i></a></th>"""
                        else:
                            data += """<th class="hcol-"""+str(sr_no)+"""">""" + item + """</th>"""
                    else:
                        data += """<th class="hcol-"""+str(sr_no)+"""">""" + item + """</th>"""
                data += """</tr>
                        </thead>
                        <tbody>"""

        for index1, row1 in enumerate(results, start=1):
            data += """<tr class="hrow-"""+str(index1)+"""">"""
            sr_no = 0
            for item1 in row1.values():
                sr_no += 1
                data += """<td class="hcol-"""+str(sr_no)+"""">""" + str(item1) + """</td>"""

            data += """</tr>"""

        data += """</tbody>
            </table>"""
        # </div>

        # if "System Manager" in role_doc:
        #     data += """<div style="display:flex; margin-left:-8px; margin-top:-5px;">
        #         <a href='"""+link_url+"""' target="_blank" class="showicon">
        #             <svg class="es-icon es-line ml-2 icon-xs" aria-hidden="true">
        #                 <use class="" href="#es-line-arrow-up-right"></use>
        #             </svg>
        #         </a>
        #     </div>"""
        
        # data += """</div>"""
    else:
        data = "<p>No data found</p>"

    # print("Line 37:",data)
    return data

@frappe.whitelist()
def get_child_table(document_type):	
    get_doc = frappe.db.sql(
			f"""
            select options
            from (
                    select options from `tabDocField`
                    where parent = '{document_type}'
                    and fieldtype='table'			

                    UNION ALL

                    select options from `tabCustom Field`
                    where dt = '{document_type}'
                    and fieldtype='table'			
                    
                ) a
                """,as_dict=1   
	        )
	

    c_list = []
    for i in get_doc:
        c_list.append(i.options)

    # print("Line 43",c_list)
    return c_list

@frappe.whitelist()
def get_all_detail(doctype,fieldname,customer,margs=None):
    # print("Line No 78 : ",margs)
    if doctype and fieldname:
        if frappe.db.exists("HNS Info Display", {"document_type":doctype,"event_field":fieldname,"enabled":1}):
            apply_onload = frappe.db.count("HNS Info Display", {"document_type":doctype,"event_field":fieldname,"apply_onload":1,"enabled":1})
            # print("Line No 83 : ", apply_onload)
            if apply_onload >= 1:
                final_data = []
                info_doc = frappe.db.get_all("HNS Info Display",{"document_type":doctype,"event_field":fieldname,"apply_onload":1,"enabled":1},["name","data_query","display_field","font_size","color","background_color"])
                # print("Line No 80:",info_doc)
                for i in info_doc:
                    info_name = i.name
                    targetValue = i.display_field
                    sqlquery = i.data_query
                    font = i.font_size or "13"
                    clor = i.color or "#000"
                    back_color = i.background_color or "#fff"
                    data = getcustdetail(info_name, sqlquery, customer, font, clor, back_color, margs)
                    final_data.append({
                        "data" : data,
                        "target" : targetValue
                    })
                if final_data:
                    return final_data
            else:
                # multi_res = frappe.db.count("HNS Info Display", {"document_type":doctype,"event_field":fieldname,"apply_onload":0,"enabled":1})
                # if multi_res > 1:
                #     info_doc = frappe.db.get_all("HNS Info Display",{"document_type":doctype,"event_field":fieldname,"apply_onload":0,"enabled":1},["name","data_query","display_field","font_size","color","background_color"])
                #     print("Line No 176:",info_doc)
                #     final_data = []
                #     for i in info_doc:
                #         info_name = i.name
                #         targetValue = i.display_field
                #         sqlquery = i.data_query
                #         font = i.font_size or "13"
                #         clor = i.color or "#000"
                #         back_color = i.background_color or "#fff"
                #         data = getcustdetail(info_name, sqlquery, customer, font, clor, back_color, margs)
                #         final_data.append({
                #             "data" : data,
                #             "target" : targetValue
                #         })
                #     if final_data:
                #         return final_data
                # else:
                info_doc = frappe.db.get_value("HNS Info Display",{"document_type":doctype,"event_field":fieldname,"enabled":1},["name","data_query","display_field","font_size","color","background_color"], as_dict=1)
                info_name = info_doc.name
                targetValue = info_doc.display_field
                sqlquery = info_doc.data_query
                font = info_doc.font_size or "13"
                clor = info_doc.color or "#000"
                back_color = info_doc.background_color or "#fff"
                data = getcustdetail(info_name, sqlquery, customer, font, clor, back_color, margs)
                if data:
                    return data + "|||" + targetValue
