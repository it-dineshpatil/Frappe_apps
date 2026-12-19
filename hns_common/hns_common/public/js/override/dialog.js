
class Hns_Dialog extends frappe.ui.Dialog {
    make(){
        super.make();        
        let mText_Transform = frappe.boot["Global~Apply Text Transform in Form~Text Transform"]?.toLowerCase()
        let mApply_Transform_Doctype = frappe.boot["Global~Apply Text Transform in Form~Apply Doctype"]
        let mApply_Doctype = [];
        if (mApply_Transform_Doctype) {
            mApply_Doctype = mApply_Transform_Doctype.split(",")
        }        
        if (mText_Transform && mApply_Doctype && mText_Transform.toString().length > 0 && mApply_Doctype.length > 0)  {            
            if (this.doc && mApply_Doctype.includes(this.doc.doctype)){
                if (["uppercase","lowercase","capitalize"].includes(mText_Transform)){
                    this.$body.find("form>.frappe-control input").css("text-transform", mText_Transform);
                    this.$body.find("form>.frappe-control textarea").css("text-transform", mText_Transform);
                }    
            }

        }
    }
}
frappe.ui.Dialog  = Hns_Dialog;