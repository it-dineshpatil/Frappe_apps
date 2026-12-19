from math import fabs
import frappe
from frappe.utils import getdate,nowdate
import base64
from frappe import utils
import calendar
import requests
from frappe.utils.file_manager import get_file_path
import json
import socket


@frappe.whitelist()
def get_docvalue(
	docname,
	docfield,
	docfieldvalue,
):
	call_category = frappe.db.get_values("DocField",{"parent": docname, "fieldname": docfield}
		,[docfieldvalue],
		as_dict=True,
	)
	
	if call_category:		
		return call_category

@frappe.whitelist()
def file_upload(
doctype,
docname,
filename,
encoded_file_data,
):	

	try:
    
		decoded_data = base64.b64decode(encoded_file_data)
		file_data = frappe.utils.file_manager.save_file(filename, decoded_data,doctype,docname, "Home")

		# Optionally, you can get the file URL to use in the response or for other purposes a
		file_url = frappe.utils.get_url(file_data.file_url)

		return file_data
	except Exception as e:
		return {"error": "Error while uploading file:"}

# @frappe.whitelist()
# def get_holiday(
# 	docname
# ):
# 	holiday_list = frappe.db.get_values("Holiday",
# 	{"parent": docname},
# 	["idx","description","holiday_date"],
# 	order_by='idx',
# 	as_dict=True,)	

@frappe.whitelist()
def get_holiday(
	employee,
	employee_fieldname="user_id"
):
	# holiday_list = frappe.db.get_values("Holiday",
	# {"parent": docname},
	# ["idx","description","holiday_date"],
	# order_by='idx',
	# as_dict=True,)

	employee = frappe.db.get_values(
		"Employee",
		{employee_fieldname: employee},
		["name"],
		as_dict=True,
	)

	if employee:
		employee = employee[0]
	else:
		return {
			"issuccess": "False"
			,"reason": ("No Employee found for the given employee field value. '{}': {}").format(employee_fieldname, employee)
		}	

	holiday_list=frappe.db.sql(f"""select h1.description,DATE_FORMAT(holiday_date, '%d')SAI,h1.weekly_off from `tabEmployee` e
		left join `tabHoliday` h1 on h1.parent=e.holiday_list
		where e.employee_name='{employee.name}' 
		and h1.weekly_off=0
		""",as_dict=True)

	if holiday_list:
		return holiday_list			

@frappe.whitelist()
def add_expense_claim(
	employee_code,	
	time,
	claim_type,
	desc,
	amount,
	image_name="",
	encoded_file_data="",
	employee_fieldname="user_id",
):
	
	
	if not employee_code or not time:
		# frappe.throw(("'Employee_field_value' and 'Date stamp' are required."))
		return {"issuccess": "False","reason": "'Employee_field_value' and 'Date stamp' are required."}	

	employee = frappe.db.get_values(
		"Employee",
		{employee_fieldname: employee_code},
		["name", "employee_name","expense_approver"],
		as_dict=True,
	)

	if claim_type:
		default_account = frappe.db.get_values("Expense Claim Account",{"parent": claim_type}
		,["default_account"],
		as_dict=True,
		)
	
		if default_account:			
			acc = default_account[0]			
			default_acc =  acc.default_account
		else:
			return {"issuccess": "False","reason": "Default account not set in Expense Claim Account "}	

	# if image_name:
	# 	decoded_data = base64.b64decode(encoded_file_data)		
	# 	file_data = frappe.utils.file_manager.save_file(image_name, decoded_data,"Hns Punch Data","vvv", "Home")		

	if employee:
		employee = employee[0]
	else:
		# frappe.throw(
		# 	("No Employee found for the given employee field value. '{}': {}").format(
		# 		employee_fieldname, employee_code
		# 	)					
		# )
		return {
			"issuccess": "False"
			,"reason": ("No Employee found for the given employee field value. '{}': {}").format(employee_fieldname, employee_code)
		}
	
	date = getdate(time)

	
	doc = frappe.new_doc("Expense Claim")	
	# doc.naming_series = "HR-EXP-.YYYY.-"
	doc.employee = employee.name
	doc.employee_name = employee.employee_name
	doc.department = employee.department
	doc.expense_approver = employee.expense_approver
	doc.approval_status = "Draft"

	doc.append("expenses",{
		"expense_date":date,
		"expense_type":claim_type,
		"default_account":default_acc,
		"description":desc,
		"amount":amount,
		"sanctioned_amount":amount		
	})
	doc.insert()
		
	if image_name:
		decoded_data = base64.b64decode(encoded_file_data)
		file_data = frappe.utils.file_manager.save_file(image_name, decoded_data,"Expense Claim",doc.name, "Home")

	# return doc
	if doc:
		return {"issuccess": "True","message":doc}
	else:
		return {
				"issuccess": "False"
				,"reason": ("Entry not save. '{}': {}").format(employee_fieldname, employee_code)
			}


