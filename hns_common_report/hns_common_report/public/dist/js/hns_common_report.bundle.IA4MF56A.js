(()=>{var Re=Object.defineProperty,De=Object.defineProperties;var qe=Object.getOwnPropertyDescriptors;var he=Object.getOwnPropertySymbols;var Ee=Object.prototype.hasOwnProperty,Fe=Object.prototype.propertyIsEnumerable;var be=(i,t,a)=>t in i?Re(i,t,{enumerable:!0,configurable:!0,writable:!0,value:a}):i[t]=a,O=(i,t)=>{for(var a in t||(t={}))Ee.call(t,a)&&be(i,a,t[a]);if(he)for(var a of he(t))Fe.call(t,a)&&be(i,a,t[a]);return i},X=(i,t)=>De(i,qe(t));frappe.provide("hns.report");$.extend(hns.report,{async get_tablecards_data(i){return frappe.xcall("hns_common_report.utils.utils.get_dashboard_master",{dashboard_name:"",dashboard_type:"Table",name:i})},create_report_header_setting:function(i){var t=frappe.model.get_new_doc("Hns Report Setting");return t.report=i,frappe.ui.form.make_quick_entry("Hns Report Setting",()=>{frappe.msgprint({title:__("Message"),indicator:"blue",message:"Successfully Create Report Header Setting.. "}),html_rep_set=`<a href="${frappe.utils.get_form_link("Hns Report Setting",frappe.query_report.report_name,!1)}" target="_blank" style="color: dodgerblue;">Report Header Setting</a>`,cur_dialog.header.find(".hdr")[0].innerHTML=html_rep_set},null,t),!0},createTooltip:function(i,t,a){let e=1;a&&(e=a),t.forEach(async function(n){var r=".tooltip_dashboard_"+e;e=e+1;var l=i.querySelector(r);n.tooltip_dashboard&&(tooltip_data=await hns.report.get_tablecards_data(n.tooltip_dashboard),l.innerHTML=hns.report.createTableCards(tooltip_data))})},createNumberCards:function(i){var t="";let a=1;return i.forEach(async function(e){let n="tooltip_dashboard_"+a;a=a+1;let r="";e.row_idx==1&&e.header_line1&&(t+="<div style=width:100%>",t+=`<p style="${e.css_text1};">${e.header_line1}</p>`,t+="</div>"),e.row_idx==1&&e.header_line2&&(t+="<div style=width:100%>",t+=`<p style="${e.css_text2};">${e.header_line2}</p>`,t+="</div>"),e.row_idx==1&&e.header_line3&&(t+="<div style=width:100%>",t+=`<p style="${e.css_text3};">${e.header_line3}</p>`,t+="</div>");let l="";e.css_text&&(l=e.css_text),mspace=".";let s="fa fa-rupee";e.favicon&&(s=e.favicon);let p="";e.third_data&&(p=e.third_data);let d=4;e.no_of_lines&&(d=e.no_of_lines);let o=3;e.card_width&&(o=e.card_width);let _=125;e.card_height&&(_=e.card_height),_=="Dynamic"&&(_="2");var f="",c="";e.url_link&&(frappe.is_mobile()?f=`<a onclick="return false" ondblclick="location=this.href" href="${frappe.urllib.get_full_url(e.url_link)}" target="_blank" style='text-decoration:none !important;'>`:f=`<a href="${frappe.urllib.get_full_url(e.url_link)}" target="_blank" style='text-decoration:none !important;'>`,c="</a>");var h="";d==4?t+=`<div class="col-md-8 col-xl-${o} pb" id="mydiv${e.idx}">    
                        ${f}
                        <span class="${n}" id="tooltip" style="overflow-x: scroll;display: block;width: 100%;white-space:nowrap;${h}">${r}</span>
                        <div class="card order-card css_box" style="${l} ;  height:${_}px;">    
                            <div class="card-block">
                                <div>
                                    <span style="float:left; width:90%;">
                                        <h4 class="m-b-20"><b>${e.primary_line}</b></h4>
                                    </span>
                                    <span style="float:right; width:10%; text-align:right;" class="showicon">
                                        <i class="fa fa-refresh" onclick="refresh_div('${e.parent}','${e.name}',${e.idx})"></i>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:left; width:30%;">
                                        <h4><i class="${s}"></i></h4>
                                    </span>
                                    <span style="float:right; width:70%;">
                                        <h4 class="text-right">
                                            <span id="a1">${e.primary_data}</span>
                                        </h4>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:left; width:60%;">
                                        <h5><class=m-b-20"><b>${e.secondary_line}<b></h5>
                                    </span>
                                    <span style="float:right; width:40%;">
                                        <h5 class="text-right">
                                            <span id="a1"><b>${e.secondary_data}</b></span>
                                        </h5>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:right; width:65%;">
                                        <h5 class="m-b-20";"text-right"><b>${p}</b></h5>
                                    </span>
                                </div>
                            </div>    
                        </div>    
                    ${c}
                    </div>`:d==3?t+=`<div class="col-md-8 col-xl-${o} pb" id="mydiv${e.idx}">  
                        ${f}
                        <span class="${n}" id="tooltip" style="overflow-x: scroll;display: block;width: 100%;white-space:nowrap;${h}">${r}</span>
                        <div class="card order-card pa" style="${l} ;  height:${_}px;">    
                            <div class="card-block">
                                <div>
                                    <span style="float:left; width:90%;">
                                        <h4 class="m-b-20"><b>${e.primary_line}</b></h4>
                                    </span>
                                    <span style="float:right; width:10%; text-align:right;" class="showicon">
                                        <i class="fa fa-refresh" onclick="refresh_div('${e.parent}','${e.name}',${e.idx})"></i>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:left; width:30%;">
                                        <h3><i class="${s}"></i></h3>
                                    </span>
                                    <span style="float:right; width:70%;">
                                        <h3 class="text-right">
                                            <span id="a1">${e.primary_data}</span>
                                        </h3>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:left; width:60%;">
                                        <h5><class=m-b-20"><b>${e.secondary_line}<b></h5>
                                    </span>
                                    <span style="float:right; width:40%;">
                                        <h5 class="text-right">
                                            <span id="a1"><b>${e.secondary_data}</b></span>
                                        </h5>
                                    </span>
                                </div>
                            </div>    
                        </div>    
                    </div>`:d==2?t+=`<div class="col-md-8 col-xl-${o} pb" id="mydiv${e.idx}">    
                        ${f}
                        <span class="${n}" id="tooltip" style="overflow-x: scroll;display: block;width: 100%;white-space:nowrap;${h}">${r}</span>
                        <div class="card order-card pa" style="${l};  height:${_}px;">    
                            <div class="card-block">
                                <div>
                                    <span style="float:left; width:90%;">
                                        <h4 class="m-b-20"><b>${e.primary_line}</b></h4>
                                    </span>
                                    <span style="float:right; width:10%; text-align:right;" class="showicon">
                                        <i class="fa fa-refresh" onclick="refresh_div('${e.parent}','${e.name}',${e.idx})"></i>
                                    </span>
                                </div>
                                <div> ${mspace}  </div>
                                <div>
                                    <span style="float:left; width:30%;">
                                        <h3><i class="${s}"></i></h3>
                                    </span>
                                    <span style="float:right; width:70%;">
                                        <h3 class="text-right">
                                            <span id="a1">${e.primary_data}</span>
                                        </h3>
                                    </span>
                                </div>
                            </div>    
                        </div>
                    </div>`:d==1&&(t+=`<div class="col-md-8 col-xl-${o} pb">    
                        ${f}
                        <span class="${n}" id="tooltip" style="overflow-x: auto;display: block;width: 100%;white-space:nowrap;${h}">${r}</span>
                        <div class="card order-card pah" style="${l};  height:${_}px;">    
                            <div class="card-block"> 
                                <h2 class="text-center" style="padding-bottom:0px; margin-bottom:0px;">${e.primary_line}</h2>
                            </div>    
                        </div>    
                    </div>`),e.url_link&&(t+="</a>")}),t},createSingleNumberCard:function(i,t){var a="";let e=t;return i.forEach(async function(n){let r="tooltip_dashboard_"+e,l="",s="";n.css_text&&(s=n.css_text),mspace=".";let p="fa fa-rupee";n.favicon&&(p=n.favicon);let d="";n.third_data&&(d=n.third_data);let o=4;n.no_of_lines&&(o=n.no_of_lines);let _=3;n.card_width&&(_=n.card_width);let f=125;n.card_height&&(f=n.card_height),f=="Dynamic"&&(f="2");var c="",h="";n.url_link&&(frappe.is_mobile()?c=`<a onclick="return false" ondblclick="location=this.href" href="${frappe.urllib.get_full_url(n.url_link)}" target="_blank" style='text-decoration:none !important;'>`:c=`<a href="${frappe.urllib.get_full_url(n.url_link)}" target="_blank" style='text-decoration:none !important;'>`,h="</a>");var v="";o==4?a+=`   
                        ${c}                        
                        <span class="${r}" id="tooltip" style="overflow-x: scroll;display: block;width: 100%;white-space:nowrap;${v}">${l}</span>
                        <div class="card order-card css_box" style="${s} ;  height:${f}px;">    
                            <div class="card-block">
                                <div>
                                    <span style="float:left; width:90%;">
                                        <h4 class="m-b-20"><b>${n.primary_line}</b></h4>
                                    </span>
                                    <span style="float:right; width:10%; text-align:right;" class="showicon">
                                        <i class="fa fa-refresh" onclick="refresh_div('${n.parent}','${n.name}',${n.idx})"></i>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:left; width:30%;">
                                        <h4><i class="${p}"></i></h4>
                                    </span>
                                    <span style="float:right; width:70%;">
                                        <h4 class="text-right">
                                            <span id="a1">${n.primary_data}</span>
                                        </h4>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:left; width:60%;">
                                        <h5><class=m-b-20"><b>${n.secondary_line}<b></h5>
                                    </span>
                                    <span style="float:right; width:40%;">
                                        <h5 class="text-right">
                                            <span id="a1"><b>${n.secondary_data}</b></span>
                                        </h5>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:right; width:65%;">
                                        <h5 class="m-b-20";"text-right"><b>${d}</b></h5>
                                    </span>
                                </div>
                            </div>    
                        </div>    
                    ${h}
                    `:o==3?a+=`
                        <span class="${r}" id="tooltip" style="overflow-x: scroll;display: block;width: 100%;white-space:nowrap;${v}">${l}</span>
                        <div class="card order-card pa" style="${s} ;  height:${f}px;">    
                            <div class="card-block">
                                <div>
                                    <span style="float:left; width:90%;">
                                        <h4 class="m-b-20"><b>${n.primary_line}</b></h4>
                                    </span>
                                    <span style="float:right; width:10%; text-align:right;" class="showicon">
                                        <i class="fa fa-refresh" onclick="refresh_div('${n.parent}','${n.name}',${n.idx})"></i>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:left; width:30%;">
                                        <h3><i class="${p}"></i></h3>
                                    </span>
                                    <span style="float:right; width:70%;">
                                        <h3 class="text-right">
                                            <span id="a1">${n.primary_data}</span>
                                        </h3>
                                    </span>
                                </div>
                                <div>
                                    <span style="float:left; width:60%;">
                                        <h5><class=m-b-20"><b>${n.secondary_line}<b></h5>
                                    </span>
                                    <span style="float:right; width:40%;">
                                        <h5 class="text-right">
                                            <span id="a1"><b>${n.secondary_data}</b></span>
                                        </h5>
                                    </span>
                                </div>
                            </div>    
                        </div>`:o==2?a+=`
                        <span class="${r}" id="tooltip" style="overflow-x: scroll;display: block;width: 100%;white-space:nowrap;${v}">${l}</span>
                        <div class="card order-card pa" style="${s};  height:${f}px;">    
                            <div class="card-block">
                                <div>
                                    <span style="float:left; width:90%;">
                                        <h4 class="m-b-20"><b>${n.primary_line}</b></h4>
                                    </span>
                                    <span style="float:right; width:10%; text-align:right;" class="showicon">
                                        <i class="fa fa-refresh" onclick="refresh_div('${n.parent}','${n.name}',${n.idx})"></i>
                                    </span>
                                </div>
                                <div> ${mspace}  </div>
                                <div>
                                    <span style="float:left; width:30%;">
                                        <h3><i class="${p}"></i></h3>
                                    </span>
                                    <span style="float:right; width:70%;">
                                        <h3 class="text-right">
                                            <span id="a1">${n.primary_data}</span>
                                        </h3>
                                    </span>
                                </div>
                            </div>    
                        </div>`:o==1&&(a+=`
                        <span class="${r}" id="tooltip" style="overflow-x: auto;display: block;width: 100%;white-space:nowrap;${v}">${l}</span>
                        <div class="card order-card pah" style="${s};  height:${f}px;">    
                            <div class="card-block"> 
                                <h2 class="text-center" style="padding-bottom:0px; margin-bottom:0px;">${n.primary_line}</h2>
                            </div>    
                        </div>`),n.url_link&&(a+="</a>")}),a},createTableCards:function(i){var t="";let a=e=>!isNaN(e)&&!isNaN(parseFloat(e));return i.forEach(function(e){var n=JSON.parse(e.tabular_data);e.row_idx==1&&e.header_line1&&(t+='<div style="width:100%;box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf;">',t+=`<p style="${e.css_text1};">${e.header_line1}</p>`,t+="</div>"),e.row_idx==1&&e.header_line2&&(t+='<div style="width:100%;box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf;">',t+=`<p style="${e.css_text2};">${e.header_line2}</p>`,t+="</div>"),e.row_idx==1&&e.header_line3&&(t+='<div style="width:100%;box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf;">',t+=`<p style="${e.css_text3};">${e.header_line3}</p>`,t+="</div>");let r="background:white";e.css_list_table_rows&&(r=e.css_list_table_rows);let l="background-color:#e2e2e2";e.css_list_table_header&&(l=e.css_list_table_header);var s="",p="";t+=`${s}`,t+='<table class="table table-bordered" style="box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf;">',t+="<thead><tr> ",Object.keys(n[0]).forEach(d=>{var o="";a(n[0][d])&&(o="text-align:right"),t+=`<th style="text-transform:propercase ; ${l}; ${o}">${d}</th>`}),t+="</tr></thead>",t+="<tbody>",n.forEach(d=>{t+=`<tr style= ${r}> `,Object.keys(d).forEach(o=>{let _=d[o];var f="";a(_)&&(f="text-align:right"),t+=`<td style=${f}>`+_+"</td>"}),t+="</tr>"}),t+="</tbody>",t+="</table>",t+=`${p}`}),t},report_choice:async function(i,t){let a=!0,e=!0;if(await frappe.model.with_doctype("Hns Report Setting",function(){let n=frappe.get_meta("Hns Report Setting");if(!frappe.perm.has_perm("Hns Report Setting",0,"write",n))return a=!1,!1}),await frappe.model.with_doctype("Hns Report Choice Details",function(){let n=frappe.get_meta("Hns Report Choice Details");if(!frappe.perm.has_perm("Hns Report Choice Details",0,"delete",n))return e=!1,!1}),a){let n=__('<i class="fa fa-gear fa-spin" style="font-size:20px;"></i> Setting');i.page.add_inner_button(__("Edit Report"),()=>{open_report_setting(i,t)},n),i.page.add_inner_button("Column Chooser",()=>{console.log("line 1238"),!(!frappe.query_report.columns||!frappe.query_report.columns.length)&&open_column_chooser(i,t)},n),i.page.add_inner_button(__("Clone Report Choice"),async()=>{clone_report(i,t)},n),i.page.add_inner_button(__("Add Column"),()=>{open_add_column_designer(t)},n),i.page.add_inner_button(__("Custom Field"),()=>{show_custom_field_list(i,t)},n),i.page.add_inner_button(__("Filter Editor"),async()=>{open_filter_editor(t)},n),i.page.add_inner_button(__("Rename Field"),async()=>{rename_field(i,t)},n),i.page.add_inner_button(__("Allow Access"),async()=>{allow_access(t)},n),e&&i.page.add_inner_button(__("Delete Report Choice"),()=>{delete_repo_choice(t)},n),i.page.add_inner_button(__("Pivot"),()=>{open_pivot_designer(t)},n),i.page.add_inner_button(__("Add Running Field"),()=>{show_running_balance_field_list(i,t)},n),i.page.add_inner_button(__("Add Aging Range"),()=>{add_aging(t)},n)}return!0},crostab_formatter:function(i,t,a,e,n){var s,p;if(i=n(i,t,a,e),!e)return i;let r=(s=a.fieldname)==null?void 0:s.startsWith("A"),l=(p=e.row_type)==null?void 0:p.startsWith("h");return i===null?'<div style="display:none"></div>':e.row_type==="h1"?`<div style="
                text-align:center;
                font-weight:bold;
                color:green;
                background:#e6ffeb;
            ">${i||""}</div>`:e.row_type==="grand_total"?a.fieldname===Object.keys(e)[1]?`<div style="
                    text-align:center;
                    font-weight:bold;
                    color:red;
                    padding-left:5px;
                    background:#fff0f0;
                ">${i}</div>`:`<div style="
                text-align:right;
                font-weight:bold;
                color:red;
                background:#fff0f0;
            ">${i}</div>`:e.row_type==="group_total"?a.fieldname===Object.keys(e)[1]?`<div style="
                    text-align:center;
                    font-weight:bold;
                    color:#d35400;
                    background:#fff6e6;
                ">${i}</div>`:`<div style="
                text-align:right;
                font-weight:bold;
                color:#d35400;
                background:#fff6e6;
            ">${i}</div>`:a.fieldname==="total_col"?`<div style="text-align:right;font-weight:bold;color:blue;">${i}</div>`:l&&r?`<div style="text-align:center;font-weight:bold;">
                ${i||""}
            </div>`:r&&e.row_type==="data"?`<div style="text-align:right;">${i||""}</div>`:l?`<div style="font-weight:bold;color:#910c03;">${i||""}</div>`:a.fieldtype==="Float"?`<div style="text-align:right;">${i}</div>`:i},default_formatter:function(i,t,a,e,n){let r=e&&e[`${a.fieldname}_formatter`];r&&(e=Object.assign({},e,{formatter:r})),i=n(i,t,a,e);var l="font-weight:bold;";if(e&&e.formatter){var s="";e.formatter.includes("merge_print_col")?s="hns_grp_hdr":s="hns_grp_tot",e.rep_group_field&&(s="hns_grp_hdr",a.fieldname!=e.rep_group_field&&(l+="content-visibility:hidden;"));var p=e.formatter.split("~"),d="red green blue maroon purple cyan magenta bold";if(p&&p.length>0&&(d.includes(p[0])||p[0].startsWith("#"))){if(a&&a.fieldtype=="Link"){let o=$(i).attr("data-value");o&&(i=o)}p.length>1&&p[1].split("-").length>2&&p[1].split("-")[2].split(":")[1]!=a.fieldname&&(l+="content-visibility:hidden;"),p[0]?i=`<span class=${s} style="color:${p[0]};${l} ">${i}</span>`:i=`<span class=${s} style=${l} ">${i}</span>`}}return e&&e.formatter!==void 0&&e.formatter.includes("page_eject")&&(i='<div class="page-break">'+i+"</div>"),e&&e.formatter!==void 0&&e.formatter.includes("tiny")&&(i='<span style="font-size:8px;">'+i+"</span>"),e&&e.formatter!==void 0&&e.formatter.includes("small")&&(i='<span style="font-size:10px;">'+i+"</span>"),e&&e.formatter!==void 0&&e.formatter.includes("medium")&&(i='<span style="font-size:12px;">'+i+"</span>"),e&&e.formatter!==void 0&&e.formatter.includes("normal")&&(i='<span style="font-size:14px;">'+i+"</span>"),e&&e.formatter!==void 0&&e.formatter.includes("large")&&(i='<span style="font-size:16px;">'+i+"</span>"),i},add_marquee:function(i,t="'color: red;'"){frappe.query_report.$page.find(".page-head .container .hns-marquee").remove(),i&&frappe.query_report.$page.find(".page-head .container").append($(`<marquee class="hns-marquee" onmouseover="this.stop();" onmouseout="this.start();"><div style=${t}>${i}</div></marquee>`))},add_custom_filters:function(i,t){frappe.call({method:"hns_common_report.hns_common_reports.doctype.hns_report_setting.hns_report_setting.get_custom_filters",args:{report_name:t},callback:async function(a){a.message&&a.message.length>0&&(a.message.forEach(e=>{var n={fieldname:e.fieldname,label:e.label,fieldtype:e.fieldtype,options:e.options||"",reqd:e.reqd||0,default:e.default||"",hidden:e.hidden||0};e.width&&(n.width=e.width),e.fieldtype=="Select"&&e.options&&(n.options=e.options.split(`
`).join(`
`)),e.on_change&&(n.on_change=new Function(e.on_change)),e.fieldtype=="MultiSelectList"&&e.options&&!e.get_data&&(get_data=`return frappe.db.get_link_options("${e.options}", txt)`,n.get_data=new Function("txt",get_data)),e.get_data&&(n.get_data=new Function("txt",e.get_data)),i.report_settings.filters.push(n)}),i.setup_filters())}})}});frappe.ui.toolbar.Toolbar=class extends frappe.ui.toolbar.Toolbar{setup_notifications(){super.setup_notifications(),this.favourite=new frappe.ui.Favourite}};function Ne(){let i=new frappe.ui.Dialog({title:"Add Report to Merge",fields:[{label:"PDF Name",fieldname:"pdf_name",fieldtype:"Data",reqd:1},{label:"Orientation",fieldname:"orientation",fieldtype:"Select",options:`Portrait
Landscape`,reqd:1,default:frappe.query_report.get_columns_for_print().length<=8?"Portrait":"Landscape"}],primary_action_label:"Generate PDF",primary_action(t){frappe.call({method:"hns_common_report.utils.report.pdf_report",args:{report:frappe.query_report.report_name,columns:frappe.query_report.get_columns_for_print(),data:frappe.query_report.get_data_for_print(),filters:frappe.query_report.get_filter_values(),filter_meta:frappe.query_reports[frappe.query_report.report_name],print_preview:t.orientation},callback(a){if(a.message){let e=JSON.parse(localStorage.getItem("merge_pdf_report")||"[]");e.push({name:a.message.name,display_name:t.pdf_name,content:a.message}),localStorage.setItem("merge_pdf_report",JSON.stringify(e)),frappe.msgprint("PDF Generated...")}else frappe.msgprint("PDF Generation Failed.")}}),i.hide()}});i.show()}window.gen_report_pdf=Ne;function Ae(){let i=JSON.parse(localStorage.getItem("merge_pdf_report")||"[]");if(!i.length){frappe.msgprint("No reports available to merge");return}let t=new frappe.ui.Dialog({title:"Select PDFs to Merge",fields:[{label:"Select PDFs",fieldname:"selected_pdfs",fieldtype:"MultiCheck",options:i.map((a,e)=>({label:`${a.display_name||"Untitled"}`,value:a.display_name})),reqd:1}],primary_action_label:"Merge and Open",primary_action(a){let e=Array.isArray(a.selected_pdfs)?a.selected_pdfs:[];if(!e.length){frappe.msgprint("No PDF selected.");return}let r=i.filter(s=>e.includes(s.display_name)).map(s=>s.content);frappe.call({method:"hns_common_report.utils.report.merge_pdf_base64",args:{pdfs:JSON.stringify(r)},callback(s){if(!s.message){frappe.msgprint("PDF Merge Failed.");return}let p=new Blob([Uint8Array.from(atob(s.message),d=>d.charCodeAt(0))],{type:"application/pdf"});window.open(URL.createObjectURL(p),"_blank")}});let l=i.filter(s=>!e.includes(s.display_name));l.length?localStorage.setItem("merge_pdf_report",JSON.stringify(l)):localStorage.removeItem("merge_pdf_report"),t.hide()}});t.show()}window.merge_report_pdf=Ae;var ie=class extends frappe.views.QueryReport{load_report(t){super.load_report(t);let a=[{label:__("Add Favourite"),action:()=>{showFavouriteDialog("add")},standard:!0},{label:__("Add Report to Merge"),action:()=>{gen_report_pdf()},standard:!0},{label:__("Merge PDF"),action:()=>{merge_report_pdf()},standard:!0},{label:__("Hns Export"),action:()=>{get_selected_row_export_report(this)},standard:!0},{label:__("Setup Info Robot"),action:()=>{He()},standard:!0},{label:__("Clone Report"),action:()=>{standard_clone()},standard:!0}];frappe.boot.setup_wizard_not_required_apps.includes("hns_whatsapp")&&a.push({label:__("Send Report via WhatsApp"),action:()=>{activity_and_report_send_whatsapp("report")},standard:!0}),a.forEach(e=>{this.menu_items.push(e)})}async setup_filters(){super.setup_filters();let t=this,a=this.page.page_form;await frappe.call({method:"hns_common_report.hns_common_reports.doctype.hns_report_setting.hns_report_setting.get_custom_filters",args:{report_name:this.report_name},callback:async function(e){e.message&&e.message.length>0&&(e.message.map(r=>{if(r.default||delete r.default,r.options||delete r.options,r.get_data||delete r.get_data,r.on_change||delete r.on_change,r.width||delete r.width,r.fieldtype=="MultiSelectList"&&r.options&&!r.get_data){let s=`return frappe.db.get_link_options("${r.options}", txt)`;r.get_data=new Function("txt",s),r.options=""}else r.get_data&&(r.get_data=new Function("txt",r.get_data));let l=t.page.add_field(r,a);return r.default&&l.set_input(r.default),r.get_query&&(l.get_query=r.get_query),r.on_change&&(l.on_change=new Function(r.on_change)),r.onchange=()=>{t.refresh_filters_dependency();let s=t.get_filter_values();t.previous_filters&&JSON.stringify(t.previous_filters)===JSON.stringify(s)||(t.previous_filters=s,setTimeout(()=>t.previous_filters=null,1e4),l.on_change?(typeof l.on_change=="string"&&(l.on_change=new Function(l.on_change)),l.on_change(t)):t._no_refresh||t.refresh(!0))},l=Object.assign(l,r),l}).filter(Boolean).forEach(r=>t.filters.push(r)),t.refresh_filters_dependency())}})}render_datatable(){super.render_datatable(),this.datatable.rowmanager.checkMap=[],this.datatable.rowmanager.refreshRows(),this.$page.find(".dt-toast").addClass("hide")}refresh(){var e,n,r,l,s,p,d,o,_;if(typeof((n=(e=frappe.query_report)==null?void 0:e.report_settings)==null?void 0:n.get_datatable_options)!="function")frappe.query_report.report_settings.get_datatable_options=function(f){return Te(f)};else if((r=this==null?void 0:this.datatable)!=null&&r.options){if(typeof((p=(s=(l=frappe==null?void 0:frappe.query_report)==null?void 0:l.datatable)==null?void 0:s.events)==null?void 0:p.onCheckRow)=="function"){let f=frappe.query_report.datatable.events.onCheckRow;frappe.query_report.datatable.events.onCheckRow=function(c){f.call(this,c),xe.call(this,c)}}if(typeof((_=(o=(d=frappe==null?void 0:frappe.query_report)==null?void 0:d.datatable)==null?void 0:o.events)==null?void 0:_.getRowHTML)=="function"){let f=frappe.query_report.datatable.events.getRowHTML;frappe.query_report.datatable.events.getRowHTML=function(c,h){let v=f?f.call(this,c,h):frappe.DataTable.prototype.getRowHTML.call(this,c,h);return ye.call(this,c,h),v}}}super.refresh(),frappe.query_report.$page.find(".report-footer.hns-footer").remove();var t=$('<div class="report-footer hns-footer"></div>').appendTo(frappe.query_report.page.main),a=$(`
			<div style='display: flex;'>
			<div class='checkbox' style='margin-right: 10px;margin-left: 10px;'><label><input type='checkbox' data-action="checkbox">${__("Report Check")}</input></label></div>			
			</div>
		`);$(t).append(a),a.find(".checkbox").find("[type=checkbox]")[0].checked=!0}get_columns_for_print(t,a){let e=[];return t&&t.columns?e=this.get_visible_columns().filter(n=>t.columns.includes(n.fieldname)):e=this.get_visible_columns(),e}get_print_template(t,a){return a||"print_grid"}checkbox(){frappe.query_report.datatable.options.checkboxColumn?frappe.query_report.datatable.options.checkboxColumn=!1:frappe.query_report.datatable.options.checkboxColumn=!0,frappe.query_report.render_datatable()}extendcolumn(){let t=document.querySelector(".dt-scrollable");if(t){var a=frappe.query_report.$page.find(".report-footer.hns-footer").find(".checkExtendColumn").find("[type=checkbox]")[0].checked;let e=new MutationObserver(()=>{ve()});a?e.observe(t,{childList:!0,subtree:!0}):ve()}}};function ve(){var i=frappe.query_report.$page.find(".report-footer.hns-footer").find(".checkExtendColumn").find("[type=checkbox]")[0].checked;let t="",a=200;document.querySelectorAll(".dt-row").forEach(n=>{if(n.classList.contains("dt-header"))return;n.style.height="",n.style.position="",n.style.top="";let r=n.querySelectorAll(".dt-cell__content"),l=t;r.forEach(s=>{s.style.height=i?"auto":"",s.style.maxHeight="",s.style.overflowX=i?"hidden":"",s.style.whiteSpace=i?"normal":"",s.style.wordBreak=i?"break-word":"",s.style.display=i?"block":"";let p=s.scrollHeight;p>l&&(l=Math.min(p,a))}),n.style.height=i?`${l}px`:"''px",r.forEach(s=>{s.style.height=i?`${l}px`:"''px",s.style.overflowY=l===a?"auto":"hidden",s.style.overflowY=i?s.style.overflowY:"hidden"})})}frappe.views.QueryReport=ie;function Te(i){let t=i.events||{},a=i.getRowHTML;return Object.assign(i,{checkboxColumn:!0,getRowHTML(e,n){let r=a?a.call(this,e,n):frappe.DataTable.prototype.getRowHTML.call(this,e,n);return r=ye.call(this,e,n),r},events:Object.assign({},t,{onCheckRow(e){t.onCheckRow&&t.onCheckRow.call(this,e),xe.call(this,e)}})})}function ye(i,t){let a=frappe.DataTable.prototype.getRowHTML.call(this,i,t);return t%2===0&&(a=a.replace("<tr",'<tr style="background-color:#f0f0f0;"')),a}function xe(i){if(i&&i.length){let t=".dt-row.dt-row-"+i[0].rowIndex;frappe.query_report.datatable.rowmanager.getCheckedRows().includes(i[0].rowIndex.toString())?frappe.query_report.$report.find(t).find(".dt-cell").addClass("report-chk"):frappe.query_report.$report.find(t).find(".dt-cell").removeClass("report-chk")}}function He(){frappe.route_options={report:frappe.query_report.report_name,subject:frappe.query_report.report_name,user:frappe.session.user,filters:JSON.stringify(frappe.query_report.get_filter_values()),from_report:!1},frappe.new_doc("Hns Info Robot")}frappe.provide("frappe.search");frappe.ui.Favourite=class{constructor(){this.tabs={};let t=`
			<li class="nav-item dropdown dropdown-help dropdown-mobile">
				<button
					class="btn-reset nav-link help-icon text-muted"
					title="Help"
				>
					<span class="fa fa-question" style="font-size:20px; color:#007cff;"></span>
				</button>
			</li>
			`,a=`<li class="nav-item dropdown dropdown-favourite dropdown-mobile hidden">
			<button
				class="btn-reset nav-link favourite-icon text-muted"
				data-toggle="dropdown"
				aria-haspopup="true"
				aria-expanded="false"
			>
				<span class="favourite-seen">
					<span class="sr-only">{{ __("No new favourite report") }}</span>
					<span class="fa fa-heart-o" style="font-size:17px;stroke:none;"></span>
				</span>
				<span class="favourite-unseen">
					<span class="sr-only">{{ __("You have unseen notifications") }}</span>
					<span class="fa fa-heart" style="font-size:17px;color:red"></span>
				</span>
			</button>
			<div class="dropdown-menu favourite-list dropdown-menu-right" role="menu">
				<div class="favourite-list-header">
					<div class="header-items"></div>
					<div class="header-actions"></div>
				</div>
				<div class="favourite-list-body">
					<div class="panel-favourite"></div>
				</div>
			</div>
		</li>`,e=$("header.navbar > .container > .navbar-collapse > ul");e.prepend(a),e.find(".dropdown-favourite").after(t),this.make(),frappe.ui.favourite_instance=this}make(){this.dropdown=$(".navbar").find(".dropdown-favourite").removeClass("hidden"),this.dropdown_list=this.dropdown.find(".favourite-list"),this.header_items=this.dropdown_list.find(".header-items"),this.header_actions=this.dropdown_list.find(".header-actions"),this.body=this.dropdown_list.find(".favourite-list-body"),this.panel_changelog_feed=this.dropdown_list.find(".panel-favourite"),this.user=frappe.session.user,this.setup_headers(),this.setup_dropdown_events()}setup_headers(){this.categories=[{label:__("Favourite Report"),id:"changelog_feed",view:le,el:this.panel_changelog_feed}];let t=e=>`<li class="favourite-category ${e.id=="changelog_feed"?"active":""}"
   					id="${e.id}"
					style="display:none"
   					data-toggle="collapse"
   				>${e.label}</li>`,a=$('<ul class="favourite-item-tabs nav nav-tabs" role="tablist"></ul>');this.categories=this.categories.map(e=>(e.$tab=$(t(e)),e.$tab.on("click",n=>{n.stopImmediatePropagation(),this.switch_tab(e)}),a.append(e.$tab),e)),a.appendTo(this.header_items),this.categories.forEach(e=>{this.make_tab_view(e)}),this.switch_tab(this.categories[0])}switch_tab(t){this.categories.forEach(a=>{a.$tab.removeClass("active")}),t.$tab.addClass("active"),Object.keys(this.tabs).forEach(a=>this.tabs[a].hide()),this.tabs[t.id].show()}make_tab_view(t){let a=new t.view(t.el,this.dropdown);this.tabs[t.id]=a}setup_dropdown_events(){this.dropdown.on("hide.bs.dropdown",t=>{let a=$(t.currentTarget).data("closable");return $(t.currentTarget).data("closable",!0),a}),this.dropdown.on("click",t=>{$(t.currentTarget).data("closable",!0)})}};frappe.ui.favourite={get_notification_config(){return frappe.xcall("frappe.desk.notifications.get_notification_info").then(i=>(frappe.ui.favourite.config=i,i))},show_open_count_list(i){frappe.ui.favourite.config?this.route_to_list_with_filters(i):this.get_notification_config().then(()=>{this.route_to_list_with_filters(i)})},route_to_list_with_filters(i){let t=frappe.ui.favourite.config.conditions[i];t&&$.isPlainObject(t)&&(frappe.route_options||(frappe.route_options={}),$.extend(frappe.route_options,t)),frappe.set_route("List",i)}};var ae=class{constructor(t,a){this.wrapper=t,this.parent=a,this.max_length=20,this.container=$("<div></div>").appendTo(this.wrapper),this.make()}show(){this.container.show()}hide(){this.container.hide()}},le=class extends ae{make(){this.favourite_icon=this.parent.find(".favourite-icon"),this.favourite_icon.attr("title",__("Favourite Report")).tooltip({delay:{show:600,hide:100},trigger:"hover"}),this.reload()}toggle_notification_icon(t){this.favourite_icon.find(".favourite-seen").toggle(t),this.favourite_icon.find(".favourite-unseen").toggle(!t)}reload(){frappe.xcall("hns_common_report.hns_common_reports.doctype.hns_fav_report_config.hns_fav_report_config.get_fav_report_items").then(t=>{this.render_changelog_feed_html(t||[]),t.length>0?this.toggle_notification_icon(!1):this.toggle_notification_icon(!0)})}render_changelog_feed_html(t){this.main_html(t)}main_html(t){if(this.container.html(""),t&&t.length){let a=t.reduce((e,n)=>{var r;return(e[r=n.report_group]||(e[r]=[])).push(n),e},{});frappe.db.get_list("Hns Fav Reports Group Master",{fields:["name","master_mode"]}).then(e=>{let n=e.filter(d=>d.master_mode==="Module Master"),r=e.filter(d=>d.master_mode==="Group Master"),l=this.render_master_html(n,a),s=this.render_group_html(r,a),p=`
					<div class="tree-container">
						<ul id="myUL">
							${l}
							${s}
						</ul>
					</div>
				`;this.container.html(p),$(".navbar").find(".dropdown-favourite").find(".favourite-list").off("click",".edit-fav, .delete-fav").on("click",".edit-fav",d=>this.handle_edit_click(d,t)).on("click",".delete-fav",async d=>await this.handle_delete_click(d,t)),this.container.find(".caret").each(function(){$(this).on("click",function(d){d.stopPropagation(),$(this).siblings(".nested").first().toggleClass("active"),$(this).toggleClass("caret-down")})})})}else{let a=`
				<div class="favourite-null-state">
					<div class="text-center">
						<img src="/assets/frappe/images/ui-states/notification-empty-state.svg" 
							alt="Generic Empty State" 
							class="null-state">
						<div class="subtitle">
							${__("There is nothing favourite report to show you right now.")}
						</div>
					</div>
				</div>`;this.container.html(a)}}render_group_html(t,a){if(!t||!t.length)return"";let e="";return t.forEach(n=>{let r=a[n.name];if(!r||!r.length)return;let l=[...new Set(r.map(p=>p.name.split("~")[0].trim()))],s="";l.forEach(p=>{let d=r.filter(_=>_.name.startsWith(p)),o="";d.forEach(_=>{o+=`<li>${this.item_html(_)}</li>`}),s+=`
					<li>
						<span class="caret">${p}</span>
						<ul class="nested">${o}</ul>
					</li>
				`}),e+=`
				<li>
					<span class="caret">${n.name}</span>
					<ul class="nested">${s}</ul>
				</li>
			`}),e.trim()===""?"":`
			<li><span class="caret">Group Master</span>
				<ul class="nested">
					${e}
				</ul>
			</li>
		`}render_master_html(t,a){if(!t||!t.length)return"";let e="";return t.forEach(n=>{let r=a[n.name];if(!r||!r.length)return;let l=[...new Set(r.map(p=>p.name.split("~")[0].trim()))],s="";l.forEach(p=>{let d=r.filter(_=>_.name.startsWith(p)),o="";d.forEach(_=>{o+=`<li>${this.item_html(_)}</li>`}),s+=`
					<li>
						<span class="caret">${p}</span>
						<ul class="nested">${o}</ul>
					</li>
				`}),e+=`
				<li>
					<span class="caret">${n.name}</span>
					<ul class="nested">${s}</ul>
				</li>
			`}),e.trim()===""?"":`
			<li><span class="caret">Module Master</span>
				<ul class="nested">
					${e}
				</ul>
			</li>
		`}item_html(t){let a=t.title||"Unnamed Fav Report",e=`
			<div class="message favourite-item"
				title="${a}"
				data-toggle="tooltip"
				data-placement="top">
				${a}
			</div>
		`,n=`
			<a class="recent-item favourite-item"
				href="${t.link}"
				data-name="${t.title}"
				target="_blank" 
				rel="noopener noreferrer">
				
				<div class="favourite-body">
					${e}
				</div>
				
				<div class="favourite-actions">
					<span class="btn-edit edit-fav" title="Edit" data-toggle="tooltip">
						<i class="fa fa-edit"></i>
					</span>
					<span class="btn-delete delete-fav" title="Delete" data-toggle="tooltip">
						<i class="fa fa-trash-o"></i>
					</span>
				</div>
			</a>
		`;return setTimeout(()=>{typeof $=="function"&&$.fn.tooltip&&$('[data-toggle="tooltip"]').tooltip()},100),n}async handle_delete_click(t,a){t.preventDefault(),t.stopPropagation();let n=$(t.currentTarget).closest(".favourite-item").data("name"),r=a.find(l=>l.title===n);r&&await frappe.db.exists("Hns Fav Report Config",r.name)&&await this.delete_fav_report(r)}async delete_fav_report(t){if(!this.deleting){this.deleting=!0;try{await frappe.db.delete_doc("Hns Fav Report Config",t.name),frappe.boot.fav_report=(frappe.boot.fav_report||[]).filter(a=>a.name!==t.name),this.reload(),frappe.show_alert({message:__("Favourite report deleted successfully"),indicator:"green"})}catch(a){console.error("Error deleting favourite report:",a),frappe.msgprint({title:__("Error"),message:__("Unable to delete favourite report. Check console for details."),indicator:"red"})}finally{this.deleting=!1}}}open_edit_dialog(t){frappe.db.get_value("Hns Fav Report Config",{favourite_report_name:t.title,user:frappe.session.user},"*").then(a=>{if(!a.message)return frappe.msgprint(__("Favourite report not found"));let e=a.message;we("edit",e)})}handle_edit_click(t,a){t.preventDefault(),t.stopPropagation();let n=$(t.currentTarget).closest(".favourite-item").data("name"),r=a.find(l=>l.title===n);r&&frappe.db.exists("Hns Fav Report Config",r.name)&&this.open_edit_dialog(r)}};function we(i,t=null){let a=frappe.ui.favourite_instance,n=(frappe.query_report&&frappe.query_report.filters?frappe.query_report.filters:[]).filter(o=>o.fieldtype==="Date").map(o=>({label:o.label,value:o.fieldname}));i==="edit"&&n.length===0&&(t.from_date_field&&n.push({label:t.from_date_field,value:t.from_date_field}),t.to_date_field&&n.push({label:t.to_date_field,value:t.to_date_field}));let r=[{label:__(""),value:""},...n.map(o=>({label:o.label,value:o.value}))],l=i==="edit",s=l?"Edit Favourite Report":"Add Favourite Report",p=[];l||p.push({label:"Favourite Name",fieldname:"fav_name",fieldtype:"Data",default:"",reqd:1}),p.push({label:"Report Group",fieldname:"report_group",fieldtype:"Link",options:"Hns Fav Reports Group Master",default:l?t.report_group:"",reqd:1},{label:"From Date Field",fieldname:"from_date",fieldtype:"Select",options:r,default:l?t.from_date_field:""},{label:"To Date Field",fieldname:"to_date",fieldtype:"Select",options:r,default:l?t.to_date_field:""},{label:"Period",fieldname:"period",fieldtype:"Link",options:"Hns Period Master",default:l?t.period:""});let d=new frappe.ui.Dialog({title:s,fields:p,primary_action_label:l?"Update":"Save",primary_action:function(o){var v;if(o.from_date||o.to_date||o.period){let R=[];o.from_date||R.push("From Date"),o.to_date||R.push("To Date"),o.period||R.push("Period"),R.length>0&&frappe.throw(`<b>${R.join(", ")} ${R.length>1?"are":"is"} mandatory.</b>`)}let _=o.from_date,f=o.to_date,c=((v=frappe.query_report)==null?void 0:v.get_filter_values(!0))||{},h={};if(Object.entries(c).forEach(([R,m])=>{Array.isArray(m)&&m.length===0||m==null||m===""||(h[R]=m)}),!l&&Object.keys(h).length===0){frappe.msgprint(__("No report filters detected to save."));return}if(l)frappe.db.set_value("Hns Fav Report Config",t.name,{report_group:o.report_group,from_date_field:_,to_date_field:f,period:o.period}).then(()=>{frappe.msgprint(__("Favourite report updated successfully")),d.hide(),a.tabs.changelog_feed.reload()});else{let R=`${frappe.query_report.report_name}~${frappe.session.user}~${o.fav_name}`;frappe.db.insert({doctype:"Hns Fav Report Config",favourite_report_name:o.fav_name,user:frappe.session.user,fav_report:R,report_group:o.report_group,report:frappe.query_report.report_name,from_date_field:_,to_date_field:f,period:o.period,filter:JSON.stringify(h),filters_with_values:JSON.stringify(h),enabled:1}).then(()=>{frappe.msgprint(__("Favourite Report saved successfully.")),d.hide(),a.tabs.changelog_feed.reload()})}}});d.show()}window.showFavouriteDialog=we;$(document).on("click",".help-icon",function(){let i=frappe.boot["Doctype~Hns Url Master~Wiki Url"],t="";if(!i){frappe.msgprint(__("Base wiki URL not configured"));return}function a(e){return i.replace(/\/$/,"")+"/"+e.replace(/^\/+/,"")}if(frappe.query_report&&frappe.boot.wiki_map){let e="Report:-"+frappe.query_report.report_name;frappe.boot.wiki_map[e]&&(t=a(frappe.boot.wiki_map[e]))}if(!t){let e=frappe.get_route();if(e&&(e[0]==="List"||e[0]==="Form")){let n="DocType:-"+e[1];frappe.boot.wiki_map&&frappe.boot.wiki_map[n]&&(t=a(frappe.boot.wiki_map[n]))}}t?window.open(t,"_blank"):frappe.msgprint(__("No wiki link found for this page"))});function ze(i){let t=i.datatable.rowmanager.getCheckedRows();if(!t.length){frappe.msgprint(__("Please select rows."));return}t=t.map(e=>parseInt(e));let a=frappe.report_utils.get_export_dialog(i.report_name,[],({file_format:e,export_in_background:n,csv_delimiter:r,csv_quoting:l})=>{let s={cmd:"frappe.desk.query_report.export_query",report_name:i.report_name,file_format_type:e,filters:i.get_filter_values(!0),applied_filters:{},visible_idx:t,csv_delimiter:r,csv_quoting:l,include_indentation:0,include_filters:0,export_in_background:n,include_hidden_columns:0,custom_columns:i.custom_columns||[]};n?frappe.call({method:s.cmd,args:s}):open_url_post(frappe.request.url,s),a.hide()});a.show()}window.get_selected_row_export_report=ze;async function Oe(i,t){let a=!0,e={};if(await frappe.model.with_doctype("Hns Report Setting",function(){let r=frappe.get_meta("Hns Report Setting");if(!frappe.perm.has_perm("Hns Report Setting",0,"write",r))return a=!1,!1}),await frappe.model.with_doctype("Hns Report Choice Details Items",function(){let r=frappe.get_meta("Hns Report Choice Details Items");$.map(r.fields,function(l){l.options&&(e[l.fieldname]=l.options)})}),await frappe.model.with_doctype("Hns Report Choice Details",function(){let r=frappe.get_meta("Hns Report Choice Details")}),a){let r=[{fieldtype:"Check",fieldname:"show_column",label:"Show Column",in_list_view:1,columns:1},{fieldtype:"Data",fieldname:"label",label:"Label",in_list_view:1,columns:2,reqd:1},{fieldtype:"Data",fieldname:"fieldname",label:"Field Name",read_only:0,reqd:1},{fieldtype:"Select",fieldname:"fieldtype",label:"Type",in_list_view:1,columns:1,reqd:1,options:e.fieldtype},{fieldtype:"Select",fieldname:"align",label:"Align",in_list_view:1,columns:1,reqd:1,options:e.align},{fieldtype:"Float",fieldname:"width",label:"Width",in_list_view:1,columns:1},{fieldtype:"Int",fieldname:"precision",label:"Precision",in_list_view:1,columns:1},{fieldtype:"Data",fieldname:"options",label:"Options",in_list_view:0,hidden:0},{fieldtype:"Select",fieldname:"group",label:"Group",in_list_view:1,columns:1,options:e.group},{fieldtype:"Check",fieldname:"total",label:"Total",in_list_view:1,columns:1},{fieldtype:"Select",fieldname:"sort",label:"Sort",options:e.sort,in_list_view:1,columns:1},{fieldtype:"Select",fieldname:"sort_by",label:"Sort By",options:e.sort_by,in_list_view:0,columns:0,default:"ascending"},{fieldtype:"Link",fieldname:"doctype",label:"Doctype",options:"DocType",in_list_view:0,columns:0},{fieldtype:"Data",fieldname:"link_field",label:"Link Field",in_list_view:0,columns:0},{fieldtype:"Select",fieldname:"pivot_area",label:"Pivot Area",options:e.pivot_area,in_list_view:1,columns:1},{fieldtype:"Select",fieldname:"summary_type",label:"Summary Type",in_list_view:0,columns:0,options:e.summary_type},{fieldtype:"Select",fieldname:"date_format",label:"Date Format",options:e.date_format,in_list_view:0,columns:0},{fieldtype:"Check",fieldname:"pivot_unique_col",label:"Pivot Column Unique Show",in_list_view:0,columns:0},{fieldtype:"Color",fieldname:"color",label:"Color",in_list_view:0,columns:0},{fieldtype:"Code",fieldname:"expression_editor",label:"Expression Editor",in_list_view:0,columns:0,hidden:1},{fieldtype:"Check",fieldname:"add_filter",label:"Add Filter",in_list_view:0,columns:0},{fieldtype:"Check",fieldname:"filter_field",label:"Add Field",in_list_view:0,columns:0}];var n=frappe.query_report.columns.filter(function(d){if(d.ar_index!=0)return d});let l=new frappe.ui.Dialog({title:"Report Setting",fields:[{fieldtype:"Data",fieldname:"report",label:"Report",reqd:1,read_only:1,default:frappe.query_report.report_name},{fieldtype:"Data",fieldname:"sort_order",label:"Report Order"},{fieldtype:"Check",fieldname:"all_col_show",label:"All Column Show",default:1,onchange:function(){ischecked=0,l.get_value("all_col_show")&&(ischecked=1),l.fields_dict.report_table.grid.grid_rows.forEach(d=>{d.doc.show_column=ischecked,d.refresh_field("show_column")})}},{fieldtype:"Column Break",fieldname:"column_break_1",label:null},{fieldtype:"Data",fieldname:"base_report_name",label:"Base Report Name",reqd:1,default:frappe.query_report.get_filter_value(t)},{fieldtype:"Select",fieldname:"report_mode",label:"Report Mode",in_list_view:1,columns:1,reqd:1,options:`Details
Details+Summary
Only Summary
Pivot
Cross Tab`,onchange:function(){Le(l),l.get_value("report_mode")=="Pivot"?(l.fields_dict.remove_zero_row_total.toggle(1),l.fields_dict.remove_zero_col_total.toggle(1)):(l.fields_dict.remove_zero_row_total.toggle(0),l.fields_dict.remove_zero_col_total.toggle(0)),["Details","Details+Summary"].includes(l.get_value("report_mode"))?l.fields_dict.hide_report_total.toggle(1):l.fields_dict.hide_report_total.toggle(0)}},{fieldtype:"Check",fieldname:"remove_zero_row_total",label:"Remove Zero Row Total"},{fieldtype:"Check",fieldname:"remove_zero_col_total",label:"Remove Zero Column Total"},{fieldtype:"Check",fieldname:"hide_report_total",label:"Hide Report Total"},{fieldtype:"Section Break",fieldname:"section_break_items"},{fieldtype:"Table",fieldname:"report_table",cannot_add_rows:0,cannot_delete_rows:1,fields:r,data:n},{fieldtype:"Page Break",fieldname:"page_break_items"},{label:__("Allowed User List"),fieldname:"allowed_user_list",fieldtype:"MultiSelectPills",get_data:function(d){return frappe.db.get_link_options("User",d,{enabled:1})}},{label:__("Allowed Role List"),fieldname:"allowed_role_list",fieldtype:"MultiSelectPills",get_data:function(d){return frappe.db.get_link_options("Role",d,{disabled:0})}},{fieldtype:"Section Break",fieldname:"column_break_1",label:null},{fieldtype:"Check",fieldname:"group_page_eject",label:"Group wise page eject",default:0},{fieldtype:"Small Text",fieldname:"report_parameters",label:"Report Parameters"},{fieldtype:"Long Text",fieldname:"additional_fields",label:"Additional Fields"},{fieldtype:"Long Text",fieldname:"join_table",label:"Join Table"},{fieldtype:"Column Break",fieldname:"column_break_1",label:null},{fieldtype:"Check",fieldname:"report_list_separator",label:"Report List Separator",default:0},{fieldtype:"Small Text",fieldname:"formatting_parameters",label:"Formatting Parameters"},{fieldtype:"Long Text",fieldname:"preset_filters",label:"Preset Filters"}],size:"large",primary_action_label:"Save",primary_action(d){let o=frappe.query_report.get_filter(t).df.options.filter(m=>d.base_report_name==m.label);if(o&&o.length==0&&(frappe.query_report.get_filter(t).df.options.push({label:d.base_report_name,value:d.base_report_name}),frappe.query_report.get_filter(t).set_options(),frappe.query_report.get_filter(t).set_value(d.base_report_name)),d.report_table){var _=!1,f=!1,c=!1;for(let m of d.report_table){if(m&&m.group==""&&m.show_column&&((m.fieldtype=="Date"||m.fieldtype=="Datetime")&&m.idx==1&&frappe.throw("Date field not allowed as a column in the first row."),!"Cross Tab".includes(d.report_mode)))break;if(m&&m.pivot_area=="Column"&&m.fieldtype=="Date"&&!m.date_format){frappe.throw("Date format cannot be blank if the date is a column in the pivot table.");break}"Cross Tab".includes(d.report_mode)&&m.pivot_area=="Column"&&(_=!0),"Cross Tab".includes(d.report_mode)&&m.pivot_area=="Row"&&(f=!0),"Cross Tab".includes(d.report_mode)&&m.pivot_area=="Value"&&(c=!0)}if("Cross Tab".includes(d.report_mode)){var h="";_||(h+="Column field cannot be selected in the pivot report.<br>"),f||(h+="Row field cannot be selected in the pivot report.<br>"),c||(h+="Value field cannot be selected in the pivot report.<br>"),h&&frappe.throw(h)}}var v=l.fields_dict.allowed_user_list.get_values().join(","),R=l.fields_dict.allowed_role_list.get_values().join(",");frappe.call({method:"hns_common_report.hns_common_reports.doctype.hns_report_choice_details.hns_report_choice_details.save_report",args:{report:d.report,base_report:d.base_report_name,report_mode:d.report_mode,item:d.report_table,group_page_eject:d.group_page_eject,formatting_parameters:d.formatting_parameters||"",report_parameters:d.report_parameters||"",allowed_user_list:v,allowed_role_list:R,sort_order:d.sort_order||"",report_list_separator:d.report_list_separator,additional_fields:d.additional_fields||"",join_table:d.join_table||"",preset_filters:d.preset_filters||"",remove_zero_row_total:d.remove_zero_row_total?d.remove_zero_row_total:!1,remove_zero_col_total:d.remove_zero_col_total?d.remove_zero_col_total:!1,hide_report_total:d.hide_report_total?d.hide_report_total:!1},callback:function(m){m.message&&(frappe.query_report.refresh(),l.hide())}}),l.hide()},secondary_action_label:"Get Base Query",secondary_action(){let d=frappe.query_report.report_name;if(!d){frappe.msgprint(__("Please select Report"));return}let o=frappe.boot.report_queries||{};o[d]?frappe.msgprint({title:__("Base Query"),message:o[d],indicator:"green"}):frappe.msgprint({message:__("No query found for this report"),indicator:"orange"})}});l.$wrapper.find(".grid-row-check").css("display","none"),l.get_field("report_table").grid.grid_pagination.page_length=50,l.show(),$(document).on("change",'[data-fieldname="report_mode"]',function(d){l.get_value("report_mode")=="Pivot"?(l.set_value("remove_zero_row_total",1),l.set_value("remove_zero_col_total",1)):(l.set_value("remove_zero_row_total",0),l.set_value("remove_zero_col_total",0))}),setTimeout(()=>{var d=frappe.query_report.datatable.datamanager.columns.map(o=>o.id);l.fields_dict.report_table.grid.grid_rows.forEach(o=>{let _=!1;d.includes(o.doc.fieldname)?(o.doc.show_column=1,_=!0):o.doc.show_column=0,["Float","Int"].includes(o.doc.fieldtype)&&(o.doc.total=1),o.refresh_field("show_column"),o.refresh_field("total"),$(o.row).find(".row-check").prop("checked",_)})},200);let s="",p="";frappe.call({method:"hns_common_report.hns_common_reports.doctype.hns_report_choice_details.hns_report_choice_details.get_detail",args:{report:l.get_field("report").value||frappe.query_report.report_name,base_report:l.get_field("base_report_name").value||frappe.query_report.get_filter_value(t)},callback:async function(d){console.log("line 562",d),await frappe.db.exists("Hns Report Setting",frappe.query_report.report_name).then(c=>{c?p=`<h5 class = "hdr" style="padding-top: 10px;padding-right: 20px;"><a href="${frappe.utils.get_form_link("Hns Report Setting",frappe.query_report.report_name,!1)}" target="_blank" style="color: dodgerblue;">Report Header Setting</a></h5>`:p=`<h5 class = "hdr" style="padding-top: 10px;padding-right: 20px;"><a onclick="return hns.report.create_report_header_setting('${frappe.query_report.report_name}')"
                            style="color: dodgerblue;">Create Report Header Setting</a></h5>`}),s=`<h5 style="padding-top: 10px;padding-right: 20px;"><a href="${frappe.utils.get_form_link("Hns Report Choice Details",d.message[0].name,!1)}" target="_blank" style="color: crimson;">Report Choice</a></h5>`;var o=d.message[0];if(o.report_mode&&l.set_value("report_mode",o.report_mode),l.set_value("remove_zero_row_total",o.remove_zero_row_total),l.set_value("remove_zero_col_total",o.remove_zero_col_total),l.set_value("hide_report_total",o.hide_report_total),o.group_page_eject&&l.set_value("group_page_eject",o.group_page_eject),o.allowed_user_list){var _=[];o.allowed_user_list.substr(o.allowed_user_list.length-1,1)==","?_=o.allowed_user_list.slice(0,-1).split(","):_=o.allowed_user_list.split(","),l.set_value("allowed_user_list",_)}if(o.allowed_role_list){var f=[];o.allowed_role_list.substr(o.allowed_role_list.length-1,1)==","?f=o.allowed_role_list.slice(0,-1).split(","):f=o.allowed_role_list.split(","),l.set_value("allowed_role_list",f)}o.sort_order&&l.set_value("sort_order",o.sort_order),o.report_parameters&&l.set_value("report_parameters",o.report_parameters),o.report_list_separator&&l.set_value("report_list_separator",o.report_list_separator),o.formatting_parameters&&l.set_value("formatting_parameters",o.formatting_parameters),o.additional_fields&&l.set_value("additional_fields",o.additional_fields),o.join_table&&l.set_value("join_table",o.join_table),o.preset_filters&&l.set_value("preset_filters",o.preset_filters),l.fields_dict.report_table.grid.grid_rows.forEach(c=>{var h=d.message.filter(v=>v.label==c.doc.label)[0];h&&(c.doc.total=h.total,c.doc.group=h.group,c.doc.sort=h.sort,c.doc.sort_by=h.sort_by,c.doc.pivot_area=h.pivot_area,c.doc.summary_type=h.summary_type,c.doc.date_format=h.date_format,c.doc.pivot_unique_col=h.is_unique_pivot_col,c.doc.color=h.color,c.doc.expression_editor=h.expression_editor,h.ref_doctype&&(c.doc.doctype=h.ref_doctype,c.doc.link_field=h.link_field)),c.refresh_field("total"),c.refresh_field("group"),c.refresh_field("sort"),c.refresh_field("sort_by"),c.refresh_field("pivot_area"),c.refresh_field("summary_type"),c.refresh_field("date_format"),c.refresh_field("doctype"),c.refresh_field("link_field"),c.refresh_field("pivot_unique_col"),c.refresh_field("color"),c.refresh_field("expression_editor")}),l.header.find(".modal-title").css("padding-right","20px"),l.header.find(".fill-width.flex.title-section").append(s),l.header.find(".fill-width.flex.title-section").append(p)}})}}function Le(i){i.fields_dict.report_mode.value=="Pivot"?(i.fields_dict.report_table.grid.update_docfield_property("precision","in_list_view",0),i.fields_dict.report_table.grid.update_docfield_property("pivot_area","in_list_view",1),i.fields_dict.report_table.grid.reset_grid()):(i.fields_dict.report_table.grid.update_docfield_property("precision","in_list_view",1),i.fields_dict.report_table.grid.update_docfield_property("pivot_area","in_list_view",0),i.fields_dict.report_table.grid.reset_grid())}window.open_report_setting=Oe;var re="items",P="zone_column";var oe=null;async function je(){if(oe)return oe;let i={summary_type:[],date_format:[]};return await frappe.model.with_doctype("Hns Report Choice Details Items",function(){frappe.get_meta("Hns Report Choice Details Items").fields.forEach(a=>{a.fieldname==="summary_type"&&a.options&&(i.summary_type=a.options.split(`
`).filter(Boolean)),a.fieldname==="date_format"&&a.options&&(i.date_format=a.options.split(`
`).filter(Boolean))})}),oe=i,i}async function Pe(i,t=null){let a=t||frappe.query_report.get_filter_value(i),e=frappe.query_report.report_name;if(!a){frappe.msgprint("Select Report Choice first");return}let n=await frappe.db.get_value("Hns Report Choice Details",{variant:a,report_name:e},["name"]);if(!n.message){frappe.msgprint("Record not found");return}let r=n.message.name,l=await frappe.db.get_doc("Hns Report Choice Details",r);if(l.report_mode!=="Pivot"){frappe.msgprint("Pivot Designer only works when Report Mode is Pivot ");return}let s=l[re]||[],p=await je(),d=new frappe.ui.Dialog({title:"Pivot Designer",size:"medium",fields:[{fieldname:"pivot_html",fieldtype:"HTML"}],primary_action_label:"Save",primary_action:async()=>{await Ge(d,l)}});d.$wrapper.find(".modal-title").html(`
    <div>Pivot Designer</div>
    <span class="pv-header-toggles">
        <span class="pv-toggle-item">
            <label class="pv-switch">
                <input type="checkbox" id="toggle_remove_zero_row" ${l.remove_zero_row_total?"checked":""}>
                <span class="pv-switch-slider"></span>
            </label>
            <span class="pv-toggle-text">Remove Zero Row Total</span>
        </span>
        <span class="pv-toggle-item">
            <label class="pv-switch">
                <input type="checkbox" id="toggle_remove_zero_col" ${l.remove_zero_col_total?"checked":""}>
                <span class="pv-switch-slider"></span>
            </label>
            <span class="pv-toggle-text">Remove Zero Col Total</span>
        </span>
    </span>
    `),d.fields_dict.pivot_html.$wrapper.html(Me());let o=d.$wrapper,_={"":"list_filter",Row:"list_row",Column:"list_column",Value:"list_data"};s.forEach(f=>{if(!f.fieldname)return;let c=_[f.pivot_area]||"list_filter",h=Ie(f,p);o.find(`#${c}`).append(h)}),We(o),Je(o),Ue(o),de(o),se(o),ne(o),o.find("#search_filter").on("keyup",function(){let f=$(this).val().toLowerCase();o.find("#list_filter .pivot-row").each(function(){$(this).toggle($(this).find(".pivot-row-label").text().toLowerCase().includes(f))})}),d.show()}function Me(){return`
    <style>
        :root {
            --pv-primary: #3b82f6;
            --pv-primary-dark: #2563eb;

            --pv-bg: #f8fafc;
            --pv-panel-bg: #dcedfc;
            --pv-list-bg: #ffffff;
            --pv-border: #b7d3ec;

            --pv-text: #374151;
            --pv-text-light: #ffffff;
            --pv-text-muted: #5b6b82;

            --pv-search-bg: #ffffff;
            --pv-search-border: #cbd5e1;

            --pv-count-bg: #ffffff;
            --pv-count-border: #aacbeb;
            --pv-count-text: #4a90e2;

            --pv-hover: linear-gradient(135deg,#6ba9ea,#9fd3fb);
            --pv-panel-accent: #4a90e2;
            --pv-panel-border: #dbe7f7;

            --pv-icon-filter: #e2a03f;
            --pv-icon-row: #28a745;
            --pv-icon-column: #4a90e2;
            --pv-icon-data: #e14e4e;

            --pv-shadow: 0 8px 24px rgba(0,0,0,.08);
            --pv-shadow-soft: 0 4px 12px rgba(0,0,0,.12);
        }

        [data-theme="dark"],
        body[data-theme="dark"],
        body.dark {
            --pv-primary: #3b82f6;
            --pv-primary-dark: #2563eb;

            --pv-bg: #1b1d22;
            --pv-panel-bg: #262b33;
            --pv-list-bg: #20242b;
            --pv-border: #434b57;

            --pv-text: #eceff4;
            --pv-text-light: #ffffff;
            --pv-text-muted: #9aa5b5;

            --pv-search-bg: #2a2f38;
            --pv-search-border: #505967;

            --pv-count-bg: #2a2f38;
            --pv-count-border: #505967;
            --pv-count-text: #7fb8ff;

            --pv-hover: linear-gradient(135deg,#3f7dd8,#5797f0);
            --pv-panel-accent: #3b82f6;
            --pv-panel-border: #3a4150;

            --pv-icon-filter: #e2a03f;
            --pv-icon-row: #34d058;
            --pv-icon-column: #5797f0;
            --pv-icon-data: #f16b6b;

            --pv-shadow: 0 8px 24px rgba(0,0,0,.35);
            --pv-shadow-soft: 0 4px 12px rgba(0,0,0,.3);
        }

        .pivot-wrapper {
            display:flex; flex-direction:column; gap:10px;
            max-width:640px; margin:0 auto;
            background: var(--pv-bg);
            padding: 10px;
            border-radius: 12px;
        }
        .pivot-grid {
            display:grid;
            grid-template-columns: 1fr 1fr;
            grid-template-rows: 1fr 1fr;
            gap:12px;
        }
        .pivot-box {
            background: var(--pv-panel-bg);
            border: 1px solid var(--pv-border);
            border-radius:6px;
            padding:6px;
            box-shadow: var(--pv-shadow);
            transition:all .15s ease;
            display:flex;
            flex-direction:column;
        }
        .pivot-box.dragover {
            border-color: var(--pv-primary);
            box-shadow: 0 0 0 3px rgba(59,130,246,.25);
        }
        .pivot-box h6 {
            display:flex; align-items:center; gap:6px;
            font-weight:600; margin-bottom:6px; color: var(--pv-text);
            text-transform:uppercase; font-size:11px; letter-spacing:.4px;
        }
        .pivot-box .zone-count {
            background: var(--pv-count-bg); color: var(--pv-count-text);
            border-radius:10px;
            padding:0 7px; font-size:10.5px; font-weight:600;
            border:1px solid var(--pv-count-border);
        }
        #zone_filter h6 i { color: var(--pv-icon-filter); }
        #zone_row h6 i { color: var(--pv-icon-row); }
        #zone_column h6 i { color: var(--pv-icon-column); }
        #zone_data h6 i { color: var(--pv-icon-data); }

        /* Reduced-width, fixed-height scrollable LIST (Column-Chooser style) */
        .pivot-list {
            list-style:none; margin:0; padding:0;
            height:185.8px;
            overflow-y:auto;
            border:1px solid var(--pv-border);
            border-radius:px;
            background: var(--pv-list-bg);
            box-shadow: inset 0 1px 3px rgba(0,0,0,0.1);
        }
        .pivot-row {
            display:flex;
            align-items:center;
            gap:6px;
            padding:6px 6px;
            border-bottom:1px solid var(--pv-border);
            font-size:12px;
            color: var(--pv-text);
            cursor:grab;
            background: var(--pv-list-bg);
        }
        .pivot-row:last-child { border-bottom:1px solid var(--pv-border); }
        .pivot-row:hover {
            background: var(--pv-hover) !important;
            color: var(--pv-text-light) !important;
        }
        .pivot-row:hover .gear-toggle { color: var(--pv-text-light); }
        .pivot-row.dragging { opacity:.35; }
        .pivot-row-label { flex:1; }

        /* Insertion indicator lines for reordering up/down within a list */
        .pivot-row.drop-above { box-shadow: inset 0 2px 0 0 var(--pv-primary); }
        .pivot-row.drop-below { box-shadow: inset 0 -2px 0 0 var(--pv-primary); }

        .pivot-row .gear-toggle {
            display:none; /* only shown per update_zone_controls() rules */
            color: var(--pv-text-muted); cursor:pointer; font-size:12px;
            padding:2px 5px; border-radius:5px;
        }

        /* .show-gear = row is currently allowed to open its options panel:
           - any row inside Data Area
           - a Date/Datetime row inside Row Area / Column Area
           - ANY row inside Column Area (needed for the Total toggle) */
        .pivot-row.show-gear { cursor:pointer; }
        .pivot-row.show-gear .gear-toggle { display:inline-block; }

        /* Options panel \u2014 elevated card style, opens right under its row */
        .pivot-options-panel {
            display:none;
            margin:2px 6px 6px 16px;
            padding:5px 8px;
            background: var(--pv-list-bg);
            border:1px solid var(--pv-panel-border);
            border-left:3px solid var(--pv-panel-accent);
            border-radius:6px;
            box-shadow:0 2px 6px rgba(74,144,226,0.12);
            gap:12px;
            flex-wrap:wrap;
            align-items:flex-end;
            font-size:12px;
        }
        .pivot-options-panel.open { display:flex; }
        .pivot-options-panel .opt-group { display:flex; flex-direction:column; gap:3px; }
        .pivot-options-panel label {
            font-size:10px; color: var(--pv-text-muted); text-transform:uppercase;
            letter-spacing:.4px; font-weight:600;
        }
        .pivot-options-panel select {
            font-size:12px; padding:4px 6px; border:1px solid var(--pv-search-border);
            border-radius:5px; min-width:110px; background: var(--pv-search-bg);
            color: var(--pv-text); cursor:pointer;
        }
        .pivot-options-panel select:focus {
            outline:none; border-color: var(--pv-primary);
            box-shadow:0 0 0 2px rgba(59,130,246,.15);
        }
        /* Total toggle (Column Area only) */
        .pivot-options-panel .opt-group.total-group {
            flex-direction:row;
            align-items:center;
            gap:6px;
        }
        .pivot-options-panel .opt-total {
            cursor:pointer;
        }

        .pivot-search {
            width:100%; padding:4px 6px; margin-bottom:6px;
            border:1px solid var(--pv-search-border); border-radius:2px; font-size:12px;
            background: var(--pv-search-bg); color: var(--pv-text);
            box-sizing: border-box;
        }
        .pivot-search::placeholder { color: var(--pv-text-muted); }

        .pivot-empty-hint { color: var(--pv-text-muted); font-size:11px; font-style:italic; padding:8px; text-align:center; }

        /* Scrollbar \u2014 matches Column Chooser's field-list scrollbar */
        .pivot-list::-webkit-scrollbar { width: 8px; }
        .pivot-list::-webkit-scrollbar-track { background: var(--pv-bg); border-radius: 10px; }
        .pivot-list::-webkit-scrollbar-thumb { background: var(--pv-border); border-radius: 10px; }
        .pivot-list::-webkit-scrollbar-thumb:hover { background: var(--pv-primary); }


        /* iOS-style toggle switches next to dialog title */
        .pv-header-toggles {
            display:flex;
            align-items:center;
            justify-content:center;
            gap:20px;
            width:100%;
            margin-top:8px;
            padding-top:8px;
        }
        .pv-toggle-item {
            display:inline-flex;
            align-items:center;
            gap:7px;
        }
        .pv-toggle-item .pv-toggle-text {
            font-size:11px;
            font-weight:600;
            color: var(--pv-primary);
            text-transform:none;
            letter-spacing:0;
        }
        .pv-switch { position:relative; display:inline-block; width:34px; height:19px; flex-shrink:0; }
        .pv-switch input { opacity:0; width:0; height:0; position:absolute; }
        .pv-switch-slider {
            position:absolute; inset:0; cursor:pointer;
            background:#c9d3e0; transition:.2s; border-radius:19px;
        }
        .pv-switch-slider:before {
            content:""; position:absolute; height:15px; width:15px; left:2px; bottom:2px;
            background:#fff; transition:.2s; border-radius:50%;
            box-shadow:0 1px 3px rgba(0,0,0,.3);
        }
        .pv-switch input:checked + .pv-switch-slider { background: var(--pv-primary); }
        .pv-switch input:checked + .pv-switch-slider:before { transform: translateX(15px); }
        [data-theme="dark"] .pv-switch-slider,
        body.dark .pv-switch-slider { background:#4a5160; }
    </style>

    <div class="pivot-wrapper">
        <div class="pivot-grid">
            <div class="pivot-box" id="zone_filter" data-zone="">
                <h6><i class="fa fa-filter"></i> Filter Area </h6>
                <input type="text" class="pivot-search" id="search_filter" placeholder="Search fields...">
                <ul class="pivot-list" id="list_filter"></ul>
            </div>
             <div class="pivot-box" id="zone_column" data-zone="Column" >
                <h6><i class="fa fa-columns"></i> Column Area </h6>
                <ul style="height: 219px;" class="pivot-list" id="list_column"></ul>
            </div>
            <div class="pivot-box" id="zone_row" data-zone="Row">
                <h6><i class="fa fa-align-justify"></i> Row Area </h6>
                <ul  style="height: 219px;"class="pivot-list" id="list_row"></ul>
            </div>
            <div class="pivot-box" id="zone_data" data-zone="Value">
                <h6><i class="fa fa-calculator"></i> Data Area </h6>
                <ul  style="height: 219px;" class="pivot-list" id="list_data"></ul>
            </div>
        </div>
    </div>`}function Ie(i,t){let a=i.fieldname,e=i.label||i.fieldname,n=String(i.fieldtype||"").trim(),r=["date","datetime"].includes(n.toLowerCase()),l=t.summary_type.map(o=>`<option value="${o}" ${i.summary_type===o?"selected":""}>${o}</option>`).join(""),s=t.date_format.map(o=>`<option value="${o}" ${i.date_format===o?"selected":""}>${o}</option>`).join(""),p=$(`
        <li class="pivot-row ${r?"is-date-field":""}" draggable="true"
            data-fieldname="${a}"
            data-fieldtype="${n}"
            data-label="${e}">
            <span class="pivot-row-label">${e}</span>
            <i class="fa fa-sliders gear-toggle" title="Field options"></i>
        </li>
    `),d=$('<li class="pivot-options-panel"></li>');return d.append(`
        <div class="opt-group summary-group">
            <label>Summary Type</label>
            <select class="opt-summary-type">${l}</select>
        </div>
    `),r&&d.append(`
            <div class="opt-group date-group">
                <label>Date Format</label>
                <select class="opt-date-format">${s}</select>
            </div>
        `),d.append(`
        <div class="opt-group total-group">
            <label style="margin-bottom:0;">
                <input type="checkbox" class="opt-total" ${i.total?"checked":""}>
                Show Total
            </label>
        </div>
    `),d.append(`
        <div class="opt-group unique-group">
            <label style="margin-bottom:0;">
                <input type="checkbox" class="opt-unique" ${i.is_unique_pivot_col?"checked":""}>
                Show Unique
            </label>
        </div>
    `),p.data("panel",d),p}function Je(i){i.on("click",".pivot-row",function(t){let a=$(this);if(!a.hasClass("show-gear"))return;let e=a.data("panel");!e||(e.parent().length||a.after(e),e.toggleClass("open"))})}function ke(i){let t=i.attr("data-label")||i.find(".pivot-row-label").text();i.find(".pivot-row-label").text(t)}function ne(i){i.find(".pivot-row").each(function(){ke($(this))})}function Be(i){i.find(".pivot-row").each(function(){let t=$(this).data("panel");t&&t.removeClass("open")})}function Ue(i){i.on("change",".opt-summary-type, .opt-date-format, .opt-total, .opt-unique",function(){let a=$(this).closest(".pivot-options-panel").prev(".pivot-row");a.length&&ke(a)})}function $e(i,t,a){return t!==P||a===P?!1:i.find("#list_column .pivot-row").length>=1?(frappe.msgprint({title:__("Not Allowed"),message:__("Only 1 field is allowed in the Column Area."),indicator:"orange"}),!0):!1}function We(i){i.on("dragstart",".pivot-row",function(t){t.originalEvent.dataTransfer.setData("text/plain",$(this).data("fieldname")),t.originalEvent.dataTransfer.effectAllowed="move",$(this).addClass("dragging"),Be(i)}),i.on("dragend",".pivot-row",function(){$(this).removeClass("dragging"),i.find(".pivot-box").removeClass("dragover")}),i.on("dragenter",".pivot-box",function(t){t.preventDefault()}),i.on("dragover",".pivot-box",function(t){t.preventDefault(),t.originalEvent.dataTransfer.dropEffect="move",$(this).addClass("dragover")}),i.on("dragleave",".pivot-box",function(t){!$(this).has(t.relatedTarget).length&&this!==t.relatedTarget&&$(this).removeClass("dragover")}),i.on("dragover",".pivot-row",function(t){t.preventDefault(),t.stopPropagation();let a=$(this),e=this.getBoundingClientRect(),n=t.originalEvent.clientY-e.top;a.removeClass("drop-above drop-below"),n<e.height/2?a.addClass("drop-above"):a.addClass("drop-below")}),i.on("dragleave",".pivot-row",function(){$(this).removeClass("drop-above drop-below")}),i.on("drop",".pivot-row",function(t){t.preventDefault(),t.stopPropagation();let a=$(this),e=a.hasClass("drop-above");a.removeClass("drop-above drop-below");let n=t.originalEvent.dataTransfer.getData("text/plain");if(!n)return;let r=i.find(`.pivot-row[data-fieldname="${n}"]`);if(!r.length||r.is(a))return;let l=a.closest(".pivot-box").attr("id"),s=r.closest(".pivot-box").attr("id");if($e(i,l,s))return;let p=r.data("panel");p&&(p.removeClass("open").detach(),l===P&&s!==P&&p.find(".opt-total").prop("checked",!0)),e?a.before(r):a.after(r),de(i),se(i),ne(i)}),i.on("drop",".pivot-box",function(t){t.preventDefault(),t.stopPropagation(),$(this).removeClass("dragover");let a=t.originalEvent.dataTransfer.getData("text/plain");if(!a)return;let e=i.find(`.pivot-row[data-fieldname="${a}"]`);if(!e.length)return;let n=$(this).attr("id"),r=e.closest(".pivot-box").attr("id");if($e(i,n,r))return;let l=e.data("panel");l&&(l.removeClass("open").detach(),n===P&&r!==P&&l.find(".opt-total").prop("checked",!0)),$(this).find(".pivot-list").append(e),de(i),se(i),ne(i)})}function se(i){i.find(".pivot-row").each(function(){let t=$(this),a=t.closest(".pivot-box").attr("id"),e=t.hasClass("is-date-field"),n=a==="zone_data",r=a==="zone_row"||a==="zone_column",l=a===P,s=a==="zone_row",p=n||r&&e||l||s;t.toggleClass("in-data-area",n),t.toggleClass("show-gear",p);let d=t.data("panel");!d||(p?(d.find(".summary-group").toggle(n),d.find(".date-group").toggle((n||r)&&e),d.find(".total-group").toggle(l),d.find(".unique-group").toggle(s)):d.removeClass("open").detach())})}function de(i){["list_row","list_column","list_data"].forEach(t=>{let a=i.find(`#${t}`);a.find(".pivot-empty-hint").remove(),a.find(".pivot-row").length||a.append('<li class="pivot-empty-hint">Drag fields here...</li>')})}async function Ge(i,t){let a=i.$wrapper,e={},n={},r={},l={},s={},p={},d={list_filter:"",list_row:"Row",list_column:"Column",list_data:"Value"};Object.keys(d).forEach(f=>{a.find(`#${f} .pivot-row`).each(function(){let c=$(this),h=c.data("fieldname");e[h]=d[f],n[h]=f==="list_filter"?0:1;let v=c.data("panel");if(!v)return;if(f==="list_data"){let m=v.find(".opt-summary-type");m.length&&(r[h]=m.val())}if(f==="list_column"){let m=v.find(".opt-total");m.length&&(s[h]=m.is(":checked")?1:0)}if(f==="list_row"){let m=v.find(".opt-unique");m.length&&(p[h]=m.is(":checked")?1:0)}let R=v.find(".opt-date-format");R.length&&(l[h]=R.val())})});let o=t,_=o[re]||[];_.forEach(f=>{f.fieldname in e&&(f.pivot_area=e[f.fieldname],f.show_column=n[f.fieldname],f.fieldname in r&&(f.summary_type=r[f.fieldname]),f.fieldname in l&&(f.date_format=l[f.fieldname]),f.fieldname in s&&(f.total=s[f.fieldname]),f.fieldname in p&&(f.is_unique_pivot_col=p[f.fieldname]))}),o[re]=_,o.remove_zero_row_total=a.find("#toggle_remove_zero_row").is(":checked")?1:0,o.remove_zero_col_total=a.find("#toggle_remove_zero_col").is(":checked")?1:0,await frappe.call({method:"frappe.client.save",args:{doc:o}}),frappe.msgprint("Pivot layout saved successfully"),i.hide(),frappe.query_report&&frappe.query_report.refresh&&frappe.query_report.refresh()}window.open_pivot_designer=Pe;async function Ye(i,t,a){let e=frappe.query_report.get_filter_value(a),n=frappe.query_report.report_name,r=await frappe.db.get_value("Hns Report Choice Details",{variant:e,report_name:n},["report_mode"]),l=r.message&&r.message.report_mode==="Pivot";$(i).toggle(!l)}window.toggle_column_chooser=Ye;async function Ve(i,t){var F,k;i._column_cache||(i._column_cache={});let a=i.get_filter_value(t),e=i.columns.filter(u=>u.ar_index!==0);i._column_cache[a]||(i._column_cache[a]={all_columns:e.slice(),visible_columns:e.map(u=>u.fieldname)}),i._all_columns=i._column_cache[a].all_columns,i._visible_columns=i._column_cache[a].visible_columns;let n={};await frappe.model.with_doctype("Hns Report Choice Details Items",function(){let u=frappe.get_meta("Hns Report Choice Details Items");$.map(u.fields,function(C){C.options&&(n[C.fieldname]=C.options)})});let r=frappe.query_report.report_name,l=await frappe.db.get_value("Hns Report Choice Details",{variant:a,report_name:r},["name","report_mode"]);if(l.message.report_mode==="Pivot"){frappe.msgprint(__("This action is not supported for Pivot reports."));return}let s=null;(F=l.message)!=null&&F.name&&(s=await frappe.db.get_doc("Hns Report Choice Details",l.message.name));let p=new frappe.ui.Dialog({title:"Column Chooser",size:"extra-large",fields:[{fieldtype:"Select",fieldname:"report_mode",label:"Report Mode",reqd:1,options:`Details
Details+Summary
Only Summary`,columns:6},{fieldtype:"Column Break"},{fieldtype:"Check",fieldname:"hide_report_total",label:"Hide Report Total",columns:6},{fieldtype:"Section Break"},{fieldname:"html",fieldtype:"HTML"}],primary_action_label:"Apply",primary_action(u){u.report_mode==="Pivot"?(p.hide(),open_pivot_designer(t)):(Ze(p,t,u,s),p.hide())},secondary_action_label:"Reset",secondary_action(){Xe(p)}});p.$wrapper.find(".section-break").css({"margin-top":"0px","margin-bottom":"0px","padding-top":"0px","padding-bottom":"0px"}),await frappe.require("https://cdn.jsdelivr.net/npm/sortablejs@1.15.2/Sortable.min.js");let d=`
        <style>
            #column-chooser-dialog {
                --primary: #3b82f6;
                --primary-dark: #2563eb;

                --bg: #f8fafc;
                --panel-bg: #dcedfc;
                --list-bg: #ffffff;
                --border: #b7d3ec;

                --text: #374151;
                --text-light: #ffffff;

                --search-bg: #ffffff;
                --search-border: #cbd5e1;

                --button-bg: #94d2fb;
                --button-icon: #222;

                --hover: linear-gradient(135deg,#6ba9ea,#9fd3fb);
                --active: linear-gradient(135deg,#4a90e2,#7fc1f8);

                --scroll-track: #f1f5f9;
                --scroll-thumb: #cbd5e1;

                --shadow: 0 8px 24px rgba(0,0,0,.08);
            }

            /* Dark theme */
            [data-theme="dark"] #column-chooser-dialog,
            body.dark #column-chooser-dialog,
            body[data-theme="dark"] #column-chooser-dialog {

                --bg: #1b1d22;
                --panel-bg: #262b33;
                --list-bg: #20242b;
                --border: #434b57;

                --text: #eceff4;
                --text-light: #ffffff;

                --search-bg: #2a2f38;
                --search-border: #505967;

                --button-bg: #3b82f6;
                --button-icon: #ffffff;

                --hover: linear-gradient(135deg,#3f7dd8,#5797f0);
                --active: linear-gradient(135deg,#2563eb,#3b82f6);

                --scroll-track: #2d333c;
                --scroll-thumb: #5b6572;

                --shadow: 0 8px 24px rgba(0,0,0,.35);
            }

            .column-chooser-container {
                display: flex;
                gap: 18px;
                align-items: stretch;
                padding: 10px;
                background: var(--bg);
                border-radius: 12px;
            }

            /* Left & Right Panels */

            .column-box {
                flex: 1;
                display: flex;
                flex-direction: column;
                background: var(--panel-bg);
                border: 1px solid var(--border);
                border-radius: 12px;
                padding: 14px 6px 6px 6px;
                box-shadow: var(--shadow);
                min-width: 200px;
            }

            .column-box h5 {
                margin: 0 0 12px;
                color: var(--text);
                font-weight: 600;
                text-align: center;
            }

            /* Search */

            .search-box {
                width: 100%;
                padding: 4px 12px;
                margin-bottom: 12px;
                background:var(--search-bg);
                color:var(--text);
                border: 1px solid var(--search-border);
                border-radius: 8px;
                font-size: 14px;
                transition: .25s;
                outline: none;
                box-sizing: border-box;
            }

            .search-box::placeholder{
                color:#8b95a7;
            }

            .search-box:focus {
                border-color: var(--primary);
                box-shadow: 0 0 0 3px rgba(59,130,246,.15);
            }

            /* List */
            
            .column-box select {
                flex: 1;
                min-height: 300px;
                width: 100%;
                border: 1px solid #aacbeb;
                border-radius: 6px;
                background: #ffffff;
            }
            
            .column-box select option {
                padding: 6px;
                border-bottom: 1px solid #dcdcdc;
            }
            .column-box select option:checked,
            .column-box select option:focus,
            .column-box select option:hover {
                background: linear-gradient(135deg, #4a90e2, #6bbcff) !important;
                color: #fff !important;
            }

            .field-list {
                flex: 1;
                height: 340px;
                min-height: 340px;
                max-height: 340px;
                margin: 0;
                padding: 0;
                list-style: none;
                border:1px solid var(--border);
                border-radius: 6px;
                background:var(--list-bg);
                overflow-y: auto;
                overflow-x: hidden;
            }

            .field-list li{
                padding:2px 10px;
                color:var(--text);
                align-items: center;
                border-bottom:1px solid var(--border);
                cursor:pointer;
                user-select:none;
            }

            .field-list li.active{
                background:var(--active);
                color:var(--text-light);
            }

            .field-list li:hover:not(.active) {
                background:var(--hover);
                color:var(--text-light);
            }

            .sortable-ghost{
                opacity:.4;
            }

            .sortable-chosen{
                background:#d6ebff;
            }

            body.dark .sortable-chosen,
            body[data-theme="dark"] .sortable-chosen{
                background:#334155;
            }

            .sortable-drag{
                background:var(--primary);
                color:white;
            }

            /* Button Groups */

            .button-box {
                display: flex;
                flex-direction: column;
                justify-content: center;
                gap: 12px;
            }

            /* Buttons */

            .move-btn {
                width: 52px;
                height: 52px;
                border: none;
                border-radius: 10px;
                background:var(--button-bg);
                cursor: pointer;
                transition: all .25s ease;
                display: flex;
                align-items: center;
                justify-content: center;
                box-shadow: 0 4px 12px rgba(0,0,0,.12);
            }

            .move-btn:hover {
                background:var(--primary-dark);
                transform: translateY(-2px);
            }

            .move-btn:active {
                transform: scale(.95);
            }

            .move-btn i {
                font-size: 20px;
                color:var(--button-icon);
                transition: .25s;
            }

            .move-btn:hover i {
                color: white;
            }

            #move_all_left i,
            #move_all_right i {
                font-size: 24px;
            }

            /* Scrollbar */

            .field-list::-webkit-scrollbar {
                width: 8px;
            }

            .field-list::-webkit-scrollbar-track {
                background:var(--scroll-track);
                border-radius: 10px;
            }

            .field-list::-webkit-scrollbar-thumb {
                background:var(--scroll-thumb);
                border-radius: 10px;
            }

            .field-list::-webkit-scrollbar-thumb:hover {
                background: #94a3b8;
            }

            /* ================================
            Group Field Context Menu
            ================================ */

            .group-field-context-menu {
                display: none;

                position: fixed;

                z-index: 1000000;

                min-width: 180px;

                background: #ffffff;
                color: #374151;

                border: 1px solid #cbd5e1;
                border-radius: 6px;

                box-shadow: 0 8px 24px rgba(0, 0, 0, .25);

                padding: 4px 0;

                font-size: 13px;
            }


            /* Main menu item */

            .context-menu-item {
                position: relative;

                display: flex;
                align-items: center;

                min-height: 34px;

                padding: 6px 10px;

                cursor: pointer;

                white-space: nowrap;

                background: #ffffff;
                color: #374151;
            }


            .menu-icon {
                width: 24px;

                margin-right: 6px;

                text-align: center;

                font-weight: 600;
            }


            .submenu-arrow {
                margin-left: auto;

                padding-left: 20px;

                font-size: 10px;
            }


            .date-format-submenu {
                display: none;

                position: fixed;

                z-index: 1000001;

                min-width: 160px;

                background: #ffffff;
                color: #374151;

                border: 1px solid #cbd5e1;
                border-radius: 6px;

                box-shadow: 0 8px 24px rgba(0, 0, 0, .25);

                padding: 4px 0;
            }


            /* Don't use the old absolute positioning */
            /*
            .context-menu-item.has-submenu:hover > .date-format-submenu {
                display: block;
            }
            */

            .summary-submenu {
                display: none;

                position: fixed;

                z-index: 1000001;

                min-width: 160px;

                background: #ffffff;
                color: #374151;

                border: 1px solid #cbd5e1;
                border-radius: 6px;

                box-shadow: 0 8px 24px rgba(0, 0, 0, .25);

                padding: 4px 0;
            }


            /* Don't use the old absolute positioning */
            /*
            .context-menu-item.has-submenu:hover > .summary-submenu {
                display: block;
            }
            */


            .date-format-item {
                display: flex;
                align-items: center;

                min-height: 30px;

                padding: 5px 10px;

                cursor: pointer;

                white-space: nowrap;

                background: #ffffff;
                color: #374151;
            }

            .date-format-item:hover {
                background: linear-gradient(135deg, #6ba9ea, #9fd3fb);
                color: #ffffff;
            }


            .date-format-icon {
                width: 28px;

                text-align: center;

                margin-right: 5px;

                font-weight: 600;
            }


            .date-format-item.selected {
                background: linear-gradient(135deg, #4a90e2, #7fc1f8);
                color: #ffffff;
            }

            
            .summary-item {
                display: flex;
                align-items: center;

                min-height: 30px;

                padding: 5px 10px;

                cursor: pointer;

                white-space: nowrap;

                background: #ffffff;
                color: #374151;
            }

            .summary-item:hover {
                background: linear-gradient(135deg, #6ba9ea, #9fd3fb);
                color: #ffffff;
            }


            .summary-icon {
                width: 28px;

                text-align: center;

                margin-right: 5px;

                font-weight: 600;
            }


            .summary-item.selected {
                background: linear-gradient(135deg, #4a90e2, #7fc1f8);
                color: #ffffff;
            }

            .show-total-checkbox {
                margin-right: 8px;
                cursor: pointer;
            }

            #color-picker-container {
                display: none;
                position: fixed;
                z-index: 1000002;

                background: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 6px;

                box-shadow: 0 8px 24px rgba(0, 0, 0, .25);

                padding: 8px;
            }
            .color-menu-item {
                position: relative;
                display: block;
            }

            .color-picker-inline {
                display: none;
                margin-top: -24px;
                padding: 4px 0;
            }

            .color-menu-item.color-open .color-picker-inline {
                display: block;
            }
            /* Responsive */

            @media (max-width: 900px) {
                .column-chooser-container {
                    flex-direction: column;
                }

                .button-box {
                    flex-direction: row;
                    justify-content: center;
                    flex-wrap: wrap;
                }

                .move-btn {
                    width: 48px;
                    height: 48px;
                }

                .column-box select {
                    min-height: 220px;
                }
            }
        </style>
        
        <div class="column-chooser-container" id="column-chooser-dialog">
            <div class="column-box">
                <h5><b>Hidden Fields</b></h5>
                <input type="text" id="search_hidden" class="search-box" placeholder="Search...">
                <ul id="hidden_fields" class="field-list"></ul>
            </div>
            <div class="button-box">
                <button class="move-btn" id="move_all_right"><i class="fa fa-angle-double-right"></i></button>
                <button class="move-btn" id="to_right"><i class="fa fa-caret-right"></i></button>
                <button class="move-btn" id="to_left"><i class="fa fa-caret-left"></i></button>
                <button class="move-btn" id="move_all_left"><i class="fa fa-angle-double-left"></i></button>
            </div>
            <div class="column-box">
                <h5><b>Visible Fields</b></h5>
                <input type="text" id="search_visible" class="search-box" placeholder="Search...">
                <ul id="visible_fields" class="field-list"></ul>
            </div>
            <div class="button-box">
                <button class="move-btn" id="move_up"><i class="fa fa-arrow-up"></i></button>
                <button class="move-btn" id="move_down"><i class="fa fa-arrow-down"></i></button>
            </div>
            <div class="column-box">
                <h5><b>Group Fields</b></h5>
                <input type="text" id="search_group" class="search-box" placeholder="Search...">
                <ul id="group_fields" class="field-list"></ul>
            </div>
        </div>
        
        <div id="group-field-context-menu" class="group-field-context-menu">
            <div class="context-menu-item" data-action="show-total">
                <input
                    type="checkbox"
                    class="show-total-checkbox"
                    id="show-total-checkbox"
                >
                <span>Show Total</span>
            </div>

            <div class="context-menu-item color-menu-item" data-action="color">
                <span>Color</span>

                <div class="color-picker-inline">
                    <div id="field-color-picker"></div>
                </div>
            </div>

            <div class="context-menu-item has-submenu" data-action="date-format-type">
                <span>Date Format</span>
                <span class="submenu-arrow">\u25B6</span>

                <div class="date-format-submenu">

                </div>
            </div>

            <div class="context-menu-item has-submenu" data-action="summary-type">
                <span>Summery Type</span>
                <span class="submenu-arrow">\u25B6</span>

                <div class="summary-submenu">

                </div>
            </div>
        </div>
    `,o=p.$wrapper,_=[];s&&s.items&&(_=s.items.filter(u=>Number(u.show_column)===1).sort((u,C)=>Number(u.idx||0)-Number(C.idx||0)).map(u=>u.fieldname)),p.fields_dict.html.$wrapper.html(d);let f=frappe.ui.form.make_control({parent:o.find("#field-color-picker"),df:{fieldtype:"Color",fieldname:"field_color",label:"",change:function(){if(!x||!x.length)return;let u=f.get_value(),C=x.data("group-settings")||{};C.color=u,x.data("group-settings",C)}},render_input:!0});f.refresh();let c={},h={},v={},R={},m={};s&&(p.set_value("report_mode",s.report_mode||"Details"),p.set_value("hide_report_total",s.hide_report_total||0),s.items.forEach(u=>{u.group&&(c[u.fieldname]=Number(u.group)),h[u.fieldname]=Number(u.total||0),u.date_format&&(v[u.fieldname]=u.date_format),u.summary_type&&(R[u.fieldname]=u.summary_type),u.color&&(m[u.fieldname]=u.color)}));let b=[],g=[],y=[];i._all_columns.forEach(u=>{let C=u.fieldname;c[C]?b.push(u):_.includes(C)?g.push(u):y.push(u)}),b.sort((u,C)=>Number(c[u.fieldname]||0)-Number(c[C.fieldname]||0)),g.sort((u,C)=>_.indexOf(u.fieldname)-_.indexOf(C.fieldname)),[...b,...g,...y].forEach(u=>{let C;c[u.fieldname]?C="#group_fields":_.includes(u.fieldname)?C="#visible_fields":C="#hidden_fields";let E=m[u.fieldname]||"";o.find(C).append(`
            <li data-field="${u.fieldname}">
                <span class="field-label">${u.label}</span>

                <span
                    class="field-color-indicator"
                    style="
                        background-color: ${E||"transparent"};
                        ${E?"":"display:none;"}
                    "
                ></span>
            </li>
        `),o.find(`${C} li[data-field="${u.fieldname}"]`).data("group-settings",{show_total:Number(h[u.fieldname]||0)===1,date_format:v[u.fieldname]||null,summary_type:R[u.fieldname]||null,color:m[u.fieldname]||null})}),o.find("#visible_fields li:first").addClass("active"),o.on("click",".field-list li",function(u){u.ctrlKey||$(this).siblings().removeClass("active"),$(this).toggleClass("active")});let x=null,S=null;o.on("contextmenu","#group_fields li, #visible_fields li",function(u){u.preventDefault(),u.stopPropagation(),x=$(this),S=$(this).data("field");let C=o.find("#group-field-context-menu"),E=s.items.find(B=>B.fieldname===S),A=E&&E.fieldtype==="Date",M=E&&["Int","Float","Currency"].includes(E.fieldtype),J=$(this).closest("#visible_fields").length>0,I=$(this).closest("#group_fields").length>0;if(C.find('[data-action="show-total"]').toggle(M||I),C.find('[data-action="date-format-type"]').toggle(A),C.find('[data-action="summary-type"]').toggle(J&&M),C.find('[data-action="color"]').toggle(I),!(C.find(".context-menu-item").filter(function(){return $(this).css("display")!=="none"}).length>0)){C.hide();return}let N=x.data("group-settings")||{};f.set_value(N.color||"");let j=!!N.show_total;C.find("#show-total-checkbox").prop("checked",j),C.find('[data-action="show-total"]').toggleClass("total-enabled",j),C.find(".date-format-item").removeClass("selected"),N.date_format&&C.find(`.date-format-item[data-value="${N.date_format}"]`).addClass("selected"),C.find(".summary-item").removeClass("selected"),N.summary_type&&C.find(`.summary-item[data-value="${N.summary_type}"]`).addClass("selected"),C.css({display:"block",left:u.clientX+"px",top:u.clientY+"px"})}),o.on("click",'[data-action="color"]',function(u){if(u.stopPropagation(),o.find(".color-picker-inline").show(),$(this).addClass("color-open"),x&&x.length){let E=x.data("group-settings")||{};f.set_value(E.color||"")}}),$(document).off("click.groupFieldMenu").on("click.groupFieldMenu",function(u){if(!$(u.target).closest("#group-field-context-menu").length){if($(u.target).closest("#group_fields li").length||$(u.target).closest("#visible_fields li").length){o.find("#group-field-context-menu").hide(),o.find(".color-picker-inline").hide(),o.find('[data-action="color"]').removeClass("color-open");return}$(u.target).closest(".color-picker-popover, .color-picker, .color-picker-container").length||$(u.target).closest('[data-action="color"]').length||(o.find("#group-field-context-menu").hide(),o.find(".color-picker-inline").hide(),o.find('[data-action="color"]').removeClass("color-open"))}}),o.find('[data-action="show-total"]').on("click",function(u){if(u.stopPropagation(),!x||!x.length)return;let C=x.data("group-settings")||{};C.show_total=!C.show_total,x.data("group-settings",C),o.find("#show-total-checkbox").prop("checked",C.show_total),$(this).toggleClass("total-enabled",C.show_total)}),o.find('[data-action="date-format-type"]').on("click",function(u){u.preventDefault(),u.stopPropagation();let E=$(this).find(".date-format-submenu");E.empty();let A=n.date_format||"",J=(x.data("group-settings")||{}).date_format||"";A.split(/\r?\n/).map(z=>z.trim()).filter(Boolean).forEach(z=>{let ee=z===J,W=$(`
                <div
                    class="date-format-item ${ee?"selected":""}"
                    data-value="${frappe.utils.escape_html(z)}"
                >
                    <span>${frappe.utils.escape_html(z)}</span>
                </div>
            `);W.on("click",function(G){if(G.preventDefault(),G.stopPropagation(),!x||!x.length)return;let te=$(this).data("value"),Y=x.data("group-settings")||{};Y.date_format=te,x.data("group-settings",Y),E.find(".date-format-item").removeClass("selected"),$(this).addClass("selected"),E.hide(),o.find("#group-field-context-menu").hide()}),E.append(W)});let I=o.find("#group-field-context-menu"),Z=o.find("#column-chooser-dialog");E.css({display:"block",visibility:"hidden"});let N=E.outerWidth(),j=E.outerHeight(),B=this.getBoundingClientRect(),T=I[0].getBoundingClientRect(),U=Z[0].getBoundingClientRect(),K=U.right-T.right,Q=T.left-U.left,L;K>=N+5?L=T.right+2:(Q>=N+5,L=T.left-N-2);let H=B.top;H+j>window.innerHeight&&(H=window.innerHeight-j-5),H<5&&(H=5),E.css({display:"block",position:"fixed",left:L+"px",top:H+"px",visibility:"visible",zIndex:99999})}),o.find('[data-action="summary-type"]').on("click",function(u){u.preventDefault(),u.stopPropagation();let E=$(this).find(".summary-submenu");E.empty();let A=n.summary_type||"",J=(x.data("group-settings")||{}).summary_type||"";A.split(/\r?\n/).map(z=>z.trim()).filter(Boolean).forEach(z=>{let ee=z===J,W=$(`
                <div class="summary-item ${ee?"selected":""}" data-value="${frappe.utils.escape_html(z)}">
                    <span>${frappe.utils.escape_html(z)}</span>
                </div>
            `);W.on("click",function(G){if(G.preventDefault(),G.stopPropagation(),!x||!x.length)return;let te=$(this).data("value"),Y=x.data("group-settings")||{};Y.summary_type=te,x.data("group-settings",Y),E.find(".date-format-item").removeClass("selected"),$(this).addClass("selected"),E.hide(),o.find("#group-field-context-menu").hide()}),E.append(W)});let I=o.find("#group-field-context-menu"),Z=o.find("#column-chooser-dialog");E.css({display:"block",visibility:"hidden"});let N=E.outerWidth(),j=E.outerHeight(),B=this.getBoundingClientRect(),T=I[0].getBoundingClientRect(),U=Z[0].getBoundingClientRect(),K=U.right-T.right,Q=T.left-U.left,L;K>=N+5?L=T.right+2:(Q>=N+5,L=T.left-N-2);let H=B.top;H+j>window.innerHeight&&(H=window.innerHeight-j-5),H<5&&(H=5),E.css({display:"block",position:"fixed",left:L+"px",top:H+"px",visibility:"visible",zIndex:99999})}),o.find("#to_right").click(()=>{o.find("#hidden_fields li.active").removeClass("active").appendTo(o.find("#visible_fields"))}),o.find("#to_left").click(()=>{o.find("#visible_fields li.active").removeClass("active").appendTo(o.find("#hidden_fields"))}),o.find("#search_hidden").on("keyup",function(){let u=$(this).val().toLowerCase();o.find("#hidden_fields li").filter(function(){$(this).toggle($(this).text().toLowerCase().includes(u))})}),o.find("#search_visible").on("keyup",function(){let u=$(this).val().toLowerCase();o.find("#visible_fields li").filter(function(){$(this).toggle($(this).text().toLowerCase().includes(u))})}),o.find("#move_up").click(()=>{let u=o.find("#visible_fields li.active").first();u.prev().length&&u.prev().before(u)}),o.find("#move_down").click(()=>{let u=o.find("#visible_fields li.active").last();u.next().length&&u.next().after(u)}),o.find("#move_all_right").click(()=>{o.find("#hidden_fields li").appendTo(o.find("#visible_fields"))}),o.find("#move_all_left").click(()=>{o.find("#visible_fields li").appendTo(o.find("#hidden_fields"))}),p.show();let D="",q="";D=`<h5 style="padding-top: 10px; padding-left: 20px;"><a href="${frappe.utils.get_form_link("Hns Report Choice Details",(k=l.message)==null?void 0:k.name,!1)}" target="_blank" style="color: crimson;">Report Choice</a></h5>`,await frappe.db.exists("Hns Report Setting",frappe.query_report.report_name).then(u=>{u?q=`<h5 class = "hdr" style="padding-top: 10px;padding-left: 20px;"><a href="${frappe.utils.get_form_link("Hns Report Setting",frappe.query_report.report_name,!1)}" target="_blank" style="color: dodgerblue;">Report Header Setting</a></h5>`:q=`<h5 class = "hdr" style="padding-top: 10px;padding-left: 20px;"><a onclick="return hns.report.create_report_header_setting('${frappe.query_report.report_name}')"
                style="color: dodgerblue;">Create Report Header Setting</a></h5>`}),p.header.find(".fill-width.flex.title-section").append(D),p.header.find(".fill-width.flex.title-section").append(q),new Sortable(o.find("#hidden_fields")[0],{group:"columns",animation:150,ghostClass:"sortable-ghost"}),new Sortable(o.find("#visible_fields")[0],{group:"columns",animation:150,ghostClass:"sortable-ghost",onAdd:function(u){if(u.from.id==="hidden_fields"){let C=$(u.item),E=C.data("group-settings")||{};E.show_total=!0,E.summary_type="sum",C.data("group-settings",E)}}}),new Sortable(o.find("#group_fields")[0],{group:"columns",animation:150,ghostClass:"sortable-ghost",onAdd:function(u){if(u.from.id==="visible_fields"){let C=$(u.item),E=C.data("group-settings")||{};E.show_total=!0,C.data("group-settings",E)}}})}async function Ze(i,t,a,e){let n=i.$wrapper,r=frappe.query_report,l=[],s=[],p={},d={},o={},_={};n.find("#visible_fields li").each(function(){let m=$(this).data("field");l.push(m);let b=$(this).data("group-settings")||{};p[m]=b.show_total?1:0,d[m]=b.date_format||"",o[m]=b.summary_type||""}),n.find("#group_fields li").each(function(){let m=$(this).data("field");s.push(m);let b=$(this).data("group-settings")||{};p[m]=b.show_total?1:0,d[m]=b.date_format||"",_[m]=b.color||""});let f={};r._all_columns.forEach(m=>{f[m.fieldname]=m});let c=e.items,h={};c.forEach(m=>{h[m.fieldname]=m});let v=[],R=1;l.forEach(m=>{if(h[m]){let b=h[m];b.show_column=1,b.idx=R++,v.push(b)}}),c.forEach(m=>{l.includes(m.fieldname)||(m.show_column=0,m.idx=R++,v.push(m)),m.group="",m.total=0,p[m.fieldname]&&(m.total=p[m.fieldname]),d[m.fieldname]&&(m.date_format=d[m.fieldname]),o[m.fieldname]&&(m.summary_type=o[m.fieldname]),_[m.fieldname]&&(m.color=_[m.fieldname])}),s.forEach((m,b)=>{h[m]&&(h[m].group=b+1)}),r._all_columns.forEach(m=>{m.hidden=!l.includes(m.fieldname)}),e.items=v,e.report_mode=a.report_mode,e.hide_report_total=a.hide_report_total,await frappe.call({method:"frappe.client.save",args:{doc:e}}),frappe.show_alert({message:__("Columns updated...!!!"),indicator:"blue"},5),frappe.query_report.refresh()}function Xe(i){let t=frappe.query_report;t.columns=t._all_columns.slice(),t.render_datatable();let a=i.$wrapper;a.find("#hidden_fields").empty(),a.find("#visible_fields").empty(),t._all_columns.forEach(e=>{let n=e.fieldname||e.id||e.label,r=e.label||e.fieldname||e.id;a.find("#visible_fields").append(`
            <li data-field="${n}">
                ${r}
            </li>
        `)})}window.open_column_chooser=Ve;async function Ke(i,t){let a=i.get_filter_value(t),e=i.report_name;if(!a){frappe.msgprint("Select Report Choice first");return}let n=await frappe.db.get_value("Hns Report Choice Details",{variant:a,report_name:e},["name"]);if(!n.message||!n.message.name){frappe.msgprint("Record not found");return}let r=await frappe.db.get_doc("Hns Report Choice Details",n.message.name),l=new frappe.ui.Dialog({title:"Clone Report",fields:[{fieldtype:"Select",fieldname:"report_mode",label:"Report Mode",reqd:1,options:`Details
Details+Summary
Only Summary
Pivot`,columns:6},{fieldname:"new_variant",label:"New Name",fieldtype:"Data",reqd:1}],primary_action_label:"Clone",primary_action:async s=>{var d;if((d=(await frappe.db.get_value("Hns Report Choice Details",{variant:s.new_variant,report_name:e},["name"])).message)!=null&&d.name){frappe.msgprint("Already exists");return}delete r.name,delete r.creation,delete r.modified,r.variant=s.new_variant,r.report_choice=s.new_variant,r.report_mode=s.report_mode,await frappe.call({method:"frappe.client.insert",args:{doc:r}}),frappe.show_alert({message:__("Cloned Successfully...!!!"),indicator:"blue"},5),frappe.query_report.get_filter(t).df.options.push({label:s.new_variant,value:s.new_variant}),frappe.query_report.get_filter(t).set_options(),frappe.query_report.get_filter(t).set_value(s.new_variant),s.report_mode==="Pivot"&&(l.hide(),open_pivot_designer(t,s.new_variant)),l.hide()}});l.show()}window.clone_report=Ke;async function Qe(i){let t=frappe.query_report.get_filter_value(i),a=frappe.query_report.report_name;if(!t){frappe.msgprint("Select Report Choice first");return}let e=await frappe.db.get_value("Hns Report Choice Details",{variant:t,report_name:a},["name","allowed_user_list","allowed_role_list"]);if(!e.message||!e.message.name){frappe.msgprint("Record not found");return}let n=e.message.name,r=new frappe.ui.Dialog({title:"Allow Access",fields:[{fieldname:"user",label:"Select Allowed User",fieldtype:"MultiSelectPills",get_data:function(l){return frappe.db.get_link_options("User",l)},reqd:1},{fieldname:"role",label:"Select Allowed Role",fieldtype:"MultiSelectPills",get_data:function(l){return frappe.db.get_link_options("Role",l)}}],primary_action_label:"Allow",primary_action:async l=>{let p=(await frappe.call({method:"frappe.client.get",args:{doctype:"Hns Report Choice Details",name:n}})).message;p.select_allowed_user||(p.select_allowed_user=[],p.select_allowed_role=[]);let d=p.select_allowed_user.some(_=>_.user_name===l.user),o=p.select_allowed_role.some(_=>_.role===l.role);if(d&&o){frappe.msgprint("User & Role already added");return}for(let _ of l.user||[])p.select_allowed_user.some(c=>c.user_name===_)||(p.select_allowed_user.push({user_name:_}),p.allowed_user_list=p.select_allowed_user.map(c=>c.user_name).join(","));for(let _ of l.role||[])p.select_allowed_role.some(c=>c.role===_)||(p.select_allowed_role.push({role:_}),p.allowed_role_list=p.select_allowed_role.map(c=>c.role).join(","));await frappe.call("frappe.client.save",{doc:p}),frappe.show_alert({message:__("Access given successfully...!!!"),indicator:"blue"},5),frappe.query_report.refresh(),r.hide()}});if(e.message.allowed_user_list){let l=e.message.allowed_user_list.replace(/,$/,"").split(",");r.set_value("user",l)}if(e.message.allowed_role_list){let l=e.message.allowed_role_list.replace(/,$/,"").split(",");r.set_value("role",l)}r.show()}window.allow_access=Qe;async function et(i){let t=frappe.query_report.get_filter_value(i),a=frappe.query_report.report_name;if(!t){frappe.msgprint("Please select Report Choice first");return}frappe.confirm("Are you sure you want to delete this Report Choice?",async()=>{let e=await frappe.db.get_value("Hns Report Choice Details",{variant:t,report_name:a},["name"]);if(!e.message||!e.message.name){frappe.msgprint("Record not found");return}await frappe.db.delete_doc("Hns Report Choice Details",e.message.name),frappe.msgprint("Report Choice Deleted Successfully");let n=frappe.query_report.get_filter(i);n.df.options=n.df.options.filter(r=>r.value!==t),n.set_options(),n.set_value("")})}window.delete_repo_choice=et;function tt(i,t){let a=i.columns.filter(s=>s.ar_index!==0),e=i._all_columns||a||[];e=e.filter(s=>s.fieldname&&!s.hidden);let n=new frappe.ui.Dialog({title:__("Rename Field"),size:"small",fields:[{fieldtype:"Table",fieldname:"rename_fields",label:"",data:[],cannot_add_rows:!0,cannot_delete_rows:!0,in_place_edit:!0,fields:[{fieldtype:"Data",fieldname:"fieldname",label:__("Field Name"),read_only:1,in_list_view:1},{fieldtype:"Data",fieldname:"caption",label:__("Caption"),read_only:0,in_list_view:1}]}],primary_action_label:__("OK"),primary_action:async function(){let s={};n.fields_dict.rename_fields.grid.get_data().forEach(v=>{v.fieldname&&v.caption!==void 0&&(s[v.fieldname]=v.caption)});let d=frappe.query_report;d._renamed_fields=s,d.columns&&d.columns.forEach(v=>{v.fieldname&&s[v.fieldname]!==void 0&&(v.label=s[v.fieldname])}),d._all_columns&&d._all_columns.forEach(v=>{v.fieldname&&s[v.fieldname]!==void 0&&(v.label=s[v.fieldname])});let o=frappe.query_report.get_filter_value(t),_=frappe.query_report.report_name,f=await frappe.db.get_value("Hns Report Choice Details",{variant:o,report_name:_},["name"]);if(!f.message||!f.message.name){frappe.msgprint("Record not found");return}let c=await frappe.db.get_doc("Hns Report Choice Details",f.message.name),h=c.items||[];h.forEach(v=>{v.fieldname&&s[v.fieldname]!==void 0&&(v.label=s[v.fieldname])}),c.items=h,await frappe.call({method:"frappe.client.save",args:{doc:c}}),frappe.query_report.refresh(),n.hide(),frappe.show_alert({message:__("Field names updated successfully."),indicator:"blue"},5)}}),r=e.map(s=>({fieldname:s.fieldname||"",caption:s.label||s.fieldname||""}));n.fields_dict.rename_fields.df.data=r,n.fields_dict.rename_fields.grid.refresh(),n.show(),n.$wrapper.closest(".modal").find(".modal-dialog").css({"max-width":"400px"}),n.$wrapper.closest(".modal").find(".modal-body").css({"max-height":"500px","overflow-y":"auto"}),n.$wrapper.find(".grid-row-check").hide(),n.$wrapper.find(".grid-heading-row .row-check").hide(),n.$wrapper.find(".grid-row .row-check").hide();let l=n.fields_dict.rename_fields.grid;l.wrapper.on("focus",'input[data-fieldname="caption"]',function(){this.select()}),l.wrapper.on("keydown",'input[data-fieldname="caption"]',function(s){if(s.which!==13)return;s.preventDefault(),s.stopPropagation();let o=$(this).closest(".grid-row").next(".grid-row");if(!o.length)return;let _=o.find('[data-fieldname="caption"]');!_.length||setTimeout(()=>{_.click(),setTimeout(()=>{let f=_.find("input");f.length&&(f.focus(),f.select())},20)},10)})}window.rename_field=tt;async function it(i){let t=frappe.query_report,a=t.get_filter_value(i),e=t.report_name,n=await frappe.db.get_value("Hns Report Choice Details",{variant:a,report_name:e},["name"]),r="",l=null;n.message&&(l=await frappe.db.get_doc("Hns Report Choice Details",n.message.name),r=l.preset_filters||"");let s=lt(r),p=(t.columns||[]).filter(v=>v.fieldname).map(v=>({fieldname:v.fieldname,label:v.label||v.fieldname,fieldtype:v.fieldtype||"Data"})),d=new frappe.ui.Dialog({title:__("Filter Editor"),size:"large",fields:[{fieldname:"filter_editor",fieldtype:"HTML"}],primary_action_label:__("Apply"),primary_action:async function(){let v=d.fields_dict.filter_editor.$wrapper,R=[];v.find(".filter-row").each(function(){let b=$(this),g=b.find(".filter-field").val(),y=b.find(".filter-operator").val(),w=b.find(".filter-value").val();R.push({fieldname:g,operator:y,value:w})}),await at(t,R,i,v,l)&&(frappe.query_report.refresh(),d.hide())}});d.show();let o=`
        <style>
            #filter-editor-dialog {

                --primary: #3b82f6;
                --primary-dark: #2563eb;

                --bg: #f1f8ff;
                --panel-bg: #ffffff;
                --header-bg: #f8fafc;

                --border: #d9e0e7;
                --border-light: #e5e7eb;
                --border-hover: #cbd5e1;

                --text: #374151;
                --text-muted: #6b7280;
                --text-light: #ffffff;

                --input-bg: #ffffff;
                --menu-bg: #ffffff;

                --hover: #f3f4f6;
                --active: #eff6ff;

                --active-text: #2563eb;

                --button-bg: #eff6ff;
                --button-border: #bfdbfe;
                --button-hover: #dbeafe;

                --danger: #ef4444;
                --danger-bg: #fef2f2;
                --danger-border: #fecaca;

                --shadow:
                    0 1px 3px rgba(0, 0, 0, 0.04);

                --menu-shadow:
                    0 8px 20px rgba(0, 0, 0, 0.10),
                    0 2px 5px rgba(0, 0, 0, 0.05);
            }

            [data-theme="dark"] #filter-editor-dialog,
            body.dark #filter-editor-dialog,
            body[data-theme="dark"] #filter-editor-dialog {

                --primary: #60a5fa;
                --primary-dark: #3b82f6;

                --bg: #1b1d22;
                --panel-bg: #20242b;
                --header-bg: #262b33;

                --border: #434b57;
                --border-light: #3b424d;
                --border-hover: #596474;

                --text: #eceff4;
                --text-muted: #9ca3af;
                --text-light: #ffffff;

                --input-bg: #2a2f38;
                --menu-bg: #252a32;

                --hover: #303640;
                --active: #263d5d;

                --active-text: #60a5fa;

                --button-bg: #263d5d;
                --button-border: #3b82f6;
                --button-hover: #304f78;

                --danger: #f87171;
                --danger-bg: #42272b;
                --danger-border: #7f343d;

                --shadow:
                    0 1px 3px rgba(0, 0, 0, 0.30);

                --menu-shadow:
                    0 8px 20px rgba(0, 0, 0, 0.40),
                    0 2px 5px rgba(0, 0, 0, 0.25);
            }

            .filter-editor {
                padding: 4px;

                background: var(--bg);

                min-height: 230px;

                color: var(--text);

                border-radius: 8px;
            }

            .filter-group {
                background: var(--panel-bg);

                border: 1px solid var(--border);

                border-radius: 8px;

                overflow: visible;

                box-shadow: var(--shadow);
            }

            .filter-group-header {
                position: relative;

                display: flex;
                align-items: center;

                min-height: 48px;

                padding: 8px 12px;

                background: var(--header-bg);

                border-bottom: 1px solid var(--border-light);

                border-radius: 8px 8px 0 0;
            }

            .condition-label {
                margin-left: 8px;

                color: #6b7280;

                font-size: 12px;
                font-weight: 500;
            }

            .condition-badge {
                display: inline-flex;

                align-items: center;
                gap: 7px;

                min-width: 64px;
                height: 30px;

                padding: 0 10px;

                background: var(--button-bg);

                color: var(--active-text);

                border: 1px solid var(--button-border);

                border-radius: 6px;

                font-size: 12px;
                font-weight: 600;

                cursor: pointer;

                transition: all 0.15s ease;
            }

            .condition-badge:hover {
                background: var(--button-hover);

                border-color: var(--primary);
            }

            .condition-badge:focus {
                outline: none;

                box-shadow:
                    0 0 0 2px rgba(59, 130, 246, 0.15);
            }

            .condition-arrow {
                margin-left: auto;

                font-size: 10px;

                opacity: 0.65;
            }

            .condition-menu {
                display: none;

                position: absolute;

                top: 43px;
                left: 12px;

                width: 165px;

                padding: 5px;

                background: var(--menu-bg);

                border: 1px solid var(--border);

                border-radius: 7px;

                box-shadow: var(--menu-shadow);

                z-index: 1000;
            }

            .condition-menu.open {
                display: block;
            }

            .condition-option {
                display: flex;

                align-items: center;

                gap: 9px;

                padding: 8px 9px;

                border-radius: 5px;

                color: var(--text);

                font-size: 13px;

                cursor: pointer;

                transition: background 0.12s ease;
            }

            .condition-option:hover {
                background: var(--hover);
            }

            .condition-option.selected {
                background: var(--active);

                color: var(--active-text);

                font-weight: 600;
            }

            .condition-icon {
                position: relative;

                width: 16px;
                height: 16px;

                flex-shrink: 0;
            }

            .condition-icon::before,
            .condition-icon::after {
                content: "";

                position: absolute;

                width: 8px;
                height: 8px;

                top: 4px;

                border-radius: 50%;
            }

            .and-icon::before {
                left: 0;
                background: #10b981;
            }

            .and-icon::after {
                right: 0;
                background: #10b981;
            }

            .or-icon::before {
                left: 0;
                background: #3b82f6;
            }

            .or-icon::after {
                right: 0;
                background: #3b82f6;
            }

            .not-and-icon::before {
                left: 0;
                background: #f59e0b;
            }

            .not-and-icon::after {
                right: 0;
                background: #f59e0b;
            }

            .not-or-icon::before {
                left: 0;
                background: #ef4444;
            }

            .not-or-icon::after {
                right: 0;
                background: #ef4444;
            }

            .filter-rows {
                padding: 14px;
                min-height: 65px;
            }

            .filter-row {
                display: flex;

                align-items: center;

                gap: 7px;

                padding: 8px;

                margin-bottom: 8px;

                background: var(--panel-bg);

                border: 1px solid var(--border-light);

                border-radius: 7px;

                box-shadow: var(--shadow);

                transition:
                    border-color 0.15s ease,
                    box-shadow 0.15s ease;
            }

            .filter-row:hover {
                border-color: var(--border-hover);

                box-shadow:
                    0 2px 5px rgba(0, 0, 0, 0.04);
            }

            .filter-row .remove-filter {
                display: flex;

                align-items: center;
                justify-content: center;

                width: 32px;
                height: 32px;

                padding: 0;

                color: var(--text-muted);

                background: var(--input-bg);

                border: 1px solid var(--border-light);

                border-radius: 5px;

                transition: all 0.15s ease;
            }

            .filter-row .remove-filter:hover {
                color: var(--danger);

                background: var(--danger-bg);

                border-color: var(--danger-border);
            }

            .filter-actions {
                padding: 0 14px 14px;
            }

            .add-filter {
                display: inline-flex;

                align-items: center;

                gap: 6px;

                height: 32px;

                padding: 0 12px;

                color: var(--active-text);

                background: var(--button-bg);

                border: 1px solid var(--button-border);

                border-radius: 5px;

                font-size: 12px;

                font-weight: 600;

                transition: all 0.15s ease;
            }

            .add-filter:hover {
                color: var(--primary-dark);

                background: var(--button-hover);

                border-color: var(--primary);
            }

            .filter-empty {
                display: flex;
                align-items: center;
                justify-content: center;

                min-height: 55px;

                color: #9ca3af;

                font-size: 12px;
            }

            .filter-connector {
                display: flex;
                align-items: center;
                justify-content: center;

                height: 18px;

                color: #9ca3af;

                font-size: 10px;
                font-weight: 600;
            }

            @media (max-width: 700px) {

                .filter-row {
                    flex-wrap: wrap;
                }

                .filter-row .filter-field,
                .filter-row .filter-operator,
                .filter-row .filter-value {
                    width: 100%;
                    min-width: 100%;
                }

            }

        </style>


        <div class="filter-editor" id="filter-editor-dialog">

            <div class="filter-group">

                <!-- Group Header -->
                <div class="filter-group-header">

                    <button
                        type="button"
                        class="condition-badge condition-toggle">

                        <span class="condition-text">
                            ${__("And")}
                        </span>

                        <span class="condition-arrow">
                            <i class="fa fa-chevron-down"></i>
                        </span>

                    </button>

                    <!-- Condition Dropdown -->
                    <div class="condition-menu">

                        <div
                            class="condition-option selected"
                            data-condition="And">
                            <span>${__("And")}</span>

                        </div>


                        <div
                            class="condition-option"
                            data-condition="Or">
                            <span>${__("Or")}</span>

                        </div>


                        <div
                            class="condition-option"
                            data-condition="Not And">
                            <span>${__("Not And")}</span>

                        </div>


                        <div
                            class="condition-option"
                            data-condition="Not Or">
                            <span>${__("Not Or")}</span>

                        </div>

                    </div>

                </div>


                <!-- Filter Rows -->
                <div class="filter-rows">

                </div>


                <!-- Actions -->
                <div class="filter-actions">

                    <button
                        type="button"
                        class="btn btn-sm add-filter">

                        <i class="fa fa-plus"></i>

                        ${__("Add Filter")}

                    </button>

                </div>

            </div>

        </div>
    `,_=d.fields_dict.filter_editor.$wrapper;_.html(o);let f=_.find(".filter-group-header"),c=s.condition||"And";f.data("condition",c),f.find(".condition-text").text(c);let h="condition-icon and-icon";c==="Or"?h="condition-icon or-icon":c==="Not And"?h="condition-icon not-and-icon":c==="Not Or"&&(h="condition-icon not-or-icon"),f.find(".condition-toggle .condition-icon").attr("class",h),s.filters.length?s.filters.forEach(v=>{pe(_,p,v)}):pe(_,p),_.on("click",".add-filter",function(){pe(_,p)}),_.on("click",".remove-filter",function(){$(this).closest(".filter-row").remove()}),_.on("click",".condition-toggle",function(v){v.stopPropagation(),$(this).closest(".filter-group-header").find(".condition-menu").toggleClass("open")}),_.on("click",".condition-option",function(v){v.stopPropagation();let R=$(this),m=R.data("condition"),b=R.closest(".filter-group-header"),g=b.find(".condition-toggle");g.find(".condition-text").text(m);let y=R.find(".condition-icon").attr("class");g.find(".condition-icon").attr("class",y),b.data("condition",m),b.find(".condition-menu").removeClass("open")}),$(document).on("click.filter-editor",function(){_.find(".condition-menu").removeClass("open")})}function pe(i,t,a=null){let e=(a==null?void 0:a.operator)||"=",n=$(`
        <div class="filter-row">

            <!-- Field -->
            <input
                type="text"
                class="filter-field form-control"
                value="${frappe.utils.escape_html((a==null?void 0:a.fieldname)||"")}"
                placeholder="${__("Enter field name")}"
            />

            <!-- Operator -->
            <select class="filter-operator form-control">

                <option value="="
                    ${e==="="?"selected":""}>
                    Equals
                </option>

                <option value="!="
                    ${e==="!="?"selected":""}>
                    Does not equal
                </option>

                <option value=">"
                    ${e===">"?"selected":""}>
                    Is greater than
                </option>

                <option value=">="
                    ${e===">="?"selected":""}>
                    Is greater than or equal to
                </option>

                <option value="<"
                    ${e==="<"?"selected":""}>
                    Is less than
                </option>

                <option value="<="
                    ${e==="<="?"selected":""}>
                    Is less than or equal to
                </option>

                <option value="between"
                    ${e==="between"?"selected":""}>
                    Is between
                </option>

                <option value="not between"
                    ${e==="not between"?"selected":""}>
                    Is not between
                </option>

                <option value="like"
                    ${e==="like"?"selected":""}>
                    Contains
                </option>

                <option value="not like"
                    ${e==="not like"?"selected":""}>
                    Does not contain
                </option>

                <option value="begins with"
                    ${e==="begins with"?"selected":""}>
                    Begins with
                </option>

                <option value="ends with"
                    ${e==="ends with"?"selected":""}>
                    Ends with
                </option>

                <option value="in"
                    ${e==="in"?"selected":""}>
                    Is any of
                </option>

            </select>

            <!-- Value -->
            <input
                type="text"
                class="filter-value form-control"
                value="${frappe.utils.escape_html((a==null?void 0:a.value)||"")}"
                placeholder="${__("Enter a value")}"
            />

            <!-- Remove -->
            <button
                type="button"
                class="remove-filter btn btn-default">

                <i class="fa fa-times"></i>

            </button>

        </div>
    `);i.find(".filter-rows").append(n)}async function at(i,t,a,e,n){t||(t=[]);let r=[];for(let d=0;d<t.length;d++){let h=function(R){return String(R).replace(/'/g,"''")};var p=h;let o=t[d];if(!o.fieldname)return frappe.msgprint(__("Row {0}: Please select a field in filter.",[d+1])),!1;if(!o.operator)return frappe.msgprint(__("Row {0}: Please select an operator in filter.",[d+1])),!1;if(o.value===void 0||o.value===null||String(o.value).trim()==="")return frappe.msgprint(__("Row {0}: Please enter a value in filter.",[d+1])),!1;let _=o.fieldname,f=o.operator,c=o.value,v="";if(f==="between"||f==="not between"){let R=String(c).split(",").map(m=>m.trim());if(R.length<2||!R[0]||!R[1])return frappe.msgprint(__("Row {1}: Please enter both values for '{0}' in filter.",[f,d+1])),!1;f==="between"?v=`${_} BETWEEN '${h(R[0])}' AND '${h(R[1])}'`:v=`${_} NOT BETWEEN '${h(R[0])}' AND '${h(R[1])}'`}else if(f==="=")v=`${_} = '${h(c)}'`;else if(f==="!=")v=`${_} != '${h(c)}'`;else if(f===">")v=`${_} > '${h(c)}'`;else if(f===">=")v=`${_} >= '${h(c)}'`;else if(f==="<")v=`${_} < '${h(c)}'`;else if(f==="<=")v=`${_} <= '${h(c)}'`;else if(f==="like")v=`${_} LIKE '%${h(c)}%'`;else if(f==="not like")v=`${_} NOT LIKE '%${h(c)}%'`;else if(f==="begins with")v=`${_} LIKE '${h(c)}%'`;else if(f==="ends with")v=`${_} LIKE '%${h(c)}'`;else if(f==="in"){let m=String(c).split(",").map(b=>b.trim()).filter(Boolean).map(b=>`'${h(b)}'`).join(", ");v=`${_} IN (${m})`}v&&r.push(v)}let l=e.find(".filter-group-header").data("condition"),s="";return r.length===0?s="":l==="And"?s="and "+r.join(" and "):l==="Or"?s="or "+r.join(" or "):l==="Not And"?r.length===1?s="not "+r[0]:s=`not (${r.join(" and ")})`:l==="Not Or"&&(r.length===1?s="not "+r[0]:s=`not (${r.join(" or ")})`),n.preset_filters=s,await frappe.call({method:"frappe.client.save",args:{doc:n}}),i._preset_filters=s,frappe.query_report.refresh(),frappe.show_alert({message:r.length?__("Filters updated successfully...!!!"):__("All filters removed successfully."),indicator:"blue"},5),!0}function lt(i){if(!i)return{condition:"And",filters:[]};let t=i.trim(),a="And";/^and\s+/i.test(t)?(a="And",t=t.replace(/^and\s+/i,"")):/^or\s+/i.test(t)?(a="Or",t=t.replace(/^or\s+/i,"")):/^not\s*\(/i.test(t)&&(a="Not And",t=t.replace(/^not\s*\(/i,"").replace(/\)\s*$/i,""));let e=a==="Or"?"or":"and",n=[],r="",l=!1;for(let p=0;p<t.length;p++){let d=t[p];if(d==="'"){if(l&&t[p+1]==="'"){r+="''",p++;continue}l=!l,r+=d;continue}if(!l){let o=t.substring(p),_=new RegExp("^\\s+"+e+"\\s+","i"),f=o.match(_);if(f){n.push(r.trim()),r="",p+=f[0].length-1;continue}}r+=d}r.trim()&&n.push(r.trim());let s=[];return n.forEach(p=>{let d=p.match(/^(.+?)\s+(not\s+between|between|not\s+like|like|begins\s+with|ends\s+with|!=|>=|<=|=|>|<|in)\s+(.+)$/i);if(!d){console.warn("Could not parse:",p);return}let o=d[1].trim().replace(/^not\s+/i,""),_=d[2].trim().toLowerCase(),f=d[3].trim();if(f.startsWith("'")&&f.endsWith("'")&&(f=f.substring(1,f.length-1),f=f.replace(/''/g,"'")),_==="in"&&(f=f.replace(/^\(/,"").replace(/\)$/,"").split(",").map(c=>(c=c.trim(),c.startsWith("'")&&c.endsWith("'")&&(c=c.substring(1,c.length-1)),c.replace(/''/g,"'"))).join(", ")),_==="between"||_==="not between"){let c=f.match(/^'(.*?)'\s+and\s+'(.*?)'$/i);c&&(f=`${c[1]}, ${c[2]}`)}s.push({fieldname:o,operator:_,value:f})}),{condition:a,filters:s}}window.open_filter_editor=it;var fe="items",ot=["Data","Float","Dynamic Link","Int","Currency","Percent","Date","Datetime","Time","Duration","Check","Select","Link","Fold","HTML"];async function rt(i){let t=frappe.query_report.get_filter_value(i),a=frappe.query_report.report_name;if(!t){frappe.msgprint("Select Report Choice first");return}let e=await frappe.db.get_value("Hns Report Choice Details",{variant:t,report_name:a},["name","variant"]);if(!e.message){frappe.msgprint("No Report Choice records found for this report");return}let n=e.message.name,r=await frappe.db.get_doc("Hns Report Choice Details",n),l=r[fe]||[],s=[""].concat(l.map(d=>d.label||d.fieldname)),p=new frappe.ui.Dialog({title:"Add Column",size:"small",fields:[{fieldname:"col_label",fieldtype:"Data",label:"Label",reqd:1},{fieldname:"col_fieldname",fieldtype:"Data",label:"Field Name",reqd:1},{fieldname:"col_fieldtype",fieldtype:"Select",label:"Field Type",options:ot.join(`
`),default:"Data",reqd:1},{fieldname:"col_options_link",fieldtype:"Link",label:"Options (DocType)",options:"DocType",depends_on:'eval:doc.col_fieldtype=="Link"'},{fieldname:"col_options_select",fieldtype:"Small Text",label:"Select Options (one per line)",depends_on:'eval:doc.col_fieldtype=="Select"',description:"Enter one option per line"},{fieldname:"col_insert_after",fieldtype:"Select",label:"Insert After (Apply This Report Choice Only)",options:s.join(`
`)},{fieldname:"col_apply_to_all",fieldtype:"Check",label:"Apply to All Report Choices",default:0}],primary_action_label:"Add Column",primary_action:async d=>{await nt(p,d,e.message,n,l,r)}});p.fields_dict.col_apply_to_all.df.onchange=()=>{let o=p.get_value("col_apply_to_all")?"Insert After":"Insert After (Apply This Report Choice Only)";p.set_df_property("col_insert_after","label",o)},p.show()}async function nt(i,t,a,e,n,r){let l=(t.col_label||"").trim(),s=(t.col_fieldname||"").trim(),p=t.col_fieldtype,d=t.col_insert_after,o=cint(t.col_apply_to_all),_="";if(d){let b=(n||[]).find(g=>(g.label||g.fieldname)===d);_=b?b.fieldname:""}let f="";if(p==="Link"?f=t.col_options_link||"":p==="Select"&&(f=(t.col_options_select||"").trim()),!l||!s){frappe.msgprint("Label and Fieldname are required");return}if((n||[]).some(b=>(b.fieldname||"").trim()===s)){frappe.msgprint(`Column "<b>${s}</b>" already exists. Rename/update is not allowed \u2014 please choose a different fieldname.`);return}let h=120,v=p==="Float"||p==="Int"?"Right":"Left",R=o?[a]:[a],m=0;for(let b of R){let g=b.name===e,y=r[fe]||[];if(y.some(x=>(x.fieldname||"").trim()===s))continue;let w={fieldname:s,label:l,fieldtype:p,width:h,align:v,options:f,show_column:g?1:0};if(g&&_){let x=y.findIndex(S=>S.fieldname===_);x>-1?y.splice(x+1,0,w):y.push(w)}else y.push(w);y.forEach((x,S)=>{x.idx=S+1}),r[fe]=y,await frappe.call({method:"frappe.client.save",args:{doc:r}}),m++}frappe.msgprint(o?"Column added in "+m+" variant(s)":"Column added in current variant"),i.hide(),frappe.query_report.refresh()}window.open_add_column_designer=rt;frappe.provide("hns.dialogs");var st=["+","-","*","/","%","=","<>",">","<",">=","<=","AND","OR","NOT","(",")"],dt={DateTime:["today()","now()","year(fieldname)","month(fieldname)","day(fieldname)","date_diff(fieldname1,fieldname2)","date_add(fieldname,days)","weekday(fieldname)","month_name(fieldname)","quarter(fieldname)","day_of_week(fieldname)","week(fieldname)"],Logical:["if(cond,true,false)","isnull(fieldname)","notnull(fieldname)","str(fieldname)","int(fieldname)","float(fieldname)","len(fieldname)","and","or","not"],Math:["abs(fieldname)","round(fieldname,number)","sum(fieldname)","avg(fieldname)","min(fieldname)","max(fieldname)","avg(fieldname)","ceil(fieldname)","floor(fieldname)","sqrt(fieldname)"],String:['concat(fieldname_1,fieldname_2,sep="")',"trim(fieldname)","left(fieldname,number)","right(fieldname,number)","upper(fieldname)","lower(fieldname)","is_numeric(fieldname)","capped(fieldname,0,15)","between(fieldname,11,20)","title(fieldname)","replace(fieldname,old_value,new_value)",'contains(fieldname,"XYZ")','starts_with(fieldname,"ABC")','ends_with(fieldname,"XYZ")','pad_left(fieldname,6,"*")','pad_right(fieldname,6,"*")']},pt=["Data","Float","Int","Currency","Date","Datetime"],ft=["Float","Int","Currency"],me="items";async function _e(i){let t=frappe.query_report.get_filter_value(i||"filt_repo_choice"),a=frappe.query_report.report_name;if(!t)throw new Error("Select Report Choice first");let e=await frappe.db.get_value("Hns Report Choice Details",{variant:t,report_name:a},["name","variant"]);if(!e.message)throw new Error("No Report Choice records found for this report");let n=e.message.name,r=await frappe.db.get_doc("Hns Report Choice Details",n);if(!r.report_choice||!r.variant)throw console.error("Corrupt Hns Report Choice Details record:",r),new Error(`Record "${n.name}" is missing mandatory fields (Report Choice / Variant). Please fix this record manually.`);let l=r[me]||[];return{vdoc:r,items:l,current_record:n}}async function ct(i,t){let a=await _e(i),e=a.vdoc,n=a.items,r=n.filter(l=>l.fieldname!==t);if(r.length===n.length)throw new Error(`Field "${t}" not found \u2014 nothing to delete.`);return r.forEach((l,s)=>{l.idx=s+1}),e[me]=r,frappe.call({method:"frappe.client.save",args:{doc:e}})}function ce(i,t,a={}){hns.dialogs.show_add_unbound_field(i,t,a).then(e=>{})}$.extend(hns.dialogs,{show_custom_field_list:async function(i,t){let a;try{a=await _e(t)}catch(s){frappe.msgprint({title:__("Error"),message:s.message,indicator:"red"});return}let e=(a.items||[]).filter(s=>(s.expression_editor||"").trim());if(!e.length){ce(i,t,{edit_mode:!1});return}let{dialog:n,wrapper:r}=open_field_list_dialog(i,t,{title:"Custom Fields",fieldname:"cf_list_html",open_editor:ce});r.html(`
            <style>
                .hns-cf-list {
                    max-height: 340px;
                    overflow-y: auto;
                    display: flex;
                    flex-direction: column;
                    gap: 6px;
                }
                .hns-cf-card {
                    display: flex;
                    align-items: center;
                    justify-content: space-between;
                    padding: 10px 12px;
                    border: 1px solid var(--border-color);
                    border-radius: 8px;
                    background: var(--fg-color);
                    transition: box-shadow .15s ease, border-color .15s ease;
                }
                .hns-cf-card:hover {
                    border-color: var(--primary);
                    box-shadow: 0 2px 8px rgba(0,0,0,.06);
                }
                .hns-cf-name {
                    flex: 1;
                    overflow: hidden;
                    text-overflow: ellipsis;
                    white-space: nowrap;
                    font-size: 13.5px;
                    font-weight: 500;
                    color: var(--text-color);
                    cursor: pointer;
                    text-decoration: none;
                }
                .hns-cf-actions {
                    display: flex;
                    align-items: center;
                    gap: 4px;
                    margin-left: 10px;
                    flex-shrink: 0;
                }
                .hns-cf-icon-btn {
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    width: 28px;
                    height: 28px;
                    border-radius: 6px;
                    cursor: pointer;
                    color: var(--text-muted);
                    font-size: 13px;
                    transition: background .15s ease, color .15s ease;
                }
                .hns-cf-icon-btn.edit:hover {
                    background: rgba(59,130,246,.1);
                    color: var(--primary);
                }
                .hns-cf-icon-btn.delete:hover {
                    background: rgba(226,76,76,.1);
                    color: #e24c4c;
                }
            </style>
            <div class="hns-cf-list">
                ${e.map(s=>`
                    <div class="hns-cf-card">
                        <span class="hns-cf-name" data-fieldname="${frappe.utils.escape_html(s.fieldname)}">
                            ${frappe.utils.escape_html(s.label||s.fieldname)}
                        </span>
                        <span class="hns-cf-actions">
                            <span class="hns-cf-icon-btn edit" data-fieldname="${frappe.utils.escape_html(s.fieldname)}" title="Edit">
                                <i class="fa fa-pencil"></i>
                            </span>
                            <span class="hns-cf-icon-btn delete" data-fieldname="${frappe.utils.escape_html(s.fieldname)}" title="Delete">
                                <i class="fa fa-trash"></i>
                            </span>
                        </span>
                    </div>
                `).join("")}
            </div>
        `);function l(s){let p=e.find(d=>d.fieldname===s);!p||(n.hide(),ce(i,t,{edit_mode:!0,edit_fieldname:p.fieldname,initial_label:p.label,initial_field_name:p.fieldname,initial_column_type:p.fieldtype,initial_expression:p.expression_editor}))}r.find(".hns-cf-name, .hns-cf-icon-btn.edit").on("click",function(){l($(this).data("fieldname"))}),r.find(".hns-cf-icon-btn.delete").on("click",function(s){s.stopPropagation();let p=$(this).data("fieldname"),d=e.find(o=>o.fieldname===p);!d||frappe.confirm(__('Are you sure you want to delete the custom field "{0}"?',[d.label||d.fieldname]),async()=>{try{await ct(t,p),frappe.show_alert({message:__("Custom field deleted"),indicator:"green"}),n.hide(),hns.dialogs.show_custom_field_list(i,t),frappe.query_report&&frappe.query_report.refresh&&frappe.query_report.refresh()}catch(o){console.error("Delete failed:",o),frappe.msgprint({title:__("Delete Failed"),message:o&&o.message||__("Unknown error \u2014 check console for details."),indicator:"red"})}})}),n.show()},show_add_unbound_field:function(i,t,a={}){let e=i&&i.columns||[],n=!!a.edit_mode,r=a.edit_fieldname||"";return new Promise(l=>{let s,p=!1,d=!1,o=a.initial_expression||"",_=_e(t);function f(){let b=(s.get_value("label")||"").trim(),g=s.get_value("field_type");return!!(b&&g)}let c=null;function h(){!c||c.find(".hns-expr-btn").prop("disabled",!f())}function v(b){let g=s.get_value("label")||"";s.set_value("field_name",frappe.scrub(g)),h()}async function R(b){let g=await _,y=g.vdoc,w=g.items,x=b.field_name;if(w.some(F=>(F.fieldname||"").trim()===x&&F.fieldname!==r))throw new Error(`Column "<b>${x}</b>" already exists. Please choose a different fieldname.`);let D=ft.includes(b.field_type),q={fieldname:x,label:b.label,fieldtype:b.field_type,width:120,align:D?"Right":"Left",options:"",show_column:1,total:D?1:0,decimal:D?2:"",expression_editor:b.expression_editor};if(n&&r){let F=w.findIndex(k=>k.fieldname===r);F>-1?w[F]=O(O({},w[F]),q):w.push(q)}else{let F=b.col_insert_after?w.find(u=>(u.label||u.fieldname)===b.col_insert_after):null,k=F?w.findIndex(u=>u.fieldname===F.fieldname):-1;k>-1?w.splice(k+1,0,q):w.push(q)}return w.forEach((F,k)=>{F.idx=k+1}),y[me]=w,frappe.call({method:"frappe.client.save",args:{doc:y}})}async function m(){let b=s.get_values(!0);if(!b.label)return frappe.msgprint({title:__("Missing Field"),message:__("Label is required."),indicator:"red"}),!1;if(!n&&!b.col_insert_after)return frappe.msgprint({title:__("Missing Field"),message:__("Insert After is required."),indicator:"red"}),!1;if(!o||!o.trim())return frappe.msgprint({title:__("Missing Expression"),message:__("Please set the Internal Expression before saving."),indicator:"red"}),!1;let g=frappe.scrub(b.label),y={label:b.label,field_name:g,field_type:b.field_type,col_insert_after:b.col_insert_after,expression_editor:o};s.get_primary_btn().prop("disabled",!0).text(__("Saving..."));try{let w=await R(y);return p=!0,s.hide(),frappe.show_alert({message:__("Field saved"),indicator:"green"}),l(X(O({},y),{doc:w.message})),!0}catch(w){s.get_primary_btn().prop("disabled",!1).text(__("Save"));let x=w&&w.message||w&&w.responseJSON&&(w.responseJSON.exception||w.responseJSON._server_messages)||(typeof w=="string"?w:null)||__("Unknown error \u2014 check the browser console for details.");return frappe.msgprint({title:__("Save Failed"),message:x,indicator:"red"}),!1}}s=new frappe.ui.Dialog({title:n?"Edit Custom Field":"Custom Field",fields:[{label:"Label",fieldname:"label",fieldtype:"Data",reqd:1,default:a.initial_label||"",onchange:()=>v()},{label:"Field Name",fieldname:"field_name",fieldtype:"Data",hidden:1,default:frappe.scrub(a.initial_label||"")},{label:"Field Type",fieldname:"field_type",fieldtype:"Select",options:pt.join(`
`),default:a.initial_column_type||"Data",onchange:()=>h()},{fieldname:"col_insert_after",fieldtype:"Select",label:"Insert After",options:"",reqd:!n,hidden:n},{label:"Internal Expression",fieldname:"internal_expression_html",fieldtype:"HTML"}],primary_action_label:"Save",async primary_action(){await m(),frappe.query_report.refresh()},secondary_action_label:"Cancel",secondary_action(){s.hide()},onhide(){!p&&!d&&l(null)}}),s.fields_dict.label.$input.on("input",v),n||_.then(b=>{let g=[""].concat((b.items||[]).map(y=>y.label||y.fieldname));s.set_df_property("col_insert_after","options",g.join(`
`))}).catch(b=>console.error("Failed to load Insert After options:",b)),c=s.fields_dict.internal_expression_html.$wrapper,c.html(`
                <div style="display:flex; gap:6px;">
                    <input type="text" class="form-control hns-expr-input" readonly
                           style="flex:1; background:#f5f5f5;" value="${frappe.utils.escape_html(o)}">
                    <button type="button" class="btn btn-default btn-sm hns-expr-btn" disabled>\u279C</button>
                </div>
            `),h(),c.find(".hns-expr-btn").on("click",()=>{if(!f()){frappe.msgprint({title:__("Missing Fields"),message:__("Please fill Label and Field Type first."),indicator:"orange"});return}d=!0,s.hide(),hns.dialogs.show_expression_editor(i,t,{initial_expression:o,on_direct_save:async b=>{o=b,c.find(".hns-expr-input").val(o),d=!1,await m()||s.show()}}).then(b=>{b===null&&(d=!1,s.show())})}),s.show()})},show_expression_editor:function(i,t,a={}){let e=i&&i.columns||[],n=a.operators||st,r=a.functions||dt,l=a.on_direct_save||null;return new Promise(s=>{let p,d=!1;p=new frappe.ui.Dialog({title:"Expression Editor",size:"Medium",fields:[{fieldtype:"HTML",fieldname:"expr_editor_html"}],primary_action_label:"Save",async primary_action(){let b=p.$wrapper.find(".hns-expr-textarea").val();if(!b||!b.trim()){frappe.msgprint({title:__("Expression Required"),message:__("Please enter an expression before saving."),indicator:"red"});return}d=!0,p.hide(),frappe.query_report.refresh(),l?await l(b):s(b)},secondary_action_label:"Cancel",secondary_action(){p.hide()},onhide(){d||s(null)}});let o=p.fields_dict.expr_editor_html.$wrapper;o.html(`
                <div class="hns-expr-root">
                    <textarea class="hns-expr-textarea form-control"
                        style="width:100%; height:130px; margin-bottom:10px; font-family:monospace; resize:vertical;"
                        placeholder="Drag items from below, or type your expression here..."
                    >${frappe.utils.escape_html(a.initial_expression||"")}</textarea>

                    <div style="display:flex; gap:10px; height:260px;">
                        <div class="hns-expr-categories" style="width:150px; border:1px solid #d1d8dd; border-radius:4px; overflow-y:auto;"></div>
                        <div class="hns-expr-items" style="flex:1; border:1px solid #d1d8dd; border-radius:4px; overflow-y:auto; padding:6px;">
                            <div class="hns-expr-items-search" style="margin-bottom:6px;"></div>
                            <div class="hns-expr-items-list"></div>
                        </div>
                    </div>
                </div>
            `);let _=o.find(".hns-expr-textarea"),f=o.find(".hns-expr-categories"),c=o.find(".hns-expr-items-list"),h=o.find(".hns-expr-items-search");function v(b){let g=_.get(0),y=g.selectionStart,w=g.selectionEnd,x=g.value;g.value=x.slice(0,y)+b+x.slice(w),g.focus(),g.selectionStart=g.selectionEnd=y+b.length}function R(b,g){h.html('<input type="text" class="form-control input-sm hns-expr-search" placeholder="Search...">'),c.empty();function y(w){c.empty(),b.filter(x=>!w||x.toLowerCase().includes(w.toLowerCase())).forEach(x=>{$(`<div class="hns-expr-item" draggable="true"
                                    style="padding:4px 6px; cursor:grab; border-radius:3px;">${frappe.utils.escape_html(x)}</div>`).on("dragstart",S=>{S.originalEvent.dataTransfer.setData("text/plain",g?g(x):x)}).on("dblclick",()=>v(g?g(x):x)).on("mouseenter",function(){$(this).css("background","#f0f4f7")}).on("mouseleave",function(){$(this).css("background","")}).appendTo(c)})}y(""),h.find(".hns-expr-search").on("keyup",function(){y($(this).val())})}function m(){f.empty(),[{label:"Columns",action:()=>R(e.map(w=>w.label||w.fieldname),w=>{let x=e.find(S=>(S.label||S.fieldname)===w);return x?x.fieldname:w})},{label:"Operators",action:()=>R(n)}].forEach(w=>{$(`<div class="hns-expr-cat" style="padding:6px 8px; cursor:pointer;">${w.label}</div>`).on("click",function(){f.find(".hns-expr-cat").css("background",""),$(this).css("background","#e8f0fe"),w.action()}).appendTo(f)});let g=$('<div class="hns-expr-cat" style="padding:6px 8px; cursor:pointer;">Functions \u25BE</div>').appendTo(f),y=$('<div class="hns-expr-fn-sub" style="display:none; padding-left:14px;"></div>').appendTo(f);Object.keys(r).forEach(w=>{$(`<div class="hns-expr-cat" style="padding:4px 8px; cursor:pointer; font-size:12px; color:#555;">${w}</div>`).on("click",function(x){x.stopPropagation(),f.find(".hns-expr-cat").css("background",""),$(this).css("background","#e8f0fe"),R(r[w])}).appendTo(y)}),g.on("click",()=>y.slideToggle(100))}_.on("dragover",b=>b.preventDefault()),_.on("drop",b=>{b.preventDefault();let g=b.originalEvent.dataTransfer.getData("text/plain");v(g)}),m(),p.show()})}});window.show_custom_field_list=hns.dialogs.show_custom_field_list;var _t=["Float","Int","Currency"];async function ge(i){let t=frappe.query_report.get_filter_value(i||"filt_repo_choice"),a=frappe.query_report.report_name;if(!t)throw new Error("Select Report Choice first");let e=await frappe.db.get_value("Hns Report Choice Details",{variant:t,report_name:a},["name","variant","report_mode"]);if(e.message.report_mode==="Pivot"){frappe.msgprint(__("This action is not supported for Pivot reports."));return}if(!e.message)throw new Error("No Report Choice records found for this report");let n=e.message.name,r=await frappe.db.get_doc("Hns Report Choice Details",n);if(!r.report_choice||!r.variant)throw console.error("Corrupt Hns Report Choice Details record:",r),new Error(`Record "${n.name}" is missing mandatory fields (Report Choice / Variant). Please fix this record manually.`);let l=r.items||[];return{vdoc:r,items:l,current_record:n}}async function mt(i,t){let a=await ge(i),e=a.vdoc,n=a.items,r=n.filter(l=>l.fieldname!==t);if(r.length===n.length)throw new Error(`Field "${t}" not found \u2014 nothing to delete.`);return r.forEach((l,s)=>{l.idx=s+1}),e.items=r,frappe.call({method:"frappe.client.save",args:{doc:e}})}function ue(i,t,a={}){ut(i,t,a).then(e=>{})}async function Ce(i,t){let a;try{a=await ge(t)}catch(s){frappe.msgprint({title:__("Error"),message:s.message,indicator:"red"});return}let e=(a.items||[]).filter(s=>(s.running_balance_based_on||"").trim());if(!e.length){ue(i,t,{edit_mode:!1});return}let{dialog:n,wrapper:r}=open_field_list_dialog(i,t,{title:"Running Fields",fieldname:"running_field_list_html",open_editor:ue});r.html(`
        <style>
            .hns-cf-list {
                max-height: 340px;
                overflow-y: auto;
                display: flex;
                flex-direction: column;
                gap: 6px;
            }
            .hns-cf-card {
                display: flex;
                align-items: center;
                justify-content: space-between;
                padding: 10px 12px;
                border: 1px solid var(--border-color);
                border-radius: 8px;
                background: var(--fg-color);
                transition: box-shadow .15s ease, border-color .15s ease;
            }
            .hns-cf-card:hover {
                border-color: var(--primary);
                box-shadow: 0 2px 8px rgba(0,0,0,.06);
            }
            .hns-cf-name {
                flex: 1;
                overflow: hidden;
                text-overflow: ellipsis;
                white-space: nowrap;
                font-size: 13.5px;
                font-weight: 500;
                color: var(--text-color);
                cursor: pointer;
                text-decoration: none;
            }
            .hns-cf-actions {
                display: flex;
                align-items: center;
                gap: 4px;
                margin-left: 10px;
                flex-shrink: 0;
            }
            .hns-cf-icon-btn {
                display: flex;
                align-items: center;
                justify-content: center;
                width: 28px;
                height: 28px;
                border-radius: 6px;
                cursor: pointer;
                color: var(--text-muted);
                font-size: 13px;
                transition: background .15s ease, color .15s ease;
            }
            .hns-cf-icon-btn.edit:hover {
                background: rgba(59,130,246,.1);
                color: var(--primary);
            }
            .hns-cf-icon-btn.delete:hover {
                background: rgba(226,76,76,.1);
                color: #e24c4c;
            }
        </style>
        <div class="hns-cf-list">
            ${e.map(s=>`
                <div class="hns-cf-card">
                    <span class="hns-cf-name" data-fieldname="${frappe.utils.escape_html(s.fieldname)}">
                        ${frappe.utils.escape_html(s.label||s.fieldname)}
                    </span>
                    <span class="hns-cf-actions">
                        <span class="hns-cf-icon-btn edit" data-fieldname="${frappe.utils.escape_html(s.fieldname)}" title="Edit">
                            <i class="fa fa-pencil"></i>
                        </span>
                        <span class="hns-cf-icon-btn delete" data-fieldname="${frappe.utils.escape_html(s.fieldname)}" title="Delete">
                            <i class="fa fa-trash"></i>
                        </span>
                    </span>
                </div>
            `).join("")}
        </div>
    `);function l(s){let p=e.find(d=>d.fieldname===s);!p||(n.hide(),ue(i,t,{edit_mode:!0,edit_fieldname:p.fieldname,initial_label:p.label,initial_field_name:p.fieldname,initial_column_type:p.fieldtype,initial_running_field:p.running_balance_based_on}))}r.find(".hns-cf-name, .hns-cf-icon-btn.edit").on("click",function(){l($(this).data("fieldname"))}),r.find(".hns-cf-icon-btn.delete").on("click",function(s){s.stopPropagation();let p=$(this).data("fieldname"),d=e.find(o=>o.fieldname===p);!d||frappe.confirm(__('Are you sure you want to delete the custom field "{0}"?',[d.label||d.fieldname]),async()=>{try{await mt(t,p),frappe.show_alert({message:__("Running field deleted"),indicator:"green"}),n.hide(),Ce(i,t),frappe.query_report.refresh()}catch(o){console.error("Delete failed:",o),frappe.msgprint({title:__("Delete Failed"),message:o&&o.message||__("Unknown error \u2014 check console for details."),indicator:"red"})}})}),n.show()}function ut(i,t,a={}){let e=!!a.edit_mode,n=a.edit_fieldname||"";return new Promise(r=>{let l,s=!1,p=!1,d=a.initial_running_field||"",o=ge(t);function _(){let m=(l.get_value("label")||"").trim(),b=l.get_value("field_type");return!!(m&&b)}let f=null;function c(){!f||f.find(".hns-expr-btn").prop("disabled",!_())}function h(m){let b=l.get_value("label")||"";l.set_value("field_name",frappe.scrub(b)),c()}async function v(m){let b=await o,g=b.vdoc,y=b.items,w=m.field_name;if(y.some(q=>(q.fieldname||"").trim()===w&&q.fieldname!==n))throw new Error(`Column "<b>${w}</b>" already exists. Please choose a different fieldname.`);let S=_t.includes(m.field_type),D={fieldname:w,label:m.label,fieldtype:m.field_type,width:m.width,align:"right",options:"",show_column:1,total:0,decimal:m.precision,running_balance_based_on:m.running_balance_based_on};if(e&&n){let q=y.findIndex(F=>F.fieldname===n);if(q>-1){let F=O(O({},y[q]),D);y.splice(q,1);let k=y.findIndex(u=>u.fieldname===m.running_balance_based_on);k>-1?y.splice(k+1,0,F):y.push(F)}else y.push(D)}else{let q=y.findIndex(F=>F.fieldname===m.col_insert_after);q>-1?y.splice(q+1,0,D):y.push(D)}return y.forEach((q,F)=>{q.idx=F+1}),g.items=y,frappe.call({method:"frappe.client.save",args:{doc:g}})}async function R(){var x;let m=l.get_values(!0);if(!m.label)return frappe.msgprint({title:__("Missing Field"),message:__("Label is required."),indicator:"red"}),!1;if(!m.running_balance_based_on)return frappe.msgprint({title:__("Missing Running Field"),message:__("Please set the Running Field before saving."),indicator:"red"}),!1;let b=frappe.scrub(m.label),g=m.running_balance_based_on,y=(x=i.columns)==null?void 0:x.find(S=>S.fieldname===g||S.label===g);if(!y)return frappe.msgprint({title:__("Invalid Running Field"),message:__("Selected running balance field was not found."),indicator:"red"}),!1;let w={label:m.label,field_name:b,field_type:y.fieldtype,width:y.width,precision:y.precision,col_insert_after:y.fieldname,running_balance_based_on:y.fieldname};l.get_primary_btn().prop("disabled",!0).text(__("Saving..."));try{let S=await v(w);return s=!0,l.hide(),frappe.query_report.refresh(),frappe.show_alert({message:__("Field saved"),indicator:"green"}),r(X(O({},w),{doc:S.message})),!0}catch(S){l.get_primary_btn().prop("disabled",!1).text(__("Save"));let D=S&&S.message||S&&S.responseJSON&&(S.responseJSON.exception||S.responseJSON._server_messages)||(typeof S=="string"?S:null)||__("Unknown error \u2014 check the browser console for details.");return frappe.msgprint({title:__("Save Failed"),message:D,indicator:"red"}),!1}}l=new frappe.ui.Dialog({title:e?"Edit Running Field":"Running Field",fields:[{label:"Label",fieldname:"label",fieldtype:"Data",reqd:1,default:a.initial_label||"",onchange:()=>h()},{label:"Running Balance Based On",fieldname:"running_balance_based_on",fieldtype:"Select",options:"",default:a.initial_running_field||"",onchange:()=>c()}],primary_action_label:"Save",async primary_action(){await R()},secondary_action_label:"Cancel",secondary_action(){l.hide()},onhide(){!s&&!p&&r(null)}}),l.fields_dict.label.$input.on("input",h),o.then(m=>{let b=e?(m.items||[]).find(y=>y.fieldname===n):null,g=[""].concat((m.items||[]).filter(y=>["Int","Float","Currency"].includes(y.fieldtype)).map(y=>y.label||y.fieldname));if(l.set_df_property("running_balance_based_on","options",g.join(`
`)),b){let y=b.running_balance_based_on||"",w=e?(m.items||[]).find(x=>x.fieldname===y):null;l.set_value("running_balance_based_on",w.label)}c()}).catch(m=>{console.error("Failed to load Running Balance options:",m)}),l.show()})}window.show_running_balance_field_list=Ce;function gt(i,t,a={}){let{title:e="Fields",fieldname:n="field_list_html",primary_action_label:r="Add New Field",open_editor:l}=a,s=new frappe.ui.Dialog({title:e,size:"small",fields:[{fieldtype:"HTML",fieldname:n}],primary_action_label:r,primary_action(){s.hide(),l&&l(i,t,{edit_mode:!1})}}),p=s.fields_dict[n].$wrapper;return{dialog:s,wrapper:p}}window.open_field_list_dialog=gt;async function ht(i){let t=frappe.query_report.get_filter_value(i||"filt_repo_choice"),a=frappe.query_report.report_name;if(!t)throw new Error("Select Report Choice first.");let e=await frappe.db.get_value("Hns Report Choice Details",{variant:t,report_name:a},["name","report_mode"]);if(!e.message)throw new Error("No Report Choice records found for this report");if(e.message.report_mode==="Pivot"){frappe.msgprint(__("This action is not supported for Pivot reports."));return}let n=e.message.name,r=await frappe.db.get_doc("Hns Report Choice Details",n);if(dialog=new frappe.ui.Dialog({title:"Add Aging",fields:[{label:"Aging Range",fieldname:"aging_range",fieldtype:"Data",placeholder:"For ex. 30,60,90",reqd:1},{label:"Value Field for Aging",fieldname:"value_field_for_aging",fieldtype:"Select",options:"",reqd:1},{label:"Insert After",fieldname:"insert_after_aging",fieldtype:"Select",options:"",reqd:1},{fieldtype:"Column Break"},{label:"Aging Days Field",fieldname:"aging_days_field",fieldtype:"Select",options:"",onchange:function(){Se()}},{label:"Reference Date",fieldname:"reference_date",fieldtype:"Select",options:""},{label:"Date Field",fieldname:"date_field_for_aging",fieldtype:"Select",options:"",reqd:1,onchange:function(){bt()}},{label:"Column Prefix",fieldname:"aging_column_prefix",fieldtype:"Data"},{label:"Enable Aging",fieldname:"enable_aging",fieldtype:"Check",default:1}],primary_action_label:"Save",async primary_action(l){let s=(l.aging_range||"").trim();if(!/^[0-9]+(?:,[0-9]+)*$/.test(s)){frappe.msgprint({title:__("Invalid Aging Range"),message:__("Enter aging values as comma-separated numbers."),indicator:"red"});return}let p=s.split(",").map(g=>Number(g));for(let g=1;g<p.length;g++)if(p[g]<p[g-1]){frappe.msgprint({title:__("Invalid Aging Range"),message:__(`Aging value ${p[g]} cannot be less than the previous value ${p[g-1]}.`),indicator:"red"});return}r.aging_range=s,r.aging_column_prefix=l.aging_column_prefix,r.enable_aging=l.enable_aging;let d=dialog.value_field_for_aging_map||{},o=dialog.date_field_for_aging_map||{},_=dialog.aging_days_field_map||{},f=dialog.reference_date_map||{},c=dialog.insert_after_aging_map||{},h=d[l.value_field_for_aging]||l.value_field_for_aging,v=o[l.date_field_for_aging]||l.date_field_for_aging,R=_[l.aging_days_field]||l.aging_days_field,m=f[l.reference_date]||l.reference_date,b=c[l.insert_after_aging]||l.insert_after_aging;r.value_field_for_aging=h,r.date_field_for_aging=v,r.aging_days_field=R,r.reference_date=m,r.insert_after_aging=b,await frappe.call("frappe.client.save",{doc:r}),frappe.show_alert({message:__("Aging Added Successfully...!!!"),indicator:"blue"},5),frappe.query_report.refresh(),dialog.hide()},secondary_action_label:"Cancel",secondary_action(){dialog.hide()}}),V(dialog,r.items,"value_field_for_aging",["Int","Float","Currency"]),V(dialog,r.items,"date_field_for_aging",["Date"]),V(dialog,r.items,"aging_days_field",["Int","Float"]),V(dialog,r.items,"reference_date",["Date"],["Today"]),V(dialog,r.items,"insert_after_aging"),r){let l=r.aging_range,s=r.value_field_for_aging,p=r.date_field_for_aging,d=r.reference_date,o=r.aging_days_field,_=r.aging_column_prefix,f=r.insert_after_aging;dialog.set_value("aging_range",l),dialog.set_value("value_field_for_aging",dialog.value_field_for_aging_reverse_map[s]||s),dialog.set_value("date_field_for_aging",dialog.date_field_for_aging_reverse_map[p]||p),dialog.set_value("reference_date",dialog.reference_date_reverse_map[d]||d),dialog.set_value("aging_days_field",dialog.aging_days_field_reverse_map[o]||o),dialog.set_value("aging_column_prefix",_),dialog.set_value("insert_after_aging",dialog.insert_after_aging_reverse_map[f]||f),r.aging_range&&r.insert_after_aging?dialog.set_value("enable_aging",r.enable_aging?1:0):dialog.set_value("enable_aging",1),Se()}dialog.show()}function V(i,t,a,e=null,n=[]){let r=(t||[]).filter(s=>!e||e.includes(s.fieldtype));i[`${a}_map`]={},i[`${a}_reverse_map`]={},r.forEach(s=>{let p=s.label||s.fieldname;i[`${a}_map`][p]=s.fieldname,i[`${a}_reverse_map`][s.fieldname]=p});let l=[""].concat(n).concat(r.map(s=>s.label||s.fieldname));i.set_df_property(a,"options",l.join(`
`))}function Se(){dialog.get_value("aging_days_field")?(dialog.set_df_property("reference_date","hidden",1),dialog.set_df_property("reference_date","reqd",0),dialog.set_value("reference_date",""),dialog.set_df_property("date_field_for_aging","hidden",1),dialog.set_df_property("date_field_for_aging","reqd",0),dialog.set_value("date_field_for_aging","")):(dialog.set_df_property("reference_date","hidden",0),dialog.set_df_property("reference_date","reqd",1),dialog.set_df_property("date_field_for_aging","hidden",0))}function bt(){dialog.get_value("date_field_for_aging")?(dialog.set_df_property("aging_days_field","hidden",1),dialog.set_value("aging_days_field","")):dialog.set_df_property("aging_days_field","hidden",0)}window.add_aging=ht;async function vt(){let i=frappe.query_report,t=i.report_doc.report_name,a=await yt(i),e=i.columns,n=[],r=[],l=new frappe.ui.Dialog({title:"Clone Report",fields:[{label:"Report Name",fieldname:"report_name",fieldtype:"Data",reqd:1},{fieldtype:"HTML",fieldname:"tabs_html"}],primary_action_label:"Save",async primary_action(g){if(!g.report_name){frappe.msgprint(__("Please enter Report Name"));return}if(await frappe.db.exists("Report",g.report_name)){frappe.msgprint({title:__("Report Already Exists"),message:__('A report with the name "{0}" already exists. Please enter a different Report Name.',[g.report_name]),indicator:"red"});return}let w=[];l.$wrapper.find(".clone-report-filter:checked").each(function(){w.push(parseInt($(this).attr("data-index")))});let x=w.map(k=>a[k]),S=[];l.$wrapper.find(".clone-report-column:checked").each(function(){S.push(parseInt($(this).attr("data-index")))});let D=S.map(k=>e[k]),q=_.get_value(),F=o[q];try{let k=xt(g.report_name,x,n,F),u=$t(g.report_name,t,x,n,D,r,F);frappe.new_doc("Report",{report_name:g.report_name,ref_doctype:i.report_doc.ref_doctype,report_type:i.report_doc.report_type,is_standard:"No",javascript:k,report_script:u})}catch(k){console.error(k),frappe.msgprint({title:__("Error"),message:k.message||k,indicator:"red"})}},secondary_action_label:"Cancel",secondary_action(){l.hide()}});l.set_value("report_name",t);let s=`
        <style>
        .clone-report-tab-header {
            display: flex;
            align-items: center;
            gap: 30px;
            border-bottom: 1px solid #d1d8dd;
            margin: 0 -15px;
            padding: 0 15px;
        }

        .clone-report-tab {
            position: relative;
            padding: 12px 0 11px;
            font-size: 14px;
            color: #5e6062;
            cursor: pointer;
            white-space: nowrap;
        }

        .clone-report-tab:hover {
            color: var(--text-color);
        }

        .clone-report-tab.active {
            color: var(--text-color);
        }

        .clone-report-tab.active::after {
            content: "";

            position: absolute;
            left: 0;
            right: 0;
            bottom: -1px;

            height: 1px;
            background: var(--text-color);
        }

        .clone-report-tab-content {
            padding-top: 15px;
        }

        .clone-report-tab-pane {
            display: none;
        }

        .clone-report-tab-pane.active {
            display: block;
        }
        </style>
        <div class="clone-report-tabs">

            <div class="clone-report-tab-header">

                <div class="clone-report-tab active"
                    data-tab="select-filters">
                    Select Filters
                </div>

                <div class="clone-report-tab"
                    data-tab="additional-columns">
                    Additional Columns
                </div>

                <div class="clone-report-tab"
                    data-tab="additional-filters">
                    Additional Filters
                </div>

                <div class="clone-report-tab"
                    data-tab="select-columns">
                    Select Columns
                </div>

            </div>

            <div class="clone-report-tab-content">

                <div class="clone-report-tab-pane active"
                    data-tab-content="select-filters">
                    <div class="select-filters-container"></div>
                </div>

                <div class="clone-report-tab-pane"
                    data-tab-content="additional-filters">
                    <div class="additional-filters-container"></div>
                </div>

                <div class="clone-report-tab-pane"
                    data-tab-content="select-columns">
                    <div class="select-columns-container"></div>
                </div>

                <div class="clone-report-tab-pane"
                    data-tab-content="additional-columns">
                    <div class="additional-columns-container"></div>
                </div>

            </div>

        </div>
    `;l.fields_dict.tabs_html.$wrapper.html(s),l.$wrapper.on("click",".clone-report-tab",function(){let g=$(this).attr("data-tab");l.$wrapper.find(".clone-report-tab").removeClass("active"),$(this).addClass("active"),l.$wrapper.find(".clone-report-tab-pane").removeClass("active"),l.$wrapper.find(`[data-tab-content="${g}"]`).addClass("active")});let p=`
    <style>

        .clone-filter-container {
            border: 1px solid var(--border-color);
            border-radius: 8px;
            overflow: hidden;
            color: black;
        }

        /* Header */
        .clone-filter-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 12px 12px;
            background: var(--subtle-fg);
        }

        .clone-select-all {
            display: flex;
            align-items: center;
            gap: 8px;
            margin: 0;
            line-height: 1;
            cursor: pointer;
            color: var(--text-color);
        }

        .clone-select-all input {
            margin: 0;
        }

        .clone-filter-title {
            font-weight: 600;
            font-size: 13px;
            text-transform: uppercase;
            letter-spacing: 0.3px;
        }

        .clone-filter-count {
            font-size: 12px;
            color: var(--text-muted);
        }

        /* Search */
        .clone-filter-search {
            padding: 8px 10px;
            border-bottom: 1px solid var(--border-color);
        }

        .clone-filter-search-input {
            height: 32px;
            font-size: 13px;
        }

        /* Filter list */
        .clone-filter-list {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 2px 10px;

            max-height: 250px;
            overflow-y: auto;

            padding: 8px 10px;
        }

        /* Individual filter */
        .clone-filter-item {
            display: flex;
            align-items: center;
            gap: 8px;

            padding: 3px 5px;
            margin: 0;

            font-size: 13px;
            cursor: pointer;
            border-radius: 5px;

            color: var(--text-color);
        }

        .clone-filter-item:hover {
            background: var(--control-bg);
        }

        .clone-filter-item input {
            margin: 0;
            flex-shrink: 0;
        }

        /* Scrollbar */
        .clone-filter-list::-webkit-scrollbar {
            width: 6px;
        }

        .clone-filter-list::-webkit-scrollbar-thumb {
            background: var(--border-color);
            border-radius: 10px;
        }

        /* Responsive */
        @media (max-width: 700px) {
            .clone-filter-list {
                grid-template-columns: repeat(2, 1fr);
            }
        }

        </style>

        <div class="clone-filter-link-field">
            <div class="clone-filter-link-control"></div>
        </div>

        <div class="clone-filter-container">

            <!-- Header -->
            <div class="clone-filter-header">
                <label class="clone-select-all">
                    <span>Select Filters</span>

                    <input
                        type="checkbox"
                        id="clone-select-all-filters"
                        checked
                    >
                </label>
            </div>

            

            <!-- Filter List -->
            <div class="clone-filter-list">
                ${a.map((g,y)=>`
                        <label
                            class="clone-filter-item"
                            data-label="${frappe.utils.escape_html(g.label||g.fieldname).toLowerCase()}"
                        >
                            <input
                                type="checkbox"
                                class="clone-report-filter"
                                data-index="${y}"
                                checked
                            >

                            <span>
                                ${frappe.utils.escape_html(g.label||g.fieldname)}
                            </span>
                        </label>
                    `).join("")}
            </div>

        </div>
    `;l.$wrapper.find(".select-filters-container").html(p);let d=a.filter(g=>(g.fieldtype||"").toLowerCase()==="autocomplete"),o={};d.forEach(g=>{o[g.label||g.fieldname]=g.fieldname});let _=frappe.ui.form.make_control({parent:l.$wrapper.find(".clone-filter-link-control"),df:{label:__("Select Report Choice Filter"),fieldname:"filter",fieldtype:"Select",options:d.map(g=>g.label||g.fieldname).join(`
`),placeholder:__("Select Filter")},render_input:!0});l.$wrapper.on("change",".select-filters-container #clone-select-all-filters",function(){let g=$(this).is(":checked");l.$wrapper.find(".select-filters-container .clone-report-filter").prop("checked",g)});let f=`
        <style>
            .clone-additional-filter-container {
                border: 1px solid var(--border-color);
                border-radius: 8px;
                overflow: hidden;
                margin-top: 12px;
            }

            .clone-additional-filter-header {
                display: flex;
                align-items: center;
                justify-content: space-between;
                padding: 7px 12px;
                background: var(--subtle-fg);
            }

            .clone-additional-filter-title {
                font-weight: 600;
                font-size: 13px;
                text-transform: uppercase;
                letter-spacing: 0.3px;
            }

            .clone-add-filter-btn {
                border: none;
                background: transparent;
                color: var(--text-color);
                font-weight: 600;
                font-size: 12px;
                cursor: pointer;
            }

            .clone-add-filter-btn:hover {
                color: var(--primary);
            }

            .additional-filter-list {
                padding: 10px;
                height: 130px;
                overflow-y: auto;
            }

            .additional-filter-row {
                display: grid;
                grid-template-columns: 1fr 1fr 1fr 55px;
                gap: 8px;
                margin-bottom: 8px;
                align-items: center;
            }

            .additional-filter-actions {
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 8px;
            }

            .additional-filter-edit,
            .additional-filter-delete {
                cursor: pointer;
                text-align: center;
                font-size: 17px;
            }

            .additional-filter-edit {
                cursor: pointer;
                text-align: center;
                font-size: 13px;
                color: var(--text-muted);
            }

            .additional-filter-edit:hover {
                color: var(--text-color);
            }

            .additional-filter-delete {
                color: var(--text-muted);
            }

            .additional-filter-delete:hover {
                color: var(--red-500);
            }

            .additional-filter-row input,
            .additional-filter-row select {
                height: 32px;
                width: 100%;
            }

            .additional-filter-delete {
                cursor: pointer;
                text-align: center;
                color: var(--text-muted);
            }

            .additional-filter-delete:hover {
                color: var(--red-500);
            }

            .additional-filter-empty {
                text-align: center;
                color: var(--text-muted);
                font-size: 12px;
                padding: 8px;
            }
        </style>

        <div class="clone-additional-filter-container">

            <div class="clone-additional-filter-header">

                <span class="clone-additional-filter-title">
                    Additional Filters
                </span>

                <button
                    type="button"
                    class="clone-add-filter-btn"
                >
                    + Add Filter
                </button>

            </div>

            <div class="additional-filter-list">

                <div class="additional-filter-empty">
                    No additional filters added
                </div>

            </div>

        </div>
    `;l.$wrapper.find(".additional-filters-container").html(f);function c(g=null){let y={},w=[];i.columns.forEach(D=>{y[D.label]=D.fieldname,w.push(D.label)}),r.forEach(D=>{y[D.label]=D.fieldname,w.push(D.label)});let x=null;g!==null&&(x=n[g]);let S=new frappe.ui.Dialog({title:g!==null?__("Edit Filter"):__("Add Filter"),fields:[{label:__("Label"),fieldname:"label",fieldtype:"Data",reqd:1},{label:__("Field Type"),fieldname:"fieldtype",fieldtype:"Select",options:["Data","Select","Link","Date","Int","Float","Check","MultiSelectList"].join(`
`),default:"Data",reqd:1,change:function(){let D=S.get_value("fieldtype"),q=[];["Data","Select"].includes(D)?q=["=","!=","like","not like"]:["Link","Check"].includes(D)?q=["=","!="]:["Int","Float","Date"].includes(D)?q=["=","!=",">","<",">=","<="]:D==="MultiSelectList"?q=["in","not in"]:q=["=","!=","in","not in","like","not like"],S.set_df_property("condition","options",q.join(`
`)),S.set_value("condition",q[0])}},{label:__("Options"),fieldname:"options_data",fieldtype:"Data",hidden:1},{label:__("Options"),fieldname:"options_link",fieldtype:"Link",options:"DocType",hidden:1},{label:__("Condition"),fieldname:"condition",fieldtype:"Select",options:["=","!=",">","<",">=","<=","in","not in","like","not like"].join(`
`),default:"=",reqd:1},{fieldtype:"Select",label:__("Apply Filter On"),fieldname:"apply_filter_on",options:w.join(`
`)}],primary_action_label:g!==null?__("Update"):__("Add"),primary_action(D){let q=D.options_data?D.options_data:D.options_link,F={fieldname:frappe.scrub(D.label),label:D.label,fieldtype:D.fieldtype,options:q||"",reqd:0,on_change:D.on_change||"",condition:D.condition||"",apply_on:y[D.apply_filter_on]||""};g!==null?n[g]=F:n.push(F),h(),S.hide()}});if(S.fields_dict.fieldtype.$input.on("change",function(){let D=S.get_value("fieldtype");S.set_df_property("options_data","hidden",!0),S.set_df_property("options_link","hidden",!0),D==="Select"?S.set_df_property("options_data","hidden",!1):["Link","MultiSelectList"].includes(D)&&S.set_df_property("options_link","hidden",!1)}),S.show(),x){S.set_value("label",x.label||""),S.set_value("fieldtype",x.fieldtype||"Data"),S.set_value("condition",x.condition||"=");let D=Object.keys(y).find(q=>y[q]===x.apply_on);D&&S.set_value("apply_filter_on",D),x.fieldtype==="Select"?(S.set_df_property("options_data","hidden",!1),S.set_value("options_data",x.options||"")):x.fieldtype==="Link"&&(S.set_df_property("options_link","hidden",!1),S.set_value("options_link",x.options||""))}}l.$wrapper.on("click",".additional-filters-container .clone-add-filter-btn",function(){c()}).on("click",".additional-filters-container .additional-filter-edit",function(){let g=$(this).data("index");c(g)}).on("click",".additional-filters-container .additional-filter-delete",function(){let g=$(this).data("index");n.splice(g,1),h()});function h(){let y=l.$wrapper.find(".additional-filters-container .additional-filter-list");if(!n.length){y.html(`
                <div class="additional-filter-empty">
                    No additional filters added
                </div>
            `);return}y.html(n.map((w,x)=>`
                    <div
                        class="additional-filter-row"
                        data-index="${x}"
                    >

                        <input
                            type="text"
                            class="form-control additional-filter-fieldname"
                            placeholder="Field Name"
                            value="${frappe.utils.escape_html(w.fieldname||"")}"
                        >

                        <input
                            type="text"
                            class="form-control additional-filter-label"
                            placeholder="Label"
                            value="${frappe.utils.escape_html(w.label||"")}"
                        >

                        <select
                            class="form-control additional-filter-type"
                        >

                            <option value="Data"
                                ${w.fieldtype==="Data"?"selected":""}>
                                Data
                            </option>

                            <option value="Autocomplete"
                                ${w.fieldtype==="Autocomplete"?"selected":""}>
                                Autocomplete
                            </option>

                            <option value="Select"
                                ${w.fieldtype==="Select"?"selected":""}>
                                Select
                            </option>

                            <option value="Link"
                                ${w.fieldtype==="Link"?"selected":""}>
                                Link
                            </option>

                            <option value="Date"
                                ${w.fieldtype==="Date"?"selected":""}>
                                Date
                            </option>

                            <option value="Datetime"
                                ${w.fieldtype==="Datetime"?"selected":""}>
                                Datetime
                            </option>

                            <option value="Int"
                                ${w.fieldtype==="Int"?"selected":""}>
                                Int
                            </option>

                            <option value="Float"
                                ${w.fieldtype==="Float"?"selected":""}>
                                Float
                            </option>

                            <option value="Check"
                                ${w.fieldtype==="Check"?"selected":""}>
                                Check
                            </option>

                        </select>

                        <div class="additional-filter-actions">

                            <span
                                class="additional-filter-edit"
                                data-index="${x}"
                                title="Edit"
                            >
                                <i class="fa fa-pencil"></i>
                            </span>

                            <span
                                class="additional-filter-delete"
                                data-index="${x}"
                                title="Delete"
                            >
                                \u{1F5D1}
                            </span>

                        </div>

                    </div>
                `).join(""))}let v=`
        <style>
            .clone-column-container {
                border: 1px solid var(--border-color);
                border-radius: 8px;
                overflow: hidden;
                margin-top: 12px;
            }

            .clone-column-header {
                display: flex;
                align-items: center;
                justify-content: space-between;
                padding: 12px 12px;
                background: var(--subtle-fg);
            }

            .clone-column-title {
                font-weight: 600;
                font-size: 13px;
                text-transform: uppercase;
                letter-spacing: 0.3px;
            }

            .clone-column-list {
                display: grid;
                grid-template-columns: repeat(3, 1fr);
                gap: 2px 10px;

                max-height: 250px;
                overflow-y: auto;

                padding: 8px 10px;
            }
        </style>

        <div class="clone-column-container">

            <div class="clone-column-header">
                <label class="clone-select-all">
                    <span>Select Columns</span>
                    <input
                        type="checkbox"
                        id="clone-select-all-columns"
                        checked
                    >
                </label>
            </div>

            <div class="clone-column-list">
                ${e.map((g,y)=>`
                        <label
                            class="clone-filter-item"
                            data-label="${frappe.utils.escape_html(g.label||g.fieldname).toLowerCase()}"
                        >
                            <input
                                type="checkbox"
                                class="clone-report-column"
                                data-index="${y}"
                                checked
                            >

                            <span>
                                ${frappe.utils.escape_html(g.label||g.fieldname)}
                            </span>
                        </label>
                    `).join("")}
            </div>

        </div>
    `;l.$wrapper.find(".select-columns-container").html(v),l.$wrapper.on("change",".select-columns-container #clone-select-all-columns",function(){let g=$(this).is(":checked");l.$wrapper.find(".select-columns-container .clone-report-column").prop("checked",g)});let R=`
        <style>
            .clone-additional-column-container {
                border: 1px solid var(--border-color);
                border-radius: 8px;
                overflow: hidden;
                margin-top: 12px;
            }

            .clone-additional-column-header {
                display: flex;
                align-items: center;
                justify-content: space-between;
                padding: 7px 12px;
                background: var(--subtle-fg);
            }

            .clone-additional-column-title {
                font-weight: 600;
                font-size: 13px;
                text-transform: uppercase;
                letter-spacing: 0.3px;
            }

            .clone-add-column-btn {
                border: none;
                background: transparent;
                color: var(--text-color);
                font-weight: 600;
                font-size: 12px;
                cursor: pointer;
            }

            .clone-add-column-btn:hover {
                color: var(--primary);
            }

            .additional-column-list {
                padding: 10px;
                height: 130px;
                overflow-y: auto;
            }

            .additional-column-row {
                display: grid;
                grid-template-columns: 1fr 1fr 1fr 55px;
                gap: 8px;
                margin-bottom: 8px;
                align-items: center;
            }
            
            .additional-column-actions {
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 8px;
            }

            .additional-column-edit,
            .additional-column-delete {
                cursor: pointer;
                text-align: center;
                font-size: 17px;
            }

            .additional-column-edit {
                cursor: pointer;
                text-align: center;
                font-size: 13px;
                color: var(--text-muted);
            }

            .additional-column-edit:hover {
                color: var(--text-color);
            }

            .additional-column-delete {
                color: var(--text-muted);
            }

            .additional-column-delete:hover {
                color: var(--red-500);
            }

            .additional-column-row input,
            .additional-column-row select {
                height: 32px;
                width: 100%;
            }

            .additional-column-delete {
                cursor: pointer;
                text-align: center;
                color: var(--text-muted);
            }

            .additional-column-delete:hover {
                color: var(--red-500);
            }

            .additional-column-empty {
                text-align: center;
                color: var(--text-muted);
                font-size: 12px;
                padding: 8px;
            }
        </style>

        <div class="clone-additional-column-container">

            <div class="clone-additional-column-header">

                <span class="clone-additional-column-title">
                    Additional Columns
                </span>

                <button
                    type="button"
                    class="clone-add-column-btn"
                >
                    + Add column
                </button>

            </div>

            <div class="additional-column-list">

                <div class="additional-column-empty">
                    No additional columns added
                </div>

            </div>

        </div>
    `;l.$wrapper.find(".additional-columns-container").html(R);function m(g=null){let y=[],w=[],x=new Set,S={};i.columns.forEach(k=>{k.fieldtype=="Link"&&k.options&&k.options!="Currency"?y.push({doctype:k.options,fieldname:k.fieldname}):k.fieldtype=="Dynamic Link"&&k.options&&w.push({link_name:k.options,fieldname:k.fieldname})}),i.data.forEach(k=>{w.forEach(u=>{k[u.link_name]&&x.add(k[u.link_name]+":"+u.fieldname)})}),y=y.concat(Array.from(x).map(k=>{let u=k.split(":");return{doctype:u[0],fieldname:u[1]}})),y.forEach(k=>{S[k.doctype]||(S[k.doctype]={}),S[k.doctype][k.fieldname]={names:new Set}}),i.data.forEach(k=>{y.forEach(u=>{S[u.doctype]&&S[u.doctype][u.fieldname]&&S[u.doctype][u.fieldname].names.add(k[u.fieldname])})});let D=y.map(k=>({label:k.doctype+" ("+frappe.unscrub(k.fieldname)+")",value:JSON.stringify({doctype:k.doctype,fieldname:k.fieldname})})),q=null;g!==null&&(q=r[g]);let F=new frappe.ui.Dialog({title:g!==null?__("Edit Column"):__("Add Column"),fields:[{label:__("From Doctype"),fieldname:"from_doctype",fieldtype:"Select",options:D,change:()=>{let k=F.get_value("from_doctype");if(!k)return;let{doctype:u,fieldname:C}=JSON.parse(k);frappe.model.with_doctype(u,()=>{let E=frappe.meta.get_docfields(u).filter(frappe.model.is_value_type).map(A=>({label:A.label,value:A.fieldname}));E.sort((A,M)=>A.label.localeCompare(M.label)),F.set_df_property("field","options",E),q&&q.fieldname&&F.set_value("field",q.fieldname)})},reqd:1},{fieldtype:"Select",label:__("Field"),fieldname:"field",options:[],reqd:1},{fieldtype:"Select",label:__("Insert After"),fieldname:"insert_after",options:i.columns.map(k=>k.label)}],primary_action_label:g!==null?__("Update"):__("Add"),primary_action(k){let u=JSON.parse(k.from_doctype),C=frappe.meta.get_docfields(u.doctype).find(A=>A.fieldname===k.field),E={from_doctype:u.doctype,link_fieldname:u.fieldname,fieldname:k.field,label:C?C.label:k.field,fieldtype:C?C.fieldtype:"Data",options:C?C.options:"",insert_after:k.insert_after};g!==null?r[g]=E:r.push(E),b(),F.hide()}});if(F.show(),q){let k=JSON.stringify({doctype:q.from_doctype,fieldname:q.link_fieldname});F.set_value("from_doctype",k),F.set_value("insert_after",q.insert_after)}}l.$wrapper.on("click",".additional-columns-container .clone-add-column-btn",function(){m()}),l.$wrapper.on("click",".additional-columns-container .additional-column-edit",function(){let g=$(this).data("index");m(g)}).on("click",".additional-columns-container .additional-column-delete",function(){let g=$(this).data("index");r.splice(g,1),b()});function b(){let y=l.$wrapper.find(".additional-columns-container .additional-column-list");if(!r.length){y.html(`
                <div class="additional-column-empty">
                    No additional columns added
                </div>
            `);return}y.html(r.map((w,x)=>`
                    <div
                        class="additional-column-row"
                        data-index="${x}"
                    >

                        <input
                            type="text"
                            class="form-control additional-column-fieldname"
                            placeholder="Field Name"
                            value="${frappe.utils.escape_html(w.fieldname||"")}"
                        >

                        <input
                            type="text"
                            class="form-control additional-column-label"
                            placeholder="Label"
                            value="${frappe.utils.escape_html(w.label||"")}"
                        >

                        <input
                            type="text"
                            class="form-control additional-column-doctype"
                            placeholder="From Doctype"
                            value="${frappe.utils.escape_html(w.from_doctype||"")}"
                            readonly
                        >

                        <div class="additional-column-actions">

                            <span
                                class="additional-column-edit"
                                data-index="${x}"
                                title="Edit"
                            >
                                <i class="fa fa-pencil"></i>
                            </span>

                            <span
                                class="additional-column-delete"
                                data-index="${x}"
                                title="Delete"
                            >
                                \u{1F5D1}
                            </span>

                        </div>

                    </div>
                `).join(""))}l.show()}async function yt(i){var e;let t=i.report_doc.report_name;if(!t)return[];let a=await frappe.call({method:"frappe.desk.query_report.get_script",args:{report_name:t}});return frappe.dom.eval(a.message.script||""),(e=frappe.query_reports[t])==null?void 0:e.filters}function xt(i,t,a,e){let n=e||"filt_repo_choice",r=[...t];if(e){let d=r.findIndex(o=>o.fieldname===e);d!==-1&&(r.splice(d,1),r.push({fieldname:"filt_repo_choice",label:"Select Report Choice",fieldtype:"Autocomplete",options:"hns.report.get_report_choice_options()",reqd:1,is_dynamic_options:!0}),n="filt_repo_choice")}let l=r.map(d=>{let o=O({},d);return o.is_dynamic_options?(delete o.is_dynamic_options,`{
    "fieldname": ${JSON.stringify(o.fieldname)},
    "label": ${JSON.stringify(o.label)},
    "fieldtype": ${JSON.stringify(o.fieldtype)},
    "options": hns.report.get_report_choice_options(),
    "reqd": 1
}`.split(`
`).map(f=>"        "+f).join(`
`)):JSON.stringify(o,null,4).split(`
`).map(_=>"        "+_).join(`
`)}).join(`,
`),s=a.map(d=>{let o=`{
    "fieldname": ${JSON.stringify(d.fieldname)},
    "label": __(${JSON.stringify(d.label)}),
    "fieldtype": ${JSON.stringify(d.fieldtype)}`;return d.options&&(o+=`,
    "options": ${JSON.stringify(d.options)}`),d.reqd&&(o+=`,
    "reqd": 1`),d.on_change&&(o+=`,
    "on_change": function () {
        ${d.on_change}
    }`),d.fieldtype=="MultiSelectList"&&(o+=`,
    "get_data": function (txt) {
        return frappe.db.get_link_options(${JSON.stringify(d.options)}, txt)
    }`),o+=`
}`,o.split(`
`).map(_=>"        "+_).join(`
`)}).join(`,
`);if(!e){let d=r.findIndex(o=>o.fieldname==="filt_repo_choice"||o.fieldname==="filt_repo_type");if(d!==-1)r.splice(d,1),r.push({fieldname:"filt_repo_choice",label:"Select Report Choice",fieldtype:"Autocomplete",options:"hns.report.get_report_choice_options()",reqd:1,is_dynamic_options:!0}),n="filt_repo_choice",l=r.map(o=>{let _=O({},o);return _.is_dynamic_options?(delete _.is_dynamic_options,`{
    "fieldname": ${JSON.stringify(_.fieldname)},
    "label": ${JSON.stringify(_.label)},
    "fieldtype": ${JSON.stringify(_.fieldtype)},
    "options": hns.report.get_report_choice_options(),
    "reqd": 1
}`.split(`
`).map(c=>"        "+c).join(`
`)):JSON.stringify(_,null,4).split(`
`).map(f=>"        "+f).join(`
`)}).join(`,
`);else{let o=`{
    "fieldname": "filt_repo_choice",
    "label": "Select Report Choice",
    "fieldtype": "Autocomplete",
    "options": hns.report.get_report_choice_options(),
    "reqd": 1
}`;s?s+=`,
`+o.split(`
`).map(_=>"        "+_).join(`
`):l?l+=`,
`+o.split(`
`).map(_=>"        "+_).join(`
`):l=o.split(`
`).map(_=>"        "+_).join(`
`)}}let p=[l,s].filter(Boolean).join(`,
`);return`frappe.query_reports[${JSON.stringify(i)}] = {
    "filters": [
${p}
    ],

    onload: function (report) {
        hns.report.report_choice(report,${JSON.stringify(n)})
    },

    formatter:function(value, row, column, data, default_formatter){
        return hns.report.default_formatter(value, row, column, data, default_formatter);
    }
};`}function wt(i,t=[]){if(!i||!i.length)return"col_string = []";let a=[];return i.forEach((e,n)=>{let r=e.fieldname||"",l=e.label||r,s=e.fieldtype||"Data",p=e.align||"left",d=e.width||150,o=e.options?`,0,${JSON.stringify(e.options)}`:"",_;n===0?_=`col_string = hns.set_df_column(${JSON.stringify(r)},${JSON.stringify(l)},${JSON.stringify(s)},${JSON.stringify(p)},${d}${o})`:_=`col_string = col_string+hns.set_df_column(${JSON.stringify(r)},${JSON.stringify(l)},${JSON.stringify(s)},${JSON.stringify(p)},${d}${o})`,a.push(_),t.filter(c=>c.insert_after===l).forEach(c=>{var k,u,C,E;let h=c.fieldname||"",v=c.label||h,R=c.fieldtype||"Data",m=c.align||"left",b=c.width||120,g=(k=c.precision)!=null?k:2,y=c.options||"",w=(u=c.show_column)!=null?u:1,x=c.group||"",S=(C=c.total)!=null?C:0,D=(E=c.ar_index)!=null?E:1,q=c.from_doctype||"",F=`'{"fieldname": ${JSON.stringify(c.link_fieldname||"")}, "names": {}}'`;a.push(`col_string = col_string+hns.set_df_column(${JSON.stringify(h)},${JSON.stringify(v)},${JSON.stringify(R)},${JSON.stringify(m)},${b},${g},${JSON.stringify(y)},${w},${JSON.stringify(x)},${S},${D},${JSON.stringify(q)},${F})`)})}),`col_string = []
${a.join(`
`)}`}function $t(i,t,a,e,n,r,l){let s=l||"filt_repo_choice",d=a.map(f=>{let c=f.fieldname;return`    "${c}": filters.${c}`}).join(`,
`),o="";e.length>0&&(o=e.map(c=>`if filters.${c.fieldname}:
    cust_filters["${c.apply_on}"] = ("${c.condition}", filters.${c.fieldname})`).join(`,
`));let _=wt(n,r);return`stdreport_name = ${JSON.stringify(t)}

report = frappe.get_doc("Report", stdreport_name)

custom_filter = {
${d}
}

report_data = report.get_data(limit=500,user='Administrator',filters=custom_filter,as_dict=True,ignore_prepared_report=True,are_default_filters=True)

columns = report_data[0]
rep_data = report_data[1]

${_}

cust_filters = {}

${o}

result  = hns.gen_report(rep_data,${JSON.stringify(i)},filters.${s},col_string,cust_filters)

data = result
`}window.standard_clone=vt;})();
//# sourceMappingURL=hns_common_report.bundle.IA4MF56A.js.map
