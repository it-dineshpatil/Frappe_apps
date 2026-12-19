// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt

// if (!window.location.hash.includes('#reloaded')) {
//     window.location.hash = 'reloaded';
//     frappe.query_report.refresh()
// }

let colsing_balance;


frappe.query_reports["General Ledger - HnsReport"] = {
	"filters": [
         {
            fieldname: "filt_company",
            label: "Company",
            fieldtype: "Link",
            options: "Company",
            reqd: 1,
            default: frappe.defaults.get_user_default('company'),

        },

       

        // {
        //     fieldname: "filt_doctype",
        //     label: "Doc Type",
        //     fieldtype: "Link",
        //     options: "DocType", 
        //     reqd: 1,
        //     default: "Account",
            
        //     get_query : function() {
                
        //         return {
        //             doctype: "DocType",
        //             "filters" : [{
        //                 "name" : ["in", ["Account","Customer","Supplier","Employee"]] 
        //                 }]
        //         }            
        //     },   

        // },

       {
            fieldname: "filt_doctype",
            label: "Doc Type",
            fieldtype: "Link",
            options: "DocType", 
            reqd: 1,
            default: "Account",
            
            get_query : function() {
                
                return {
                    doctype: "DocType",
                    "filters" : [
                        ["DocType", "name", "in", [
                            "Account",
                            "Customer",
                            "Supplier",
                            "Employee"
                        ]]
                    ]
                }            
            },   

        },

        {
            fieldname: "filt_value",
            label: "Filter Value",
            fieldtype: "Link",
            options: "Account" , 
            
            // default: localStorage.getItem("akb") || 0 ,
            
            get_query: function() {
                let party_type = frappe.query_report.get_filter_value("filt_doctype");
                let company = frappe.query_report.get_filter_value("filt_company");
                if (!party_type) return {};
        
                if (party_type === "Account") {
                    return {
                        doctype: "Account",
                        filters: {
                            company,
                            "is_group" : 0
                        }
                    };
                }
                if (party_type === "Employee") {
                    return {
                        doctype: "Employee",
                        filters: {
                            status: "Active"
                        }
                    };
                }
                return { doctype: party_type };
            },
            change: async function() {
                set_closing_balance();         
            },   
            
        },
        

        {
            fieldname: "filt_fdat",
            label: "From Date",
            fieldtype: "Date",
			//"default": erpnext.utils.get_fiscal_year(frappe.datetime.get_today(),true)[1]

        },


        {
            fieldname: "filt_tdat",
            label: "Upto Date",
            fieldtype: "Date",
            change: async function() {
                set_closing_balance();
                            
            },   
            
        },
 

        {
            fieldname: "filt_repo_type",
            label: "Select Report Option",
            reqd:1,
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),

        },
 //---  
 /*
        {
            fieldname: "ledger_summary",
            label: "Summary (Yes/No)",
            fieldtype: "Data",
            // reqd:1,
            
            "default": frappe.boot["Report~Script General Ledger - HnsReport~ledg_sum"],
        },
*/
        {
            fieldname: "ledger_summary",
            label: "Summary (Yes/No)",
            fieldtype: "Select",
            options: ["Yes","No"],
            "default": frappe.boot["Report~Script General Ledger - HnsReport~ledg_sum"],

        }, 
 //---  
        
        {
            fieldname: "show_add_filters",
            label: "Show Additional Options",
            fieldtype: "Check",
            "default": 0,         
        },


 //--- 16/03/2026
        {
            fieldname: "show_cost_center",
            label: "Show Cost Center",
            fieldtype: "Check",
            default: 0,
            depends_on: 'eval:doc.show_add_filters==1 '  ,

        },


        {
			"fieldname": "filt_cost_center",
			"label": "Cost Center",
			"fieldtype": "MultiSelectList",
			depends_on: 'eval:doc.show_cost_center == 1 ' , 
			"options": "Cost Center",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Cost Center", txt)
			},

	    },        
        
