import frappe
from frappe.utils import flt
from erpnext.accounts.doctype.pricing_rule.utils import ( 
	apply_multiple_pricing_rules,
    filter_pricing_rule_based_on_condition,
	sorted_by_priority,
	# filter_pricing_rules,
	_get_tree_conditions,
	get_other_conditions,	
	filter_pricing_rules_for_qty_amount,
	validate_quantity_and_amount_for_suggestion,
	get_qty_amount_data_for_cumulative,
	get_qty_and_rate_for_mixed_conditions
)
import copy
from erpnext.accounts.doctype.pricing_rule import utils
from erpnext.setup.doctype.item_group.item_group import get_child_item_groups
from erpnext.accounts.doctype.pricing_rule import pricing_rule
from frappe.utils import cint, flt, fmt_money, get_link_to_form, getdate, today


apply_on_table = {"Item Code": "items", "Item Group": "item_groups", "Brand": "brands"}

def get_pricing_rules(args, doc=None):
	pricing_rules = []
	values = {}

	apply_on_table["Hns Item Group"] = "hns_item_group"
	apply_on_table["Hns Category"] = "hns_category"

	if not frappe.db.exists("Pricing Rule", {"disable": 0, args.transaction_type: 1}):
		return
	
	for apply_on in ["Item Code", "Item Group", "Brand","Hns Item Group","Hns Category"]:
		pricing_rules.extend(_get_pricing_rules(apply_on, args, values))
		if pricing_rules and pricing_rules[0].has_priority:
			continue

		if pricing_rules and not apply_multiple_pricing_rules(pricing_rules):
			break

	rules = []

	if doc and doc.items:
		for im in doc.items:
			hns_cust = frappe.db.get_value("Item",im.get("item_code"),["custom_hns_group","custom_hns_category"],as_dict=1)
			if hns_cust:
				im.set("hns_item_group",hns_cust.custom_hns_group or "")
				im.set("hns_category",hns_cust.custom_hns_category or "")	

	pricing_rules = filter_pricing_rule_based_on_condition(pricing_rules, doc)
	pricing_rules = hns_other_filter_condition(pricing_rules, args)

	if not pricing_rules:
		return []

	# print("Line 49",pricing_rules)
	if apply_multiple_pricing_rules(pricing_rules):		
		pricing_rules = sorted_by_priority(pricing_rules, args, doc)		
		for pricing_rule in pricing_rules:
			if isinstance(pricing_rule, list):
				rules.extend(pricing_rule)
			else:
				rules.append(pricing_rule)				
	else:
		# print("Line 58 ")
		pricing_rule = filter_pricing_rules(args, pricing_rules, doc)
		# print("Line 60 ",pricing_rules)
		if pricing_rule:
			rules.append(pricing_rule)
	# print("Line 63 ",rules)

	# rule_group = {}
	# new_rule = []
	# for pricing_rule in rules:
	# 	children = rule_group.get(pricing_rule.name, [])
	# 	if not children:
	# 		children = [pricing_rule.name]
	# 		rule_group.setdefault(pricing_rule.apply_on, []).extend(children)

	# print("Line 83 ",rule_group)
	# for k,v in rule_group.items():			
	# 	print("Line 85 ",k,v)
	# 	print("Line 86 ",v[len(v)-1])
	# 	new_rule.append(v[len(v)-1])
		

	# print("Line 85 ",new_rule)
	# change_rules = rules
	# rules = []
	# for pricing_rule in change_rules:
	# 	if pricing_rule.name in new_rule:
	# 		rules.append(pricing_rule)
	# print("Line 822222222 ",rules)
	# 	
	return rules


# Ashish
def hns_other_filter_condition(pricing_rules, args):
	filtered_pricing_rules = []
	if args.item_code:
		for pricing_rule in pricing_rules:
			if pricing_rule.apply_rule_on_other:
				try:
					item = frappe.get_cached_doc("Item", args.item_code)
					if pricing_rule.apply_rule_on_other == "Hns Category":
						if item and item.custom_hns_category == pricing_rule.other_hns_category:
							filtered_pricing_rules.append(pricing_rule)
					elif pricing_rule.apply_rule_on_other == "Hns Item Group":
						if item and item.custom_hns_group == pricing_rule.other_hns_item_group:
							filtered_pricing_rules.append(pricing_rule)
					else:
						filtered_pricing_rules.append(pricing_rule)
				except Exception:
					pass
			else:
				filtered_pricing_rules.append(pricing_rule)

	else:
		filtered_pricing_rules = pricing_rules

	return filtered_pricing_rules