@frappe.whitelist()
def add_hns_activity(
	task,	
	time,
	detail,
	category,
	status,
	followup_date,
	followup_by,
	followup_priority,
	active_by,
	is_add_task,
	subject	
):
	
	if not task or not time:		
		return {"issuccess": "False","reason": "'Task' and 'Date stamp' are required."}		

	date = getdate(time)
	followup_date = getdate(followup_date)
	
	doc = frappe.new_doc("Hns Activity")	
	# doc.naming_series = ""
	doc.task = task
	doc.date = date
	doc.detail = detail
	doc.cat = category
	doc.status = status
	doc.followup_date = followup_date
	doc.followup_by = followup_by
	doc.followup_priority = followup_priority
	doc.activity_by = active_by
	doc.insert()	

	# print("is add task:",is_add_task)
	
	if is_add_task=="True":
		# print("Line 182")	
		user=frappe.db.get_value("Employee",{"name":followup_by},["user_id"],as_dict=True)
		if user.user_id:
			# print("Line 184")	
			add_task(subject,user.user_id,followup_date,"","",followup_priority,status)
		else:
			# print("Line 186")
			# add_task(subject,"",followup_date,"","",followup_priority,status)
			return {"issuccess": "False","reason": "Define Userid In Employee For Generate Task"}

	if doc:
	# 	doc_task = frappe.get_doc("Task",task)
	# 	doc_task.status = doc.status
	# 	doc_task.save()

		return {"issuccess": "True","message":doc}
	else:
		return {
				"issuccess": "False"
				,"reason": ("Entry not save.")
			}



@frappe.whitelist()
def add_task(
	subject,
	project,
	assignto,
	completedate,
	category,
	description,
	priority,
	status,
):

	if not subject :
		return {"issuccess": "False","reason": "'Subject' is required."}	
	
	if not project :
		return {"issuccess": "False","reason": "'project' is required."}
	doc_task = frappe.new_doc("Task")
	doc_task.subject = subject
	doc_task.project = project
	doc_task.assigned_to = assignto
	doc_task._assign  = assignto
	doc_task.exp_start_date = nowdate()
	doc_task.exp_end_date = completedate
	doc_task.type = category
	doc_task.description = description
	doc_task.priority = priority
	doc_task.status = status		
	doc_task.insert()


	doc1=frappe.new_doc("ToDo")
	doc1.status=status
	doc1.priority=priority
	doc1.date=utils.now()
	doc1.allocated_to=assignto
	doc1.description="Assignment For Task "+subject
	doc1.reference_type="Task"
	doc1.reference_name=doc_task.name
	doc1.assigned_by=frappe.session.user
	doc1.insert()

	# return doc
	if doc_task:
		# return{project}
		return {"issuccess": "True","message":doc_task}
	else:
		return {
				"issuccess": "False"
				,"reason": ("Entry not save.")
			}			

