// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Batch Number Missing List - HnsTools"] = {
	"filters": [
	    {
            fieldname: "from_date",
            label: "From Date",
            fieldtype: "Date",
            options: "",
            default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
        },
        {
            fieldname: "to_date",
            label: "To Date",
            fieldtype: "Date",
            options: "",
            default: new Date()
        },        
        {
            fieldname: "number_length",
            label: "Serinumber Numeric Length (suffix)",
            fieldtype: "Int",
            default: 5,
        },          
                    /*
                    {
                        fieldname: "doctype_1_fields",
                        label: "Doctype A Fields",
                        fieldtype: "MultiSelectList",
                        get_data: function(txt) {
                            let doctype = frappe.query_report.get_filter_value("doctype_1");
                    
                            if (!doctype) return [];
                    
                            return frappe.call({
                                method: "frappe.client.get",
                                args: {
                                    doctype: "DocType",
                                    name: doctype
                                }
                            }).then(r => {
                                let fields = r.message.fields || [];
                    
                                return fields
                                    .filter(f => f.fieldname && !f.hidden)
                                    .map(f => ({
                                        value: f.fieldname,
                                        description: f.label
                                    }))
                                    .filter(f => !txt || f.value.includes(txt));
                            });
                        }
                    },
                    
                    */



	],
	
	
	
	onload: function (report) {
    	hns.report.report_choice(report,"filt_repo_choice")
        const filters = [
            { fieldname: 'number_length', message: 'Number Length' },
            { fieldname: 'to_date', message: 'Upto' },
            { fieldname: 'from_date', message: 'From' },
            { fieldname: 'filt_company', message: 'Company' },
            //{ fieldname: 'doctype_1', message: 'Select Doctype 1'},
            //{ fieldname: 'doctype_2', message: 'Select Doctype 2'},
            //{ fieldname: 'doctype_linkfield', message: 'Link Fields' },
            //{ fieldname: 'select_cmp_trbal', message: 'Select Compare Trial Balance' },
            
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
    }

};
