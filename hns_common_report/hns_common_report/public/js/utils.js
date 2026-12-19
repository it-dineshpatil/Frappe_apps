frappe.provide("hns.report");

$.extend(hns.report, {   

    async get_tablecards_data(name) {

        return frappe.xcall(
			"hns_common_report.utils.utils.get_dashboard_master",
			{ dashboard_name: "",dashboard_type: "Table",name:name }
		);      
    },
    create_report_header_setting: function(report_hdr_name) {                
        var doc = frappe.model.get_new_doc("Hns Report Setting");
        doc.report = report_hdr_name;
        frappe.ui.form.make_quick_entry("Hns Report Setting",
            () => {
                frappe.msgprint({
                    title: __('Message'),
                    indicator: 'blue',
                    message: "Successfully Create Report Header Setting.. "
                });
                
                html_rep_set = `<a href="${frappe.utils.get_form_link(
                        "Hns Report Setting",frappe.query_report.report_name,false,                       
                    )}" target="_blank" style="color: dodgerblue;">Report Header Setting</a>`;
                
                cur_dialog.header.find(".hdr")[0].innerHTML = html_rep_set
            }
            ,null,doc);
        // frappe.open_in_new_tab = true
        // frappe.set_route("Form", "Hns Report Setting", doc.name);
        return true //frappe.utils.get_form_link("Hns Report Setting",doc.name,false)
    },
    
    createTooltip: function(root_element, dashboard_master_data, div_id) {     
        let srno = 1;
        if(div_id)
        {
            srno = div_id;
        }
        // console.log("sr_no : ", srno);
        dashboard_master_data.forEach(async function (d) {
            var id = ".tooltip_dashboard_"+srno;
            // console.log("tooltip_dashboard_ : ", id);
            srno = srno + 1
            var tooltip = root_element.querySelector(id);
            // console.log("tooltip : ", tooltip);
            // console.log("tooltip_dashboard : ", d.tooltip_dashboard);
            if (d.tooltip_dashboard){
                tooltip_data = await hns.report.get_tablecards_data(d.tooltip_dashboard)
                tooltip.innerHTML = hns.report.createTableCards(tooltip_data)
            }            
        });

    },
    createNumberCards: function(dashboard_master_data) {        
        // console.log("Line no 49 : ", dashboard_master_data)
        var tableHTML = "";
        // tableHTML += "<div>";
        // if (d.idx == 1 && d.header_line1){
        //     tableHTML += `<p style="${dashboard_master_data[0].css_text1};">${dashboard_master_data[0].header_line1}</p>`
        // }
        // if (d.idx == 1 && d.header_line2){            
        //     tableHTML += `<p style="${dashboard_master_data[0].css_text2};">${dashboard_master_data[0].header_line2}</p>`
        // }
        // if (d.idx == 1 && d.header_line3){            
        //     tableHTML += `<p style="${dashboard_master_data[0].css_text3};">${dashboard_master_data[0].header_line3}</p>`
        // }
        // tableHTML += "</div>";        
        let srno = 1
        dashboard_master_data.forEach(async function (d) {
                let tooltip = "tooltip_dashboard_" + srno
                srno = srno+1            
                let tooltip_html = ""
                // if (d.tooltip_dashboard){                
                //     tooltip_data = await hns.report.get_tablecards_data(d.tooltip_dashboard)
                //     tooltip.innerHTML = hns.report.createTableCards(tooltip_data)                 
                // }
                
                if (d.row_idx == 1 && d.header_line1){
                    tableHTML += "<div style=width:100%>";
                    tableHTML += `<p style="${d.css_text1};">${d.header_line1}</p>`
                    tableHTML += "</div>";
                }
                if (d.row_idx == 1 && d.header_line2){            
                    tableHTML += "<div style=width:100%>";
                    tableHTML += `<p style="${d.css_text2};">${d.header_line2}</p>`
                    tableHTML += "</div>";
                }
                if (d.row_idx == 1 && d.header_line3){            
                    tableHTML += "<div style=width:100%>";
                    tableHTML += `<p style="${d.css_text3};">${d.header_line3}</p>`
                    tableHTML += "</div>";
                }
                

                // console.log("Line 17 ",d.css)
                let mcss = ""
                if (d.css_text){
                    mcss = d.css_text
                }
                //-------
                mspace = '.'
                //------- 
                let mfavicon = "fa fa-rupee"
                if (d.favicon){
                    mfavicon = d.favicon
                }
                //------- 
                let mthird_data = ""
                if (d.third_data){
                    mthird_data = d.third_data
                } 
                //------- 
                let mno_of_lines = 4
                if (d.no_of_lines){
                    mno_of_lines = d.no_of_lines
                }

                //-------  
                let mcard_width = 3 
                if (d.card_width){
                    mcard_width = d.card_width
                }
                let mcard_height = 125
                if (d.card_height){
                    mcard_height = d.card_height
                }
                if (mcard_height == "Dynamic"){mcard_height = "2"}
            
                var murl_link_start = "";
                var murl_link_end = "";
                if (d.url_link){          
                    if (frappe.is_mobile()){
                        murl_link_start = `<a onclick="return false" ondblclick="location=this.href" href="${frappe.urllib.get_full_url(d.url_link)}" target="_blank" style='text-decoration:none !important;'>`
                    }
                    else
                    {
                        murl_link_start = `<a href="${frappe.urllib.get_full_url(d.url_link)}" target="_blank" style='text-decoration:none !important;'>`
                    }
                    
                    murl_link_end = `</a>`
                }
                var mtooltip_style = ""
                // console.log("mno_of_lines : ",mno_of_lines)
                if ( mno_of_lines == 4 ){                  
                    tableHTML += `<div class="col-md-8 col-xl-${mcard_width} pb" id="mydiv${d.idx}">    
                        ${murl_link_start}
                        <span class="${tooltip}" id="tooltip" style="overflow-x: scroll;display: block;width: 100%;white-space:nowrap;${mtooltip_style}">${tooltip_html}</span>
                        <div class="card order-card css_box" style="${mcss} ;  height:${mcard_height}px;">    
                            <div class="card-block">
                                <div>
                                    <span style="float:left; width:90%;">
                                        <h4 class="m-b-20"><b>${d.primary_line}</b></h4>
                                    </span>
                                    <span style="float:right; width:10%; text-align:right;" class="showicon">
                                        <i class="fa fa-refresh" onclick="refresh_div('${d.parent}','${d.name}',${d.idx})"></i>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:left; width:30%;">
                                        <h4><i class="${mfavicon}"></i></h4>
                                    </span>
                                    <span style="float:right; width:70%;">
                                        <h4 class="text-right">
                                            <span id="a1">${d.primary_data}</span>
                                        </h4>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:left; width:60%;">
                                        <h5><class=m-b-20"><b>${d.secondary_line}<b></h5>
                                    </span>
                                    <span style="float:right; width:40%;">
                                        <h5 class="text-right">
                                            <span id="a1"><b>${d.secondary_data}</b></span>
                                        </h5>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:right; width:65%;">
                                        <h5 class="m-b-20";"text-right"><b>${mthird_data}</b></h5>
                                    </span>
                                </div>
                            </div>    
                        </div>    
                    ${murl_link_end}
                    </div>`
                }                
                else if ( mno_of_lines == 3 ){  
                    tableHTML += `<div class="col-md-8 col-xl-${mcard_width} pb" id="mydiv${d.idx}">  
                        ${murl_link_start}
                        <span class="${tooltip}" id="tooltip" style="overflow-x: scroll;display: block;width: 100%;white-space:nowrap;${mtooltip_style}">${tooltip_html}</span>
                        <div class="card order-card pa" style="${mcss} ;  height:${mcard_height}px;">    
                            <div class="card-block">
                                <div>
                                    <span style="float:left; width:90%;">
                                        <h4 class="m-b-20"><b>${d.primary_line}</b></h4>
                                    </span>
                                    <span style="float:right; width:10%; text-align:right;" class="showicon">
                                        <i class="fa fa-refresh" onclick="refresh_div('${d.parent}','${d.name}',${d.idx})"></i>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:left; width:30%;">
                                        <h3><i class="${mfavicon}"></i></h3>
                                    </span>
                                    <span style="float:right; width:70%;">
                                        <h3 class="text-right">
                                            <span id="a1">${d.primary_data}</span>
                                        </h3>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:left; width:60%;">
                                        <h5><class=m-b-20"><b>${d.secondary_line}<b></h5>
                                    </span>
                                    <span style="float:right; width:40%;">
                                        <h5 class="text-right">
                                            <span id="a1"><b>${d.secondary_data}</b></span>
                                        </h5>
                                    </span>
                                </div>
                            </div>    
                        </div>    
                    </div>`}
                else if ( mno_of_lines == 2 ){  
                    tableHTML += `<div class="col-md-8 col-xl-${mcard_width} pb" id="mydiv${d.idx}">    
                        ${murl_link_start}
                        <span class="${tooltip}" id="tooltip" style="overflow-x: scroll;display: block;width: 100%;white-space:nowrap;${mtooltip_style}">${tooltip_html}</span>
                        <div class="card order-card pa" style="${mcss};  height:${mcard_height}px;">    
                            <div class="card-block">
                                <div>
                                    <span style="float:left; width:90%;">
                                        <h4 class="m-b-20"><b>${d.primary_line}</b></h4>
                                    </span>
                                    <span style="float:right; width:10%; text-align:right;" class="showicon">
                                        <i class="fa fa-refresh" onclick="refresh_div('${d.parent}','${d.name}',${d.idx})"></i>
                                    </span>
                                </div>
                                <div> ${mspace}  </div>
                                <div>
                                    <span style="float:left; width:30%;">
                                        <h3><i class="${mfavicon}"></i></h3>
                                    </span>
                                    <span style="float:right; width:70%;">
                                        <h3 class="text-right">
                                            <span id="a1">${d.primary_data}</span>
                                        </h3>
                                    </span>
                                </div>
                            </div>    
                        </div>
                    </div>`}
                else if ( mno_of_lines == 1 ){
                    tableHTML += `<div class="col-md-8 col-xl-${mcard_width} pb">    
                        ${murl_link_start}
                        <span class="${tooltip}" id="tooltip" style="overflow-x: auto;display: block;width: 100%;white-space:nowrap;${mtooltip_style}">${tooltip_html}</span>
                        <div class="card order-card pah" style="${mcss};  height:${mcard_height}px;">    
                            <div class="card-block"> 
                                <h2 class="text-center" style="padding-bottom:0px; margin-bottom:0px;">${d.primary_line}</h2>
                            </div>    
                        </div>    
                    </div>`}

                if (d.url_link){
                    tableHTML += `</a>`
                }
                
            }) ;  

            
        return tableHTML
    },
    createSingleNumberCard: function(dashboard_master_data, div_id)
    {
        // console.log("Line no 266 : ", dashboard_master_data)
        var tableHTML = "";
        
        let srno = div_id;
        dashboard_master_data.forEach(async function (d) {
                let tooltip = "tooltip_dashboard_" + srno
                let tooltip_html = ""
                

                // console.log("Line 17 ",d.css)
                let mcss = ""
                if (d.css_text){
                    mcss = d.css_text
                }
                //-------
                mspace = '.'
                //------- 
                let mfavicon = "fa fa-rupee"
                if (d.favicon){
                    mfavicon = d.favicon
                }
                //------- 
                let mthird_data = ""
                if (d.third_data){
                    mthird_data = d.third_data
                } 
                //------- 
                let mno_of_lines = 4
                if (d.no_of_lines){
                    mno_of_lines = d.no_of_lines
                }

                //-------  
                let mcard_width = 3 
                if (d.card_width){
                    mcard_width = d.card_width
                }
                let mcard_height = 125
                if (d.card_height){
                    mcard_height = d.card_height
                }
                if (mcard_height == "Dynamic"){mcard_height = "2"}
            
                var murl_link_start = "";
                var murl_link_end = "";
                if (d.url_link){          
                    if (frappe.is_mobile()){
                        murl_link_start = `<a onclick="return false" ondblclick="location=this.href" href="${frappe.urllib.get_full_url(d.url_link)}" target="_blank" style='text-decoration:none !important;'>`
                    }
                    else
                    {
                        murl_link_start = `<a href="${frappe.urllib.get_full_url(d.url_link)}" target="_blank" style='text-decoration:none !important;'>`
                    }
                    
                    murl_link_end = `</a>`
                }
                var mtooltip_style = ""
                // console.log("mno_of_lines : ",mno_of_lines)
                if ( mno_of_lines == 4 ){  
                    // <div class="col-md-8 col-xl-${mcard_width} pb" id="mydiv${d.idx}">                 
                    tableHTML += `   
                        ${murl_link_start}                        
                        <span class="${tooltip}" id="tooltip" style="overflow-x: scroll;display: block;width: 100%;white-space:nowrap;${mtooltip_style}">${tooltip_html}</span>
                        <div class="card order-card css_box" style="${mcss} ;  height:${mcard_height}px;">    
                            <div class="card-block">
                                <div>
                                    <span style="float:left; width:90%;">
                                        <h4 class="m-b-20"><b>${d.primary_line}</b></h4>
                                    </span>
                                    <span style="float:right; width:10%; text-align:right;" class="showicon">
                                        <i class="fa fa-refresh" onclick="refresh_div('${d.parent}','${d.name}',${d.idx})"></i>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:left; width:30%;">
                                        <h4><i class="${mfavicon}"></i></h4>
                                    </span>
                                    <span style="float:right; width:70%;">
                                        <h4 class="text-right">
                                            <span id="a1">${d.primary_data}</span>
                                        </h4>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:left; width:60%;">
                                        <h5><class=m-b-20"><b>${d.secondary_line}<b></h5>
                                    </span>
                                    <span style="float:right; width:40%;">
                                        <h5 class="text-right">
                                            <span id="a1"><b>${d.secondary_data}</b></span>
                                        </h5>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:right; width:65%;">
                                        <h5 class="m-b-20";"text-right"><b>${mthird_data}</b></h5>
                                    </span>
                                </div>
                            </div>    
                        </div>    
                    ${murl_link_end}
                    `
                    // </div>
                }                
                else if ( mno_of_lines == 3 ){  
                    // <div class="col-md-8 col-xl-${mcard_width} pb" id="mydiv${d.idx}">  
                    tableHTML += `
                        <span class="${tooltip}" id="tooltip" style="overflow-x: scroll;display: block;width: 100%;white-space:nowrap;${mtooltip_style}">${tooltip_html}</span>
                        <div class="card order-card pa" style="${mcss} ;  height:${mcard_height}px;">    
                            <div class="card-block">
                                <div>
                                    <span style="float:left; width:90%;">
                                        <h4 class="m-b-20"><b>${d.primary_line}</b></h4>
                                    </span>
                                    <span style="float:right; width:10%; text-align:right;" class="showicon">
                                        <i class="fa fa-refresh" onclick="refresh_div('${d.parent}','${d.name}',${d.idx})"></i>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:left; width:30%;">
                                        <h3><i class="${mfavicon}"></i></h3>
                                    </span>
                                    <span style="float:right; width:70%;">
                                        <h3 class="text-right">
                                            <span id="a1">${d.primary_data}</span>
                                        </h3>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:left; width:60%;">
                                        <h5><class=m-b-20"><b>${d.secondary_line}<b></h5>
                                    </span>
                                    <span style="float:right; width:40%;">
                                        <h5 class="text-right">
                                            <span id="a1"><b>${d.secondary_data}</b></span>
                                        </h5>
                                    </span>
                                </div>
                            </div>    
                        </div>`
                    // </div>
                }
                else if ( mno_of_lines == 2 ){  
                    // <div class="col-md-8 col-xl-${mcard_width} pb" id="mydiv${d.idx}">    
                    tableHTML += `
                        <span class="${tooltip}" id="tooltip" style="overflow-x: scroll;display: block;width: 100%;white-space:nowrap;${mtooltip_style}">${tooltip_html}</span>
                        <div class="card order-card pa" style="${mcss};  height:${mcard_height}px;">    
                            <div class="card-block">
                                <div>
                                    <span style="float:left; width:90%;">
                                        <h4 class="m-b-20"><b>${d.primary_line}</b></h4>
                                    </span>
                                    <span style="float:right; width:10%; text-align:right;" class="showicon">
                                        <i class="fa fa-refresh" onclick="refresh_div('${d.parent}','${d.name}',${d.idx})"></i>
                                    </span>
                                </div>
                                <div> ${mspace}  </div>
                                <div>
                                    <span style="float:left; width:30%;">
                                        <h3><i class="${mfavicon}"></i></h3>
                                    </span>
                                    <span style="float:right; width:70%;">
                                        <h3 class="text-right">
                                            <span id="a1">${d.primary_data}</span>
                                        </h3>
                                    </span>
                                </div>
                            </div>    
                        </div>`
                    // </div>
                }
                else if ( mno_of_lines == 1 ){
                    // <div class="col-md-8 col-xl-${mcard_width} pb">    
                    tableHTML += `
                        <span class="${tooltip}" id="tooltip" style="overflow-x: auto;display: block;width: 100%;white-space:nowrap;${mtooltip_style}">${tooltip_html}</span>
                        <div class="card order-card pah" style="${mcss};  height:${mcard_height}px;">    
                            <div class="card-block"> 
                                <h2 class="text-center" style="padding-bottom:0px; margin-bottom:0px;">${d.primary_line}</h2>
                            </div>    
                        </div>`
                    // </div>
                }

                if (d.url_link){
                    tableHTML += `</a>`
                }
                
            }) ;  

        return tableHTML
    },
    createTableCards: function(dashboard_master_data) {    
        var tableHTML = "";
        const isNumeric = value => !isNaN(value) && !isNaN(parseFloat(value));  
        
        dashboard_master_data.forEach(function (d) {
            var table_data = JSON.parse(d.tabular_data)
           
            if (d.row_idx == 1 && d.header_line1){
                tableHTML += `<div style="width:100%;box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf;">`;
                tableHTML += `<p style="${d.css_text1};">${d.header_line1}</p>`
                tableHTML += "</div>";
            }
            if (d.row_idx == 1 && d.header_line2){            
                tableHTML += `<div style="width:100%;box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf;">`;
                tableHTML += `<p style="${d.css_text2};">${d.header_line2}</p>`
                tableHTML += "</div>";
            }
            if (d.row_idx == 1 && d.header_line3){            
                tableHTML += `<div style="width:100%;box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf;">`;
                tableHTML += `<p style="${d.css_text3};">${d.header_line3}</p>`
                tableHTML += "</div>";
            }    
            //----- 
            let mcss = "background:white"
            if (d.css_list_table_rows){
                mcss = d.css_list_table_rows
            }

            let mcss_list_table_header = "background-color:#e2e2e2"
            if (d.css_list_table_header){
                mcss_list_table_header = d.css_list_table_header
            }

            // mcss = 'background-color:lightpink' ; 
            //----- ;
            var murl_link_start = "";
            var murl_link_end = "";
            // if (d.url_link){
            //     murl_link_start = `<a href="${d.url_link}" target="_blank" style='text-decoration:none !important;'>`
            //     murl_link_end = `</a>`
            // }
            tableHTML +=`${murl_link_start}`
            tableHTML +=`<table class="table table-bordered" style="box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf;">`
            tableHTML += "<thead><tr> "
            
            Object.keys(table_data[0]).forEach((fieldname) => {
            
                var n_right = ""
                if(isNumeric(table_data[0][fieldname])){
                    n_right = "text-align:right"
                }
                //capitalize
                tableHTML += `<th style="text-transform:propercase ; ${mcss_list_table_header}; ${n_right}">${fieldname}</th>`;  // change uppercase to propercase --by sai sir -- 06-11-2025 -- komal
            })
            tableHTML += "</tr></thead>"
            tableHTML += "<tbody>";
            table_data.forEach((d) => {
                tableHTML += `<tr style= ${mcss}> `;
                Object.keys(d).forEach((fieldname) => {
                    let tb_field_value = d[fieldname];
                    var n_right = ""
                    if(isNumeric(tb_field_value)){
                        n_right = "text-align:right"
                    }
                    tableHTML += `<td style=${n_right}>` + tb_field_value + "</td>";
                })
                tableHTML += "</tr>";
            })
            tableHTML += "</tbody>";
            tableHTML += "</table>";
            tableHTML +=`${murl_link_end}`            
        })
        
        return tableHTML
        
    },
    report_choice:async function(report,base_report){
        let mPerm = true;
        let deletePerm = true;
        // let rep_det_option = {}
        
        await frappe.model.with_doctype("Hns Report Setting", function () {
			let meta = frappe.get_meta("Hns Report Setting");
            if (!frappe.perm.has_perm('Hns Report Setting',0, 'write',meta)) {
                mPerm = false;
                return false;
            }
        })

        await frappe.model.with_doctype("Hns Report Choice Details", function () {
			let meta = frappe.get_meta("Hns Report Choice Details");

            if (!frappe.perm.has_perm('Hns Report Choice Details',0, 'delete',meta)) {
                deletePerm = false;
                return false;
            }
        })

        // await frappe.model.with_doctype("Hns Report Choice Details Items", function () {
		// 	let det_meta = frappe.get_meta("Hns Report Choice Details Items");
        //     $.map(det_meta.fields, function (d) {
        //         if (d.options){
        //             rep_det_option[d.fieldname] = d.options		
        //         }
        //     });
        // })

        // await frappe.model.with_doctype("Hns Report Choice Details", function () {
		// 	let header_meta = frappe.get_meta("Hns Report Choice Details");			
        // })
        
        if (mPerm){
            // hns.report.add_custom_filters(report,report.report_name);
            // report.page.add_inner_button(__('<i class="fa fa-gear fa-spin" style="font-size:20px;"></i> Setting'), function () {
        
            //     const table_fields = [
            //         {
            //             fieldtype: 'Check',
            //             fieldname: 'show_column',
            //             label: 'Show Column',
            //             in_list_view: 1,
            //             columns:1,
            //         },
            //         {
            //             fieldtype: 'Data',
            //             fieldname: 'label',
            //             label: 'Label',
            //             in_list_view: 1,
            //             columns:2,
            //             reqd: 1
            //         },
            //         {
            //             fieldtype: 'Data',
            //             fieldname: 'fieldname',
            //             label: 'Field Name',
            //             read_only:0,
            //             reqd: 1
            //         },
            //         {
            //             fieldtype: 'Select',
            //             fieldname: 'fieldtype',
            //             label: 'Type',
            //             in_list_view: 1,
            //             columns:1,
            //             reqd: 1,
            //             options:rep_det_option.fieldtype //"Data\nFloat\nInt\nLink\nDate\nCurrency\nPercent\nDynamic Link\nCheck\nDatetime\nDuration\nFold\nLink\nSelect\nTime\nAutocomplete"
            //         },
            //         {
            //             fieldtype: 'Select',
            //             fieldname: 'align',
            //             label: 'Align',
            //             in_list_view: 1,
            //             columns:1,
            //             reqd: 1,
            //             options:rep_det_option.align //"left\nright\ncenter"
            //         },
            //         {
            //             fieldtype: 'Float',
            //             fieldname: 'width',
            //             label: 'Width',
            //             in_list_view: 1,
            //             columns:1
            //         },			
            //         {
            //             fieldtype: 'Int',
            //             fieldname: 'precision',
            //             label: 'Precision',
            //             in_list_view: 1,
            //             columns:1
            //         },				
            //         {
            //             fieldtype: "Data",
            //             fieldname: "options",
            //             label: "Options",
            //             in_list_view: 0,
            //             hidden:0
            //         },
            //         {
            //             fieldtype: 'Select',
            //             fieldname: 'group',
            //             label: 'Group',
            //             in_list_view: 1,
            //             columns:1,
            //             options:rep_det_option.group //"\n1\n2"
            //         },
            //         {
            //             fieldtype: 'Check',
            //             fieldname: 'total',
            //             label: 'Total',
            //             in_list_view: 1,
            //             columns:1
            //         },
            //         {
            //             fieldtype: 'Select',
            //             fieldname: 'sort',
            //             label: 'Sort',
            //             options:rep_det_option.sort, //"\n1\n2\n3\n4\n5\n6\n7\n8\n9",
            //             in_list_view: 1,                    
            //             columns:1
            //         },
            //         {
            //             fieldtype: 'Select',
            //             fieldname: 'sort_by',
            //             label: 'Sort By',
            //             options:rep_det_option.sort_by, //"ascending\ndescending",
            //             in_list_view: 0,
            //             columns:0,
            //             default:"ascending"
            //         },
            //         {
            //             fieldtype: 'Link',
            //             fieldname: 'doctype',
            //             label: 'Doctype',
            //             options:"DocType",
            //             in_list_view: 0,
            //             columns:0,  
            //             // read_only:1,                              
            //         },
            //         {
            //             fieldtype: 'Data',
            //             fieldname: 'link_field',
            //             label: 'Link Field',
            //             in_list_view: 0,
            //             columns:0,
            //             // read_only:1,
            //         },
            //         {
            //             fieldtype: 'Select',
            //             fieldname: 'pivot_area',
            //             label: 'Pivot Area',      
            //             options:rep_det_option.pivot_area, //"\nRow\nColumn\nValue",                        
            //             in_list_view: 1,
            //             columns:1,
            //             // read_only:1,
            //         },
            //         {
            //             fieldtype: 'Select',
            //             fieldname: 'summary_type',
            //             label: 'Summary Type',                        
            //             in_list_view: 0,
            //             columns:0,
            //             options:rep_det_option.summary_type //"\nsum\nmin\nmax\navg\ncount"
            //             // read_only:1,
            //         },
            //         {
            //             fieldtype: 'Select',
            //             fieldname: 'date_format',
            //             label: 'Date Format',     
            //             options:rep_det_option.date_format, //"\nDay\nWeek\nMonth\nQuarter\nYear\nMonth of Year\nMonth(Short Name) of Year\nMonth(Full Name) of Year\nQuarter of Year\nWeek of Year\nDay-Month-Year",
            //             in_list_view: 0,
            //             columns:0,
            //             // read_only:1,
            //         },
            //         {
            //             fieldtype: 'Check',
            //             fieldname: 'pivot_unique_col',
            //             label: 'Pivot Column Unique Show',
            //             in_list_view: 0,
            //             columns:0
            //         },
            //         {
            //             fieldtype: 'Color',
            //             fieldname: 'color',
            //             label: 'Color',
            //             in_list_view: 0,
            //             columns:0
            //         },
            //         {
            //             fieldtype: 'Check',
            //             fieldname: 'add_filter',
            //             label: 'Add Filter',
            //             in_list_view: 0,
            //             columns:0
            //         },
            //                             {
            //             fieldtype: 'Check',
            //             fieldname: 'filter_field',
            //             label: 'Add Field',
            //             in_list_view: 0,
            //             columns:0
            //         },

            //     ]
            //     var mcolumn = frappe.query_report.columns.filter( function(obj){
            //         if(obj.ar_index != 0){
            //             return obj;
            //         }
            //     });    	
            //     let d = new frappe.ui.Dialog({
            //         title: 'Report Setting',
            //         fields: [                                     
            //             {
            //                 fieldtype: 'Data',
            //                 fieldname: 'report',
            //                 label: 'Report',
            //                 reqd: 1,
            //                 read_only:1,
            //                 default:frappe.query_report.report_name
            //             },   
            //             {
            //                 fieldtype: 'Data',
            //                 fieldname: 'sort_order',
            //                 label: 'Report Order'
            //             },
            //             {
            //                 fieldtype: 'Check',
            //                 fieldname: 'all_col_show',
            //                 label: 'All Column Show',
            //                 default:1,
            //                 onchange: function () {
            //                     ischecked = 0
            //                     if (d.get_value("all_col_show")){
            //                         ischecked = 1
            //                     }
            //                     d.fields_dict['report_table'].grid.grid_rows.forEach((row) => {
            //                         row.doc.show_column = ischecked
            //                         row.refresh_field('show_column');
            //                     })
            //                 }
            //             }, 		                   
            //             {
            //                 fieldtype: 'Column Break',
            //                 fieldname: 'column_break_1',
            //                 label: null
            //             },				
            //             {
            //                 fieldtype: 'Data',
            //                 fieldname: 'base_report_name',
            //                 label: 'Base Report Name',
            //                 reqd: 1,
            //                 default:frappe.query_report.get_filter_value(base_report),                            
            //             },
            //             {
            //                 fieldtype: 'Select',
            //                 fieldname: 'report_mode',
            //                 label: 'Report Mode',
            //                 in_list_view: 1,
            //                 columns:1,
            //                 reqd: 1,
            //                 options:"Details\nDetails+Summary\nOnly Summary\nPivot\nCross Tab",
            //                 onchange: function () {
            //                     hns_report_field_hide(d);
            //                     if (d.get_value("report_mode") == "Pivot"){
            //                         d.fields_dict['remove_zero_row_total'].toggle(1)
            //                         d.fields_dict['remove_zero_col_total'].toggle(1)
            //                     }
            //                     else{
            //                         d.fields_dict['remove_zero_row_total'].toggle(0)
            //                         d.fields_dict['remove_zero_col_total'].toggle(0)
            //                     }
            //                 }
            //             },      
            //             {
            //                 fieldtype: 'Check',
            //                 fieldname: 'remove_zero_row_total',
            //                 label: 'Remove Zero Row Total',                            
            //             }, 	   
            //             {
            //                 fieldtype: 'Check',
            //                 fieldname: 'remove_zero_col_total',
            //                 label: 'Remove Zero Column Total',                            
            //             }, 	          
            //             {
            //                 fieldtype: 'Section Break',
            //                 fieldname: 'section_break_items'
            //             },
            //             {
            //                 fieldtype: 'Table',
            //                 fieldname: 'report_table',
            //                 cannot_add_rows: 0,
            //                 cannot_delete_rows: 1,
            //                 fields: table_fields,
            //                 data : mcolumn
            //             },   
            //             {
            //                 fieldtype: 'Page Break',
            //                 fieldname: 'page_break_items'
            //             },                
            //             {
            //                 label: __('Allowed User List'),
            //                 fieldname: 'allowed_user_list',
            //                 fieldtype: 'MultiSelectPills',
            //                 get_data: function (txt) {
            //                     return frappe.db.get_link_options("User", txt, {
            //                         enabled: 1,
            //                     });
            //                 },
            //                 // get_data: function (txt) {                            
            //                 //     return frappe.db.get_list("User", { limit: 0 }).then((res) => {
            //                 //         let options = [];
            //                 //         res.forEach((r) => {
            //                 //             options.push(r.name);
            //                 //         }); 
            //                 //         return options                               
            //                 //     });                            
            //                 // },                      
            //             },     
            //             {
            //                 label: __('Allowed Role List'),
            //                 fieldname: 'allowed_role_list',
            //                 fieldtype: 'MultiSelectPills',
            //                 get_data: function (txt) {
            //                     return frappe.db.get_link_options("Role", txt, {
            //                         disabled: 0,
            //                     });
            //                 },
            //                 // get_data: function (txt) {                            
            //                 //     return frappe.db.get_list("User", { limit: 0 }).then((res) => {
            //                 //         let options = [];
            //                 //         res.forEach((r) => {
            //                 //             options.push(r.name);
            //                 //         }); 
            //                 //         return options                               
            //                 //     });                            
            //                 // },                      
            //             },              
            //             {
            //                 fieldtype: 'Section Break',
            //                 fieldname: 'column_break_1',
            //                 label: null
            //             },
            //             {
            //                 fieldtype: 'Check',
            //                 fieldname: 'group_page_eject',
            //                 label: 'Group wise page eject',
            //                 default:0
            //             },	  
            //             {
            //                 fieldtype: 'Small Text',
            //                 fieldname: 'report_parameters',
            //                 label: 'Report Parameters'
            //             },         
            //             {
            //                 fieldtype: 'Long Text',
            //                 fieldname: 'additional_fields',
            //                 label: 'Additional Fields'
            //             },   
            //             {
            //                 fieldtype: 'Long Text',
            //                 fieldname: 'join_table',
            //                 label: 'Join Table'
            //             },              
            //             {
            //                 fieldtype: 'Column Break',
            //                 fieldname: 'column_break_1',
            //                 label: null
            //             },	     
            //             {
            //                 fieldtype: 'Check',
            //                 fieldname: 'report_list_separator',
            //                 label: 'Report List Separator',
            //                 default:0
            //             },
            //             {
            //                 fieldtype: 'Small Text',
            //                 fieldname: 'formatting_parameters',
            //                 label: 'Formatting Parameters'
            //             },     
            //             {
            //                 fieldtype: 'Long Text',
            //                 fieldname: 'preset_filters',
            //                 label: 'Preset Filters'
            //             } 
            //         ],
            //         size: 'large', // small, large, extra-large 
            //         primary_action_label: 'Save',
            //         primary_action(values) {
            //             // console.log("line 923",values)
            //             let mRep_ex = frappe.query_report.get_filter(base_report).df.options.filter(
            //                 row => {
            //                     return values.base_report_name == row.label
            //                 }
            //             )

            //             if (mRep_ex && mRep_ex.length == 0){
            //                 frappe.query_report.get_filter(base_report).df.options.push({"label":values.base_report_name,"value":values.base_report_name})
            //                 frappe.query_report.get_filter(base_report).set_options()
            //                 frappe.query_report.get_filter(base_report).set_value(values.base_report_name)
            //             }

            //             if (values.report_table){
            //                 var mPivot_Column_Flag = false;
            //                 var mPivot_Row_Flag = false;
            //                 var mPivot_Value_Flag = false;
            //                 for (const row of values.report_table) {
            //                     if (row && row.group == "" && row.show_column){                                
            //                         if ((row.fieldtype == "Date" || row.fieldtype == "Datetime") && row.idx == 1){
            //                             frappe.throw("Date field not allowed as a column in the first row.")                                        
            //                         }
            //                         if (!("Pivot","Cross Tab").includes(values.report_mode)){
            //                             break
            //                         }

            //                     }                                
            //                     if (row && row.pivot_area == "Column" && row.fieldtype == "Date" && !row.date_format){                                
            //                         frappe.throw("Date format cannot be blank if the date is a column in the pivot table.")
            //                         break
            //                     }

            //                     if (("Pivot","Cross Tab").includes(values.report_mode) && row.pivot_area == "Column"){
            //                         mPivot_Column_Flag = true;
            //                     }
            //                     if (("Pivot","Cross Tab").includes(values.report_mode) && row.pivot_area == "Row"){
            //                         mPivot_Row_Flag = true;
            //                     }
            //                     if (("Pivot","Cross Tab").includes(values.report_mode) && row.pivot_area == "Value"){
            //                         mPivot_Value_Flag = true;
            //                     }

            //                 }
            //                 if (("Pivot","Cross Tab").includes(values.report_mode)){
			// 					var pivot_msg = "";
	        //                     if (!mPivot_Column_Flag){
	        //                         pivot_msg += "Column field cannot be selected in the pivot report.<br>"
	        //                     }
	        //                     if (!mPivot_Row_Flag){
	        //                         pivot_msg += "Row field cannot be selected in the pivot report.<br>"
	        //                     }
	        //                     if (!mPivot_Value_Flag){
	        //                         pivot_msg += "Value field cannot be selected in the pivot report.<br>"
	        //                     }
	        //                     if (pivot_msg){
	        //                         frappe.throw(pivot_msg)                                
	        //                     }	
			// 				}
            //                 // values.report_table.forEach((row) =>{
            //                 // 	if (row && row.group == "" && row.show_column){                                
            //                 // 		if (row.fieldtype == "Date" || row.fieldtype == "Datetime"){
            //                 // 			frappe.throw("Date Field Column not validated in First Row")
            //                 // 		}                                
            //                 // 	}
            //                 // });
            //             };

            //             var user_list = d.fields_dict.allowed_user_list.get_values().join(","); //"";
            //             var role_list = d.fields_dict.allowed_role_list.get_values().join(","); //"";
            //             // if (values.allowed_user_list){
            //             //     values.allowed_user_list.forEach((row) =>{ 
            //             //         if (row){
            //             //             user_list = user_list + row +','
            //             //         }
            //             //     });
            //             // }
            //             frappe.call({
            //                 method: "hns_common_report.hns_common_reports.doctype.hns_report_choice_details.hns_report_choice_details.save_report",
            //                 args: {
            //                     report: values.report,
            //                     base_report: values.base_report_name,
            //                     report_mode:values.report_mode,
            //                     item:values.report_table,
            //                     group_page_eject : values.group_page_eject,                                
            //                     formatting_parameters : values.formatting_parameters || "",                            
            //                     report_parameters : values.report_parameters || "",                            
            //                     allowed_user_list : user_list,
            //                     allowed_role_list : role_list,
            //                     sort_order : values.sort_order || "",
            //                     report_list_separator:values.report_list_separator,
            //                     additional_fields : values.additional_fields || "",
            //                     join_table : values.join_table || "",
            //                     preset_filters : values.preset_filters || "",
            //                     remove_zero_row_total : values.remove_zero_row_total ? values.remove_zero_row_total : false,
            //                     remove_zero_col_total : values.remove_zero_col_total ? values.remove_zero_col_total : false,
            //                 },
            //                 callback: function (r) {
            //                     if (r.message){                                
            //                         frappe.query_report.refresh()
            //                         d.hide();
            //                     }
            //                 },
            //             });
            //             d.hide();
            //         },
            //         secondary_action_label:'Get Base Query',
            //         secondary_action() {
            //             const report_name =  frappe.query_report.report_name
                        
            //             if (!report_name) {
            //                 frappe.msgprint(__('Please select Report'));
            //                 return;
            //             }

            //             const queries = frappe.boot.report_queries || {};

            //             if (queries[report_name]) {
            //                 frappe.msgprint({
            //                     title: __('Base Query'),
            //                     message: queries[report_name],
            //                     indicator: 'green'
            //                 });
            //             } else {
            //                 frappe.msgprint({
            //                     message: __('No query found for this report'),
            //                     indicator: 'orange'
            //                 });
            //             }
            //         }
            //     });
            //     d.$wrapper.find('.grid-row-check').css('display', 'none');
            //     d.get_field("report_table").grid.grid_pagination.page_length = 50;
                
            //     d.show();
            //     $(document).on('change', '[data-fieldname="report_mode"]', function(event) {
            //         if (d.get_value("report_mode") == "Pivot"){
            //             d.set_value("remove_zero_row_total",1)
            //             d.set_value("remove_zero_col_total",1)
            //         }
            //         else{
            //             d.set_value("remove_zero_row_total",0)
            //             d.set_value("remove_zero_col_total",0)
            //         }
            //     })

            //     setTimeout(() => {
            //         var a_list = frappe.query_report.datatable.datamanager.columns.map(c => c.id);
            //         d.fields_dict['report_table'].grid.grid_rows.forEach((row) => {
            //             let isChecked = false;
            //             if (a_list.includes(row.doc.fieldname)){
            //                 row.doc.show_column = 1;
            //                 isChecked = true;
            //             }
            //             else{
            //                 row.doc.show_column = 0;
            //             }
            //             if (["Float","Int"].includes(row.doc.fieldtype)){
            //                 row.doc.total = 1;
            //             }
            //             row.refresh_field('show_column');
            //             row.refresh_field('total');
    
            //             const checkbox = $(row.row).find('.row-check');
            //             checkbox.prop('checked', isChecked);
    
            //         })
            //     },200);

            //     let html_rep_choi = "";
            //     let html_rep_set = "";
                
            //     frappe.call({
            //         method: "hns_common_report.hns_common_reports.doctype.hns_report_choice_details.hns_report_choice_details.get_detail",
            //         args: {
            //             report: d.get_field("report").value || frappe.query_report.report_name,
            //             base_report: d.get_field("base_report_name").value || frappe.query_report.get_filter_value(base_report),
            //         },
            //         callback: async function (r) {
            //             await frappe.db.exists("Hns Report Setting", frappe.query_report.report_name).then((exists) => {
            //                 if (exists){                            
            //                     html_rep_set = `<h5 class = "hdr" style="padding-top: 10px;padding-right: 20px;"><a href="${frappe.utils.get_form_link(
            //                             "Hns Report Setting",
            //                             frappe.query_report.report_name,
            //                             false,                                
            //                         )}" target="_blank" style="color: dodgerblue;">Report Header Setting</a></h5>`;
                                
            //                 }
            //                 else{
            //                     html_rep_set = `<h5 class = "hdr" style="padding-top: 10px;padding-right: 20px;"><a onclick="return hns.report.create_report_header_setting('${frappe.query_report.report_name}')"
            //                         style="color: dodgerblue;">Create Report Header Setting</a></h5>`;
            //                 }
            //             })

                            
            //             html_rep_choi = `<h5 style="padding-top: 10px;padding-right: 20px;"><a href="${frappe.utils.get_form_link(
            //                     "Hns Report Choice Details",r.message[0].name,false,                           
            //                 )}" target="_blank" style="color: crimson;">Report Choice</a></h5>`;                    

            //             // r.message.forEach((a) =>{
            //             var hdr_data = r.message[0];
            //             if (hdr_data.report_mode){
            //                 d.set_value("report_mode",hdr_data.report_mode)                            
            //             }

            //             d.set_value("remove_zero_row_total",hdr_data.remove_zero_row_total)
            //             d.set_value("remove_zero_col_total",hdr_data.remove_zero_col_total)

            //             if (hdr_data.group_page_eject){
            //                 d.set_value("group_page_eject",hdr_data.group_page_eject)
            //             }
            //             if (hdr_data.allowed_user_list){   
            //                 var allow_usr = [];                         
            //                 if (hdr_data.allowed_user_list.substr(hdr_data.allowed_user_list.length-1,1) == ",") 
            //                 {
            //                     allow_usr = hdr_data.allowed_user_list.slice(0,-1).split(",");
            //                 }
            //                 else
            //                 {
            //                     allow_usr = hdr_data.allowed_user_list.split(",")
            //                 }
                                
            //                 d.set_value("allowed_user_list",allow_usr)
            //             }
            //             if (hdr_data.allowed_role_list){   
            //                 var allow_role = [];                         
            //                 if (hdr_data.allowed_role_list.substr(hdr_data.allowed_role_list.length-1,1) == ",") 
            //                 {
            //                     allow_role = hdr_data.allowed_role_list.slice(0,-1).split(",");
            //                 }
            //                 else
            //                 {
            //                     allow_role = hdr_data.allowed_role_list.split(",")
            //                 }
                                
            //                 d.set_value("allowed_role_list",allow_role)
            //             }
            //             if (hdr_data.sort_order){
            //                 d.set_value("sort_order",hdr_data.sort_order)
            //             }
            //             if (hdr_data.report_parameters){
            //                 d.set_value("report_parameters",hdr_data.report_parameters)
            //             }
            //             if (hdr_data.report_list_separator){
            //                 d.set_value("report_list_separator",hdr_data.report_list_separator)
            //             }                        
            //             if (hdr_data.formatting_parameters){
            //                 d.set_value("formatting_parameters",hdr_data.formatting_parameters)
            //             }
            //             if (hdr_data.additional_fields){
            //                 d.set_value("additional_fields",hdr_data.additional_fields)
            //             }
            //             if (hdr_data.join_table){
            //                 d.set_value("join_table",hdr_data.join_table)
            //             }
            //             if (hdr_data.preset_filters){
            //                 d.set_value("preset_filters",hdr_data.preset_filters)
            //             }
            //             d.fields_dict['report_table'].grid.grid_rows.forEach((v) => {
            //                 var det_data = r.message.filter(r => r.label == v.doc.label)[0]
            //                 if (det_data){
            //                     v.doc.total = det_data.total                                    
            //                     v.doc.group = det_data.group
            //                     v.doc.sort = det_data.sort
            //                     v.doc.sort_by = det_data.sort_by
            //                     v.doc.pivot_area = det_data.pivot_area
            //                     v.doc.summary_type = det_data.summary_type 
            //                     v.doc.date_format = det_data.date_format
            //                     v.doc.pivot_unique_col = det_data.is_unique_pivot_col
            //                     v.doc.color = det_data.color
            //                     if (det_data.ref_doctype){
            //                         v.doc.doctype = det_data.ref_doctype
            //                         v.doc.link_field = det_data.link_field
            //                     }                                    
            //                 }

            //                 v.refresh_field('total');
            //                 v.refresh_field('group');
            //                 v.refresh_field('sort');
            //                 v.refresh_field('sort_by');
            //                 v.refresh_field('pivot_area');
            //                 v.refresh_field('summary_type');
            //                 v.refresh_field('date_format');
            //                 v.refresh_field('doctype');
            //                 v.refresh_field('link_field');
            //                 v.refresh_field('pivot_unique_col');
            //                 v.refresh_field('color');
            //             })
            //             // })
            //             d.header.find(".modal-title").css("padding-right","20px")
            //             d.header.find(".fill-width.flex.title-section").append(html_rep_choi)
            //             d.header.find(".fill-width.flex.title-section").append(html_rep_set)
            //         },
            //     });   

            // });
        
            const settings_group = __(`<i class="fa fa-gear fa-spin" style="font-size:20px;"></i> Setting`);

            report.page.add_inner_button(__("Edit Report"),() => {
                open_report_setting(report,base_report)
            },settings_group);

            // console.log("line 1237")
            report.page.add_inner_button("Column Chooser", () => {
                console.log("line 1238")
                if (!frappe.query_report.columns || !frappe.query_report.columns.length) {
                    return;
                }
                open_column_chooser(report,base_report);
            },settings_group);

            report.page.add_inner_button(__("Clone Report Choice"), async () => { 
                clone_report(report, base_report);
            }, settings_group);
            
            report.page.add_inner_button(__("Add Column"), () => {
                open_add_column_designer(base_report)
            }, settings_group);

            report.page.add_inner_button(__("Custom Field"), () => {
                show_custom_field_list(report, base_report)
            }, settings_group);

            report.page.add_inner_button(__("Filter Editor"), async () => {
                open_filter_editor(base_report)
            }, settings_group);

            report.page.add_inner_button(__("Rename Field"), async () => {
                rename_field(report, base_report)
            }, settings_group);

            report.page.add_inner_button(__("Allow Access"), async () => {
                allow_access(base_report)
            }, settings_group);          

            // report.page.add_inner_button(__("Conditional Formatting"), () => {
            //     open_formatting_rule_dialog()
            // }, settings_group)

            if(deletePerm){
                report.page.add_inner_button(__("Delete Report Choice"), () => {
                    delete_repo_choice(base_report)
                }, settings_group);
            }

            report.page.add_inner_button(__("Pivot"), () => {
                open_pivot_designer(base_report)
            }, settings_group);

            report.page.add_inner_button(__("Add Running Field"), () => {
                show_running_balance_field_list(report, base_report)
            }, settings_group);
            
            report.page.add_inner_button(__("Add Aging Range"), () => {
                add_aging(base_report)
            }, settings_group);
        }
        return true
    	
    },    
   
    crostab_formatter:function(value, row, column, data, default_formatter){
        value = default_formatter(value, row, column, data);
        if (!data) return value;

        const isACol = column.fieldname?.startsWith("A");
        const isHeader = data.row_type?.startsWith("h");

        // 🔥 Hide merged cells
        if (value === null) {
            return `<div style="display:none"></div>`;
        }

        // 🟢 H1 HEADER (GREEN like image 1)
        if (data.row_type === "h1") {
            return `<div style="
                text-align:center;
                font-weight:bold;
                color:green;
                background:#e6ffeb;
            ">${value || ""}</div>`;
        }

        // 🔴 GRAND TOTAL → ONLY FIRST COLUMN HIGHLIGHT
        if (data.row_type === "grand_total") {

            // 👉 only first column (label field)
            if (column.fieldname === Object.keys(data)[1]) {
                return `<div style="
                    text-align:center;
                    font-weight:bold;
                    color:red;
                    padding-left:5px;
                    background:#fff0f0;
                ">${value}</div>`;
            }

            // 👉 other columns normal red text (no box)
            return `<div style="
                text-align:right;
                font-weight:bold;
                color:red;
                background:#fff0f0;
            ">${value}</div>`;
        }

        // 🟠 GROUP TOTAL
        if (data.row_type === "group_total") {
            if (column.fieldname === Object.keys(data)[1]) {
                return `<div style="
                    text-align:center;
                    font-weight:bold;
                    color:#d35400;
                    background:#fff6e6;
                ">${value}</div>`;
            }
            
            return `<div style="
                text-align:right;
                font-weight:bold;
                color:#d35400;
                background:#fff6e6;
            ">${value}</div>`;
        }

        // 🟡 Total column
        if (column.fieldname === "total_col") {
            return `<div style="text-align:right;font-weight:bold;color:blue;">${value}</div>`;
        }

        // 🔵 Header (other levels)
        if (isHeader && isACol) {
            return `<div style="text-align:center;font-weight:bold;">
                ${value || ""}
            </div>`;
        }

        // 🔢 Data alignment
        if (isACol && data.row_type === "data") {
            return `<div style="text-align:right;">${value || ""}</div>`;
        }

        // 🔵 Other headers
        if (isHeader) {
            return `<div style="font-weight:bold;color:#910c03;">${value || ""}</div>`;
        }

        // 🔢 Float alignment
        if (column.fieldtype === "Float") {
            return `<div style="text-align:right;">${value}</div>`;
        }

        return value;        
    },

    default_formatter: function(value, row, column, data, default_formatter){
        let col_formatter = data && data[`${column.fieldname}_formatter`];

        if (col_formatter) {
            data = Object.assign({}, data, {
                formatter: col_formatter
            });
        }

        value = default_formatter(value, row, column, data);
        // value = hns.report.crostab_formatter(value, row, column, data, default_formatter);

        var style_css = "font-weight:bold;"

        if (data && data.formatter){
            // console.log("data.formatter",data.formatter)
            var madd_class = "";
            if (data.formatter.includes("merge_print_col")){
                madd_class = "hns_grp_hdr"                
            }
            else{
                madd_class = "hns_grp_tot"
            }
            if (data.rep_group_field){
                madd_class = "hns_grp_hdr"
                if (column.fieldname != data.rep_group_field){
                    style_css += "content-visibility:hidden;"
                }
            }

            var grp_for = data.formatter.split('~')
            var group_color = "red green blue maroon purple cyan magenta bold"            
            if (grp_for && grp_for.length>0){
                if (group_color.includes(grp_for[0]) || grp_for[0].startsWith("#")){
                    if (column && column.fieldtype == "Link"){
                        let va = $(value).attr("data-value");
                        if (va){
                            value = va;
                        }
                    }
                    if (grp_for.length>1){
                        if (grp_for[1].split("-").length>2){
                            if (grp_for[1].split("-")[2].split(":")[1] != column.fieldname){
                                style_css += "content-visibility:hidden;"                                
                            }
                        }
                    }
                    if (grp_for[0]){
                        value = `<span class=${madd_class} style="color:${grp_for[0]};${style_css} ">${value}</span>`;
                    }
                else{
                        value = `<span class=${madd_class} style=${style_css} ">${value}</span>`;
                    }
                }
            }
        }      
		
    
        if (data &&  data.formatter !==  undefined && data.formatter.includes("page_eject")  ) {
                value = '<div class="page-break">' + value + '</div>' ;
        }

 		
		if (data &&  data.formatter !==  undefined  && data.formatter.includes("tiny")  ) {
			value = '<span style="font-size:8px;">' + value + '</span>';
		}
		
		if (data &&  data.formatter !==  undefined  && data.formatter.includes("small")  ) {
			value = '<span style="font-size:10px;">' + value + '</span>';
		}

		if (data &&  data.formatter !==  undefined  && data.formatter.includes("medium")  ) {
			value = '<span style="font-size:12px;">' + value + '</span>';
		}

		if (data &&  data.formatter !==  undefined  && data.formatter.includes("normal")  ) {
			value = '<span style="font-size:14px;">' + value + '</span>';
		}

		if (data &&  data.formatter !==  undefined  && data.formatter.includes("large")  ) {
			value = '<span style="font-size:16px;">' + value + '</span>';
		}

		return value;
    },
    add_marquee:function(msg,add_style="'color: red;'"){
        frappe.query_report.$page.find(".page-head .container .hns-marquee").remove();
        if (msg){
            frappe.query_report.$page.find(".page-head .container").append($(`<marquee class="hns-marquee" onmouseover="this.stop();" onmouseout="this.start();"><div style=${add_style}>${msg}</div></marquee>`))
        }
    },
    add_custom_filters: function(report,report_name){
		// const mcustom_flt = [];
		frappe.call({
			method: "hns_common_report.hns_common_reports.doctype.hns_report_setting.hns_report_setting.get_custom_filters",
			args: {
				report_name: report_name
			},
			callback: async function (r) {
				if (r.message && r.message.length>0){
					r.message.forEach((d) =>{
						var mfilter = {
							fieldname: d.fieldname,
							label: d.label,
							fieldtype: d.fieldtype,
							options: d.options || "",
							reqd: d.reqd || 0,
							default: d.default || "",
							hidden: d.hidden || 0,
						}
						if (d.width){
							mfilter.width = d.width
						}
						if (d.fieldtype == "Select" && d.options){
							mfilter.options = d.options.split("\n").join("\n")
						}
						if (d.on_change){
                            mfilter.on_change = new Function(d.on_change);
						}
                        if (d.fieldtype == "MultiSelectList" && d.options && !d.get_data){
                            get_data = `return frappe.db.get_link_options("${d.options}", txt)`;
                            mfilter.get_data = new Function("txt", get_data);
                        }
						if (d.get_data){
                            // return frappe.db.get_link_options("Customer", txt)
                            mfilter.get_data = new Function("txt", d.get_data);							
						}						
						report.report_settings.filters.push(mfilter)							
					})      
					report.setup_filters();
				}
			}
		})	
		
			
	}
    
});

function isNumeric(n) {
    return !isNaN(parseFloat(n)) && isFinite(n);
}