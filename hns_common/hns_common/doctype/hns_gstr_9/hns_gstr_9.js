// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns GSTR 9", {
    company(frm) {
        if (!frm.doc.company) return;

        frappe.db.get_value("Company", frm.doc.company, "gstin").then(r => {
            if (r && r.message) {
                frm.set_value("company_gstin", r.message.gstin);
            }
        });
    },

    refresh(frm) {
        // if (frm.doc.company && frm.doc.company_gstin && frm.doc.fiscal_year) {
            HNS_GSTR9_UI.render_tabs(frm);

            
            frm.add_custom_button(__("Data Export"), function () { 
                frappe.require("https://cdn.sheetjs.com/xlsx-latest/package/dist/xlsx.full.min.js", function() {
                    export_gstr9_excel(frm);
                });
            }, __("Export"));


            frm.add_custom_button(__("Government Excel"), () => {
                frappe.call({
                    method: "hns_common.hns_common.doctype.hns_gstr_9.hns_gstr_9.generate_government_excel",
                    args: {
                        company: this.frm.doc.company,
                        company_gstin: this.frm.doc.company_gstin,
                        fiscal_year: this.frm.doc.fiscal_year
                    },
                    callback: function (r) {
                        if (r.message) {
                            console.log("B2C Taxable Value:", r.message.b2c_taxable_value);
                            window.open(r.message.file_url);
                            frappe.msgprint("Government GSTR-9 Excel generated successfully");
                            let url = r.message.file_url;
                            window.open(url, "_blank");
                        }
                    }
                });
            }, __("Export"));
        // }

        frm.disable_save();
        
        frm.add_custom_button(__("Generate"), function() {
            if (frm.doc.company && frm.doc.company_gstin && frm.doc.fiscal_year) {
                HNS_GSTR9_UI.render_tabs(frm);
            }
            else{
                frappe.msgprint({
                    title: __("Missing Information"),
                    message: __("<b>Company, GSTIN and Fiscal Year are Mandatory.</b>"),
                    indicator: "red"
                });
            }
            // frm.save();
        });
    }
});

// function export_gstr9_excel(frm) {
//     let me = HNS_GSTR9_UI;
//     if (!me.tabMap) me.setup_tabMap();  
//     let wb = XLSX.utils.book_new();
//     // let tabs = [
//     //     {name: "4 Outward", data: me.get_data_4(), columns: me.get_columns()},
//     //     {name: "5 Outward", data: me.get_data_5(), columns: me.get_columns()},
//     //     {name: "6 ITC Availed", data: me.get_data_6(), columns: me.get_columns_6()},
//     //     {name: "7 ITC Rev", data: me.get_data_7(), columns: me.get_columns_6()},
//     //     {name: "8 Other ITC", data: me.get_data_8(), columns: me.get_columns_6()},
//     //     {name: "9 Tax Paid", data: me.get_data_9(), columns: me.get_columns_9()},
//     //     {name: "10 PY trans in current FY", data: me.get_data_10(), columns: me.get_columns()},
//     //     {name: "14 Differential tax", data: me.get_data_14(), columns: me.get_columns_14()},
//     //     {name: "15 Demand & Refunds", data: me.get_data_15(), columns: me.get_columns_15()},
//     //     {name: "16 Comp DS & Goods Sent On Appr", data: me.get_data_16(), columns: me.get_columns()},
//     //     {name: "17 HSN Outward", data: me.get_data_17(), columns: me.get_columns_17()},
//     //     {name: "18 HSN Inward", data: me.get_data_18(), columns: me.get_columns_17()},
//     // ];
//     Object.values(me.tabMap).forEach(tab => {
//         let ws_data = [];
//         ws_data.push(tab.columns.map(col => col.name)); 
//         tab.data.forEach(row => {
//             ws_data.push(tab.columns.map(col => row[col.id]));
//         });
//         let ws = XLSX.utils.aoa_to_sheet(ws_data);
//         XLSX.utils.book_append_sheet(wb, ws, tab.name);
//     });
//     XLSX.writeFile(wb, `GSTR9_${frm.doc.company || "Company"}.xlsx`);
// }

function export_gstr9_excel(frm) {
    const me = HNS_GSTR9_UI;
    me.setup_tabMap();

    const wb = XLSX.utils.book_new();
    const text_cols = ["index", "hsn", "description", "details", "uqc", "action"];

    Object.values(me.tabMap).forEach(tab => {
        const columns = tab.columns.call(me);
        const data = tab.data.call(me);

        const ws_data = [columns.map(col => col.name)];

        data.forEach(row => {
            ws_data.push(columns.map(col => {
                const value = row[col.id] ?? "";
                // toFixed() returns strings; store amounts as real numbers in Excel
                if (!text_cols.includes(col.id) && typeof value === "string"
                        && value.trim() !== "" && !isNaN(value)) {
                    return Number(value);
                }
                return value;
            }));
        });

        const ws = XLSX.utils.aoa_to_sheet(ws_data);
        ws["!cols"] = columns.map(col => ({ wpx: col.width || 120 }));
        XLSX.utils.book_append_sheet(wb, ws, tab.label);
    });

    XLSX.writeFile(wb, `GSTR9_${frm.doc.company || "Company"}.xlsx`);
}

