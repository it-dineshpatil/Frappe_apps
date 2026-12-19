frappe.ui.form.PrintView = class PrintView extends frappe.ui.form.PrintView {
	constructor(wrapper) {
		super(wrapper);
		
	}
    make() {
        super.make();
    }
    printit() {
        super.printit();
    }
    preview() {
        super.preview();
    }

	async show(frm) {
        await super.show(frm);

		let description = "<div class='form-message yellow p-3 mt-3'>" +			
			("Print Copies apply only for PDF download</div>");
			
	

		let print_copy_options = [];                
		if (frappe.boot["Global~Get Print Copy~Print Copy"]) {
			let values = frappe.boot["Global~Get Print Copy~Print Copy"];
			print_copy_options = values.split(",").map(v => v.trim());
			// this.print_copy_selector.empty();
			this.print_copy_selector?.$wrapper.empty()
			this.print_copy_selector = this.add_sidebar_item({
				fieldtype: "MultiSelectPills",
				label: __("Select Print Copies"),
				fieldname: "print_copy",
				options: print_copy_options,
				description: description,
				change: () => this.refresh_print_format(),
			})
		}		

		//get default company wise print format for filter
		this.frm = frm;
        this.doc_type = frm.doctype;
		const company = frappe.defaults.get_user_default("company");

		const records = await frappe.db.get_list('Hns Print Format Map', {
            fields: ['name'],
            filters: {
                doc_type: this.doc_type,
                hns_company: ["like", `%${company}%`]
            }
        });
        this.print_format_names = records.map(r => r.name);
		// console.log("Line no 45 : ", this.print_format_names)
		if(this.print_format_names.length > 0)
			this.set_sidebar_items();
		//get default company wise print format for filter end

		let tasks = [		
			this.set_default_print_format,
		].map((fn) => fn.bind(this));

		return frappe.run_serially(tasks);
	}
	async set_default_print_format() {
		super.set_default_print_format();

		await frappe.xcall("hns_common.utils.utils.get_def_print_format",{"doctype":this.frm.doc.doctype}).then((r) => {			
			let mdf_print_format = this.frm.doc.hns_default_print_format ? this.frm.doc.hns_default_print_format : r
			if (mdf_print_format){
				this.print_format_selector.empty();
				this.print_format_selector.val(mdf_print_format);
				this.refresh_print_format();
			}
		});
		
	}

	//05-08-2025 : Nisha : Add Company Filter in Print Format
	set_sidebar_items() {
		const me = this;

		// Remove only the existing print_format field from the sidebar
		this.sidebar.find('.frappe-control[data-fieldname="print_format"]').remove();

		// Now add your custom print_format field
		this.print_format_item = this.add_sidebar_item({
			fieldtype: "Link",
			fieldname: "print_format",
			options: "Print Format",
			placeholder: __("Print Format"),
			label: __("Print Format"),
			get_query() {
				let filters = { doc_type: me.doc_type };
				if (me.print_format_names?.length) {
					filters["name"] = ["in", me.print_format_names];
				}
				console.log("Final Filters:", filters);
				return { filters };
			},
			change: () => {
				if (this.print_format_item.value == this.print_format_item.last_value) return;

				frappe.after_ajax(() => {
					if (this.toolbar_print_format_selector?.set_value) {
						this.toolbar_print_format_selector.set_value(this.print_format_item.value);
					}
					this.refresh_print_format?.();
				});

				this.refresh_print_format();
			},
		});
		this.print_format_selector = this.print_format_item.$input;

		// Move the new field before the language field in the sidebar
		let $language_field = this.sidebar.find('.frappe-control[data-fieldname="language"]');
		if ($language_field.length) {
			this.print_format_item.$wrapper.insertBefore($language_field);
		}
	}
	selected_print_copy() {
		// this.print_copy_selector.get_value().join(",")
		let print_copy = this?.print_copy_selector?.get_values() || "";	
		return print_copy ? print_copy.join(",") : "";
	}
	render_pdf() {
		let print_format = this.get_print_format();
		if (print_format.print_format_builder_beta) {
			let params = new URLSearchParams({
				doctype: this.frm.doc.doctype,
				name: this.frm.doc.name,
				print_format: print_format.name,
				letterhead: this.get_letterhead(),
				print_copy: this.selected_print_copy()
			});
			let w = window.open(`/api/method/frappe.utils.weasyprint.download_pdf?${params}`);
			if (!w) {
				frappe.msgprint(__("Please enable pop-ups"));
				return;
			}
		} else {
			this.is_wkhtmltopdf_valid();
			this.render_page("/api/method/frappe.utils.print_format.download_pdf?");
		}
	}
	render_page(method, printit = false) {
		let w = window.open(
			frappe.urllib.get_full_url(
				method +
					"doctype=" +
					encodeURIComponent(this.frm.doc.doctype) +
					"&name=" +
					encodeURIComponent(this.frm.doc.name) +
					(printit ? "&trigger_print=1" : "") +
					"&format=" +
					encodeURIComponent(this.selected_format()) +
					"&no_letterhead=" +
					(this.with_letterhead() ? "0" : "1") +
					"&letterhead=" +
					encodeURIComponent(this.get_letterhead()) +
					"&settings=" +
					encodeURIComponent(JSON.stringify(this.additional_settings)) +
					(this.lang_code ? "&_lang=" + this.lang_code : "")+
					"&print_copy=" +
					encodeURIComponent(this.selected_print_copy())
			)
		);
		if (!w) {
			frappe.msgprint(__("Please enable pop-ups"));
			return;
		}
	}
};