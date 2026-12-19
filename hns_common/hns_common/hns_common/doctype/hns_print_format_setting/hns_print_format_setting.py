# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from collections import Counter
from frappe.utils import today, getdate, cint, now, add_days, parse_val, cstr,nowdate
from frappe.utils.safe_exec import get_safe_globals
from frappe import _, bold
from hns_common.hns_common.doctype.hns_print_format_log.hns_print_format_log import gen_print_log
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter

def getChangingIndex(finalList):
		indexes = []
		last = finalList[0][0][6:8]
		for item in range(len(finalList)):
			if last != finalList[item][0][6:8]:
				indexes.append(item)
				last =finalList[item][0][6:8]
		return indexes

def outer_create_new_print_format(self,seprate_tp,group_field,doctype,print_format,child_table,show_field_string,voucher,maxcol,maxrow,sepfil,sepchar,conditions,log_id=None):
		"""
		doc_type
		print_format
		child_table
		show_field
		voucher
		item
		"""
		try:
		
			# print("show:",show_field_string[0:len(show_field_string)-2].split(','))
			# if frappe.db.exists(doctype, voucher):
			# 	frappe.delete_doc(doctype, voucher, ignore_missing=True)
			if self.doctype != "Hns Print Format Setting":
				voucher = self.name

			id_name = frappe.db.get_value("Hns Packing List Format",{"voucher":voucher,"print_format":print_format},"name")
			# print("Line 31 ",id_name)
			if frappe.db.exists('Hns Packing List Format',id_name):
				# frappe.delete_doc('Hns Packing List Format',id_name,ignore_missing=True)
				doc = frappe.get_doc('Hns Packing List Format',id_name)
				doc.item = []
			else:
				doc = frappe.new_doc('Hns Packing List Format')

			doc.doc_type = doctype
			doc.print_format = print_format
			doc.child_table = child_table
			doc.voucher = voucher

			if group_field == None:
				group_field = ""

			sorting_field = group_field
			list_of_fields= show_field_string[0:len(show_field_string)-1].split(',')				
			# for item in show_field:
			# 	list_of_fields.append(item.get('field'))
			# print(list_of_fields)
			original_list_of_fields = list_of_fields.copy()
			if group_field not in list_of_fields and group_field!= '':
				# print("Line 49 ",sorting_field)
				list_of_fields.insert(0,sorting_field)

			# print("list_of_fields",list_of_fields)

			# print("valueoftp:",seprate_tp)

			if not conditions:
				conditions = "1=1"

			child_table_data = frappe.db.sql(f"""			
				SELECT {', '.join(list_of_fields)}
				FROM `tab{child_table}`
				WHERE parent = '{voucher}'
				and {conditions}
				order by idx
				""",as_dict=1)

			# print("line no 76 :",sorting_field)
			# print("line no 77 :",list_of_fields)
			# print("line no 79 :",child_table_data)
			
			if group_field != '':
				child_table_data = sorted(child_table_data,key=lambda x: x[sorting_field])
			
			doc.show_field = ', '.join(list_of_fields)
					
			# doc.insert()

			# print("line no 73 :",child_table_data)
			columnName = "column_{}_{}"
			col_sep_tp = "seprate_tp_{}"
			col_sep_hdr = "seprate_hdr_{}"
			ref = ['a','b','c','d','e','f','g']
			ref2 = list(range(1,11))
			currCol = -1
			currrow = 0
			newDict = {}
			newChildTableData = []
			lenOfData = len(child_table_data)
			# print("line no 82 :",lenOfData)
			if seprate_tp == 1:
				for item in range(lenOfData):
					# print("line no 93 :",item)
					plusing = 0
					sepItem=child_table_data[item].get(sepfil)
					# print("line no 96 :",sepchar)
					# print("line no 97 :",sepItem)
					sepItemList = sepItem.split(sepchar)
					sepItemListLen = len(sepItemList)
					# print(item)
					tp_srno = 0
					for i in range(sepItemListLen):
						tp_srno += 1
						# print("Line 99 ",tp_srno)
						# print("Line 100 ",sepItemList[i])
						for j in list_of_fields:
							if j == sepfil:
								newDict[j]=sepItemList[i]
								if tp_srno == 1:
									newDict["seprate_tp"] = "T"
								else:
									newDict["seprate_tp"] = "F"
							else:
								newDict[j]=child_table_data[item].get(j)
								
						newChildTableData.append(newDict)
						# print("Line 117 ",newDict)
						newDict={}
			else:
				# print("in this if",len(child_table_data))
				newChildTableData=child_table_data
			# print(newChildTableData,end="\n\n")
			# print("Line 113 ",newChildTableData)
			# newList=[{'column_a_1':''} for i in range(maxrow)]
			newList=[{'column_a_1':'','column_b_1':'','column_c_1':'','column_d_1':'','column_e_1':'','column_f_1':'','column_g_1':''} for i in range(maxrow)]

			# print("Line 109",newList)
			# print("Line 110",newChildTableData)
			
			# for i in range(maxrow):
			# 	newList.append()

			if maxcol > 7:
				maxcol = 7

			last_ind=-1
			# print('original:',original_list_of_fields)
			# print("sorting:",sorting_field)
			if sorting_field not in original_list_of_fields and group_field!='':
				list_of_fields.append(list_of_fields.pop(0))
			srno = 0
			forFirst = 1
			inLastCol = 0
			# print("group:",group_field)
			if group_field != "":
				# print('in if')
				max_row_end_flag = False
				for item in range(len(newChildTableData)):
					# print("Line 130",item)
					# print("Line 131",newChildTableData[item])
					# print("Line 132",currCol)
					# print("Line 133",last_ind)
					newDict = {}
					# print("Line 152 ",currCol)
					# print("Line 153 ",maxcol)
					if (currCol) == maxcol:
						break
					if last_ind != newChildTableData[item].get(sorting_field):
						if max_row_end_flag == False:
							currCol+=1
						srno = 0
						inLastCol = 0
						last_ind=newChildTableData[item].get(sorting_field)
						# print("Line 163 ",currCol)
						# print("Line 164 ",ref)
						newDict[col_sep_hdr.format(ref[currCol])] = "T"
					else:
						newDict[col_sep_hdr.format(ref[currCol])] = "F"

					max_row_end_flag = False
					plusing = 0
					# print("Line 144",currCol)
					# print("Line 145",last_ind)
					# print("Line 146",ref[currCol])
					# print("Line 147",ref2[plusing])
					newDict[col_sep_tp.format(ref[currCol])]=newChildTableData[item].get("seprate_tp")
					
					
					# print("Line 156 ",newDict)
					for l_item in list_of_fields:									
						# print("Line 145",newDict[columnName.format(ref[currCol],ref2[plusing])])
						newDict[columnName.format(ref[currCol],ref2[plusing])]=newChildTableData[item].get(l_item)
						plusing+=1

					inLastCol+=1
					# print("Line 163 ",len(newList))
					# print("Line 164 ",srno)
					# print("Line 165 ",inLastCol)
					if len(newList) > srno:
						if group_field not in original_list_of_fields and group_field!= '':
							newDict.popitem()
						newList[srno].update(newDict)
					else:
						if group_field not in original_list_of_fields and group_field!= '':
							newDict.popitem()
						newList.append(newDict)
					# print("Line 171 ",newList)
					srno += 1
					newDict={}
					# print(item+1)
					if (inLastCol) % maxrow == 0:
						# print("Line 167",currCol)
						max_row_end_flag = True
						srno=0
						currCol+=1
			else:
				my_flag = False
				currCol+=1
				myn = 0
				# print("Line no 208 : ",newChildTableData)
				for item in range(len(newChildTableData)):
					newDict = {}
					myn += 1
					# print("Length 216 : ",len(newChildTableData))
					# print("Length 217 : ",myn)
					# print("currCol : ",currCol)
					if currCol == maxcol:
						if len(newChildTableData) != myn or len(newChildTableData) == myn:
						# if len(newChildTableData) <= myn:
							# print(currCol)
							currCol = 0
						else:
							# print(currCol)
							break

					# if last_ind != newChildTableData[item].get(sorting_field):
					# 	currCol+=1
					# 	srno = 0
					# 	inLastCol = 0
					# 	last_ind=newChildTableData[item].get(sorting_field)
					# print("Line no 227 : ",list_of_fields)
					plusing = 0
					for l_item in list_of_fields:
						# print("Line 230",newDict[columnName.format(ref[currCol],ref2[plusing])])
						newDict[columnName.format(ref[currCol],ref2[plusing])]=newChildTableData[item].get(l_item)
						plusing+=1
					inLastCol+=1

					# print("Line no 234 :",newDict)
					# print("Line no 236 : ",srno)
					
					if len(newList) > srno:
						if group_field not in original_list_of_fields and group_field!= '':
							newDict.popitem()
						newList[srno].update(newDict)
					else:
						if group_field not in original_list_of_fields and group_field!= '':
							newDict.popitem()
						newList.append(newDict)
					
					srno += 1
					newDict={}
					# print("inLastCol : ",inLastCol)
					
					# print("maxrow : ",maxrow)
					# print("maxcol : ",maxcol)
					# print("srno : ",srno)
					# print("flag_no : ",flag_no)
					if (inLastCol) % maxrow == 0:
						currCol+=1
						if currCol == maxcol and len(newChildTableData) != myn:
							srno = srno
							my_flag = True
						else:
							if my_flag == True:
								srno = srno - maxrow
								# print("line 265 : ",srno)
							else:
								srno=0
								# print("this")
								my_flag = False
							
				# frappe.throw("test")
			for i in newList:
				doc.append('item',i)

			doc.save()
			gen_print_log(ref_doctype=self.doctype,ref_voucher=self.name,print_format=print_format,mode="upd",log_id=log_id)
		except Exception:
			gen_print_log(ref_doctype=self.doctype,ref_voucher=self.name,print_format=print_format,mode="error",log_id=log_id,error_msg=frappe.get_traceback())