//===
        {
            fieldname: "show_voucher_breakup",
            label: "Show Voucher Breakup",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 ' ,

        },


        {
            fieldname: "show_posting_details",
            label: "Show GL Posting Details",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '  ,

        },


        {
            fieldname: "show_item_details",
            label: "Show Invoice Item Details in A.Notes",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '  ,

        },


        {
            fieldname: "show_taxes_details",
            label: "Show Taxes Details in A.Notes",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 ' ,

        },


        {
            fieldname: "show_tds",
            label: "Show TDS in A.Notes",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 ' ,

        },       


        {
            fieldname: "show_referance",
            label: "Show Ref.in A.Notes",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '  ,

        },


        {
            fieldname: "interest_rate",
            label: "Interest Rate",
            fieldtype: "Data",
            "default": 12.00,
            depends_on: 'eval:doc.show_add_filters==1 ' ,

        },
        

        {
            fieldname: "show_data_audit",
            label: "Show Data Audit Info in Anote",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 ' ,

        },

     
        {
            fieldname: "show_cancelled",
            label: "Show Cancelled Entries",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 ' ,

        },


        {
            fieldname: "for_data_export",
            label: "For Data Export",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 ',

        },


    //    {
    //         fieldname: "documentaion",
    //         label: '<h5><a href="https://support.hnscloud.in/new-general-ledger-hnsrep" target="_blank"><u>Click for Documentation</u></a></h5> ',
    //         fieldtype: "Check",
    //         depends_on: 'eval:doc.show_add_filters==1 ',        
    //         default: ""
    //     },


        {
            fieldname: "no_view_link",
            label: "No View Link",
            fieldtype: "Check",
            default: "",
            depends_on: 'eval:doc.show_add_filters==1 ' ,
            
        },
//---

        {
            fieldname: "filt_voucher_no",
            label: "Voucher Number",
            fieldtype: "Data",
            default: "",
            //hidden : 1,
            //depends_on: 'eval:doc.show_add_filters==1 '
            
        },
//---

        {
            fieldname: "export_to_excel",
            label: "Export To Excel",
            fieldtype: "Check",
            default: "",
            depends_on: 'eval:doc.show_add_filters==1 ',

        },


        {
            fieldname: "show_party_currency",
            label: "Show Party/Transaction Currency",
            fieldtype: "Check",
            default: "",
            depends_on: 'eval:doc.show_add_filters==1 ' ,

        },


        {
            fieldname: "show_pono_dat",
            label: "Show PO No. and Date in Annote",
            fieldtype: "Check",
            default: "1",
            depends_on: 'eval:doc.show_add_filters==1 ',

        },       


        {
            fieldname: "show_billto_shipto",
            label: "Show Bill To Ship To in Annote",
            fieldtype: "Check",
            default: "1",
            depends_on: 'eval:doc.show_add_filters==1 ',

        }, 
        
        
        {
            fieldname: "filt_vch_type_and_no",
            label: "Voucher type and no.in Annote",
            fieldtype: "Check",
            default: "1",
            depends_on: 'eval:doc.show_add_filters==1 ',

        },   
        
        
//--- 05/06/2024
        {
            fieldname: "show_full_against",
            label: "Show Only Against Name",
            fieldtype: "Check",
            default: "1",
            depends_on: 'eval:doc.show_add_filters==1 ' ,

        },


        {
            fieldname: "show_hns_notes",
            label: "<b style='color:blue;'>Show Hns Notes</b>",
            fieldtype: "Check",
            default: "1",
            depends_on: 'eval:doc.show_add_filters==1 ',

        },


        {
            fieldname: "show_user_remarks",
            label: "<b style='color:blue;'>Show User Remarks</b>",
            fieldtype: "Check",
            default: "1",
            depends_on: 'eval:doc.show_add_filters==1 ',

        },


        {
            fieldname: "show_standard_remarks",
            label: "<b style='color:blue;'>Show Standard Remarks</b>",
            fieldtype: "Check",
            default: "1",
            depends_on: 'eval:doc.show_add_filters==1 ',

        },  
        
        
        {
            fieldname: "show_hns_doc_remark",
            label: "<b style='color:blue;'>Hns Doc Remarks</b>",
            fieldtype: "Check",
            default: "1",
            depends_on: 'eval:doc.show_add_filters==1 ' ,

        },   


        {
            fieldname: "show_rcm_only",
            label: "<b style='color:blue;'>RCM Documents Only</b>",
            fieldtype: "Check",
            default: "0",
            depends_on: 'eval:doc.show_add_filters==1 ',

        },           
        

        {
            fieldname: "show_decimal_float",
            label: "<b style='color:blue;'>Decimal on Float Precision</b>",
            fieldtype: "Check",
            default: "0",
            depends_on: 'eval:doc.show_add_filters==1 ',

        },  


        {
            fieldname: "show_decimal_currency",
            label: "<b style='color:blue;'>Decimal on Curreny Precision</b>",
            fieldtype: "Check",
            default: "0",
            depends_on: 'eval:doc.show_add_filters==1 ',

        },  
        
        
        {
            fieldname: "show_address",
            label: "<b style='color:blue;'>Address</b>",
            fieldtype: "Check",
            default: "0",
            //depends_on: 'eval:doc.show_add_filters==1 ' ,
            hidden : 1,       
        }, 
        {
            fieldname: "btn_execute",
            label: "<b>Execute</b>",
            fieldtype: "Button",
            click: async function() {
                frappe.query_report.refresh();
            },
            hidden : frappe.query_report.report_doc.prepared_report,
        }, 
              