@frappe.whitelist()
def expense_list(
	employee,
	month,
	year,	
	employee_fieldname="user_id",
):	
	employee = frappe.db.get_values(
		"Employee",
		{employee_fieldname: employee},
		["name"],
		as_dict=True,
	)
	
	if employee:
		employee = employee[0]
	else:
		return {
			"issuccess": "False"
			,"reason": ("No Employee found for the given employee field value. '{}': {}").format(employee_fieldname, employee)
		}

	fr_date = f"{year}-{month:02d}-01"
	last_day = calendar.monthrange(year, month)[1]
	to_date = f"{year}-{month:02d}-{last_day:02d}"


	Exp_Claim = []
	Exp_Claim.append({"Draft":frappe.db.count('Expense Claim',{'status':'Draft','employee':employee.name,'posting_date':['between', [fr_date,to_date]]})})
	Exp_Claim.append({"Unpaid":frappe.db.count('Expense Claim',{'status':'Unpaid','employee':employee.name,'posting_date':['between', [fr_date,to_date]]})})
	Exp_Claim.append({"Paid":frappe.db.count('Expense Claim',{'status':'Paid','employee':employee.name,'posting_date':['between', [fr_date,to_date]]})})
	
	if Exp_Claim:		
		return {"issuccess": "True","message":Exp_Claim}
	else:
		return {
				"issuccess": "False"
				,"reason": ("Error in Expense Claim ")
			}

@frappe.whitelist()
def expense_list_data(
	employee,
	status,
	employee_fieldname="user_id",
):

	employee = frappe.db.get_values(
		"Employee",
		{employee_fieldname: employee},
		["name"],
		as_dict=True,
	)

	if employee:
		employee = employee[0]
	else:
		return {
			"issuccess": "False"
			,"reason": ("No Employee found for the given employee field value. '{}': {}").format(employee_fieldname, employee)
		}

	# Exp_Claim_Data = frappe.db.get_values('Expense Claim',{'status':status, 'employee':employee},"employee ,status")
	values = {"employee": employee.name,"status": status}

	Exp_Claim_Data = frappe.db.sql("""
		Select t2.description,t2.amount,t2.expense_date,t2.expense_type 
		from `tabExpense Claim` as t1
		Left Join `tabExpense Claim Detail` as t2 on t1.name=t2.parent
		Where 1=1 and employee = %(employee)s
		and status = %(status)s"""
		, values=values,as_dict=1)

	if Exp_Claim_Data:		
		return {"issuccess": "True","message":Exp_Claim_Data}
	else:
		return {
				"issuccess": "False"
				,"reason": ("Expense Claim Not Found")
			}

@frappe.whitelist()
def add_leave(
	employee,
	leavetype,
	fromdate,
	todate,
	halfday,
	reason,	
	employee_fieldname="user_id",
):
	
	if not employee or not leavetype or not fromdate or not todate :		
		return {"issuccess": "False","reason": "'Mandatory Field Required in Leave Application: EMployee,Leavetype,from_date,to_date "}			
	
	employee = frappe.db.get_values(
		"Employee",
		{employee_fieldname: employee},
		["name"],
		as_dict=True,
	)

	if employee:
		employee = employee[0]
	else:
		return {
			"issuccess": "False"
			,"reason": ("No Employee found for the given employee field value. '{}': {}").format(employee_fieldname, employee)
		}	

	leaveapprover=""
	leaveapprover=frappe.db.get_value("Employee",employee.name,"leave_approver")
	if not leaveapprover :
		return {"issuccess": "False","reason": "''Define Leave Approver in Employee"}	
				
	doc = frappe.new_doc("Leave Application")
	doc.employee = employee.name
	doc.leave_type = leavetype
	doc.from_date = fromdate
	doc.to_date = todate
	doc.half_day = halfday
	doc.description = reason
	doc.leave_approver = leaveapprover
	doc.follow_via_email=0
	doc.insert()

	if doc:
		return {"issuccess": "True","message":doc}
	else:
		return {
				"issuccess": "False"
				,"reason": ("Entry not save.")
			}

