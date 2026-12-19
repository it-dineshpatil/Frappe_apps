import frappe
from erpnext.accounts.doctype.payment_request.payment_request import (
	PaymentRequest as _PaymentRequest,
)
from erpnext.accounts.doctype.payment_request.payment_request import _get_payment_gateway_controller
from frappe.utils import flt, nowdate

class PaymentRequest(_PaymentRequest):
    def get_payment_url(self):
        if self.reference_doctype != "Fees":
            data = frappe.db.get_value(
                self.reference_doctype, self.reference_name, ["company", "customer_name"], as_dict=1
            )
        else:
            data = frappe.db.get_value(
                self.reference_doctype, self.reference_name, ["student_name"], as_dict=1
            )
            data.update({"company": frappe.defaults.get_defaults().company})

        controller = _get_payment_gateway_controller(self.payment_gateway)
        controller.validate_transaction_currency(self.currency)

        if hasattr(controller, "validate_minimum_transaction_amount"):
            controller.validate_minimum_transaction_amount(self.currency, self.grand_total)

        return controller.get_payment_url(
            **{
                "amount": flt(self.grand_total, self.precision("grand_total")),
                "title": data.company, ##.encode("utf-8"),
                "description": self.subject, ##.encode("utf-8"),
                "reference_doctype": "Payment Request",
                "reference_docname": self.name,
                "payer_email": self.email_to or frappe.session.user,
                "payer_name": data.customer_name, ##frappe.safe_encode(data.customer_name),
                "order_id": self.name,
                "currency": self.currency,
            }
        )