def _get_pricing_rules(apply_on, args, values):
	
	apply_on_field = frappe.scrub(apply_on)	
	# print("Line 96 ",apply_on_field)
	if apply_on_field in ["hns_item_group","hns_category"]:		

		hns_cust = frappe.db.get_value("Item",args.get("item_code"),["custom_hns_group","custom_hns_category"],as_dict=1)
		# print("Line 100 ",hns_cust)
		if hns_cust:
			args['hns_item_group'] = hns_cust.custom_hns_group or ""
			args['hns_category'] = hns_cust.custom_hns_category or ""

	if not args.get(apply_on_field):
		return []

	child_doc = f"`tabPricing Rule {apply_on}`"

	conditions = item_variant_condition = item_conditions = ""
	values[apply_on_field] = args.get(apply_on_field)
	# Ashisha
	# print("Line 113",apply_on_field)
	if apply_on_field in ["item_code", "brand","hns_item_group","hns_category"]:
		item_conditions = f"{child_doc}.{apply_on_field}= %({apply_on_field})s"

		if apply_on_field == "item_code":
			if args.get("uom", None):
				item_conditions += (
					" and ({child_doc}.uom='{item_uom}' or IFNULL({child_doc}.uom, '')='')".format(
						child_doc=child_doc, item_uom=args.get("uom")
					)
				)
			if "variant_of" not in args:
				args.variant_of = frappe.get_cached_value("Item", args.item_code, "variant_of")

			if args.variant_of:
				item_variant_condition = f" or {child_doc}.item_code=%(variant_of)s "
				values["variant_of"] = args.variant_of
	elif apply_on_field == "item_group":
		item_conditions = _get_tree_conditions(args, "Item Group", child_doc, False)
		if args.get("uom", None):
			item_conditions += " and ({child_doc}.uom='{item_uom}' or IFNULL({child_doc}.uom, '')='')".format(
				child_doc=child_doc, item_uom=args.get("uom")
			)

	conditions += get_other_conditions(conditions, values, args)
	warehouse_conditions = _get_tree_conditions(args, "Warehouse", "`tabPricing Rule`")
	if warehouse_conditions:
		warehouse_conditions = f" and {warehouse_conditions}"

	if not args.price_list:
		args.price_list = None

	conditions += " and ifnull(`tabPricing Rule`.for_price_list, '') in (%(price_list)s, '')"
	values["price_list"] = args.get("price_list")
	# print("Line 155",values)
	# print("Line 156",apply_on_field)
	# print("Line 157",item_conditions)
	# print("Line 158",item_variant_condition)
	# print("Line 159",args.transaction_type)
	# print("Line 160",warehouse_conditions)
	# print("Line 161",conditions)

	# print("Line 156",values)
	# aar = """select `tabPricing Rule`.*,
	# 		{child_doc}.{apply_on_field}, {child_doc}.uom
	# 	from `tabPricing Rule`, {child_doc}
	# 	where ({item_conditions} or (`tabPricing Rule`.apply_rule_on_other is not null
	# 		and `tabPricing Rule`.{apply_on_other_field}=%({apply_on_field})s) {item_variant_condition})
	# 		and {child_doc}.parent = `tabPricing Rule`.name
	# 		and `tabPricing Rule`.disable = 0 and
	# 		`tabPricing Rule`.{transaction_type} = 1 {warehouse_cond} {conditions}
	# 	order by `tabPricing Rule`.priority desc,
	# 		`tabPricing Rule`.name desc""".format(
	# 			child_doc=child_doc,
	# 			apply_on_field=apply_on_field,
	# 			item_conditions=item_conditions,
	# 			item_variant_condition=item_variant_condition,
	# 			transaction_type=args.transaction_type,
	# 			warehouse_cond=warehouse_conditions,
	# 			apply_on_other_field=f"other_{apply_on_field}",
	# 			conditions=conditions,
	# 		)
	# print("Line 176 ",aar)
	
	pricing_rules = (
		frappe.db.sql(
			"""select `tabPricing Rule`.*,
			{child_doc}.{apply_on_field}, {child_doc}.uom
		from `tabPricing Rule`, {child_doc}
		where ({item_conditions} or (`tabPricing Rule`.apply_rule_on_other is not null
			and `tabPricing Rule`.{apply_on_other_field}=%({apply_on_field})s) {item_variant_condition})
			and {child_doc}.parent = `tabPricing Rule`.name
			and `tabPricing Rule`.disable = 0 and
			`tabPricing Rule`.{transaction_type} = 1 {warehouse_cond} {conditions}
		order by `tabPricing Rule`.priority desc,
			`tabPricing Rule`.name desc""".format(
				child_doc=child_doc,
				apply_on_field=apply_on_field,
				item_conditions=item_conditions,
				item_variant_condition=item_variant_condition,
				transaction_type=args.transaction_type,
				warehouse_cond=warehouse_conditions,
				apply_on_other_field=f"other_{apply_on_field}",
				conditions=conditions,
			),
			values,
			as_dict=1,
		)
		or []
	)
	# print("Line 202 ",pricing_rules)
	# print("Line 203 ",args)
	# print("Line 204 ",values)

	return pricing_rules