//---


],
	onload: function (report) {


        // =====================================================
        // DO NOT AUTO-REFRESH REPORT WHEN ANY FILTER CHANGES
        // =====================================================
        report.filters.forEach(function (filter) {
            if (filter.fieldname != "btn_execute"){
                filter.on_change = function () {
                    // Intentionally blank.
                    // Filter changes do NOT execute the report.
                };
            }            
        });

        // =====================================================
        // EXISTING CODE...
        // =====================================================  


    	hns.report.report_choice(report,"filt_repo_choice");
        // hns.report.report_choice(report,"filt_repo_type");

        const filters = [
            { fieldname: 'filt_company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_doctype', message: 'Select Doc Type' },
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_value', message:'Filter Value' },
            { fieldname: 'filt_repo_type', message: 'Select Report Option'},
            { fieldname: 'ledger_summary', message:'Summary'},
            { fieldname: 'interest_rate', message:'Interest Rate'},
            { fieldname: 'filt_voucher_no', message:'Voucher Number'},
        ];
        
        filters.forEach(filter => {
            let f = report.get_filter(filter.fieldname);
            if (f && f.$wrapper) {
                f.$wrapper.find('.custom-label').remove();
                $('<div class="custom-label" style="font-size:11px;">' + filter.message + '</div>').appendTo(f.$wrapper);
            }
        });
        toggle_ar_ap_buttons(report);

        report.get_filter("filt_doctype").df.onchange = () => {
            toggle_ar_ap_buttons(report);
        };

    	hns.report.add_marquee("=><b>Always use Ctrl+F5 </b> to refresh screen in case Account And Report Type selection list does not open  \
    	=> NEW update: Whenever you change any filter please press <b>Reload Report</b> button at Top Right location\
        =><b>General Ledger - HnsReport Parameter</b> for activate GL summary parameter \
    	=><b>Include Provisional Transactions Parameter</b> to show/hide GL Provisional transaction \
    	=><b>ignore previous year transactions Parameter</b> to show/hide all or specific entries in OB of GL \
    	=>Last update <b>26/09/2026 1200</b>   ")
    	//frappe.query_report.refresh()
        let dt_filter = report.get_filter("filt_doctype");
        let value_filter = report.get_filter("filt_value");
    
        let dt = dt_filter.get_value();
        if (dt) {
            value_filter.df.options = dt;
            value_filter.refresh();
        }
        dt_filter.$input.on("change", function () {
            let dt = dt_filter.get_value();
            value_filter.set_value(null);
            value_filter.df.options = dt;
            value_filter.refresh();
        });

        report.page.add_inner_button(
            __("Show Balance"),
            () => get_balance(report)
        );

       

    },     

	formatter:function(value, row, column, data, default_formatter){
        value = default_formatter(value, row, column, data);
        if (column.fieldname == "run_bal") {
        value = `<div style="text-align:right !important;">${value}</div>`;
    }

    return value;
},
//---
    
//==============================================================
/*
    onload: function(report) {
        // Optionally clear it
        localStorage.removeItem('akb');
    },
*/
//==============================================================    
}

