

class hns_view extends frappe.views.ListView {        
    setup_columns() {
        super.setup_columns();
        // cur_list.data[0]["owner"]
        // cur_list.fields
        
        if (this.settings.show_last_column_name && this.meta.fields){

            let field_det = this.meta.fields.filter(r => [this.settings.show_last_column_name].includes(r.fieldname));
            let is_field = this.fields.filter(r => [this.settings.show_last_column_name].includes(r[0]));

            if (field_det){

                if (is_field.length == 0 ){
                    this.fields.push([this.settings.show_last_column_name,this.doctype])
                }

                let mtot_field = parseInt(this.list_view_settings.total_fields || total_fields || 0)
                this.columns = this.columns.slice(0, mtot_field);
    
                let bypass_name = [];
                this.columns.forEach((row) => {                
                    if (row.df?.fieldname != "name"){
                        bypass_name.push(row);
                    }
                })
                this.columns = bypass_name
    
                this.columns.push({
                    type: "Field",
                    df: field_det[0],
                });
    
                this.columns = this.columns.slice(1, (this.columns.length+1));
                let mid = [{
                    type: "Subject",
                    df: {
                        label: __("ID"),
                        fieldname: "name",
                    },
                }];
                this.columns = mid.concat(this.columns)
            }
        }

    }

    setup_defaults() {
		super.setup_defaults();
		
		if (this.view_user_settings.filters?.length > 0) {
			// Priority 1: view_user_settings
			const saved_filters = this.view_user_settings.filters;
			this.filters = this.validate_filters(saved_filters);
		} else {
			// Priority 2: filters in listview_settings
             
			this.filters = (this.settings.filters || []).map((f) => {
				if (f.length === 3) {
					f = [this.doctype, f[0], f[1], f[2]];
				}
				return f;
			});            
		}       
       

		this.patch_refresh_and_load_lib();
		return this.get_list_view_settings();
    }

    before_refresh(){
        super.before_refresh();
         if (this.settings.fix_filters?.length > 0) {          
            let msaved_filters = this.settings.fix_filters.map((f) => {
                if (f.length === 3) {                    
                    f = [this.doctype, f[0], f[1], f[2]]; 
                }                    
                return f
            })

            if (this.filters && this.filters.length > 0){
                msaved_filters.forEach((a) =>{
                    let mflag = true;
                    this.filters.forEach((r) =>{
                        if (a[1] == r[1]){
                            r[3] = a[3]
                            mflag = false
                        }
                    })
                    if (mflag){
                        this.filters.push(a)
                    }
                })            
            }
            else{
                msaved_filters.forEach((a) =>{
					this.filters.push(a)	
				})
            }           
            if (this.filters && this.filters.length > 0) {                         
				return this.filter_area
					.clear(false)
					.then(() => this.filter_area.add(this.filters));
			}

        }

        return Promise.resolve();      
        
    }
    set_actions_menu_items() {
        super.set_actions_menu_items();   
            if (frappe.boot["hns_layout_list"] && frappe.boot["hns_layout_list"].includes(this.doctype)){
            hns.hns_layout_list_print(this)
        }
    }

    
}

frappe.views.ListView = hns_view;