@frappe.whitelist()
def employee_leave_data(
	employee,	
	month,
	year,
	employee_fieldname="user_id",
):
	employee = frappe.db.get_values(
		"Employee",
		{employee_fieldname: employee},
		["name"],
		as_dict=True,
	)

	if employee:
		employee = employee[0]
	else:
		return {
			"issuccess": "False"
			,"reason": ("No Employee found for the given employee field value. '{}': {}").format(employee_fieldname, employee)
		}

	fr_date = f"{year}-{month:02d}-01"
	last_day = calendar.monthrange(year, month)[1]	
	to_date = f"{year}-{month:02d}-{last_day:02d}"

	leave_Data = frappe.get_all('Leave Application',
		filters={'employee': employee.name,'from_date':['between', [fr_date,to_date]]},
		fields=['leave_type','from_date','to_date','half_day','description','status'],		
	)

	if leave_Data:		
		return {"issuccess": "True","message":leave_Data}
	else:
		return {
				"issuccess": "False"
				,"reason": ("Leave Data Not Found")
			}

@frappe.whitelist()
def employee_attendance_data(
	employee,
	month,
	year,
	employee_fieldname="user_id",	
):
	employee = frappe.db.get_values(
	"Employee",
	{employee_fieldname: employee},
	["name"],
	as_dict=True,
	)

	if employee:
		employee = employee[0]
	else:
		return {
			"issuccess": "False"
			,"reason": ("No Employee found for the given employee field value. '{}': {}").format(employee_fieldname, employee)
		}
		
	fr_date = f"{year}-{month:02d}-01"
	last_day = calendar.monthrange(year, month)[1]	
	to_date = f"{year}-{month:02d}-{last_day:02d}"

	attendance_Data = frappe.get_all('Attendance',
		filters={'employee': employee.name,'docstatus':1,'attendance_date':['between', [fr_date,to_date]]},
		fields=['attendance_date','status'],		
	)

	# values = {"employee": employee}
	
	# attendance_Data = frappe.db.sql("""
	# 	select employee,attendance_date,status 
	# 	from `tabAttendance`		
	# 	Where 1=1 and docstatus=1 and employee = %(employee)s 
		
	# 	"""
	# 	# and year(attendance_date)=%(year)s and month(attendance_date)=%(month)s
	# 	, values=values
	# 	,as_dict=1)

	if attendance_Data:		
		return {"issuccess": "True","message":attendance_Data}
	else:
		return {
				"issuccess": "False"
				,"reason": ("Attendance Data Not Found")
			}

@frappe.whitelist()
def get_leave_balance(
	employee,
	employee_fieldname="user_id",
	):

	employee = frappe.db.get_values(
		"Employee",
		{employee_fieldname: employee},
		["name"],
		as_dict=True,
	)

	if employee:
		employee = employee[0]
	else:
		return {
			"issuccess": "False"
			,"reason": ("No Employee found for the given employee field value. '{}': {}").format(employee_fieldname, employee)
		}

	# leave_balances = frappe.get_all('Leave Ledger Entry',
	# 	filters={'employee': employee.name,'docstatus':1},
	# 	fields=['leave_type', 'SUM(leaves)as balance'],
	# 	group_by='leave_type'
	# )

	values = {"employee": employee.name}

	leave_balances = frappe.db.sql("""
		select leave_type,sum(leaves) balance
		,abs(sum(case when leaves<0 then leaves else 0 end )) use_leave
		,abs(sum(case when leaves>0 then leaves else 0 end )) allocate_leave
		from `tabLeave Ledger Entry`	
		Where 1=1 and employee = %(employee)s
		and docstatus = 1
		group by leave_type"""
		,values=values,as_dict=1)
				

	if leave_balances:		
		return {"issuccess": "True","message":leave_balances}
	else:
		return {
				"issuccess": "False"
				,"reason": ("Leave Balance Data Not Found ")
			}	


