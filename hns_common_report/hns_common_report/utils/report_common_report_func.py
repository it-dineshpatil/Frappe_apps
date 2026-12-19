import frappe
from frappe import _
from frappe.utils import date_diff, now_datetime, getdate, get_datetime, to_timedelta, today, add_to_date, get_first_day, get_last_day, get_quarter_start, time_diff_in_hours, time_diff_in_seconds, add_days
from datetime import datetime, timedelta
from frappe.model.naming import has_custom_parser,determine_consecutive_week_number
import frappe.utils
from erpnext.stock.doctype.batch.batch import get_batch_qty
from frappe.utils.data import get_time
from hns_common_report.hns_common_reports.doctype.hns_report_choice_details.hns_report_choice_details import multikeysort,date_formate_strftime,get_aging_col
from operator import itemgetter
import json
import pandas as pd

class hns_common_report_fun:
    def get_current_stock(item_id, warehouse, batch_no=None):
        current_stock = 0
        if item_id and warehouse:
            bin_filter = {
                'item_code' : item_id,
                'warehouse' : warehouse
            }
            if batch_no:
                current_stock = get_batch_qty(
                    item_code=item_id,
                    batch_no= batch_no,
                    warehouse=warehouse,
                    for_stock_levels=False
                )
            elif frappe.db.exists("Bin", bin_filter):
                current_stock = frappe.db.get_value("Bin", bin_filter, "actual_qty")
        return current_stock
                
    def get_series_number(self):
        doc = self
        series_name=""
        _sentinel = object()    
        naming_series = self.naming_series
        parts=naming_series.split('.')     
        today = now_datetime()    
        
        for e in parts:
            if not e:
                continue
            if e == "YY":
                series_name += today.strftime("%y")
            elif e == "MM":
                series_name += today.strftime("%m")
            elif e == "DD":
                series_name += today.strftime("%d")
            elif e == "YYYY":
                series_name += today.strftime("%Y")
            elif e == "WW":
                series_name += determine_consecutive_week_number(today)
            elif e == "timestamp":
                series_name += str(today)
            elif doc and (e.startswith("{") or doc.get(e, _sentinel) is not _sentinel):
                e = e.replace("{", "").replace("}", "")
                if doc.get(e):
                    series_name += doc.get(e)
            elif method := has_custom_parser(e):
                series_name += frappe.get_attr(method[0])(doc, e)
            elif not e.startswith("#"):
                series_name += e

        return series_name
    
    def create_cols(fld_name,fld_label,fld_type,align,width,precision=2,fld_opt=''): 
        tmp_columns = [
            {
                'fieldname': fld_name,
                'label': _(fld_label),
                'fieldtype': fld_type,
                'align': align,
                'width': width,
                'options':fld_opt,
                'precision': precision
            },
        ]
        return tmp_columns
#=== 13/10/2026
    #Special Password System by Akb ==================================
    def spl_pass():
        mprefix = ""
        mdate = frappe.utils.now()
        mmonth = frappe.db.sql(f"select month(NOW())",as_list=1)[0][0];
        mmonth_2digi = frappe.db.sql(f"select DATE_FORMAT(CURDATE(), '%m')",as_list=1)[0][0];
        myear_1digi = frappe.db.sql(f"select right(DATE_FORMAT(CURDATE(), '%y'),1)",as_list=1)[0][0];
        mdt = frappe.db.sql(f"select DATE_FORMAT(CURDATE(), '%d')",as_list=1)[0][0];
        
        if mmonth == 1 :
            mprefix = "Maka" # Makar Sankranti
        if mmonth == 2 :    
            mprefix = "Vasa" # Vasant Panchami
        if mmonth == 3 :    
            mprefix = "Holi" # Holi 
        if mmonth == 4 :    
            mprefix = "Good" # Good Friday 
        if mmonth == 5 :    
            mprefix = "Budd" # Buddha Purnima
        if mmonth == 6 :    
            mprefix = "Gang" # Ganga Dussehra  from chat gpt
        if mmonth == 7 :    
            mprefix = "Rath" # Rath Yatra   
        if mmonth == 8 :    
            mprefix = "Inde" # Independence Day 
        if mmonth == 9 :    
            mprefix = "Gane" # Ganesh Chaturthi     
        if mmonth == 10 :    
            mprefix = "Duss" # Dussehra     
        if mmonth == 11 :    
            mprefix = "Diwa" # Diwali         
        if mmonth == 12 :    
            mprefix = "Chri" #  Christmas   
        mpas = mprefix+mmonth_2digi+myear_1digi+mdt  
        return mpas
