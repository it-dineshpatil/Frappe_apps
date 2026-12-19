
frappe.provide("hns.ui.form.PrintView");

hns.ui.form.PrintView = class {
    constructor() {
		// this.make();
        this.default_print_format = "";
        this.default_letter_head = "";
        this.default_language = "";       
        this.set_default_letterhead_doc();
			
	}

    make(doctype,docname) {
        this.print_settings = frappe.model.get_doc(":Print Settings", "Print Settings");        
        let frm = { doctype: doctype, docname: docname };
        frappe.model.with_doc(doctype, docname, () => {            
            frm.doc = frappe.get_doc(doctype, docname);
            frappe.model.with_doctype(doctype, () => {
                frm.meta = frappe.get_meta(doctype);
            });
        });
        this.frm = frm;
        this.set_default_print_language();
        this.set_default_letterhead_doc();
        this.set_default_letterhead();        
    }

    
    direct_print(doctype,docname,print_format,language,letter_head) {
        this.doctype = doctype
        this.docname = docname
        this.print_format = print_format
        this.language = language
        this.letter_head = letter_head
        this.make(doctype,docname)

        let me = this;        
        if (cint(me.print_settings.enable_print_server)) {
			if (localStorage.getItem("network_printer")) {
				me.print_by_server();
			} else {
				me.network_printer_setting_dialog(() => me.print_by_server());
			}
        }
        else if (me.get_mapped_printer().length === 1) {            
            if (me.is_raw_printing()) {
                me.get_raw_commands(function (out) {
                    frappe.ui.form
                        .qz_connect()
                        .then(function () {
                            let printer_map = me.get_mapped_printer()[0];
                            let data = [out.raw_commands];
                            let config = qz.configs.create(printer_map.printer);
                            return qz.print(config, data);
                        })
                        .then(frappe.ui.form.qz_success)
                        .catch((err) => {
                            frappe.ui.form.qz_fail(err);
                        });
                });
            } else {
                frappe.show_alert(
                    {
                        message: __('PDF printing via "Raw Print" is not supported.'),
                        subtitle: __(
                            "Please remove the printer mapping in Printer Settings and try again."
                        ),
                        indicator: "info",
                    },
                    14
                );
                //Note: need to solve "Error: Cannot parse (FILE)<URL> as a PDF file" to enable qz pdf printing.
            }
        } else if (me.is_raw_printing()) {
            // printer not mapped in localstorage and the current print format is raw printing
            frappe.show_alert(
                {
                    message: __("Printer mapping not set."),
                    subtitle: __(
                        "Please set a printer mapping for this print format in the Printer Settings"
                    ),
                    indicator: "warning",
                },
                14
            );        
        } else {
            // render_page("/printview?", true);
            me.render_page(doctype,docname,print_format,language)
        }
    }


    render_page(doctype,name,formate,lang,printit = true){    
        this.additional_settings = {};
        let w = window.open(
            frappe.urllib.get_full_url(
                "/printview?" +
                    "doctype=" +
                    encodeURIComponent(doctype) +
                    "&name=" +
                    encodeURIComponent(name) +
                    (printit ? "&trigger_print=1" : "") +
                    "&format=" +
                    encodeURIComponent(formate) +
                    "&no_letterhead=" +
                    (this.with_letterhead() ? "0" : "1") +
                    "&letterhead=" +
                    encodeURIComponent(this.get_letterhead()) +
                    "&settings=" +
                    encodeURIComponent(JSON.stringify(this.additional_settings)) +
                    (lang ? "&_lang=" + lang : "")
            )
        );
        if (!w) {
            frappe.msgprint(__("Please enable pop-ups"));
            return;
        }
    }
    
    with_letterhead() {
        return cint(this.letter_head !== __("No Letterhead"));
    }
    
    get_letterhead() {
        return this.letter_head || __("No Letterhead");
    }
    
    get_mapped_printer() {
        // returns a list of "print format: printer" mapping filtered by the current print format
        let print_format_printer_map = this.get_print_format_printer_map();
        if (print_format_printer_map[this.doctype]) {
            return print_format_printer_map[this.doctype].filter(
                (printer_map) => printer_map.print_format == this.print_format
            );
        } else {
            return [];
        }
    }
    get_print_format_printer_map() {
        // returns the whole object "print_format_printer_map" stored in the localStorage.
        try {
            return JSON.parse(localStorage.print_format_printer_map);
        } catch (e) {
            return {};
        }
    }
    // set_default_print_format() {
	// 	if (
	// 		frappe.meta
	// 			.get_print_formats(this.doctype)
	// 			.includes(this.print_format_selector.val()) ||
	// 		!this.frm.meta.default_print_format
	// 	)
	// 		return;

	// 	this.print_format_selector.empty();
	// 	this.print_format_selector.val(this.frm.meta.default_print_format);
	// }
    set_default_print_language() {
		let print_format = this.get_print_format();
		this.default_language = this.frm.doc.language || print_format.default_print_language || frappe.boot.lang;					
	}

    set_default_letterhead() {
		if (this.frm.doc.letter_head) {
			this.default_letter_head = this.frm.doc.letter_head;
			return;
		}        
	}
    set_default_letterhead_doc() {
        return frappe.db.get_value("Letter Head", { disabled: 0, is_default: 1 }, "name").then(({ message }) =>  this.default_letter_head = message.name);            
	}

    is_raw_printing(format) {
        return this.get_print_format(format).raw_printing === 1;
    }
    
    get_print_format(format) {
        let print_format = {};
        if (!format) {
            format = this.print_format;
        }
    
        if (locals["Print Format"] && locals["Print Format"][format]) {
            print_format = locals["Print Format"][format];
        }
    
        return print_format;
    }
    
    get_raw_commands(callback) {
        // fetches rendered raw commands from the server for the current print format.
        frappe.call({
            method: "frappe.www.printview.get_rendered_raw_commands",
            args: {
                doc: this.frm.doc,
                print_format: this.print_format,
                _lang: this.lang_code,
            },
            callback: function (r) {
                if (!r.exc) {
                    callback(r.message);
                }
            },
        });
    }    

    print(doctype,docname)         
    {
        this.make(doctype,docname);
        this.print_dialog(doctype,docname);
    }

    print_dialog(doctype,docname) {                
        // this.make();
        let me = this; 

        let d = new frappe.ui.Dialog({
            title: 'Print',
            fields: [
                {
                    fieldtype: "Link",
                    fieldname: "print_format",
                    options: "Print Format",
                    label: __("Print Format"),
                    get_query: () => {
                        return { filters: { doc_type: doctype } };
                    },
                    default:this.default_print_format || ""
        
                },
                {
                    label: 'Letter Head',
                    fieldname: 'letter_head',
                    fieldtype: 'Link',
                    options:"Letter Head",
                    default:this.default_letter_head                    
                },
                {
                    label: 'Language',
                    fieldname: 'language',
                    fieldtype: 'Link',
                    options:"Language",
                    default:this.default_language,
                    hidden:1
                },
                {
                    label: 'DocType',
                    fieldname: 'doctype',
                    fieldtype: 'Data',
                    default:doctype,
                    hidden:1
                },
                {
                    label: 'DocName',
                    fieldname: 'docname',
                    fieldtype: 'Data',
                    default:docname,
                    hidden:1
                }
            ],
            size: 'small', // small, large, extra-large 
            primary_action_label: 'Print',
            primary_action(v) {
                console.log(v);
                this.letter_head = v.letter_head;
                this.print_format = v.print_format;
                this.lang_code = v.language;
                me.direct_print(v.doctype,v.docname,v.print_format,v.language,v.letter_head);
                d.hide();
            }
        });
        
        d.show(); 
    }  
};
// })