@frappe.whitelist()
def attendance_list(
	employee,
	employee_fieldname="user_id",
):
	employee = frappe.db.get_values(
		"Employee",
		{employee_fieldname: employee},
		["name"],
		as_dict=True,
	)

	if employee:
		employee = employee[0]
	else:
		return {
			"issuccess": "False"
			,"reason": ("No Employee found for the given employee field value. '{}': {}").format(employee_fieldname, employee)
		}

	current_date = nowdate()	
	month=int(current_date.split('-')[1])
	year=int(current_date.split('-')[0])	

	fr_date = f"{year}-{month:02d}-01"
	last_day = calendar.monthrange(year, month)[1]	
	to_date = f"{year}-{month:02d}-{last_day:02d}"

	attendance = []
	cnt_present=frappe.db.count('Attendance',{'employee':employee.name,'status':'Present','docstatus':1,'attendance_date':['between', [fr_date,to_date]]})
	cnt_absent=frappe.db.count('Attendance',{'employee':employee.name,'status':'Absent','docstatus':1,'attendance_date':['between', [fr_date,to_date]]})
	cnt_onleave=frappe.db.count('Attendance',{'employee':employee.name,'status':'On Leave','docstatus':1,'attendance_date':['between', [fr_date,to_date]]})
	cnt_halfday=frappe.db.count('Attendance',{'employee':employee.name,'status':'Half Day','docstatus':1,'attendance_date':['between', [fr_date,to_date]]})
	cnt_workfromhome=frappe.db.count('Attendance',{'employee':employee.name,'status':'Work From Home','docstatus':1,'attendance_date':['between', [fr_date,to_date]]})		
	
	attendance.append({"Present":cnt_present+cnt_halfday+cnt_workfromhome})
	attendance.append({"Absent":cnt_absent+cnt_onleave})
	
	if attendance:		
		return {"issuccess": "True","message":attendance}
	else:
		return {
				"issuccess": "False"
				,"reason": ("Attendance Data Not Found ")
			}

@frappe.whitelist()
def salaryslip_data(
	employee,
	month,
	year,
	employee_fieldname="user_id",	
):	
	employee = frappe.db.get_values(
		"Employee",
		{employee_fieldname: employee},
		["name"],
		as_dict=True,
	)	

	if employee:
		employee = employee[0]
	else:
		return {
			"issuccess": "False"
			,"reason": ("No Employee found for the given employee field value. '{}': {}").format(employee_fieldname,employee)
		}

	fr_date = f"{year}-{month:02d}-01"
	last_day = calendar.monthrange(year, month)[1]
	# Create a date string in the format "YYYY-MM-DD" for the last day of the month
	to_date = f"{year}-{month:02d}-{last_day:02d}"

	doc=frappe.get_doc("Salary Slip",{"employee":employee.name,'docstatus':1,'posting_date':['between', [fr_date,to_date]]})

	salaryslip=[]
	salaryslip.append({"Working Days":doc.total_working_days})
	salaryslip.append({"Payment Days":doc.payment_days})
	salaryslip.append({"Absent Days":doc.absent_days})	

	total_earnings=[]
	for i in doc.earnings:
		total_earnings.append({
			"component":i.salary_component,
			"amount":i.amount
		})	

	total_deduction=[]
	for j in doc.deductions:
		total_deduction.append({
			"component":j.salary_component,
			"amount":j.amount
		})

	salaryslip.append({"Earnings":total_earnings})	
	salaryslip.append({"Deduction":total_deduction})			
	salaryslip.append({"Total Allowance":doc.base_gross_pay})
	salaryslip.append({"Total Deduction":doc.base_total_deduction})
	salaryslip.append({"Net Salary":doc.base_net_pay})

	if doc:		
		return {"issuccess": "True","message":salaryslip}
	else:
		return {
				"issuccess": "False"
				,"reason": ("Salary Data Found")
			}

@frappe.whitelist()
def get_tasklist(
		user_id,
		fieldlist,
		status,
):	
	task_Data = frappe.db.sql(f"""
		select {fieldlist}	
		from `tabTask`
		Where 1=1 and _assign LIKE '%{user_id}%'
		and status = '{status}'
		order by creation desc
		""",as_dict=1)
	

	if task_Data:		
		return {"issuccess": "True","message":task_Data}
	else:
		return {
				"issuccess": "False"
				,"reason": ("Task Not Found")
			}