def get_item_hns_detail(item_code, apply_on,value):
	# print("Line 541 ",item_code,apply_on,value)
	flag = False
	item = frappe.get_cached_doc("Item", item_code)
	if apply_on == "hns_item_group":
		if item.custom_hns_group == value:
			flag = True
	if apply_on == "hns_category":
		if item.custom_hns_category == value:
			flag = True

	return flag

def get_qty_and_rate_for_other_item(doc, pr_doc, pricing_rules, row_item):

	other_items = get_pricing_rule_items(pr_doc, other_items=True)
	pricing_rule_apply_on = apply_on_table.get(pr_doc.get("apply_on"))
	apply_on = frappe.scrub(pr_doc.get("apply_on"))
	
	items = []
	# print("Line 509 ",other_items)
	# print("Line 510 ",apply_on_table)
	# print("Line 511 ",pricing_rule_apply_on)
	# print("Line 512 ",frappe.as_json(pr_doc))
	for d in pr_doc.get(pricing_rule_apply_on):
		if apply_on == "item_group":
			items.extend(get_child_item_groups(d.get(apply_on)))
		else:
			items.append(d.get(apply_on))
	# print("Line 518 ",apply_on)
	# print("Line 519 ",items)
	for row in doc.items:
		flag = False
		if (row.get(apply_on) in items):
			flag = True
		elif get_item_hns_detail(row.item_code,apply_on,items[0]):
			flag = True

		if flag :
			if not row.get("qty"):
				continue

			stock_qty = row.get("qty") * (row.get("conversion_factor") or 1.0)
			amount = stock_qty * (flt(row.get("price_list_rate")) or flt(row.get("rate")))
			pricing_rules = filter_pricing_rules_for_qty_amount(stock_qty, amount, pricing_rules, row)
			# print("Line 534 ",other_items)
			# print("Line 535 ",pricing_rules)
			if pricing_rules and pricing_rules[0]:
				pricing_rules[0].apply_rule_on_other_items = other_items
				return pricing_rules
			

def get_pricing_rule_items(pr_doc, other_items=False) -> list:
	# print("Line 259",apply_on_table)
	apply_on_table["Hns Item Group"] = "hns_item_group"
	apply_on_table["Hns Category"] = "hns_category"
	# apply_on_table = {"Item Code": "items", "Item Group": "item_groups", "Brand": "brands", "Hns Item Group": "hns_item_group", "Hns Category": "hns_category"}
	# print("Line 263",apply_on_table)
	apply_on_data = []
	apply_on = frappe.scrub(pr_doc.get("apply_on"))

	pricing_rule_apply_on = apply_on_table.get(pr_doc.get("apply_on"))

	if pr_doc.apply_rule_on_other and other_items:
		apply_on = frappe.scrub(pr_doc.apply_rule_on_other)
		apply_on_data.append(pr_doc.get("other_" + apply_on))
	else:
		for d in pr_doc.get(pricing_rule_apply_on):
			if apply_on == "item_group":
				apply_on_data.extend(get_child_item_groups(d.get(apply_on)))
			else:
				apply_on_data.append(d.get(apply_on))

	return list(set(apply_on_data))

