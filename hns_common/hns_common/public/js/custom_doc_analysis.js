frappe.ui.form.on('Purchase Invoice', {	
	custom_doc_analysis:function(frm){
		console.log("P Invoice")
    	custom_doc_analysis(frm)
	}
})
frappe.ui.form.on('Sales Invoice', {
    custom_doc_analysis:function(frm){
    	custom_doc_analysis(frm)
	}
})
frappe.ui.form.on('Payment Entry', {
	custom_doc_analysis:function(frm){
    	custom_doc_analysis(frm)
	}
})
frappe.ui.form.on('Journal Entry', {
    custom_doc_analysis:function(frm){
    	custom_doc_analysis(frm)
	}
})

function custom_doc_analysis(frm){
	let vhashtag=""
	let vhashtagdeatail=frm.doc.custom_doc_analysis		
	if (vhashtagdeatail.length!=0){
		 for (let i = 0; i < vhashtagdeatail.length; i++) {
			frappe.model.get_value("Doc Analysis Master",{"name":vhashtagdeatail[i].doc_analysis_master},["name","hashtag"],function(a){
				if (a.name){			
					vhashtag += "," + a.hashtag														
						frm.doc.custom_doc_hashtag=vhashtag.slice(1)							
						frm.refresh_field("custom_doc_hashtag")
			}
			})
		}		
	}
	else
	{
		frm.doc.custom_doc_hashtag=vhashtag
		frm.refresh_field("custom_doc_hashtag")
	}	
}