@frappe.whitelist()
def get_task_status(
	employee,
	status = "All",
):	

	task_Claim = []	
	if status == "All":
		task_Claim.append({"status":"Open","count":frappe.db.count('Task',{'status':'Open','_assign':['like', f"%{employee}%"]})})
		task_Claim.append({"status":"Working","count":frappe.db.count('Task',{'status':'Working','_assign':['like', f"%{employee}%"]})})
		task_Claim.append({"status":"Pending Review","count":frappe.db.count('Task',{'status':'Pending Review','_assign':['like', f"%{employee}%"]})})
		task_Claim.append({"status":"Overdue","count":frappe.db.count('Task',{'status':'Overdue','_assign':['like', f"%{employee}%"]})})	
		task_Claim.append({"status":"Template","count":frappe.db.count('Task',{'status':'Template','_assign':['like', f"%{employee}%"]})})	
		task_Claim.append({"status":"Completed","count":frappe.db.count('Task',{'status':'Completed','_assign':['like', f"%{employee}%"]})})	
		task_Claim.append({"status":"Cancelled","count":frappe.db.count('Task',{'status':'Cancelled','_assign':['like', f"%{employee}%"]})})	
	else:
		task_Claim.append({"status":status,"count":frappe.db.count('Task',{'status':status,'_assign':['like', f"%{employee}%"]})})	
	
	if task_Claim:		
		return {"issuccess": "True","message":task_Claim}
	else:
		return {
				"issuccess": "False"
				,"reason": ("Error in Task List ")
			}	

@frappe.whitelist()
def get_leave_types_for_employee(
	user_id,
	user_fieldname="user_id",
):		

	employee = frappe.db.get_values(
		"Employee",
		{user_fieldname: user_id},
		["name"],
		as_dict=True,
	)

	if employee:
		employee = employee[0]
	else:
		return {
			"issuccess": "False"
			,"reason": ("No Employee found for the given employee field value. '{}': {}").format(user_fieldname,user_id)
		}



	leave_types = frappe.get_all(
			"Leave Allocation",
			filters={"employee": employee.name},
			fields=["leave_type"],
			distinct=True,
	)


	leave_doc = frappe.get_all(
			"Leave Type",
			filters={"is_lwp": 1},						
			fields=["name"],
			distinct=True,
	)
	
	for i in leave_doc:
		leave_types.append({"leave_type":i.name})
	
	return leave_types

	if leave_types:		
		return {"issuccess": "True","message":leave_types}
	else:
		return {
				"issuccess": "False"
				,"reason": ("Error in Get Leave Types For Employee ")
			}	

	
 
 
@frappe.whitelist(allow_guest=True)
def get_specified_activities(
	taskname,
	count,
):
    
    
	get_doc = frappe.db.sql(
			f"""
			select a.name act_id,date,detail,cat,c.category,a.status,followup_date,followup_by,followup_priority,activity_by
			,t.name tsk_id,t.subject,t.owner,t.exp_start_date
			from `tabHns Activity` a
			left join `tabTask` t on t.name=a.task
			left join `tabActivity Category` c on c.name=a.cat		
			where t.name = '{taskname}'
			order by a.date desc,a.creation desc
			""",as_dict=1
	)
	if count == 1:
		return {"issuccess": "True","message":len(get_doc)}
	# print("Line 789",get_doc)	

	if get_doc:		
		return {"issuccess": "True","message":get_doc}
	else:
		return {
				"issuccess": "False"
				,"reason": ("Error in Hns Activities")
		}

	
@frappe.whitelist()
def get_hnsactivities(
	user_id="",
	user_fieldname="user_id",
):
	
	if user_id:
	
		get_doc = frappe.db.sql(
			f"""
			select a.name act_id,date,detail,cat,c.category,a.status,followup_date,followup_by,followup_priority,activity_by
			,t.name tsk_id,t.subject,t.owner,t.exp_start_date
			from `tabHns Activity` a
			left join `tabTask` t on t.name=a.task
			left join `tabActivity Category` c on c.name=a.cat
			where a.activity_by = '{user_id}'
			order by a.date desc,a.creation desc
			""",as_dict=1
		)
		print("Line 789",get_doc)
	else:		
		get_doc = frappe.db.sql(
			f"""
			select a.name act_id,date,detail,cat,c.category,a.status,followup_date,followup_by,followup_priority,activity_by
			,t.name tsk_id,t.subject,t.owner,t.exp_start_date
			from `tabHns Activity` a
			left join `tabTask` t on t.name=a.task
			left join `tabActivity Category` c on c.name=a.cat			
			order by a.date desc,a.creation desc
			""",as_dict=1
		)

	

	if get_doc:		
		return {"issuccess": "True","message":get_doc}
	else:
		return {
				"issuccess": "False"
				,"reason": ("Error in Hns Activities")
			}