@frappe.whitelist()
def generate_print_format_schedule(doctype="",status="Queued"):		
	filters = {"status":status}	
	if doctype:
		filters["ref_doctype"] = doctype
 
	schd_list = frappe.get_all("Hns Print Format Log",filters=filters,fields=["ref_doctype","ref_voucher","name"])	
	for i in schd_list:
		if frappe.db.exists(i.get("ref_doctype"),i.get("ref_voucher")):
			if i.get("ref_doctype") and i.get("ref_voucher"):
				doc = frappe.get_doc(i.get("ref_doctype"),i.get("ref_voucher"))
				generate_print_format(doc,method="",force_gen=True,gen_log=False,log_id=i.name)
 
def generate_print_format(doc,method,force_gen=False,gen_log=True,log_id=None):
	mPrint_log_enqueue = read_parameter("Global","Enqueue Base Hns Print Format")        
	# obj = HnsPrintFormatSetting()
	# print("line 19 Print Format setting ",doc.name)	
	if frappe.db.exists("DocType", "Hns Print Format Setting"):    
	# doc_page = frappe.get_list("Hns Doctype Configuration", filters={"disabled":0}, fields=["ref_doctype","title_formula","conditions"])

		doc_page = frappe.db.sql(
			f"""
			Select *
			from `tabHns Print Format Setting`
			where disabled=0
			and doc_type = '{doc.doctype}'
			""",
			as_dict=1
		)

		if doc_page:
			for i in doc_page:
				mFlag = False
				if i.doc_type == doc.doctype:
					if i.fields and force_gen == False:
						if doc.is_new():
							mFlag = True
						elif chk_value_Change(doc,i.fields):
							mFlag = True
					else:
						mFlag = True

					if mFlag:
						# frappe.log_error("Line 318 ",f"{method}-{doc.name}-{doc.docstatus}")
						if mPrint_log_enqueue.lower() == "true":
							job_name=f"Hns Print Format Setting : {i.name} - {doc.name} - {i.print_format}"						
							# return frappe.msgprint(_(f"The {i.name} print formate are currently being fetched in the background."))
							if gen_log:
								log_id = gen_print_log(ref_doctype=doc.doctype,ref_voucher=doc.name,print_format=i.print_format,mode="new")
							else:
								frappe.enqueue(deduplicate=True,job_name=job_name,job_id=job_name, method=outer_create_new_print_format, queue="short", self=doc, seprate_tp=i.seprate_tp,group_field=i.group_field,doctype=i.doc_type,print_format=i.print_format,child_table=i.child_table,show_field_string=i.show_field_string,voucher=doc.name,maxcol=i.max_column,maxrow=i.max_row,sepfil=i.seprate_fill,sepchar=i.seprate_char,conditions=i.conditions,log_id=log_id)												
						else:
							outer_create_new_print_format(doc,i.seprate_tp,i.group_field,i.doc_type,i.print_format,i.child_table,i.show_field_string,doc.name,i.max_column,i.max_row,i.seprate_fill,i.seprate_char,i.conditions)			

