# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import json
import frappe
from frappe import _
from frappe.utils	import flt
import re

from frappe.utils.data import date_diff

def execute(filters=None):
	# print('ttt',filters)
	# CustData = frappe.db.sql(
	# 		""" SELECT 	Distinct """+sel_col+"""
	# 			from `tabSales Order` a
	# 			left join `tabSales Order Item` b on a.name=b.parent
	# 			Left Join `tabItem` as d On b.item_code = d.name				
	# 			Left Join `tabItem Group` as f On d.item_group = f.name
	# 			WHERE a.docstatus = 1
	# 			{conditions}
	# 			{orderbycol}
	# 		""".format(
	# 			conditions=conditions,orderbycol=orderbycol
	# 		),
	# 		filters,
	# 		as_dict=1,
	# 	)
	features = []

	features.append({		
		"type":"Feature",
		"properties":{},
		"geometry":{
			"type":"Point","coordinates":[72.78,21.142]
		}
	})

	
	location = '{"type":"FeatureCollection","features":[]}'

	location = json.loads(location)
	location["features"] = features

	print("Line 37",json.dumps(location))


	columns, data = [
 
		{
		  	"label": _("Location"),
		  	"fieldname": "location",
			"fieldtype": "Geolocation",
		  	"width":1000
		  },
		  ], [{'location':json.dumps(location)}]
	return columns,data