@frappe.whitelist()
def get_stock(
	item_code,
	warehouse
):
	if item_code and warehouse:
		get_doc = frappe.db.sql(
			f"""
			Select item_code
			,warehouse
			,actual_qty as current_stock
			FROM `tabBin`
			WHERE item_code='{item_code}'
			and warehouse ='{warehouse}'
			""",as_dict=1
		)
	elif item_code:
		get_doc = frappe.db.sql(
			f"""
			Select item_code
			,sum(actual_qty) as current_stock
			FROM `tabBin`
			WHERE item_code='{item_code}'
			GROUP BY item_code
			""",as_dict=1
		)
	elif not item_code:
		return {"status": "False","reason": "Item Code is Mandatory"}

	if get_doc:		
		return {"status": "True","Data":get_doc}
		
	elif not get_doc:
		if item_code and warehouse:
			return {"status": "False","reason": "Item Code {0} : Stock Does Not Exist for Warehouse : {1}".format(item_code,warehouse)}
		elif item_code:
			return {"status": "False","reason": "Stock Does Not Exist for Item Code : {0}".format(item_code)}
		

@frappe.whitelist()
def set_docvalue(
	doctype,
	docname,
	docfield,
):
	try:
		if docfield:			
			doc = frappe.get_doc(doctype,docname)
			doc.update(docfield)
			doc.save()
		else:
			return {"status": "False","remark": "{0} : {1} Field Not Found".format(doctype,docname)}
	except Exception as e:		
		return {"status": "False","remark": "{0} : {1} Record Not Update".format(doctype,docname)}
	finally:
		return {"status": "True","remark": "{0} : {1} Record Update".format(doctype,docname)}
	
@frappe.whitelist()
def data_transfer_export(**args):
	try:
		new_doc = frappe.new_doc("Integration Request")		
		# print("Line 991",type(args),args)
		new_doc.update(args)
		# print("Line 993")		
		new_doc.insert(ignore_permissions=True)
		return {"status": "True","message":"Successfully Export"}
	except Exception as e:
		# return {"status": "False","message":e,"type":type(args),'aa':(args)}
		return {"status": "False","message":e}

@frappe.whitelist()
def data_transfer_map_export(name="",re_export=False):
	filter = {
		"status":"Queued",
		"integration_request_service":"Hns Data Export"
	}

	if re_export:		
		filter['status'] = ['in',['Queued','Failed']]

	if name:
		filter["name"] = name

	save_flag = False
	export_list = frappe.db.get_all("Integration Request",filters=filter,fields=["name","request_id"],order_by='creation')	
	if export_list:
		for i in export_list:
			doc_setting = frappe.get_doc("Hns Data Transfer Setting",i.request_id)
			doc = frappe.get_doc("Integration Request",i.name)
			copy_doc = doc
			copy_doc.integration_request_service = "Hns Data Import"
			copy_doc.name = ""
			copy_doc.status = "Queued"
			copy_doc.output = ""
			copy_doc.error = ""
			if not doc_setting.is_intercompany_transfer:			
				token = doc_setting.get_token()				
				web_usr = doc_setting.web_url()
				# web_usr = doc_setting.website if doc_setting.website[-1] == "/" else doc_setting.website + '/'
				url = f"{web_usr}api/method/hns_common.hns_common.hns_api.data_transfer_export"
				try:
					json_doc = frappe.as_json(copy_doc)
					headers = {
						'Authorization': token,
						'Content-Type': 'application/json',
					}

					response=requests.post(url,data=json_doc,headers=headers)

					if response.status_code == 200:
						frappe.db.set_value("Integration Request",i.name,{"status":"Completed","output":response.text},update_modified=True)
						save_flag = True
					else:
						frappe.db.set_value("Integration Request",i.name,{"status":"Failed","output":response.text})
				except Exception as e:
					frappe.db.set_value("Integration Request",i.name,{"status":"Failed","error":e})
			else:
				try:
					new_doc = frappe.new_doc("Integration Request")
					new_doc.update(frappe.as_json(copy_doc))
					new_doc.insert(ignore_permissions=True)

					frappe.db.set_value("Integration Request",i.name,{"status":"Completed","output":"Successfully Import"})
					save_flag = True
				except Exception as e:
					frappe.db.set_value("Integration Request",i.name,{"status":"Failed","error":e})
		if save_flag:
			return {"status": "True","message":"Successfully Import"}
		else:
			return {"status": "Fale","message":"Data not Import"}
		