class HnsPrintFormatSetting(Document):  
        
    

	def validate(self):
		if self.max_column > 7:
			frappe.throw("More then 7 Column Not Allow...")

		if self.conditions:
			try:
				query = frappe.db.sql(f"""
						 SELECT name from `tab{self.child_table}`
						 where 1=1 and {self.conditions}
						 limit 1
						 """,as_dict=1)
			except:
				frappe.throw(
                    _(
                        "Condition field does not match with selected child table : {0}"
                    ).format(
                        bold(self.child_table)
                    )
                )

	@frappe.whitelist()
	def get_multi_field(self,doctype,child_table):
		doc_names = frappe.get_all(doctype, filters={}, fields=['name'])
		
		for doc_name in doc_names:
			frappe.delete_doc(doctype, doc_name.name)

		meta = frappe.get_meta(child_table)
		# print("Line no 309 : ",meta.fields)
		target_doc = frappe.get_doc({
			"doctype": "HNS MultiField2",
			"fieldname": "idx",
		})
		target_doc.insert()

		child_table_fields = []
		for field in meta.fields:
			# print("Line no 312 : ",field.fieldname)
			try:
				target_doc = frappe.get_doc({
					"doctype": "HNS MultiField2",
					"fieldname": field.fieldname,
				})
			
			except():
				pass
			target_doc.insert()
		return True  # Failed to remove documents
	
	@frappe.whitelist()
	def create_new_print_format(self,seprate_tp,group_field,doctype,print_format,child_table,show_field_string,voucher,maxcol,maxrow,sepfil,sepchar,conditions):
		outer_create_new_print_format(self,seprate_tp,group_field,doctype,print_format,child_table,show_field_string,voucher,maxcol,maxrow,sepfil,sepchar,conditions)
		frappe.msgprint(voucher + " Voucher Generated", alert=True, indicator='green')
	
	# @frappe.whitelist()
	# def getInMultifieldAgain(self,doctype,show_field_string):
	# 	show_field_string = show_field_string[0:len(show_field_string)-1].split(',')
	# 	show_field_string = list(map(lambda x:f'"{x}"',show_field_string))
	# 	# print(','.join(show_field_string))

	# 	doctype_data = frappe.db.sql(f"""			
	# 		SELECT *
	# 		FROM `tab{doctype}`
	# 		WHERE name IN ({",".join(show_field_string)})
	# 		""",as_dict=1)
		
	# 	return doctype_data


def chk_value_Change(doc,fields):
	if frappe.db.has_column(doc.doctype, fields):	
		doc_before_save = doc.get_doc_before_save()
		field_value_before_save = doc_before_save.get(
			fields) if doc_before_save else None
		field_value_before_save = parse_val(field_value_before_save)
		if (doc.get(fields) == field_value_before_save):
			# value not changed
			return False
		else:
			return True