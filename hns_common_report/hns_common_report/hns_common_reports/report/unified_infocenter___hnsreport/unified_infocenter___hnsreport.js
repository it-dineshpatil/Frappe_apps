// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt
if (!window.location.hash.includes('#reloaded')) {
  window.location.hash = 'reloaded';
  location.reload();
}

frappe.query_reports["Unified Infocenter - HnsReport"] = {
	"filters": [
        {
            fieldname: "filt_company",
            label: "Company",
            fieldtype: "Link",
            options: "Company",
            reqd: 1,
            default: frappe.defaults.get_user_default('company')
        },
//=============================================================================      
        {
            fieldname: "filt_doctype",
            label: __("Doctype"),
            fieldtype: "Autocomplete",
            options: ["Supplier", "Customer", "Employee", "Account", "User", "Item", "Item Group", "Project"],
            on_change: function () {
                frappe.query_report.set_filter_value("filt_doctype", []);
            },
      
        
            on_change: function(query_report) {
                const selected_doctype = frappe.query_report.get_filter_value("filt_doctype");

                if (!selected_doctype) return;

                frappe.call({
                    method: "frappe.client.get_list",
                    args: {
                        doctype: "Hns Unified Infocenter Master",
                        filters: {
                            info_mode: selected_doctype
                        },
                        fields: ["query_name"],
                        distinct: true,
                        limit_page_length: 100
                    },
                    callback: function(response) {
                        const repo_types = response.message.map(row => row.query_name);

                        const filter = frappe.query_report.get_filter("filt_repo_choice");
                        filter.df.options = repo_types;
                        filter.refresh();
                    }
                });
            }
        },
//==============================================================        

        {
            fieldname: "filt_value",
            label: "Filter Value",
            fieldtype: "Dynamic Link",
            options: "filt_doctype" , 
            reqd: 1,
            "get_query": function() {
                var party_type = frappe.query_report.get_filter_value('filt_doctype');
                if (party_type == 'Account') {
                    return  {"filters" : {
                            "company"  : frappe.query_report.get_filter_value("filt_company"),
                            "is_group" : 0
                        }
                    };
                }
            },
        },
        
        //===============================================================
//---
        {
            fieldname: "filt_period",
            label: "Filter Period",
            fieldtype: "Link",
            options: "Hns Period Master", 
            default : "ytd",
              get_query: function(txt) {
                return frappe.db.get_link_options('Hns Period Master',txt,{name: ['Like','%FY%']});
                //return frappe.db.get_link_options('Hns Period Master',txt,{name: 'FY 25-26'});
                }
        }, 
//---	    
	    {
            fieldname: "filt_fdat",
            label: "From Date",
            fieldtype: "Date",
            options: "",
            "default": erpnext.utils.get_fiscal_year(frappe.datetime.get_today(),true)[1],
            depends_on: 'eval:doc.filt_period==null  ' ,
        },
        {
            fieldname: "filt_tdat",
            label: "To Date",
            fieldtype: "Date",
            options: "",
            default: frappe.datetime.get_today(),
            depends_on: 'eval:doc.filt_period==null  ' ,
        },	

//============================================================    

        {
            fieldname: "filt_repo_choice",
            label: "Repository Type",
            fieldtype: "Select",
            options: []
        },
//---
        {
            fieldname: "show_add_filters",
            label: "Show Additional Options",
            fieldtype: "Check",
            "default": 0,
        },
        {
            fieldname: "filt_docstatus",
            label: "All/Submitted/Draft/Cancelled",
            fieldtype: "Select",
            options: [" ","Submitted","Draft","Cancelled"],
            "default": "Submitted",
            depends_on: 'eval:doc.show_add_filters==1 '        
        },  
        /*
        {
            fieldname: "filt_is_opening",
            label: "Is Opening",
            fieldtype: "Select",
            options: [" ","Yes","No"],
            "default": " ",
            depends_on: 'eval:doc.show_add_filters==1 '        
        }, 
        */
//============================================================

],    
	onload: function (report) {
    	//hns.report.report_choice(report,"filt_repo_choice")
    	//hns.report.report_choice(report,"filt_repo_choice1")
    	hns.report.add_marquee("ATTENTION : 1] Note: Unified new Doctype is created in Account module before Implementation must be changed to Hns Common Reports...! \
    	2] NOTE: Do not use table aliase name more than one chareter...! \
    	3]  Note: * marked at end in the section header means it is first time introduced dynamic section...! ")
        const filters = [
            { fieldname: 'filt_company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_doctype', message:'Doctype'},
            { fieldname: 'filt_value', message: 'Filter Value'},
            { fieldname: 'filt_period',message:'Filter Period'},
            { fieldname: 'filt_docstatus',message: 'Select Dcostatus'},
        ];
        
        filters.forEach(filter => {
            let f = report.get_filter(filter.fieldname);
            if (f && f.$wrapper) {
                f.$wrapper.find('.custom-label').remove();
                $('<div class="custom-label" style="font-size:11px;">' + filter.message + '</div>').appendTo(f.$wrapper);
            }
        });
        
    },
    formatter:function(value, row, column, data, default_formatter){
        return hns.report.default_formatter(value, row, column, data, default_formatter);
    },


};

/*
	"formatter": function(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (data &&  data.formatter !==  undefined && data.formatter.includes("bold") ) {
			value = value.bold();
		}
		if (data  &&  data.formatter !==  undefined  && data.formatter.includes("red") ) {
			value = '<span style="color:#D2042D;">' + value + '</span>';
		}

		if (data &&  data.formatter !==  undefined && data.formatter.includes("green") ) {
			value = '<span style="color:green;">' + value + '</span>';
		}

		if (data &&  data.formatter !==  undefined && data.formatter.includes("blue") ) {
			value = '<span style="color:blue;">' + value + '</span>';
		}

		if (data &&  data.formatter !==  undefined && data.formatter.includes("maroon") ) {
			value = '<span style="color:maroon;">' + value + '</span>';
		}

		if (data &&  data.formatter !==  undefined && data.formatter.includes("purple") ) {
			value = '<span style="color:purple;">' + value + '</span>';
		}

		if (data &&  data.formatter !==  undefined && data.formatter.includes("cyan") ) {
			value = '<span style="color:cyan;">' + value + '</span>';
		}

		if (data &&  data.formatter !==  undefined && data.formatter.includes("magenta") ) {
			value = '<span style="color:magenta;">' + value + '</span>';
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
    }

}
*/