@frappe.whitelist()
def ai_file_import(name):

	file_path = get_file_path(name)

	url = "https://aimilexperts.pythonanywhere.com/analyze-image"

	files={'image': open(file_path, 'rb')}

	response = requests.request("POST", url,files=files)

	if response.status_code == 200:
		return {"status": "True","message":response.text}
	else:
		return {"status": "False","message":response.text}
	
@frappe.whitelist()
def add_atten(
	employee,
	time,
	log_type="",
	device_id="",
	device_name=""
):
	try:

		if employee and time:			
			emp = frappe.db.get_values("Employee",{"attendance_device_id": employee},["name","default_shift","employee_name"],as_dict=True)
			if emp:
				emp = emp[0]
			else:
				return {"status": "False","message":"Employee Not Link"}
			
			new_doc = frappe.new_doc("Employee Checkin")
			new_doc.employee = emp.name
			new_doc.employee_name = emp.employee_name
			new_doc.shift = emp.default_shift
			new_doc.time = time
			new_doc.log_type = log_type
			new_doc.device_id = device_id
			new_doc.custom_biometric_device_name = device_name			
			new_doc.insert(ignore_permissions=True)
			return {"status": "True","message":"Attendance Successfully Export","id":new_doc.name}
		else:
			return {"status": "False","message":"Please Enter Employee ID"}
	except Exception as e:
		return {"status": "False","message":e}

@frappe.whitelist()
def gen_issue():
	if isinstance(frappe.request.data, bytes):
		raw_data = frappe.request.data.decode("utf-8")    
	frappe.log_error("HNS API Issue Generation 1032 ",raw_data)
	# Parse JSON string → Python dict
	try:
		data = json.loads(raw_data) or {}
		frappe.log_error("HNS API Issue Generation 1036 ",data)
	except Exception as e:
		frappe.log_error("HNS API Issue Generation 1038 ",e)
		frappe.throw(f"Invalid JSON: {str(e)}")
  
@frappe.whitelist()
def origon_respons():
	if isinstance(frappe.request.data, bytes):
		raw_data = frappe.request.data.decode("utf-8")
		
		# Parse JSON string → Python dict
		try:
			data = json.loads(raw_data) or {}
			frappe.log_error("HNS API Origon Response 1055 ",data)
			return data
		except Exception as e:
			frappe.throw(f"Invalid JSON: {str(e)}")
   
   
# @frappe.whitelist()
# def set_live_weight(device_id, weight):
#     key = f"live_weight:{device_id}"
#     weight = float(weight)
#     frappe.cache().setex(key, 5, weight)
#     return {"status": "ok"}

# import frappe

@frappe.whitelist(allow_guest=True)
def set_live_weight(device_id, weight):

    frappe.cache().set_value(f"live_weight:{device_id}", weight)
    # key = f"live_weight:{device_id}"
    # frappe.cache().setex(key, 5, weight)
    frappe.publish_realtime(
        event="live_weight_update",
        message={
            "device_id": device_id,
            "weight": weight
        }
    )

    return {"status": "ok"}

@frappe.whitelist()
def get_live_weight(device_id):
    value = frappe.cache().get(f"live_weight:{device_id}")
    return float(value) if value is not None else None

