# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import copy
import json

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cstr, flt


class HnsToolItemTemplateClone(Document):
	pass

	@frappe.whitelist()
	def check_variant(self):
		old_doc = frappe.get_list("Item Variant Attribute",filters={'parent':self.old_template},fields=['attribute'],order_by='idx asc',ignore_permissions=True)
		# print("Line 14 : ",old_doc)
		new_doc = frappe.get_list("Item Variant Attribute",filters={'parent':self.new_template},fields=['attribute'],order_by='idx asc',ignore_permissions=True)
		# print("Line 16 : ",new_doc)
		check_two_ary = all(item in old_doc for item in new_doc)
		# print("Line 18 : ",check_two_ary)
		item = []
		if check_two_ary == True:
			doc = frappe.get_all("Item",filters={'variant_of':self.old_template})
			# print("Line No 22 : ",doc)
			for i in doc:
				item.append({"item_code":i.name})
			return item
		else:
			frappe.throw("Item Variant Mismatch")

	def before_submit(self):
		item = []
		for i in self.items:
			doc = frappe.get_doc("Item", self.old_template)

			template = frappe.get_doc("Item", self.new_template)
			variant = frappe.new_doc("Item")
			variant.variant_based_on = "Item Attribute"
			variant_attributes = []

			old_item_att = frappe.get_doc("Item", i.item_code)
			old_item_att.db_set("disabled",1)
			for j in template.attributes:
				# print("Line No 47 : ",j.attribute)
				for d in old_item_att.attributes:
					if j.attribute == d.attribute:
						variant_attributes.append({"attribute": d.attribute, "attribute_value": d.attribute_value})

			variant.set("attributes", variant_attributes)
			copy_attributes_to_variant(template, variant)
			make_variant_item_code(template.item_code, template.item_name, variant)

			if not frappe.db.exists("Item",{"item_code":variant.item_code}):
				item.append(variant.item_code)
				variant.save()
			else:
				continue

		
def make_variant_item_code(template_item_code, template_item_name, variant):
	"""Uses template's item code and abbreviations to make variant's item code"""
	if variant.item_code:
		return

	abbreviations = []
	for attr in variant.attributes:
		item_attribute = frappe.db.sql(
			"""select i.numeric_values, v.abbr
			from `tabItem Attribute` i left join `tabItem Attribute Value` v
				on (i.name=v.parent)
			where i.name=%(attribute)s and (v.attribute_value=%(attribute_value)s or i.numeric_values = 1)""",
			{"attribute": attr.attribute, "attribute_value": attr.attribute_value},
			as_dict=True,
		)

		if not item_attribute:
			continue
			# frappe.throw(_('Invalid attribute {0} {1}').format(frappe.bold(attr.attribute),
			# 	frappe.bold(attr.attribute_value)), title=_('Invalid Attribute'),
			# 	exc=InvalidItemAttributeValueError)

		abbr_or_value = (
			cstr(attr.attribute_value) if item_attribute[0].numeric_values else item_attribute[0].abbr
		)
		abbreviations.append(abbr_or_value)
	# print("line no 87 : ",abbreviations)
	if abbreviations:
		variant.item_code = "{0}-{1}".format(template_item_code, "-".join(abbreviations))
		variant.item_name = "{0}-{1}".format(template_item_name, "-".join(abbreviations))
		# print("line no 91 : ",variant.item_code)
				
def copy_attributes_to_variant(item, variant):
	# copy non no-copy fields

	exclude_fields = [
		"naming_series",
		"item_code",
		"item_name",
		"published_in_website",
		"opening_stock",
		"variant_of",
		"valuation_rate",
	]

	if item.variant_based_on == "Manufacturer":
		# don't copy manufacturer values if based on part no
		exclude_fields += ["manufacturer", "manufacturer_part_no"]

	allow_fields = [d.field_name for d in frappe.get_all("Variant Field", fields=["field_name"])]
	if "variant_based_on" not in allow_fields:
		allow_fields.append("variant_based_on")
	for field in item.meta.fields:
		# "Table" is part of `no_value_field` but we shouldn't ignore tables
		if (field.reqd or field.fieldname in allow_fields) and field.fieldname not in exclude_fields:
			if variant.get(field.fieldname) != item.get(field.fieldname):
				if field.fieldtype == "Table":
					variant.set(field.fieldname, [])
					for d in item.get(field.fieldname):
						row = copy.deepcopy(d)
						if row.get("name"):
							row.name = None
						variant.append(field.fieldname, row)
				else:
					variant.set(field.fieldname, item.get(field.fieldname))

	variant.variant_of = item.name

	if "description" not in allow_fields:
		if not variant.description:
			variant.description = ""
	else:
		if item.variant_based_on == "Item Attribute":
			if variant.attributes:
				attributes_description = item.description + " "
				for d in variant.attributes:
					attributes_description += "<div>" + d.attribute + ": " + cstr(d.attribute_value) + "</div>"

				if attributes_description not in variant.description:
					variant.description = attributes_description
