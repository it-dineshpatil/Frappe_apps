# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

from frappe.model.document import Document
import frappe
import json

class HnsFieldVisitMapping(Document):
	
	@frappe.whitelist()
	def getDataOfTheEmployee(self,employee,date):

		dataOfEmployee = frappe.db.sql(f"""			
			SELECT longitude,lattitude
			FROM `tabHns Punch Data`
			WHERE date = '{date}' and employee_code = '{employee}' and log_type = 'IN'
			order by time
			""",as_dict=1)

		features = []

		for item in dataOfEmployee:

			features.append({		
				"type":"Feature",
				"properties":{},
				"geometry":{
					"type":"Point","coordinates":[item.get('longitude'),item.get('lattitude')]
				}
			})
		# for item in dataOfEmployee:
		# 	features.append({		
		# 		"type":"Feature",
		# 		"properties":{},
		# 		"geometry":{
		# 			"type":"Polyline","coordinates":[item.get('longitude'),item.get('lattitude')]
		# 		}
		# 	})
# "type":"Feature","properties":{},"geometry":{"type":"LineString","coordinates":[[72.795859,21.16301],[72.797644,21.152892],[72.822775,21.156991],[72.819891,21.167492]]}
		features.append({
			"type":"Feature",
			"properties":{},
			"geometry":{
				"type":"LineString","coordinates":list(map(lambda x:[x.get('longitude'),x.get('lattitude')] ,dataOfEmployee))
				}}
		)
		# print(f"features: {features}")
		if not self.location:
			self.location = '{"type":"FeatureCollection","features":[]}'

		location = json.loads(self.location)
		location["features"] = features		

		# self.db_set("location", json.dumps(location), commit=True)
		self.location = json.dumps(location)
			
		# print(dataOfEmployee)

		return True