let HNS_GSTR9_UI = {
    tabMap: {}, 
    setup_tabMap() {
        const me = this;
        me.tabMap = {
            "4_outward":   { label: "4 Outward", columns: me.get_columns, data: me.get_data_4 },
            "5_outward":   { label: "5 Outward", columns: me.get_columns, data: me.get_data_5 },
            "6_outward":   { label: "6 Outward", columns: me.get_columns_6, data: me.get_data_6 },
            "7_outward":   { label: "7 Outward", columns: me.get_columns_6, data: me.get_data_7 },
            "8_outward":   { label: "8 Outward", columns: me.get_columns_6, data: me.get_data_8 },
            "9_outward":   { label: "9 Outward", columns: me.get_columns_9, data: me.get_data_9 },
            "10_outward":  { label: "10 Outward", columns: me.get_columns, data: me.get_data_10 },
            "14_outward":  { label: "14 Outward", columns: me.get_columns_14, data: me.get_data_14 },
            "15_outward":  { label: "15 Outward", columns: me.get_columns_15, data: me.get_data_15 },
            "16_outward":  { label: "16 Outward", columns: me.get_columns, data: me.get_data_16 },
            "17_outward":  { label: "17 Outward", columns: me.get_columns_17, data: me.get_data_17 },
            "18_outward":  { label: "18 Outward", columns: me.get_columns_17, data: me.get_data_18 },
        };
    },
    render_tabs(frm) {
        let me = this;
        me.frm = frm;
        me.setup_tabMap(); 
        let tabs_wrapper = me.frm.fields_dict["tabs_html"].$wrapper;
        tabs_wrapper.empty();
        me.tabs_container = $(`
            <div class="hns-tabs-scroll" style="overflow-x: auto; white-space: nowrap;">
                <ul class="nav nav-tabs flex-nowrap" role="tablist" style="display: inline-flex;">
                    <li class="nav-item">
                        <a class="nav-link active" href="#" data-tab="4_outward" >4 Outward</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="#" data-tab="5_outward">5 Outward</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="#" data-tab="6_outward">6 ITC Availed</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="#" data-tab="7_outward">7 ITC Rev</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="#" data-tab="8_outward">8 Other ITC</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="#" data-tab="9_outward">9 Tax Paid</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="#" data-tab="10_outward">10 Py Trans In FY</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="#" data-tab="14_outward">14 Differential Tax</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="#" data-tab="15_outward">15 Demand & Refunds</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="#" data-tab="16_outward">16 Comp DS & Goods Sent On Appr</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="#" data-tab="17_outward">17 HSN Outward</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="#" data-tab="18_outward">18 HSN Inward</a>
                    </li>
                </ul>
            </div>
        `);
        $(`<style>
            .hns-tabs-scroll .nav-link.active {
                background-color: #c7c7c7;
                color: black !important;
                border-radius: 4px;
            }
        </style>`).appendTo("head");


        tabs_wrapper.append(me.tabs_container);
        me.tabs_container.on('click', 'a[data-tab]', function(e) {
            e.preventDefault();

            const $this = $(this);
            const tab = $this.data('tab');

            // Remove / add active class
            me.tabs_container.find('a[data-tab]').removeClass('active');
            $this.addClass('active');

            // Get tab info from map
            const tabInfo = me.tabMap[tab];
            if (tabInfo) {
                me.make_table(tabInfo.label, "tabs_data", tabInfo.columns(), tabInfo.data());
            } 
            // if (tab === '4_outward') {
            //     me.make_table("4 Outward", "tabs_data", me.get_columns(), me.get_data_4());
            // } else if (tab === '5_outward') {
            //     me.make_table("5 Outward", "tabs_data", me.get_columns(), me.get_data_5());
            // }else if (tab === '6_outward') {
            //     me.make_table("6 Outward", "tabs_data", me.get_columns_6(), me.get_data_6());
            // }else if (tab === '7_outward') {
            //     me.make_table("7 Outward", "tabs_data", me.get_columns_6(), me.get_data_7());
            // }else if (tab === '8_outward') {
            //     me.make_table("8 Outward", "tabs_data", me.get_columns_6(), me.get_data_8());
            // }else if (tab === '9_outward') {
            //     me.make_table("9 Outward", "tabs_data", me.get_columns_9(), me.get_data_9());
            // }else if (tab === '10_outward') {
            //     me.make_table("10 Outward", "tabs_data", me.get_columns(), me.get_data_10());
            // }else if (tab === '14_outward') {
            //     me.make_table("14 Outward", "tabs_data", me.get_columns_14(), me.get_data_14());
            // }else if (tab === '15_outward') {
            //     me.make_table("15 Outward", "tabs_data", me.get_columns_15(), me.get_data_15());
            // }else if (tab === '16_outward') {
            //     me.make_table("16 Outward", "tabs_data", me.get_columns(), me.get_data_16());
            // }else if (tab === '17_outward') {
            //     me.make_table("17 Outward", "tabs_data", me.get_columns_17(), me.get_data_17());
            // }else if (tab === '18_outward') {
            //     me.make_table("18 Outward", "tabs_data", me.get_columns_17(), me.get_data_18());
            // }
        });
        me.make_table("4 Outward", "tabs_data", me.get_columns(), me.get_data_4());
    },
    make_table(label, fieldname, columns, data) {
        const me = this;
        const wrapper = me.frm.get_field(fieldname).$wrapper;
        wrapper.empty();
        setTimeout(() => {
            me.get_datatable(columns, data, wrapper);
        }, 50);
    },
    get_datatable(columns, data, wrapper) {
        const datatable_options = {
            columns: columns,
            data: data,
            layout: "auto",
            dynamicRowHeight: true,
            checkboxColumn: false,
            inlineFilters: false,
            
        };
        new frappe.DataTable(wrapper[0], datatable_options);
    },
    get_columns() {
        return [
            { name: "Index", id: "index", width: 50, align: "center"  },
            { name: "Nature of Supplies", id: "description", width: 350  },
            { name: "Taxable Value (₹)", id: "taxable", width: 130, align: "right"  },
            { name: "Central Tax", id: "central", width: 120, align: "right"  },
            { name: "State Tax / UT Tax", id: "state", width: 150, align: "right"  },
            { name: "Integrated Tax", id: "integrated", width: 150, align: "right"  },
            { name: "Cess", id: "cess", width: 100, align: "right"}
        ];
    },
    get_columns_6() {
        return [
            { name: "Index", id: "index", width: 50, align: "center",editable: false  },
            { name: "Description", id: "description", width: 350,editable: false  },
            { name: "Central Tax", id: "central", width: 120, align: "right",editable: false  },
            { name: "State Tax / UT Tax", id: "state", width: 150, align: "right",editable: false  },
            { name: "Integrated Tax", id: "integrated", width: 150, align: "right",editable: false  },
            { name: "Cess", id: "cess", width: 100, align: "right",editable: false  }
        ];
    },
    get_columns_9() {
        return [
            { name: "Index", id: "index", width: 50, align: "center",editable: false },
            { name: "Description", id: "description", width: 200,editable: false  },
            { name: "Tax Payable (₹)", id: "tax", width: 140, align: "right",editable: false  },
            { name: "Paid through cash (₹)", id: "paid", width: 120, align: "right",editable: false  },
            { name: "Central Tax", id: "central", width: 120, align: "right",editable: false  },
            { name: "State Tax / UT Tax", id: "state", width: 150, align: "right",editable: false  },
            { name: "Integrated Tax", id: "integrated", width: 150, align: "right",editable: false  },
            { name: "Cess", id: "cess", width: 100, align: "right",editable: false  },
            { name: "Total Tax Paid (₹)", id: "taxpaid", width: 120, align: "right",editable: false },
            { name: "Difference between Tax Payable and Paid (₹)", id: "taxandpaid", width: 120, align: "right",editable: false  },
        ];
    },
    get_columns_14() {
        return [
            { name: "Index", id: "index", width: 50, align: "center",editable: false},
            { name: "Description", id: "description", width: 350,editable: false},
            { name: "Payable (₹)", id: "pay", width: 120, align: "right",editable: false},
            { name: "Paid (₹)", id: "paid", width: 150, align: "right",editable: false},
            { name: "Difference(₹)", id: "diff", width: 150, align: "right",editable: false }
        ];
    },
    get_columns_15() {
        return [
            { name: "Index", id: "index", width: 50, align: "center",editable: false},
            { name: "Details", id: "details", width: 350,editable: false},
            { name: "Central Tax", id: "central", width: 120, align: "right",editable: false },
            { name: "State Tax / UT Tax", id: "state", width: 150, align: "right",editable: false },
            { name: "Integrated Tax", id: "integrated", width: 150, align: "right",editable: false},
            { name: "Cess", id: "cess", width: 100, align: "right",editable: false },
            { name: "Interest", id: "intrest", width: 120, align: "right",editable: false },
            { name: "Penalty", id: "penalty", width: 150, align: "right",editable: false },
            { name: "Late Fee /  Others", id: "latefee", width: 150, align: "right",editable: false },
            { name: "Sheet Validation Errors", id: "valid", width: 120, align: "right",editable: false },
            { name: "GST portal Validation Errors", id: "gstvalid", width: 150, align: "right",editable: false }
        ];
    },
    get_columns_17() {
        return [
            { name: "HSN Code", id: "hsn", width: 100, align: "right",editable: false },
            { name: "Description", id: "description", width: 300,editable: false },
            { name: "UQC", id: "uqc", width: 120, align: "right",editable: false },
            { name: "Total Quantity", id: "totalqty", width: 150, align: "right",editable: false },
            { name: "Total Taxable value (₹)", id: "taxval", width: 150, align: "right",editable: false },
            { name: "Is supply applicable for concessional rate of tax", id: "suprateoftax", width: 120, align: "right",editable: false },
            { name: "Rate of Tax (%)", id: "rateoftax", width: 120, align: "right",editable: false },
            { name: "Integrated Tax (₹)", id: "itax", width: 120, align: "right",editable: false },
            { name: "Central Tax (₹)", id: "ctax", width: 120, align: "right",editable: false },
            { name: "State/UT Tax (₹)", id: "state", width: 120, align: "right",editable: false },
            { name: "Cess", id: "cess", width: 120, align: "right",editable: false },
            { name: "Action", id: "action", width: 120, align: "right",editable: false },
            { name: "Sheet Validation errors", id: "sval", width: 120, align: "right",editable: false },
            { name: "GST portal Validation Errors", id: "gstval", width: 120, align: "right",editable: false },
        ];
    },
    // get_data_4() {
    //     let final_data = [
    //         { index: "A",  description: "Supplies made to un-registered persons (B2C)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
    //         { index: "B",  description: "Supplies made to registered persons (B2B)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
    //         { index: "C",  description: "Zero rated supply (Export) on payment of tax (except supplies to SEZs)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
    //         { index: "D",  description: "Supply to SEZs on payment of tax", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
    //         { index: "E",  description: "Deemed Exports", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
    //         { index: "F",  description: "Advances on which tax has been paid but invoice has not been issued", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
    //         { index: "G",  description: "Inward supplies on which tax is to be paid on reverse charge", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
    //         { index: "G1", description: "Supplies on which e-commerce operator is liable u/s 9(5)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
    //         { index: "H",  description: "Sub-total (A to G1 above)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
    //         { index: "I",  description: "Credit Notes (-)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
    //         { index: "J",  description: "Debit Notes (+)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
    //         { index: "K",  description: "Amendments (+)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
    //         { index: "L",  description: "Amendments (-)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
    //         { index: "M",  description: "Sub-total (I to L above)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
    //         { index: "N",  description: "Total Turnover (A to M above)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 }
    //     ];

    //     frappe.call({
    //         method: "hns_common.hns_common.doctype.hns_gstr_9.hns_gstr_9.get_data_4",
            // async: false,
            freeze: true,
    //         callback: (r) => {
    //             let d = r?.message || {};

    //             // ---------- MAP PYTHON RESULT TO ROWS ----------
    //             if (d.B2C) Object.assign(final_data[0], d.B2C);      
    //             if (d.B2B) Object.assign(final_data[1], d.B2B); 
    //             if (d.OVERSEAS_SEZ) Object.assign(final_data[2],d.OVERSEAS_SEZ);   
    //             if (d.SEZ) Object.assign(final_data[3], d.SEZ);      
    //             if (d.DEEMED) Object.assign(final_data[4], d.DEEMED); 
    //             if (d.G) Object.assign(final_data[6], d.G);
    //             if (d.CREDIT) Object.assign(final_data[9], d.CREDIT); 
    //             if (d.DEBIT) Object.assign(final_data[10], d.DEBIT); 
                
    //             // ---------- CALCULATE H (Sub-total A to G1) ----------
    //             let subtotalIndexes = [0,1,2,3,4,5,6,7]; 
    //             let H = { taxable:0, central:0, state:0, integrated:0, cess:0 };

    //             subtotalIndexes.forEach(i => {
    //                 H.taxable+= final_data[i].taxable || 0;
    //                 H.central+= final_data[i].central || 0;
    //                 H.state+= final_data[i].state || 0;
    //                 H.integrated+= final_data[i].integrated || 0;
    //                 H.cess+= final_data[i].cess || 0;
    //             });
    //             H.taxable= Number(H.taxable.toFixed(2));
    //             H.central = Number(H.central.toFixed(2));
    //             H.state = Number(H.state.toFixed(2));
    //             H.integrated = Number(H.integrated.toFixed(2));
    //             H.cess = Number(H.cess.toFixed(2));
    //             Object.assign(final_data[8], H);  

    //             // ---------- CALCULATE M (Sub-total I to L) ----------
    //             let subtotalIndex = [9,10,11,12]; 
    //             let M = { taxable:0, central:0, state:0, integrated:0, cess:0 };

    //             subtotalIndex.forEach(i => {
    //                 M.taxable+= final_data[i].taxable || 0;
    //                 M.central+= final_data[i].central || 0;
    //                 M.state+= final_data[i].state || 0;
    //                 M.integrated+= final_data[i].integrated || 0;
    //                 M.cess+= final_data[i].cess || 0;
    //             });
    //             M.taxable = Number(M.taxable.toFixed(2));
    //             M.central = Number(M.central.toFixed(2));
    //             M.state = Number(M.state.toFixed(2));
    //             M.integrated = Number(M.integrated.toFixed(2));
    //             M.cess = Number(M.cess.toFixed(2));
    //             Object.assign(final_data[13], M);  
    //             // ---------- TOTAL N (H + M) ----------
    //             let N = {
    //             taxable:Number((final_data[8].taxable + final_data[13].taxable).toFixed(2)),
    //             central:Number((final_data[8].central + final_data[13].central).toFixed(2)),
    //             state: Number((final_data[8].state + final_data[13].state).toFixed(2)),
    //             integrated: Number((final_data[8].integrated + final_data[13].integrated).toFixed(2)),
    //             cess:Number((final_data[8].cess + final_data[13].cess).toFixed(2))
    //         };
    //         Object.assign(final_data[14], N);
    //         }
    //     });

    //     return final_data;
    // },
    get_data_4() {
        let final_data = [
            { index: "A", description: "Supplies made to un-registered persons (B2C)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
            { index: "B", description: "Supplies made to registered persons (B2B)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
            { index: "C", description: "Zero rated supply (Export) on payment of tax (except supplies to SEZs)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
            { index: "D", description: "Supply to SEZs on payment of tax", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
            { index: "E", description: "Deemed Exports", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
            { index: "F", description: "Advances on which tax has been paid but invoice has not been issued", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
            { index: "G", description: "Inward supplies on which tax is to be paid on reverse charge", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
            { index: "G1", description: "Supplies on which e-commerce operator is liable u/s 9(5)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
            { index: "H", description: "Sub-total (A to G1 above)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
            { index: "I", description: "Credit Notes (-)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
            { index: "J", description: "Debit Notes (+)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
            { index: "K", description: "Amendments (+)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
            { index: "L", description: "Amendments (-)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
            { index: "M", description: "Sub-total (I to L above)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 },
            { index: "N", description: "Total Turnover (A to M above)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0 }
        ];

        let dataMap = {};
        final_data.forEach(d => dataMap[d.index] = d);

        frappe.call({
            method: "hns_common.hns_common.doctype.hns_gstr_9.hns_gstr_9.get_data_4",
            async: false,
            freeze: true,
            callback: (r) => {
                let d = r?.message || {};

                // Map server result to rows
                ["B2C","B2B","DEEMED","SEZ","OVERSEAS_SEZ","CREDIT","DEBIT","G"].forEach(key => {
                    if (!d[key]) return;
                    let idxMap = {
                        "B2C": "A", "B2B": "B", "DEEMED":"E", "SEZ":"D", "OVERSEAS_SEZ":"C",
                        "CREDIT":"I", "DEBIT":"J", "G":"G"
                    };
                    let line = dataMap[idxMap[key]];
                    Object.assign(line, d[key]);
                });

                // Calculate H (A to G1)
                let subtotalIndexes = ["A","B","C","D","E","F","G","G1"];
                let H = {taxable:0, central:0, state:0, integrated:0, cess:0};
                subtotalIndexes.forEach(i=>{
                    let r = dataMap[i];
                    Object.keys(H).forEach(k=> H[k]+= r[k] || 0);
                });
                Object.assign(dataMap["H"], H);

                // Calculate M (I to L)
                let subtotalI_L = ["I","J","K","L"];
                let M = {taxable:0, central:0, state:0, integrated:0, cess:0};
                subtotalI_L.forEach(i=>{
                    let r = dataMap[i];
                    Object.keys(M).forEach(k=> M[k]+= r[k] || 0);
                });
                Object.assign(dataMap["M"], M);

                // Total N = H + M
                let N = {};
                Object.keys(H).forEach(k=> N[k] = H[k] + M[k]);
                Object.assign(dataMap["N"], N);
            }
        });

        return final_data;
    },

    get_data_5() {
        // Predefined data
        let data = [
            {index: "A", description: "Zero rated supply (Export) without payment of tax", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "B", description: "Supply to SEZs without payment of tax", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "C", description: "Supplies on which tax is to be paid by recipient on reverse charge basis", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "C1", description: "Supplies on which tax is to be paid by e-commerce operators as per section 9(5)[Supplier to report]", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "D", description: "Exempted", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "E", description: "Nil Rated", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "F", description: "Non-GST supply (includes 'no supply' )", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "G", description: "Sub-total (A to F above)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "H", description: "Credit Notes issued in respect of A–F (-)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "I", description: "Debit Notes issued in respect of A–F (+)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "J", description: "Supplies declared through Amendments (+)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "K", description: "Supplies reduced through Amendments (-)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "L", description: "Sub-Total (H to K above)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "M", description: "Turnover not taxable (G + L)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "N", description: "Total Turnover (including advances)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0}
        ];

        // Convert to lookup object for fast access
        let dataMap = {};
        data.forEach(d => dataMap[d.index] = d);

        frappe.call({
            method: "hns_common.hns_common.doctype.hns_gstr_9.hns_gstr_9.five_outward",
            async: false,
            freeze: true,
            callback: function (r) {
                if (!r || !r.message) return;
                let rows = Array.isArray(r.message) ? r.message : [r.message];

                // Update main data from server
                rows.forEach(row => {
                    let line = dataMap[row.index_code];
                    if (!line) return;
                    line.taxable    = flt(row.taxable_value.toFixed(2) || 0);
                    line.central    = flt(row.central_tax.toFixed(2) || 0);
                    line.state      = flt(row.state_tax.toFixed(2) || 0);
                    line.integrated = flt(row.integrated_tax.toFixed(2) || 0);
                    line.cess       = flt(row.cess_amount.toFixed(2) || 0);
                });

                // Function to calculate totals
                const sum = (...idxs) => {
                    let t = { taxable:0, central:0, state:0, integrated:0, cess:0 };
                    idxs.forEach(i => {
                        let r = dataMap[i];
                        if (!r) return;
                        t.taxable    += r.taxable;
                        t.central    += r.central;
                        t.state      += r.state;
                        t.integrated += r.integrated;
                        t.cess       += r.cess;
                    });
                    return t;
                };

                // Auto totals
                Object.assign(dataMap["G"], sum("A","B","C","C1","D","E","F"));
                Object.assign(dataMap["M"], sum("G","L"));
                Object.assign(dataMap["N"], sum("M"));
            }
        });

        return data;
    },

//     get_data_5() {
//         let data = [
//             {index: "A", description: "Zero rated supply (Export) without payment of tax", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
//             {index: "B", description: "Supply to SEZs without payment of tax", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
//             {index: "C", description: "Supplies on which tax is to be paid by recipient on reverse charge basis", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
//             {index: "C1", description: "Supplies on which tax is to be paid by e-commerce operators as per section 9(5)[Supplier to report]", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
//             {index: "D", description: "Exempted", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
//             {index: "E", description: "Nil Rated", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
//             {index: "F", description: "Non-GST supply (includes 'no supply' )", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
//             {index: "G", description: "Sub-total (A to F above)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
//             {index: "H", description: "Credit Notes issued in respect of A–F (-)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
//             {index: "I", description: "Debit Notes issued in respect of A–F (+)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
//             {index: "J", description: "Supplies declared through Amendments (+)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
//             {index: "K", description: "Supplies reduced through Amendments (-)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
//             {index: "L", description: "Sub-Total (H to K above)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
//             {index: "M", description: "Turnover not taxable (G + L)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
//             {index: "N", description: "Total Turnover (including advances)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0}
//         ];
//         frappe.call({
//         method: "hns_common.hns_common.doctype.hns_gstr_9.hns_gstr_9.five_outward",
        // async: false,
        freeze: true,
//         callback: function (r) {
//             if (!r || !r.message) return;
//             let rows = Array.isArray(r.message) ? r.message : [r.message];
//             rows.forEach(row => {
//                 let line = data.find(d => d.index === row.index_code);
//                 if (!line) return;
//                 line.taxable    = flt(row.taxable_value);
//                 line.central    = flt(row.central_tax);
//                 line.state      = flt(row.state_tax);
//                 line.integrated = flt(row.integrated_tax);
//                 line.cess       = flt(row.cess_amount);
//             });

//             // -------- Auto totals (G, M, N) ----------
//             const sum = (...idxs) =>
//                 idxs.reduce((t, i) => {
//                     let r = data.find(d => d.index === i);
//                     if (!r) return t;
//                     t.taxable    += r.taxable;
//                     t.central    += r.central;
//                     t.state      += r.state;
//                     t.integrated += r.integrated;
//                     t.cess       += r.cess;
//                     return t;
//                 }, { taxable:0, central:0, state:0, integrated:0, cess:0 });

//             Object.assign(data.find(d => d.index === "G"), sum("A","B","C","C1","D","E","F"));
//             Object.assign(data.find(d => d.index === "M"), sum("G","L"));
//             Object.assign(data.find(d => d.index === "N"), sum("M"));
//         }
//     });

//     return data;
// },
    get_data_6(){
        let data = [
            {index: "A", description: "Total amount of input tax credit availed through FORM GSTR-3B (Sum total of table 4A of FORM GSTR-3B)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "A1", description: "ITC of any preceding financial year availed in the financial year (which is included in 6A above) other than reclaim", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "A2", description: "Net ITC of the financial year (A-A1)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "B", description: "Inward supplies (other than imports and inward supplies liable to reverse charge but includes services received from SEZs)(Input)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "B1", description: "Inward supplies (other than imports and inward supplies liable to reverse charge but includes services received from SEZs)(Capital Goods)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "B2", description: "Inward supplies (other than imports and inward supplies liable to reverse charge but includes services received from SEZs)(Input Services)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "C", description: "Inward supplies received from unregistered persons liable to reverse charge  (other than B above) on which tax is paid & ITC availed(Input)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "C1", description: "Inward supplies received from unregistered persons liable to reverse charge  (other than B above) on which tax is paid & ITC availed(Capital Goods)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "C2", description: "Inward supplies received from unregistered persons liable to reverse charge  (other than B above) on which tax is paid & ITC availed(Input Services)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "D", description: "Inward supplies received from registered persons liable to reverse charge (other than B above) on which tax is paid and ITC availed(Input)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "D1", description: "Inward supplies received from registered persons liable to reverse charge (other than B above) on which tax is paid and ITC availed(Capital Goods)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "D2", description: "Inward supplies received from registered persons liable to reverse charge (other than B above) on which tax is paid and ITC availed(Input Services)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "E", description: "Import of goods (including supplies from SEZ)(Input)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "E1", description: "Import of goods (including supplies from SEZ)(Capital Goods)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "F", description: "Import of services (excluding inward supplies from SEZs)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "G", description: "Input Tax credit received from ISD", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "H", description: "Amount of ITC reclaimed under the provisions of the Act", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "I", description: "Sub-total (B to H above)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "J", description: "Difference (I – A2 above)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "K", description: "Transition Credit through TRAN-1 (including revisions if any)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "L", description: "Transition Credit through TRAN-2", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "M", description: "ITC availed through ITC-01, ITC-02, and ITC-02A (other than GSTR-3B and TRAN Forms)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "N", description: "Sub-total (K to M above)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0},
            {index: "O", description: "Total ITC availed (I + N) above", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0}
        ];
        console.log("line 416",data)
        frappe.call({
            method: "hns_common.hns_common.doctype.hns_gstr_9.hns_gstr_9.six_itc",
            async: false,
            freeze: true,
            callback: function (r) {
                if (!r.message) return; 
                ["B_group", "C_group","D_group","E_group","F_group"].forEach(group => {
                    r.message[group].forEach(row => {
                        let d = data.find(x => x.index === row.index);
                        if (d) {
                            ["taxable", "central", "state", "integrated", "cess"].forEach(k => {
                                d[k] = row[k] || 0;
                            });
                        }
                    });
                });
                const sum = (rows) => {
                let t = { taxable:0, central:0, state:0, integrated:0, cess:0 };
                rows.forEach(r => {
                    ["taxable","central","state","integrated","cess"].forEach(k => {
                        t[k] += r[k] || 0;
                    });
                });
                return t;
            };
            // ---- I = B to H
            let I = sum(data.filter(d =>
                ["B","B1","B2","C","C1","C2","D","D1","D2","E","E1","F","G","H"].includes(d.index)
            ));
            Object.assign(data.find(d => d.index === "I"), I);

            // ---- A2 = A - A1
            let A  = data.find(d => d.index === "A");
            let A1 = data.find(d => d.index === "A1");
            let A2 = data.find(d => d.index === "A2");

            ["taxable","central","state","integrated","cess"].forEach(k => {
                A2[k] = (A[k] || 0) - (A1[k] || 0);
            });

            // ---- J = I - A2
            let J = data.find(d => d.index === "J");
            ["taxable","central","state","integrated","cess"].forEach(k => {
                J[k] = (I[k] || 0) - (A2[k] || 0);
            });

            // ---- N = K to M
            let N = sum(data.filter(d => ["K","L","M"].includes(d.index)));
            Object.assign(data.find(d => d.index === "N"), N);

            // ---- O = I + N 
            let O = data.find(d => d.index === "O");
            ["taxable","central","state","integrated","cess"].forEach(k => {
                O[k] = (I[k] || 0) + (N[k] || 0)
            });
        }
    });
    return data;
},
    get_data_7(){
        return[
            {index:"A",description:"As per Rule 37",taxable:0, central: 0, state:0, integrated:0, cess:0},
            {index:"A1",description:"As per Rule 37A",taxable:0, central: 0, state:0, integrated:0, cess:0},
            {index:"A2",description:"As per Rule 38",taxable:0, central: 0, state:0, integrated:0, cess:0},
            {index:"B",description:"As per Rule 39",taxable:0, central: 0, state:0, integrated:0, cess:0},
            {index:"C",description:"As per Rule 42",taxable:0, central: 0, state:0, integrated:0, cess:0},
            {index:"D",description:"As per Rule 43",taxable:0, central: 0, state:0, integrated:0, cess:0},
            {index:"E",description:"As per section 17(5)",taxable:0, central: 0, state:0, integrated:0, cess:0},
            {index:"F",description:"Reversal of TRAN-I credit",taxable:0, central: 0, state:0, integrated:0, cess:0},
            {index:"G",description:"Reversal of TRAN-II credit",taxable:0, central: 0, state:0, integrated:0, cess:0},
            {index:"H1",description:"Other reversals(specify)",taxable:0, central: 0, state:0, integrated:0, cess:0},
            {index:"I",description:"Total ITC Reversed (Sum of A to H above)",taxable:0, central: 0, state:0, integrated:0, cess:0},
            {index:"J",description:"Net ITC Available for Utilization (6O - 7I)",taxable:0, central: 0, state:0, integrated:0, cess:0},
        ]
    },
    get_data_8(){
        return[
            {index:"A",description:"ITC as per GSTR-2B [Table 3(I) thereof]",taxable:0, central:0, state:0, integrated:0, cess:0},
            {index:"B",description:"ITC as per sum total of 6(B) above",taxable:0, central:0, state:0, integrated:0, cess:0},
            {index:"C",description:"ITC on inward supplies (other than imports and inward supplies liable to reverse charge but includes services received from SEZs) received during the financial year but availed in the next financial year upto specified period",taxable:0, central:0, state:0, integrated:0, cess:0},
            {index:"D",description:"Difference [A-(B+C)]",taxable:0, central:0, state:0, integrated:0, cess:0},
            {index:"E",description:"ITC available but not availed",taxable:0, central:0, state:0, integrated:0, cess:0},
            {index:"F",description:"ITC available but ineligible",taxable:0, central:0, state:0, integrated:0, cess:0},
            {index:"G",description:"IGST paid  on import of goods (including supplies from SEZ)",taxable:0, central:0, state:0, integrated:0, cess:0},
            {index:"H",description:"IGST credit availed on import of goods (as per 6(E) above) in financial year",taxable:0, central:0, state:0, integrated:0, cess:0},
            {index:"H1",description:"IGST Credit availed on Import of goods in next financial year",taxable:0, central:0, state:0, integrated:0, cess:0},
            {index:"I",description:"Difference (G-H-H1)",taxable:0, central:0, state:0, integrated:0, cess:0},
            {index:"J",description:"ITC available but not availed on import of goods (Equal to I)",taxable:0, central:0, state:0, integrated:0, cess:0},
            {index:"K",description:"Total ITC to be lapsed in current financial year (E + F + J)",taxable:0, central:0, state:0, integrated:0, cess:0}
        ]
    },
    get_data_9() {
    let data = [
        {index:"A",description:"Integrated Tax",tax:0,paid:0,central:0,state:0,integrated:0,cess:0,taxpaid:0,taxandpaid:0},
        {index:"B",description:"Central Tax",tax:0,paid:0,central:0,state:0,integrated:0,cess:0,taxpaid:0,taxandpaid:0},
        {index:"C",description:"State/UT Tax",tax:0,paid:0,central:0,state:0,integrated:0,cess:0,taxpaid:0,taxandpaid:0},
        {index:"D",description:"Cess",tax:0,paid:0,central:0,state:0,integrated:0,cess:0,taxpaid:0,taxandpaid:0},
        {index:"E",description:"Interest",tax:0,paid:0,central:0,state:0,integrated:0,cess:0,taxpaid:0,taxandpaid:0},
        {index:"F",description:"Late fee",tax:0,paid:0,central:0,state:0,integrated:0,cess:0,taxpaid:0,taxandpaid:0},
        {index:"G",description:"Penalty",tax:0,paid:0,central:0,state:0,integrated:0,cess:0,taxpaid:0,taxandpaid:0},
        {index:"H",description:"Other",tax:0,paid:0,central:0,state:0,integrated:0,cess:0,taxpaid:0,taxandpaid:0}
    ];

    frappe.call({
        method: "hns_common.hns_common.doctype.hns_gstr_9.hns_gstr_9.nine_outward",
        async: false,
        freeze: true,
        callback: function(r) {
            console.log("line 522", r) 
            if (r && r.message) {
                console.log("line 524", r.message)
                let rows = Array.isArray(r.message) ? r.message : [r.message];
                rows.forEach(row => {
                    let d = data.find(x => x.index === row.index);
                    if(d){
                        d.tax        = row.tax.toFixed(2) || 0;
                        d.paid       = row.paid.toFixed(2) || 0;
                        d.central    = row.central.toFixed(2) || 0;
                        d.state      = row.state.toFixed(2) || 0;
                        d.integrated = row.integrated.toFixed(2) || 0;
                        d.cess       = row.cess.toFixed(2) || 0;
                        d.taxpaid    = row.taxpaid.toFixed(2) || 0;
                        d.taxandpaid = row.taxandpaid.toFixed(2) || 0;
                    }
                });
            }
        }
    });
    console.log("line 542", data);
    return data;
},

    get_data_10(){
        return[
            {index: "10", description: "Supplies / tax declared through Invoices/Debit Note/Amendments (+)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0, errors: "" },
            {index: "11", description: "Supplies / tax declared through Amendments/Credit Note (-)", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0, errors: "" },
            {index: "12", description: "Supplies / tax declared through Amendments/Credit Note (-)ITC of the financial year reversed in the next financial year", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0, errors: "" },
            {index: "13", description: "ITC of the financial year availed in the next financial year", taxable: 0, central: 0, state: 0, integrated: 0, cess: 0, errors: "" }
        ]
    },
    get_data_14(){
        return[
            {index:"A",description:"Integrated Tax",pay:0,paid:0,diff:0},
            {index:"B",description:"Central Tax",pay:0,paid:0,diff:0},
            {index:"C",description:"State/UT Tax",pay:0,paid:0,diff:0},
            {index:"D",description:"Cess",pay:0,paid:0,diff:0},
            {index:"E",description:"Interest",pay:0,paid:0,diff:0}
        ]
    },
    get_data_15(){
        return[
            {index:"A",details:"Total Refund claimed",central:0, state:0, integrated:0, cess:0,intrest:0,penalty:0,latefee:0,valid:0,gstvalid:0},
            {index:"B",details:"Total Refund sanctioned",central:0, state:0, integrated:0, cess:0,intrest:0,penalty:0,latefee:0,valid:0,gstvalid:0},
            {index:"C",details:"Total Refund Rejected",central:0, state:0, integrated:0, cess:0,intrest:0,penalty:0,latefee:0,valid:0,gstvalid:0},
            {index:"D",details:"Total Refund Pending",central:0, state:0, integrated:0, cess:0,intrest:0,penalty:0,latefee:0,valid:0,gstvalid:0},
            {index:"E",details:"Total demand of taxes",central:0, state:0, integrated:0, cess:0,intrest:0,penalty:0,latefee:0,valid:0,gstvalid:0},
            {index:"F",details:"Total taxes paid in respect of E above",central:0, state:0, integrated:0, cess:0,intrest:0,penalty:0,latefee:0,valid:0,gstvalid:0},
            {index:"G",details:"Total demands pending out of E above",central:0, state:0, integrated:0, cess:0,intrest:0,penalty:0,latefee:0,valid:0,gstvalid:0},
        ]
    },
    get_data_16(){
        return[
            {index:"A",description:"Supplies received from Composition taxpayers",taxable:0, central: 0, state:0, integrated:0, cess:0},
            {index:"B",description:"Deemed supply under section 143",taxable:0, central: 0, state:0, integrated:0, cess:0},
            {index:"C",description:"Goods sent on approval basis but not returned",taxable:0, central: 0, state:0, integrated:0, cess:0}
        ]
    },
    get_data_17() {
        let data = [];
        frappe.call({
            method: "hns_common.hns_common.doctype.hns_gstr_9.hns_gstr_9.get_data_17",
            async: false,
            freeze: true,
            callback: (r) => {
                let rows = r?.message || [];
                data = rows.map(row => ({
                    hsn: row.hsn || "",description: row.description || "",uqc: row.uqc || "",totalqty: row.totalqty.toFixed(2) || 0,
                    taxval: row.taxval.toFixed(2) || 0,suprateoftax: row.suprateoftax || 0,rateoftax: row.rateoftax || 0,
                    itax: row.itax.toFixed(2) || 0,ctax: row.ctax.toFixed(2) || 0,state: row.state.toFixed(2) || 0,cess: row.cess.toFixed(2) || 0,
                    action: row.action || "ADD",sval: "" || 0,gstval: "" || 0
                }));
            }
        });
        return data;
    },
    get_data_18() {
        let data = [];

        frappe.call({
            method: "hns_common.hns_common.doctype.hns_gstr_9.hns_gstr_9.get_data_18",
            async: false,
            freeze: true,
            callback: (r) => {
                let rows = r?.message || [];

                data = rows.map(row => ({hsn: row.hsn || "",description: row.description || "",uqc: row.uqc || "",
                    totalqty: row.totalqty.toFixed(2) || 0,taxval: row.taxval.toFixed(2) || 0,suprateoftax: row.suprateoftax || "No",
                    rateoftax: row.rateoftax || 0,itax: row.itax.toFixed(2) || 0,ctax: row.ctax.toFixed(2) || 0,state: row.state.toFixed(2) || 0,
                    cess: row.cess.toFixed(2) || 0,action: row.action || "ADD",sval:"" || 0,gstval: "" || 0
                }));
            }
        });

        return data;
    }
};
