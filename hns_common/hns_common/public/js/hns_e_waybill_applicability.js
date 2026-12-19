class EwaybillApplicability {
    constructor(doc) {
        // console.log("line 3",doc)
        this.st_doc = doc;
    }

    is_e_waybill_applicable(show_message = false) {
        // console.log("line 7")
        if (!gst_settings.enable_e_waybill) return false;
        // console.log("line 9")
        let is_ewb_applicable = true;
        let message_list = [];

        if (!this.st_doc.company_gstin) {
            is_ewb_applicable = false;
            message_list.push(
                "Company GSTIN is not set. Ensure its set in Company Address."
            );
        }

        if (this.st_doc.is_opening === "Yes") {
            is_ewb_applicable = false;
            message_list.push(
                "e-Waybill cannot be generated for transaction with 'Is Opening Entry' set to Yes."
            );
        }

        // at least one item is not a service
        is_ewb_applicable = this.has_goods_item(is_ewb_applicable, message_list);

        this.st_doc._ewb_message = "";
        if (show_message) {
            this.st_doc._ewb_message = message_list
                .map(message => `<li>${message}</li>`)
                .join("");
        }

        return is_ewb_applicable;
    }

    has_goods_item(is_ewb_applicable, message_list) {
        let has_goods_item = false;
        for (const item of this.st_doc.items) {
            if (
                item.gst_hsn_code &&
                !item.gst_hsn_code.startsWith("99") &&
                item.qty !== 0
            ) {
                has_goods_item = true;
                break;
            }
        }

        if (!has_goods_item) {
            is_ewb_applicable = false;
            message_list.push("All items are service items (HSN code starts with 99).");
        }

        return is_ewb_applicable;
    }

    is_e_waybill_generatable(show_message = false) {
        let is_ewb_applicable = this.is_e_waybill_applicable(show_message);
        let message_list = [];

        let is_invalid_invoice_number = india_compliance.validate_invoice_number(
            this.st_doc.name
        );

        if (is_invalid_invoice_number.length > 0) {
            is_ewb_applicable = false;
            message_list.push(...is_invalid_invoice_number);
        }

        if (!is_ewb_applicable) {
            this.st_doc._ewb_message += message_list
                .map(message => `<li>${message}</li>`)
                .join("");
        }

        return is_ewb_applicable;
    }

    auto_generate_e_waybill() {
        return false;
    }

    is_e_waybill_api_enabled() {
        // console.log("line 87")
        return gst_settings.enable_api && gst_settings.enable_e_waybill;
    }
}

class StockEntryEwaybill extends EwaybillApplicability {
    is_e_waybill_applicable(show_message = false) {
        // console.log("line 93",this.st_doc.purpose)
        if (
            !gst_settings.enable_e_waybill ||
            !gst_settings.enable_e_waybill_for_sc ||
            !["Material Transfer", "Material Issue", "Send to Subcontractor"].includes(
                this.st_doc.purpose
            )
        )
            return false;

        let is_ewb_applicable = true;
        let message_list = [];
        const is_return = this.st_doc.is_return;

        if (is_return && !this.st_doc.bill_to_gstin) {
            is_ewb_applicable = false;
            message_list.push(
                "Bill To GSTIN is not set. Ensure its set in Bill To Address."
            );
        }

        if (!is_return && !this.st_doc.bill_from_gstin) {
            is_ewb_applicable = false;
            message_list.push(
                "Bill From GSTIN is not set. Ensure its set in Bill From Address."
            );
        }

        const same_gstin = this.st_doc.bill_from_gstin === this.st_doc.bill_to_gstin;
        const applicable_for_same_gstin = !(
            is_return || this.st_doc.purpose === "Send to Subcontractor"
        );

        if (same_gstin && !applicable_for_same_gstin) {
            is_ewb_applicable = false;
            message_list.push("Bill From GSTIN and Bill To GSTIN are same.");
        }

        if (this.st_doc.is_opening === "Yes") {
            is_ewb_applicable = false;
            message_list.push(
                "e-Waybill cannot be generated for transaction with 'Is Opening Entry' set to Yes."
            );
        }

        // at least one item is not a service
        is_ewb_applicable = this.has_goods_item(is_ewb_applicable, message_list);

        this.st_doc._ewb_message = "";

        if (show_message) {
            this.st_doc._ewb_message = message_list
                .map(message => `<li>${message}</li>`)
                .join("");
        }

        return is_ewb_applicable;
    }

    is_e_waybill_generatable(show_message = false) {
        let is_ewb_generatable = this.is_e_waybill_applicable(show_message);

        let message_list = [];

        if (!this.st_doc.bill_to_address) {
            is_ewb_generatable = false;
            message_list.push("Bill To address is mandatory to generate e-Waybill.");
        }

        if (show_message) {
            this.st_doc._ewb_message += message_list
                .map(message => `<li>${message}</li>`)
                .join("");
        }

        return is_ewb_generatable;
    }

    is_e_waybill_api_enabled() {
        return (
            ["Material Transfer", "Material Issue", "Send to Subcontractor"].includes(
                this.st_doc.purpose
            ) &&
            super.is_e_waybill_api_enabled() &&
            gst_settings.enable_e_waybill_for_sc
        );
    }
}