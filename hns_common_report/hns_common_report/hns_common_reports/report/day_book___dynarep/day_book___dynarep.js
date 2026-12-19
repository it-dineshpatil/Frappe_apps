// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Day Book - DynaRep"] = {
	"filters": [
        {
            fieldname: "filt_company",
            label: "Company",
            fieldtype: "Link",
            options: "Company",
            reqd: 1,
            default: frappe.defaults.get_user_default('company')
        },

   {
            fieldname: "filt_doctype",
            label: "Doc Type",
            fieldtype: "Link",
            options: "DocType", 
            reqd: 1,
            default: "Account",
            
            get_query : function() {
                return {
                    "filters" : [{
                        "name" : ["in", ["Account"]] 
                        }]
                }
            
            }
            
            
        },
        {
            fieldname: "filt_value",
            label: "Select Account",
            fieldtype: "Dynamic Link",
            options: "filt_doctype" , 
            //reqd: 1,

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
            depends_on: 'eval:doc.filt_doctype=="Account" ' 
        },

        //===============================================================
        {
            fieldname: "filt_customer_group",
            label: "Customer Group",
            fieldtype: "Link",
            options: "Customer Group",
            depends_on: 'eval:doc.filt_doctype=="Customer" '       
        },
        {
            fieldname: "filt_supplier_group",
            label: "Supplier Group",
            fieldtype: "Link",
            options: "Supplier Group",
            depends_on: 'eval:doc.filt_doctype=="Supplier" '       
        },
        //===============================================================
        {
            fieldname: "filt_fdat",
            label: "From Date",
            fieldtype: "Date",
			"default": frappe.defaults.get_user_default("year_start_date"),
        },
        {
            fieldname: "filt_tdat",
            label: "Upto Date",
            fieldtype: "Date",
            "default": frappe.datetime.get_today(),
        },   

      //==================================================
        {
            fieldname: "filt_repo_choice",
            label: "Select Report Type",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            //reqd: 1,
            default: "Day Book Standard",
            
        },      
        {
            fieldname: "show_ac_pty_name",
            label: "Account/Party Name",
            fieldtype: "Check",
            "default": 1,
        },   
        //============================================================         
            {
                fieldname: "filt_execute",
                label: "Execute Report",
                fieldtype: "Check",
                default: 0,
                reqd : 1,
                //depends_on: 'eval:doc.new_value||doc.new_value_user_defined ' ,
            }, 
],    
	onload: function (report) {
    	hns.report.report_choice(report,"filt_repo_choice")
    	hns.report.add_marquee("ATTENTION : 1] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ")
    },
    formatter:function(value, row, column, data, default_formatter){
        return hns.report.default_formatter(value, row, column, data, default_formatter);
    }

   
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