#---    
    def cstr(number,decimals=0,mode='in'):
        other_groups=2
        if mode=='us':
            other_groups=3
        int_num = int(number)
        deci_str=''
        last=''
        if decimals>0 and '.' in str(number):
            deci_str = str(number).split('.')[1]
            if len(deci_str)<decimals:
                deci_str=deci_str+'000000000'
            deci_str = '.'+deci_str[:decimals]
        num_str = str(int_num)
        reversed_str = num_str[::-1]
        #--------  
        if len(reversed_str)>3 :
            last=reversed_str[:3]
            last=last[::-1]
            #----- 
            front=reversed_str[3:]
            count = 0
            comma_separated=''
            for char in front :
                comma_separated = comma_separated+char
                count = count+ 1
                if count % other_groups == 0 and count != len(front):
                    comma_separated = comma_separated+','
            tmp =  comma_separated[::-1] 
            tmp = tmp+','+last+deci_str
        else  : 
            comma_separated = reversed_str
            tmp =  comma_separated[::-1] +deci_str
        #-------
        return  tmp		
    
    def hns_cstr(num,deci,mode='plain') : 
        num=float(num)
        bold_on=''
        bold_off = '' 
        if '~bold' in mode :
            mode = mode.split('~')[0]
            bold_on = '<b>'
            bold_off = '</b>'
        #----- 
        if mode == 'plain' :
            retval = f"{num:.{deci}f}"
        elif mode == 'comma' :
            retval = f"{num:,.{deci}f}"
        elif mode == 'zero' :
            num = int(num)
            retval = f"{num:0{deci}d}"
        #---- 
        return bold_on+retval+bold_off
        #----- 

    def hns_add_2_date(mdate, add_days):
        mdate = f"{mdate}"
        sql = "SELECT DATE_ADD('"+mdate+"', INTERVAL "+str(add_days)+"  DAY) as cur_date "
        raw_data = frappe.db.sql(sql, as_list=True)
        retval = raw_data[0]
        retval = retval[0]
        return retval	

    def hns_date_2_fmtdate(mdate,mode):		 
        if mode == 'ddmmmyyyy' :
            mfmt = '%d-%b-%Y'
        elif mode == 'ddmmmyy' : 
            mfmt = '%d-%b-%y'
        elif mode == 'ddmmmyyddd' : 
            mfmt = '%d-%b-%y-%a'
        #---- 
        sql = f"select date_format('{mdate}' , '{mfmt}' ) as cur_date"
        data = frappe.db.sql(sql,as_dict=True)
        for row in data : 
            tmp = row.get('cur_date')
            break
        retval = tmp
        return retval

    def spl_period(mode):
        #=====================================
        # valid modes : ytd,current month,previous month,today,yesterday,last 365 days,last 30 days,last 7 days
        #=====================================
        mode = mode.lower()
        mdays = 0
        if mode  == 'ytd'  : 
            mtoday = f"{today()}"
            cmon = mtoday[5:7]
            cyear = mtoday[0:4]
            mmonth = int(cmon)
            myer = int(cyear)             
            if mmonth>=1 and mmonth <=3 : 
                fdat = str(myer-1)+'-04-01' 
            else :
                fdat = str(myer)+'-04-01'                 
            #---- 
            tdat = today()  
        elif mode == 'today' : 
            fdat = today()
            tdat=fdat
        elif mode == 'yesterday' : 
            mdays = -1      
            mtoday = today()
            fdat=add_to_date(mtoday,days=-1)
            tdat=fdat

        elif mode == 'last 90 days' : 
            mdays = -90      
            mtoday = today()
            fdat=add_to_date(mtoday,days=-90)
            tdat=today()

        elif mode  == 'as of now'  : 
            fdat = '1900-01-01'
            tdat = today()   
        elif mode  == 'previous month'  : 
            #---- 
            mtoday = today()
            fdat = get_first_day(mtoday,d_months=-1)
            tdat = get_last_day(fdat)
            #---- 
        elif mode == 'current month' : 
            mtoday = today()
            fdat = get_first_day(mtoday)
            tdat = today() 
        elif mode == 'current quarter' : 
            mtoday = today()
            fdat = get_quarter_start(mtoday)
            tdat = today() 
        elif mode == 'previous quarter' : 
            mtoday = today()
            current_fdat = get_quarter_start(mtoday)
            tdat = add_to_date(current_fdat,days=-1)
            fdat = get_quarter_start(tdat)
        else :
            if mode == 'last 365 days':
                mdays = -365
            elif mode == 'last 30 days': 
                mdays = -30
            elif mode == 'last 7 days': 
                mdays = -6
            #----- 
            # tdat = today()
            # fdat=add_to_date(tdat,days=mdays)
            tdat = add_to_date(today(),days=-1) 
            fdat=add_to_date(tdat,days=mdays)
            #--------- 
        return fdat,tdat

    def hns_numeric(func_val,func_mode=''):
        #========================================
        # Version : 14 Jun 24
        # incorporated - in valid characters
        #========================================
        retval =  0 if func_val is None  else func_val
        retval = f"{retval}"
        valid_number = 1
        i=0
        while i<len(retval):
            if retval[i] not in '-0123456789.'  :
                valid_number = 0
                break
            i = i+1
        #----- 
        if retval.isnumeric():  
            retval =   float(retval)
        elif retval== '' :
            retval = 0
        elif valid_number== 1 :
            retval =   float(retval)
        else :
            retval = 0 
            
            
        return retval
    
    def data_validate(dt,field):        
        ret = 0
        if dt.get(field):            
            if type(dt.get(field)) in [float,int]:
                ret = dt.get(field)
        return ret
    
    def hns_today(mode='date') :       
        if mode == 'now'  :
            sql = "select now() as cur_date"
        elif mode == 'now_formatted' :
            sql = "select date_format(now(),'%d-%b-%y %H:%i') as cur_date"
        elif mode == 'date_ddmmmyy' :
            sql = "select date_format(curdate(),'%d-%b-%y') as cur_date"
        else  :
            sql = "select curdate() as cur_date"
        #----------- 
        raw_data = frappe.db.sql(sql, as_dict=True)
        for row in raw_data :
            tmp = row.get('cur_date')
            break
        retval3 = f"{tmp}"
        return retval3
    
    def hns_prev_n_days(date=None, days=1, holiday_list=None, mode=None):
        loop_idx = 1
        considered_dates = []
        if not date:
            date = getdate()
        else:
            date = getdate(date)

        if days == 0:
            base_date = date
            considered_dates.append(base_date)
        else:
            base_date = date - timedelta(days=1)

        previous_date = date

        if not holiday_list and frappe.db.count('Holiday List') > 0:
            holiday_lists = frappe.db.get_all("Holiday List", limit=1)
            holiday_list = holiday_lists[0].name

        while loop_idx <= days:
            previous_date = date - timedelta(days=1)
            holday_date = previous_date + timedelta(days=1)

            if frappe.db.exists("Holiday", {
                'parent' : holiday_list,
                'holiday_date' : previous_date
            }):
                previous_date = previous_date - timedelta(days=1)
            else:
                if holday_date not in considered_dates and holday_date != base_date and holday_date < base_date:
                    considered_dates.append(holday_date)

                if len(considered_dates) < days:
                    considered_dates.append(previous_date)

                loop_idx += 1
                
            date = previous_date
            if loop_idx == days and len(considered_dates) == days:
                break

        first_date = considered_dates[days-1]

        return base_date, first_date, considered_dates

    def hns_emp_checkin_summary(from_date, upto_date, department=None, employee=None,employee_flt={}):
        if not from_date and not upto_date:
            return
        else:
            from_date = getdate(str(from_date))
            upto_date = getdate(str(upto_date))
            valid_date = from_date

            employee_filter = {}
            employee_fields = [
                "name", "employee_name",
                "date_of_joining", "relieving_date",
                "default_shift", "holiday_list"
            ]
            
            employee_filter['status'] = "Active"
            
            if employee:
                employee_filter['name'] = employee
            elif department:
                employee_filter['department'] = department
                
            if employee_flt:
                employee_filter.update(employee_flt)

            employee_list = frappe.db.get_all("Employee", filters=employee_filter, fields=employee_fields)
            active_employees = []

            # while valid_date <= upto_date:
            #     for emp in employee_list:
            #         if valid_date >= emp.date_of_joining:
            #             if (emp.relieving_date and emp.relieving_date > valid_date) or not emp.relieving_date:
            #                 active_employees.append({
            #                     emp.name : valid_date
            #                 })
            #     valid_date += timedelta(days=1)
            # print("Line no 351 : ", active_employees)

            for valid_date in get_date_range(valid_date, upto_date):
                for emp in employee_list:
                    if valid_date >= emp.date_of_joining:
                        if (emp.relieving_date and emp.relieving_date > valid_date) or not emp.relieving_date:
                            active_employees.append({
                                emp.name: valid_date
                            })

            # print("Line no 361 : ", active_employees)

            emp_shift = dict(frappe.db.get_all("Employee", filters=employee_filter, fields=["name", "default_shift"],as_list=1))
            # print("line 412",emp_shift)
            if active_employees:
                for record in active_employees:
                    key_employee = next(iter(record))
                    # print("line 416",key_employee)
                    mPayroll_Cat = frappe.get_cached_value("Employee",key_employee,"custom_payroll_category")
                    late_policy = dict(frappe.db.get_all("Hns Payroll Penalty Detail", filters={"parent":mPayroll_Cat}, fields=["penalty_base", "name"],as_list=1))                    
                    key_date = record[key_employee]
                    record['shift'] = emp_shift.get(key_employee) if emp_shift.get(key_employee) else ""
                    record['log_type'] = None
                    summary_datetime = f"{key_date} {to_timedelta('00:00:00')}"
                    record['first_in_datetime'] = get_datetime(str(summary_datetime))
                    record['first_in'] = to_timedelta('00:00:00')
                    record['last_out_datetime'] = get_datetime(str(summary_datetime))
                    record['last_out'] = to_timedelta('00:00:00')
                    record['late_in'] = 0
                    record['early_out'] = 0
                    record['short_min'] = 0
                    record['present_hours'] = 0
                    record['actual_overtime_hours'] = 0
                    record['is_absent'] = 1
                    record['in_ar_reason'] = ''
                    record['out_ar_reason'] = ''
                    record['ar_approve'] = 0
                    record['in_ar_reason_category'] = ''
                    record['out_ar_reason_category'] = ''
                    
                    shift_time_in_hours=0
                    # print("line 440",key_date)
                    emp_che_det = frappe.db.get_value("Employee Checkin", {
                        'employee': key_employee,
                        'custom_punch_date': key_date,
                        'custom_hns_log_type': "First In",
                        'custom_is_cancel': 0,
                    }, [
                        "time", "shift",
                        "shift_actual_start", "shift_actual_end",
                        "shift_start","shift_end"
                    ], as_dict=1)
                    # print("line 449",emp_che_det)
                    # 'custom_punch_date': key_date,
                    # if not emp_che_det:
                    #     continue
                                            
                    if emp_che_det and frappe.db.exists("Employee Checkin", {
                        'employee': key_employee,
                        'time': ("between", [emp_che_det.shift_actual_start, emp_che_det.shift_actual_end]),
                        'custom_hns_log_type': "First In",
                        'custom_is_cancel': 0, 
                    }):
                        # print("line 460")
                        # 'custom_punch_date': key_date,
                        first_in_details = frappe.db.get_value("Employee Checkin", {
                            'employee': key_employee,                                                        
                            "time": ("between", [emp_che_det.shift_actual_start, emp_che_det.shift_actual_end]),
                            'custom_hns_log_type': "First In",
                            'custom_is_cancel': 0, 
                        }, [
                            "time", "shift",
                            "custom_late_in_mins", "custom_punch_time",
                            "shift_start","shift_end","custom_ar_reason","custom_ar_approve","custom_ar_reason_category"
                        ], as_dict=1)
                        # print("Line no 469 : ", first_in_details)

                        shift_time_in_hours = time_diff_in_hours(first_in_details.shift_end, first_in_details.shift_start)
                        shift_time_in_min = round(float(time_diff_in_seconds(first_in_details.shift_end, first_in_details.shift_start))/60)

                        # print("Line no 447411 : ", shift_time_in_hours)
                        # print("Line no 475 : ", shift_time_in_min)
                        
                        record['first_in'] = first_in_details.custom_punch_time if first_in_details.custom_punch_time else record['first_in']
                        record['first_in_datetime'] = first_in_details.time
                        record['late_in'] = first_in_details.custom_late_in_mins 
                        record['in_ar_reason'] = first_in_details.custom_ar_reason if first_in_details.custom_ar_reason else record['in_ar_reason']
                        record['in_ar_reason_category'] = first_in_details.custom_ar_reason_category if first_in_details.custom_ar_reason_category else record['in_ar_reason_category']
                        record["ar_approve"] = first_in_details.custom_ar_approve or 0
                        mapply_deduction = frappe.get_cached_value("Hns Payroll Penalty Detail",late_policy.get("Late In"),"apply_deduction")
                        if late_policy and mapply_deduction:
                            mthreshold_minutes = frappe.get_cached_value("Hns Payroll Penalty Detail",late_policy.get("Late In"),"threshold_minutes")                            
                            if mthreshold_minutes and record['late_in'] < mthreshold_minutes:
                                record['late_in'] = 0
                            
                        record['shift'] = first_in_details.shift
                        record['log_type'] = "NA"
                        record['is_absent'] = 0
                        
                        # print("Line no 493 : ", record)

                        shift_details = frappe.db.get_value(
                            "Shift Type", first_in_details.shift, ["start_time", "end_time"], as_dict=1
                        )
                        # print("Line no 498 : ", shift_details)
                        if shift_details.start_time > shift_details.end_time:
                            out_date = add_days(key_date, 1)
                        else:
                            out_date = key_date

                        # 'custom_punch_date': out_date,
                        if frappe.db.exists("Employee Checkin",{
                            'employee': key_employee,                            
                            "time": ("between", [emp_che_det.shift_actual_start, emp_che_det.shift_actual_end]),
                            'custom_hns_log_type': "Last Out",
                            'custom_is_cancel': 0, 					
                        }):
                            # 'custom_punch_date': out_date,
                            last_out_details = frappe.db.get_value("Employee Checkin", {
                                'employee': key_employee,
                                "time": ("between", [emp_che_det.shift_actual_start, emp_che_det.shift_actual_end]),
                                'custom_hns_log_type': "Last Out",
                                'custom_is_cancel': 0, 
                            }, [
                                "time","custom_delta_mins", "custom_punch_time",
                                "custom_late_in_mins","custom_early_out_mins",
                                "custom_present_mins","custom_present_hours","custom_ar_reason","custom_ar_approve","custom_ar_reason_category"
                            ], as_dict=1)

                            record['last_out'] = last_out_details.custom_punch_time if last_out_details.custom_punch_time else to_timedelta('00:00:00')
                            mapply_deduction = frappe.get_cached_value("Hns Payroll Penalty Detail",late_policy.get("Late In"),"apply_deduction")
                            record['early_out'] = last_out_details.custom_early_out_mins if last_out_details.custom_early_out_mins else 0                          
                            record['out_ar_reason'] = last_out_details.custom_ar_reason if last_out_details.custom_ar_reason else record['out_ar_reason']
                            record['out_ar_reason_category'] = last_out_details.custom_ar_reason_category if last_out_details.custom_ar_reason_category else record['out_ar_reason_category']
                            record["ar_approve"] = (
                                1 if (record.get("ar_approve") == 1 or last_out_details.custom_ar_approve == 1)
                                else 0
                            )
                            if late_policy and mapply_deduction:
                                mthreshold_minutes = frappe.get_cached_value("Hns Payroll Penalty Detail",late_policy.get("Early Out"),"threshold_minutes")                            
                                if mthreshold_minutes and record['early_out'] < mthreshold_minutes:
                                    record['early_out'] = 0
                            record['early_out'] = 0 if record['early_out']<0 else record['early_out']
                            record['last_out_datetime'] = last_out_details.time
                            record['short_min'] = shift_time_in_min - last_out_details.custom_present_mins
                            
                            if late_policy and late_policy.get("Late In") and late_policy.get("Early Out"):
                                record['short_min'] = 0
                                
                            record['log_type'] = "Present"

                            if last_out_details.custom_present_hours > shift_time_in_hours:
                                record['present_hours'] = shift_time_in_hours
                                record['actual_overtime_hours'] = last_out_details.custom_present_hours - shift_time_in_hours
                            else:
                                record['present_hours'] = last_out_details.custom_present_hours
                                record['actual_overtime_hours'] =  0
                    # print("line 551")
                    Employee_Checking_ID = frappe.db.get_value("Hns Employee Checkin Summary",{
                                'employee_code': key_employee,
                                'date': key_date
                            }, pluck="name")
                    # print("line 555",Employee_Checking_ID)
                    # if not frappe.db.exists("Hns Employee Checkin Summary",{
                    #     'employee_code': key_employee,
                    #     'date': key_date
                    # }):
                    present_hours = record.get('present_hours')
                    if not Employee_Checking_ID:                        
                        summary_doc = frappe.new_doc("Hns Employee Checkin Summary")
                    else:
                        summary_doc = frappe.get_doc("Hns Employee Checkin Summary",Employee_Checking_ID)
                    
                        ##### 30-06-2025 Panelty Calculation (Round Off) #####
                        # print("Line No 510 : ",mPayroll_Cat)
                        pdoc = frappe.get_all("Hns Payroll Penalty Detail", {"parent":mPayroll_Cat}, ["penalty_base", "threshold_minutes"])
                        emp_first_in = get_time(record.get('first_in_datetime'))
                        emp_late_out = get_time(record.get('last_out_datetime'))
                        # print("line 572",record.get('shift'))
                        shift_details = frappe.db.get_value(
                            "Shift Type", record.get('shift'), ["start_time", "end_time"], as_dict=1
                        )
                        # print("line 576",shift_details)
                        if shift_details:
                            shift_start_time_obj = final_start_time = (datetime.min + shift_details.start_time).time()
                            shift_end_time_obj = final_end_time = (datetime.min + shift_details.end_time).time()
                            # print("line 579",shift_start_time_obj)
                            # print("line 580",shift_end_time_obj)
                        else:
                            shift_start_time_obj = final_start_time = frappe.utils.get_time("00:00:00")
                            shift_end_time_obj = final_end_time = frappe.utils.get_time("00:00:00")
                        # print("Line no 581 : ", pdoc)
                        if pdoc:
                            for n in pdoc:
                                if n.penalty_base == "Late In":
                                    dt = datetime.combine(datetime.today(), shift_start_time_obj) + timedelta(minutes=n.threshold_minutes)
                                    final_start_time = dt.time()
                                    # final_start_time = get_time(add_to_date(shift_start_time, minutes=int(n.threshold_minutes)))
                                if n.penalty_base == "Early Out":
                                    dt = datetime.combine(datetime.today(), shift_end_time_obj) - timedelta(minutes=n.threshold_minutes)
                                    final_end_time = dt.time()
                                    # final_end_time = get_time(add_to_date(shift_end_time, minutes=int(-n.threshold_minutes)))
                                # else:
                                #     final_start_time = shift_start_time_obj
                                #     final_end_time = shift_end_time_obj
                        else:
                            final_start_time = shift_start_time_obj
                            final_end_time = shift_end_time_obj
                        
                        if emp_first_in <= final_start_time and emp_late_out >= final_end_time:
                            present_hours = abs(shift_time_in_hours)
                        else:
                            present_hours = time_diff_in_hours(str(record.get('last_out_datetime')), str(record.get('first_in_datetime')))
                        
                        # if final_start_time <= emp_first_in and final_end_time >= emp_late_out:
                        #     present_hours = abs(shift_time_in_hours)
                        # else:
                        #     present_hours = time_diff_in_hours(str(record.get('last_out_datetime')), str(record.get('first_in_datetime')))
                    
                    # print("Line no 547 : ", present_hours)
                    # if not present_hours:
                    #     record.get('present_hours')
                    ##### 30-06-2025 Panelty Calculation (Round Off) End #####
                        
                    summary_doc.employee_code = key_employee
                    summary_doc.date = key_date
                    summary_doc.shift = record.get('shift')
                    summary_doc.log_type = record.get('log_type')
                    summary_doc.first_in_datetime = record.get('first_in_datetime')
                    summary_doc.first_in = record.get('first_in')
                    summary_doc.in_ar_reason = record.get('in_ar_reason')
                    summary_doc.in_ar_reason_category = record.get('in_ar_reason_category')
                    summary_doc.late_in = record.get('late_in')
                    summary_doc.last_out_datetime = record.get('last_out_datetime')
                    summary_doc.last_out = record.get('last_out')
                    summary_doc.out_ar_reason = record.get('out_ar_reason')
                    summary_doc.out_ar_reason_category = record.get('out_ar_reason_category')
                    summary_doc.early_out = record.get('early_out')
                    summary_doc.short_min = record.get('short_min')
                    summary_doc.ar_approve = record.get("ar_approve", 0)
                    # summary_doc.present_hours = record.get('present_hours')
                    summary_doc.present_hours = present_hours
                    summary_doc.actual_overtime_hours = record.get('actual_overtime_hours')
                    summary_doc.is_absent = record.get('is_absent')
                    summary_doc.based_on_hns_standard = 0
                    # summary_doc.actual_present_hours = frappe.utils.flt(record.get('present_hours')) + frappe.utils.flt(record.get('actual_overtime_hours'))
                    summary_doc.actual_present_hours = frappe.utils.flt(present_hours) + frappe.utils.flt(record.get('actual_overtime_hours'))
                    summary_doc.save()
                    frappe.db.commit()
                    frappe.db.set_value(summary_doc.doctype, summary_doc.name, "based_on_hns_standard", 1, update_modified=False)
                    # else:
                    #     record.pop(key_employee)
                    #     update_fields = ""
                    #     record['based_on_hns_standard'] = 1
                    #     record['first_in'] = get_time(record.get('first_in_datetime'))
                    #     record['last_out'] = get_time(record.get('last_out_datetime'))

                    #     if not record.get('log_type'):
                    #         existing_record = frappe.db.get_value("Hns Employee Checkin Summary",{
                    #             'employee_code': key_employee,
                    #             'date': key_date
                    #         }, ['log_type', "is_holiday"], as_dict=1)
                    #         record['log_type'] = existing_record.log_type
                    #         if existing_record.is_holiday == 1:
                    #             record['actual_overtime_hours'] = record['present_hours']

                    #     for field, field_value in record.items():
                    #         if not update_fields:
                    #             update_fields += f" {field}='{field_value}'"
                    #         else:
                    #             update_fields += f" ,{field}='{field_value}'"

                    #     update_query = f"""UPDATE `tabHns Employee Checkin Summary`
                    #                         SET {update_fields}
                    #                         WHERE employee_code='{key_employee}'
                    #                         and date='{key_date}'
                    #                     """
                    #     # print("Line 576:", update_query)
                    #     frappe.db.sql(update_query)
                    #     frappe.db.commit()
                        
    def hns_sort_data(data, columns):
        return multikeysort(data, columns)


    def pivot_col_merge(col,month_fmt_chg = {}):
        # print("Line 549",col,type(col),month_fmt_chg)
        if isinstance(col,tuple):
            if len(col)>1 and col[1]:
                col = f"{hns_common_report_fun.month_fmt_change(col[1],month_fmt_chg)}_{col[0]}"
            else:
                col = f"{hns_common_report_fun.month_fmt_change(col[0],month_fmt_chg)}"
        elif isinstance(col,float) or isinstance(col,int):
            col = f"{frappe.utils.cstr(col)}"
        else:
            col = f"{hns_common_report_fun.month_fmt_change(col,month_fmt_chg)}"
        return col.lower() if col else ""
    
    def month_fmt_change(col,month_fmt_chg):
        if month_fmt_chg and month_fmt_chg.get(col):
            return month_fmt_chg.get(col)
        else:
            return col
        
    def gen_pivot_column(fieldname,lable,field_type="Float"):
        total_field = {
                'fieldname': fieldname.replace("^^", "_").lower(),
                'id': fieldname.replace("^^", "_").lower(),
                'label': lable.replace("^^", "~").upper(),
                'fieldtype': field_type or "Float",
                'ar_index':0,
                "precision":2 if (field_type or "Float") else 0,
                "align":"right",
                "width":120
            }
        return total_field    
    
    
    def pivot_date_merge(col,mchange_format,mpivot_date_format):
        # print("Line 635",col,mchange_format)
        sr = 1
        if col == "Total":
            mformat = "Total"
        else:
            mformat = ""                
            for a in mchange_format:             					
                mfmt = date_formate_strftime(mpivot_date_format.get(a))
                # print("Line 643",mfmt,col,len(col),isinstance(col,str))
                if len(col) > 0 and not isinstance(col,str):
                    mformat += col[0]
                    mformat += "_"
                # print("Line 645",col,col[sr],type(col[sr]),mfmt)
                if mfmt:
                    mdat = col if isinstance(col,str) and len(mchange_format) == 1 else col[sr]                    
                    if mdat == "Total":
                        mformat += mdat
                        return mformat
                    # print("Line 649",mdat,type(mdat))                    
                    mdat = getdate(mdat)
                    # print("Line 651",mdat,type(mdat))
                    mformat += f"{mdat.strftime(mfmt)}"
                else:
                    mformat += f"{col}" if sr == 1 and len(mchange_format) == 1 else f"{col[sr].strftime(mfmt)}"
                sr +=1
        # print("Line 656",mformat)
        return mformat
    
    # def pivot_date_descending(pivot_data,pd):
    #     if 'Total' in pivot_data.columns:
    #         total_col = pivot_data['Total']
    #         date_cols = pivot_data.drop(columns='Total')
            
    #         # Sort date columns descending
    #         date_cols = date_cols[sorted(date_cols.columns, reverse=True)]
            
    #         # Re-attach 'Total'
    #         return pd.concat([date_cols, total_col], axis=1)
    #     else:
    #         # Sort all columns descending
    #         return pivot_data[sorted(pivot_data.columns, reverse=True)]        
                    
    def flt_match_condition(value, operator, target):
        if operator == "=":
            return value == target
        if operator == "!=":
            return value != target
        if operator == ">":
            return value > target
        if operator == "<":
            return value < target
        if operator == ">=":
            return value >= target
        if operator == "<=":
            return value <= target        
        if operator == "in":
            return value in target
        if operator == "not in":
            return value not in target
        if operator == "like":
            return target.lower() in str(value).lower()
        if operator == "not like":
            return target.lower() not in str(value).lower()
        return True
    
    def apply_custom_filters(data, custom_filters):
        
        filtered_data = list(
            filter(
                lambda d: all(
                    hns_common_report_fun.flt_match_condition(d.get(field), op, val)
                    for field, (op, val) in custom_filters.items()
                ),
                data
            )
        )
        
        return filtered_data
    

    def add_running_total(
        df,
        running_base_field,
        running_col_name="running_total",
        group_cols=None,
    ):

        """
        Build running total with dynamic multi-column grouping,   

        running_base_field : which field's values get accumulated (e.g. "amt", "debit", "balance")
        running_col_name   : what to call the resulting running-total column in the output
                            (e.g. "running_total", "running_balance", "cum_amt")
        """

        if df.empty:
            return []

        if running_base_field not in df.columns:
            raise ValueError(f"running_base_field '{running_base_field}' not found in data columns: {list(df.columns)}")

        # Normalize group_cols to a list
        if not group_cols:
            group_list = []
            
        elif isinstance(group_cols, str):
            group_list = [group_cols]
            
        else:
            group_list = list(group_cols)       

        if group_list:
            df[running_col_name] = df.groupby(group_list)[running_base_field].cumsum()
        else:
            df[running_col_name] = df[running_base_field].cumsum()
    
        return df    
        
   
        
    def add_aging_field(
        df,
        aging_range,
        value_field_for_aging,
        date_field_for_aging,
        aging_days_field="",
        reference_date=None,
        aging_prefix=""
    ):
        if df.empty:
            return []

        if aging_days_field:
            _days_field = aging_days_field
        else:            
            df[date_field_for_aging] = pd.to_datetime(df[date_field_for_aging])            
            _days_field = "_aging_days"
            ref_date = pd.Timestamp(reference_date) if reference_date and reference_date != "Today"  else pd.Timestamp(datetime.now().date())
            df[_days_field] = (ref_date - df[date_field_for_aging]).dt.days


        labels,bins = get_aging_col(aging_range,aging_prefix)       
        df["_aging_bucket_calc"] = pd.cut(df[_days_field], bins=bins, labels=labels)
        df["_aging_bucket_calc"] = df["_aging_bucket_calc"].astype(str)

        if value_field_for_aging not in df.columns:
            raise ValueError(f"aging_total_field '{value_field_for_aging}' not found in columns: {list(df.columns)}")


        bucket_cols = []
        for label in labels:
            # print("824",label)
            col_name = f"{label}"
            df[col_name] = df.apply(
                lambda row: row[value_field_for_aging] if row["_aging_bucket_calc"] == label else 0,
                axis=1
            )
            bucket_cols.append(col_name)
               
                
        df = df.drop(columns=["_aging_bucket_calc"])
        
        if not aging_days_field:
            df[date_field_for_aging] = df[date_field_for_aging].dt.strftime("%Y-%m-%d")

        return df
    

    

@frappe.whitelist()
def validate_allow_user(party,party_type):
    allow_user_list = frappe.db.get_all(
        "Multi User", 
        filters={"parenttype":party_type,"parent": party}, 
        pluck="user"
    )
    if allow_user_list:
        if frappe.session.user not in allow_user_list:  
            return False
    return True

def get_date_range(start_date: str, end_date: str) -> list[str]:
	"""returns list of dates between start and end dates"""
	no_of_days = date_diff(end_date, start_date) + 1
	return [add_days(start_date, i) for i in range(no_of_days)]


