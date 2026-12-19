import json
import frappe
import datetime
from frappe import _, _dict
from frappe.utils import (
	cint,
	cstr,
	flt,
	is_a_property,
)
from frappe.model import (
	datetime_fields,
	float_like_fields,
	table_fields,
)
from frappe.model.base_document import BaseDocument

def get_valid_dict(
		self, sanitize=True, convert_dates_to_str=False, ignore_nulls=False, ignore_virtual=False
	) -> _dict:
		d = _dict()
		field_values = self.__dict__
		for fieldname in self.meta.get_valid_columns():
			value = field_values.get(fieldname)

			# if no need for sanitization and value is None, continue
			if not sanitize and value is None:
				d[fieldname] = None
				continue

			df = self.meta.get_field(fieldname)
			is_virtual_field = getattr(df, "is_virtual", False)

			if df:
				if is_virtual_field:
					if ignore_virtual or fieldname not in self.permitted_fieldnames:
						continue

					if (prop := getattr(type(self), fieldname, None)) and is_a_property(prop):
						value = getattr(self, fieldname)

					elif options := getattr(df, "options", None):
						from frappe.utils.safe_exec import get_safe_globals

						# value = frappe.safe_eval(
						# 	code=options,
						# 	eval_globals=get_safe_globals(),
						# 	eval_locals={"doc": self},
						# )

				if isinstance(value, list) and df.fieldtype not in table_fields:
					frappe.throw(_("Value for {0} cannot be a list").format(_(df.label, context=df.parent)))

				if df.fieldtype == "Check":
					value = 1 if cint(value) else 0

				elif df.fieldtype == "Int" and not isinstance(value, int):
					value = cint(value)

				elif df.fieldtype == "JSON" and isinstance(value, dict):
					value = json.dumps(value, separators=(",", ":"))

				elif df.fieldtype in float_like_fields and not isinstance(value, float):
					value = flt(value)

				elif (df.fieldtype in datetime_fields and value == "") or (
					getattr(df, "unique", False) and cstr(value).strip() == ""
				):
					value = None

			if convert_dates_to_str and isinstance(
				value, datetime.datetime | datetime.date | datetime.time | datetime.timedelta
			):
				value = str(value)

			if ignore_nulls and not is_virtual_field and value is None:
				continue

			d[fieldname] = value

		return d
BaseDocument.get_valid_dict = get_valid_dict

def extend_base_document(self,method):
	from frappe.model.base_document import BaseDocument
	BaseDocument.get_valid_dict = get_valid_dict