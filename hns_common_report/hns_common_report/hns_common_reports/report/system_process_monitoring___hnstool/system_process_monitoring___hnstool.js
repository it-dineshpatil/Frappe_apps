// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["System Process Monitoring - HnsTool"] = {
	"filters": [
    	    {
    			"fieldname": "company",
    			"label": __("Company"),
    			"fieldtype": "Link",
    			"options": "Company",
    			"default": frappe.defaults.get_user_default("Company")
    	    },
    	    
//---
    	{
            fieldname: "filt_report_mode",
            label: "Report Mode",
            fieldtype: "Select",
            options: ["System process wise summary","User wise","Series wise"],
            default: "System process wise summary",
        },
//===

//---Report 1 filters   
/*
    	{
                fieldname: "filt_repo_choice",
                label: "Select Report",
                fieldtype: "Autocomplete",
                options: hns.report.get_report_choice_options(),
                default: "Creation Date",
                depends_on: 'eval:doc.filt_report_mode == "Doctype Wise Data Entry Monitoring" ' ,
                
        },
 */      
//===     

//---Report 2 filters
	    {
            fieldname: "filt_fdat",
            label: "From Date",
            fieldtype: "Date",
            options: "",
            default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
            depends_on: 'eval:doc.filt_report_mode == "User wise"||doc.filt_report_mode == "Series wise" ' ,
            
        },
        {
            fieldname: "filt_tdat",
            label: "To Date",
            fieldtype: "Date",
            options: "",
            default: frappe.datetime.get_today(),
            depends_on: 'eval:doc.filt_report_mode == "User wise"||doc.filt_report_mode == "Series wise"  ' ,
        },	 
    
    	//=================================================================================================
 
        {
            fieldname: "show_hns_users",
            label: "Include Hns Users",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.filt_report_mode == "User wise"||doc.filt_report_mode == "Series wise"  ' ,       
        }, 


    	{
            fieldname: "filt_domain",
            label: "Domain",
            fieldtype: "Select",
            options: ["Common","Trading","Yarn","Jacquard","Solar","Process House","Texurizing","Garmenting"],
            default: "Common",
        },

        //===============================     

        {
            fieldname: "filt_repo_choice",
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            default: "Creation Date",
            //depends_on: 'eval:doc.filt_report_mode == "User wise" ' ,
            //reqd: 1,
            
        },   


        //============================================================================================
 
//===
            {
                fieldname: "filt_execute",
                label: "Execute Report",
                fieldtype: "Check",
                default: 0,
                reqd : 1,
                //depends_on: 'eval:doc.filt_report_mode == "Doctype Wise Data Entry Monitoring" ' ,
            },  
//=======================================================================================================================        

	],
    onload: function (report) {
    	hns.report.add_marquee("ATTENTION : Warning Always select Domain=Common and Report mode=System process wise summary in case you need <b>Journal Entry Analysis</b>  \
    	    <br> 1] If you do not see the list of Select Report then type either <b>Creation Date </b>or \
    	    <b>Journal Entry Analysis</b> or <b>Creation Date</b> or <b>User Wise</b> or <b> Series wise </b> ! \
    	    2] <b> 7days(%)/15days(%)/Total [Draft]</b> base <b>Creation date</b>,<b>Last 5 dates of Entry</b> base <b>Posting/Transaction date</b> \
    	     3] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ")
    

    	//hns.report.report_choice(report,"filt_repo_type")
    	hns.report.report_choice(report,"filt_repo_choice")
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_report_mode', message: 'Report Mode' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To Date' },
            { fieldname: 'filt_domain', message: 'Select Domain' },
            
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

