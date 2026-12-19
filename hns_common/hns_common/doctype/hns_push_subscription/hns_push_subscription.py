# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import json
import frappe
from frappe.model.document import Document


class HnsPushSubscription(Document):
	pass

@frappe.whitelist()
def save_subscription(subscription):
    user = frappe.session.user
    sub_data = json.loads(subscription)
    endpoint = sub_data.get("endpoint")

    if not endpoint:
        return

    existing = frappe.db.get_value(
        "Hns Push Subscription",
        {"user": user},
        "name"
    )

    if existing:
        doc = frappe.get_doc("Hns Push Subscription", existing)
        doc.subscription = subscription      
        doc.save()
        return "updated"

    doc = frappe.get_doc({
        "doctype": "Hns Push Subscription",
        "user": user,
        "subscription": subscription
    })
    doc.insert()
    return "inserted"


@frappe.whitelist(allow_guest=True)
def get_vapid_public_key():
    return frappe.local.conf.get("hns_push_subscription_key")