def filter_pricing_rules(args, pricing_rules, doc=None):
	# print("Line 314",pricing_rules)
	if not isinstance(pricing_rules, list):
		pricing_rules = [pricing_rules]

	original_pricing_rule = copy.copy(pricing_rules)

	# filter for qty
	if pricing_rules:
		stock_qty = flt(args.get("stock_qty"))
		amount = flt(args.get("price_list_rate")) * flt(args.get("qty"))

		pr_doc = frappe.get_cached_doc("Pricing Rule", pricing_rules[0].name)

		if pricing_rules[0].mixed_conditions and doc:
			stock_qty, amount, items = get_qty_and_rate_for_mixed_conditions(doc, pr_doc, args)
			for pricing_rule_args in pricing_rules:
				pricing_rule_args.apply_rule_on_other_items = items

		elif pricing_rules[0].is_cumulative:
			items = [args.get(frappe.scrub(pr_doc.get("apply_on")))]
			data = get_qty_amount_data_for_cumulative(pr_doc, args, items)

			if data:
				stock_qty += data[0]
				amount += data[1]

		if pricing_rules[0].apply_rule_on_other and not pricing_rules[0].mixed_conditions and doc:
			pricing_rules = get_qty_and_rate_for_other_item(doc, pr_doc, pricing_rules, args) or []
		else:
			pricing_rules = filter_pricing_rules_for_qty_amount(stock_qty, amount, pricing_rules, args)

		if not pricing_rules:
			for d in original_pricing_rule:
				if not d.threshold_percentage:
					continue

				msg = validate_quantity_and_amount_for_suggestion(
					d, stock_qty, amount, args.get("item_code"), args.get("transaction_type")
				)

				if msg:
					return {"suggestion": msg, "item_code": args.get("item_code")}

		# add variant_of property in pricing rule
		for p in pricing_rules:
			if p.item_code and args.variant_of:
				p.variant_of = args.variant_of
			else:
				p.variant_of = None

	if len(pricing_rules) > 1:
		filtered_rules = list(filter(lambda x: x.currency == args.get("currency"), pricing_rules))
		if filtered_rules:
			pricing_rules = filtered_rules

	# find pricing rule with highest priority
	if pricing_rules:
		max_priority = max(cint(p.priority) for p in pricing_rules)
		if max_priority:
			pricing_rules = list(filter(lambda x: cint(x.priority) == max_priority, pricing_rules))

	if pricing_rules and not isinstance(pricing_rules, list):
		pricing_rules = list(pricing_rules)

	if len(pricing_rules) > 1:
		rate_or_discount = list(set(d.rate_or_discount for d in pricing_rules))
		if len(rate_or_discount) == 1 and rate_or_discount[0] == "Discount Percentage":
			pricing_rules = (
				list(filter(lambda x: x.for_price_list == args.price_list, pricing_rules)) or pricing_rules
			)

	# print("Line 384 ",len(pricing_rules),pricing_rules)
	if len(pricing_rules) > 1 and not args.for_shopping_cart:
		# print("Line 338 ",len(pricing_rules))
		# frappe.throw(
		# 	_(
		# 		"Multiple Price Rules exists with same criteria, please resolve conflict by assigning priority. Price Rules: {0}"
		# 	).format("\n".join(d.name for d in pricing_rules)),
		# 	MultiplePricingRuleConflict,
		# )
		
		return pricing_rules[0]
	elif pricing_rules:
		return pricing_rules[0]
	

def update_pricing_rule_uom(pricing_rule, args):
	child_doc = {"Item Code": "items", "Item Group": "item_groups", "Brand": "brands", "Hns Item Group": "hns_item_group", "Hns Category": "hns_category"}.get(
		pricing_rule.apply_on
	)

	apply_on_field = frappe.scrub(pricing_rule.apply_on)

	if pricing_rule.get(child_doc):
		for row in pricing_rule.get(child_doc):
			if row.get(apply_on_field) == args.get(apply_on_field):
				pricing_rule.uom = row.uom
			

# utils.get_pricing_rule_items = get_pricing_rule_items
# utils.get_pricing_rules = get_pricing_rules
# utils._get_pricing_rules = _get_pricing_rules
# utils.get_qty_and_rate_for_other_item = get_qty_and_rate_for_other_item
# # utils.filter_pricing_rules = hns_filter_pricing_rules

# pricing_rule.update_pricing_rule_uom = update_pricing_rule_uom