frappe.ui.form.on('Bank Account',{
    onload:function(frm){
        frm.set_df_property("custom_gl_account","hidden",1)
    },
    custom_is_gl_account:function(frm){
        if(frm.doc.custom_is_gl_account == 1){
            frm.set_df_property("party_type","hidden",1)
            frm.set_df_property("party","hidden",1)
            frm.set_df_property("custom_gl_account","hidden",0)
        }
        else{
            frm.set_df_property("party_type","hidden",0)
            frm.set_df_property("party","hidden",0)
            // frm.set_df_property("","hidden",1)
            frm.toggle_display("custom_gl_account",false)
        }
    }

})