async function set_closing_balance()
{
    const gl_filters = frappe.query_report.get_values();
    let colsing_balance = "";
    let r = await frappe.call({
        method: "hns_common.utils.jinja.hns_account_balance",
        args: {
            account: gl_filters.filt_doctype == "Account" ? gl_filters.filt_value : "",
            date: gl_filters.filt_tdat,
            party_type: gl_filters.filt_doctype != "Account" ? gl_filters.filt_doctype : "",
            party: gl_filters.filt_doctype != "Account" ? gl_filters.filt_value : "",
            company: gl_filters.filt_company
        },
    });

    balance = $(frappe.format(Math.abs(r.message), {
                    fieldtype: 'Float',
                    options: frappe.boot.sysdefaults.number_format
                })).text().replace('₹', '').trim();

    if (r.message > 0) 
    {
        // closing_balance = `${r.message} Dr`;
        closing_balance = `${balance} Dr`;
    } 
    else if (r.message < 0) 
    {
        // closing_balance = `${Math.abs(r.message)} Cr`;
        closing_balance = `${balance} Cr`;
    } 
    else 
    {
        closing_balance = "0";
    }
    
    let f = frappe.query_report.get_filter('filt_value');
    //Filter Value || 
    $(f.wrapper)
    .find('.custom-label')
    .html(`<b style="color:#e03636; font-size:14px;"> ${frappe.format(closing_balance)}</b>`);
}

function get_balance(report){
    let balance = frappe.query_report.data[frappe.query_report.data.length - 1];
    frappe.msgprint({
        title: __('Ledger Balance'),
        indicator: 'green',
        message: __(`<b>Closing Balance</b><br /><br /><b>Debit : </b>${balance['debit']}<br /><b>Credit : </b>${balance['credit']}`)
    });
}

function toggle_ar_ap_buttons(report) {
    const dt = report.get_filter_value("filt_doctype");

    // remove only our buttons
    report.page.remove_inner_button(__("Accounts Receivable"), __("Actions"));
    report.page.remove_inner_button(__("Accounts Receivable Summary"), __("Actions"));
    report.page.remove_inner_button(__("Accounts Payable"), __("Actions"));
    report.page.remove_inner_button(__("Accounts Payable Summary"), __("Actions"));

    if (dt === "Customer") {
        report.page.add_inner_button(
            __("Accounts Receivable"),
            () => open_ar_ap_report("Accounts Receivable"),
            __("Actions")
        );
        report.page.add_inner_button(
            __("Accounts Receivable Summary"),
            () => open_ar_ap_report("Accounts Receivable Summary"),
            __("Actions")
        );
    }

    if (dt === "Supplier" || dt === "Employee") {
        report.page.add_inner_button(
            __("Accounts Payable"),
            () => open_ar_ap_report("Accounts Payable"),
            __("Actions")
        );
        report.page.add_inner_button(
            __("Accounts Payable Summary"),
            () => open_ar_ap_report("Accounts Payable Summary"),
            __("Actions")
        );
    }
}



function open_ar_ap_report(report_name) {
    const filters = frappe.query_report.get_values();

    const today = frappe.datetime.get_today();

    let target_filters = {
        company: filters.filt_company,
        report_date :filters.filt_tdat,
        calculate_ageing_with: "Today Date",               
        ageing_based_on: "Posting Date",    
    };

    if (filters.filt_doctype === "Customer") {
        target_filters.party_type = "Customer";
        target_filters.party = filters.filt_value || null;
    }

    if (filters.filt_doctype === "Supplier") {
        target_filters.party_type = "Supplier";
        target_filters.party = filters.filt_value || null;
    }


    if (filters.filt_doctype === "Employee") {
        target_filters.party_type = "Employee";
        target_filters.party = filters.filt_value || null;
    }
    const query = Object.keys(target_filters)
        .filter(key => target_filters[key])
        .map(key =>
            encodeURIComponent(key) + "=" + encodeURIComponent(target_filters[key])
        )
        .join("&");

    const url =
        "/app/query-report/" +
        encodeURIComponent(report_name) +
        "?" + query;

    window.open(url, "_blank");
    // frappe.set_route("query-report", report_name, target_filters);
}
