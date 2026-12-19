frappe.ui.form.on('Report', {
    onload: function (frm) {
        let report_script_field = frappe.meta.get_docfield("Report", "example", frm.doc.name);
        if (report_script_field) {
            old_desc = report_script_field.options
            new_description = `<br><br>
            <b>Step 1  </b> 
            <b> Set Filters :- </b> <br>
            <b> 1) Multiselect Filter :- </b> <br>
            &emsp;mfilt_customer = filters.customer <br>
            &emsp;if mfilt_customer: <br>
            &emsp;&emsp;customer = ", ".join([f"'{code}'" for code in mfilt_customer])<br>
            &emsp;&emsp;where_customer =  f" and  a.pty_code IN ({customer})" if mfilt_customer else ""<br>
            <b>2) Date Filter :- </b><br>
            &emsp;mfilt_fdat = filters.from_date<br>
            &emsp;mfilt_tdat = filters.to_date<br>
            &emsp;where_fdate =  f" and  a.transaction_date  >= '{mfilt_fdat}'" if mfilt_fdat else ""<br>
            &emsp;where_tdate =  f" and  a.transaction_date  <= '{mfilt_tdat}'" if mfilt_tdat else ""<br><br>
            <b>Step 2  </b>
            <b> SQL Query :- </b><br>
            sql_query = <br>
            &emsp;'Select a.customer_name as customername,`+"\\"+`<br>
            &emsp;a.chal as challan,`+"\\"+`<br>
            &emsp;(a.gmts_desp - a.mts_desp)/a.gmts_desp *100 as shortage '+hns.set_additional_fields(filters.filt_repo_choice,frappe.form_dict.report_name)+' `+"\\"+`<br>
            &emsp;from tabGrey Inward as a `+"\\"+` <br>
            &emsp;where 1=1'+where_fdate + where_tdate + where_customer  + hns.set_preset_filters(filters.filt_repo_choice,frappe.form_dict.report_name)+' `+"\\"+`<br>
            &emsp;hns.add_custom_filters(frappe.form_dict.report_name,filters)<br>
            report_data = frappe.db.sql(sql_report_tds_data, as_dict=True); <br>
            hns.show_report_query(frappe.form_dict.report_name,sql_query)<br><br>
            <b>Step 3  </b>
            <b> Generate Default Report Choice :- </b><br>
            col_string = []<br>
            col_string = hns.set_df_column("date","Date","Data",'left',150)<br>
            col_string = col_string+hns.set_df_column("challandate","Chln Dt.","Date",'left',150)<br>
            col_string =col_string+hns.set_df_column("balgpcs","B.Taka","Int",'right',100)<br>
            col_string =col_string+hns.set_df_column("balgmts","B.Meter","Float",'right',120)<br>
            col_string =col_string+hns.set_df_column("customername","Customer","Link",'left',120,0,"Customer")<br><br>
            fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1<br>
            <b>Example :</b><br>col_string =col_string+hns.set_df_column(fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1,ar_index=1)<br>
            <b>Note :</b> If ar_index = 0 The Column Entry Is Not Saved In Report Choice
            <br><br>
            result  = hns.gen_report(report_data,frappe.form_dict.report_name,filters.filt_repo_choice,col_string)<br>
            data = result<br><br>
            ----------------------------------------------------------------------------------------------------------------------------------------------------<br>
            <b>JavaScript :- </b><br>
            ----------------------------------------------------------------------------------------------------------------------------------------------------<br><br>
            frappe.query_reports["Report Name"] = {<br>
            &emsp;"filters": [<br>
                &emsp;&emsp;{<br>
                    &emsp;&emsp;&emsp;fieldname: "filt_doctype",<br>
                    &emsp;&emsp;&emsp;label: "Doc Type",<br>
                    &emsp;&emsp;&emsp;fieldtype: "Link",<br>
                    &emsp;&emsp;&emsp;options: "DocType", <br>
                    &emsp;&emsp;&emsp;reqd: 1,<br>
                    &emsp;&emsp;&emsp;default: "Account",<br>
                    &emsp;&emsp;&emsp;get_query : function() {<br>
                        &emsp;&emsp;&emsp;&emsp;return {<br>
                            &emsp;&emsp;&emsp;&emsp; "filters" : [{<br>
                                &emsp;&emsp;&emsp; &emsp;"name" : ["in", ["Account","Customer","Supplier","Employee"]] <br>
                            &emsp;&emsp;&emsp;&emsp;&emsp; &emsp; }]<br>
                        &emsp;&emsp;&emsp;&emsp;&emsp; }<br>
                    &emsp;&emsp;&emsp;&emsp;}   <br>         
                &emsp;&emsp;},<br>
                &emsp;&emsp;{<br>
                    &emsp;&emsp;&emsp;fieldname: "filt_tdat",<br>
                    &emsp;&emsp;&emsp;label: "Upto Date",<br>
                    &emsp;&emsp;&emsp;fieldtype: "Date",<br>
                    &emsp;&emsp;&emsp;//"default": frappe.datetime.get_today(),<br>
                    &emsp;&emsp;&emsp;//"default": frappe.defaults.get_user_default("year_start_date"),<br>
                    &emsp;&emsp;&emsp;//"default": erpnext.utils.get_fiscal_year(frappe.datetime.get_today(),true)[1]<br>
                &emsp;&emsp;},<br>
                &emsp;&emsp;{<br>
                    &emsp;&emsp;&emsp;fieldname: "filt_party_account",<br>
                    &emsp;&emsp;&emsp;label: __("Party Account"),<br>
                    &emsp;&emsp;&emsp;fieldtype: "MultiSelectList",<br>
                    &emsp;&emsp;&emsp;options: "Account",<br>
                    &emsp;&emsp;&emsp;get_data: function(txt) {<br>
                        &emsp;&emsp;&emsp;&emsp;return frappe.db.get_link_options("Account",txt,{ "company"  : frappe.query_report.get_filter_value("filt_company"),is_group:0});<br>
                    &emsp;&emsp;&emsp;},<br>
                    &emsp;&emsp;&emsp;depends_on: 'eval:doc.filt_doctype!="Account" ' <br>
                &emsp;&emsp;},<br>
                &emsp;&emsp;{<br>
                    &emsp;&emsp;&emsp;fieldname: "filt_repo_type",<br>
                    &emsp;&emsp;&emsp;label: "Select Report Type",<br>
                    &emsp;&emsp;&emsp;fieldtype: "Autocomplete",<br>
                    &emsp;&emsp;&emsp;options: hns.report.get_report_choice_options(),<br>
                    &emsp;&emsp;&emsp;reqd: 1<br>
                &emsp;&emsp;},<br>
            &emsp;],<br>
            &emsp;onload: function (report) {<br>
                &emsp;&emsp;hns.report.report_choice(report,"filt_repo_type")<br>
                &emsp;&emsp;hns.report.add_marquee("Pass Informations : ")<br>
            &emsp;},<br>
            &emsp;formatter:function(value, row, column, data, default_formatter){<br>
                &emsp;&emsp;return hns.report.default_formatter(value, row, column, data, default_formatter);<br>
            &emsp; }<br>
        }<br>
            `
            frm.set_df_property("example", "options", new_description);
        }

    }
});
