# Import the necessary modules
import frappe

@frappe.whitelist()
def report_grp_subgrp(report_data,mode,grp_fld,subgrp_fld,main_fld,tot_fld1='',tot_fld2='',tot_fld3='',tot_fld4='',tot_fld5='',tot_fld6='',tot_fld7='',tot_fld8='',tot_fld9='',tot_fld10='')  :  #--- modes : 'separate_grp_column'/'merged_grp_column'
    #-----
    row_num=1
    for row in report_data : 
        row.update({'sort_order':f"{row_num:0{4}}f"  })  
        row_num =row_num+1
    #-----
    ogrp_head='~~~'
    tot1 = 0
    tot2 = tot3 = tot4=tot5=tot6=tot7=tot8=tot9=tot10=gtot1=gtot2=gtot3=gtot4=gtot5=gtot6=gtot7=gtot8=gtot9=gtot10=tot1
    #----------
    if len(tot_fld2) == 0 :
        max_tot_cols = 1
    elif len(tot_fld3) == 0 : 
        max_tot_cols = 2
    elif len(tot_fld4) == 0 : 
        max_tot_cols = 3
    elif len(tot_fld5) == 0 : 
        max_tot_cols = 4
    elif len(tot_fld6) == 0 : 
        max_tot_cols = 5
    elif len(tot_fld7) == 0 : 
        max_tot_cols = 6
    elif len(tot_fld8) == 0 : 
        max_tot_cols = 7
    elif len(tot_fld9) == 0 : 
        max_tot_cols = 8
    # elif len(tot_fld5) == 0 : 
    #     max_tot_cols = 9
    else  : 
        max_tot_cols = 10
    #---------------
    osort_order=''
    ogrp_head = '' 
    summary_data = [{'sort_order':'<p style="text-align: left;">',grp_fld:''}]
    heading_data = [{'sort_order':'<p style="text-align: left;">',grp_fld:''}]
    #------------- group processing 
    for row in report_data :
        if ogrp_head=='~~~' :   #-----first loop 
            ogrp_head=row.get(grp_fld)
            if ogrp_head == None : ogrp_head=''
            if len(ogrp_head)>0 :
                row.update({grp_fld:'**'+ogrp_head.upper()+'**'})
            #-----
            osort_order  = row.get('sort_order')
            if len(ogrp_head)>0 :
                nsort_order = osort_order[:4]
                heading_data.append({'sort_order':nsort_order+'aa',main_fld:'<b>=> '+ogrp_head.upper()+ '</b>  ', \
                    tot_fld1:'',tot_fld2:'',tot_fld3:'',tot_fld4:'',tot_fld5:''})
        elif ogrp_head == row.get(grp_fld)  :    # or ogrp_head== None : # or ogrp_head=='' :
            osort_order  = row.get('sort_order')
            ogrp_head  = row.get(grp_fld)
            if ogrp_head == None : ogrp_head=''
            row.update({grp_fld:''})
        else :  
            if len(ogrp_head)>0 : 
                summary_data.append({'sort_order':osort_order+'zz',main_fld:'<b><i>-> Total for '+ogrp_head.upper()+ ' -></b></i>  ',"bold":1, \
                    tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7, \
                    tot_fld8:tot8,tot_fld9:tot9,tot_fld10:tot10})
            #-----
            ogrp_head=str(row.get(grp_fld))
            if ogrp_head == None :  ogrp_head = ''
            #-----
            if len(ogrp_head)>0 : 
                row.update({grp_fld:'**'+ogrp_head.upper()+'**'})
            #-----
            osort_order  = row.get('sort_order')
            #-----
            if len(ogrp_head)>0 : 
                nsort_order = osort_order[:4]
                heading_data.append({'sort_order':nsort_order+'aa',main_fld:'<b>=> '+ogrp_head.upper()+ '</b>  ', \
                    tot_fld1:0,tot_fld2:0})
            #------ 
            tot1 = 0
            tot2 = tot3 = tot4=tot5=tot6=tot7=tot8=tot9=tot10=tot1 
        #----
        if row.get(tot_fld1) is not None:
            tot1 = tot1+row.get(tot_fld1)
            gtot1 = gtot1 +row.get(tot_fld1)
        if max_tot_cols>=2 :
            if row.get(tot_fld2) is not None:
                tot2 = tot2+row.get(tot_fld2)
                gtot2 = gtot2 +row.get(tot_fld2)
        if max_tot_cols>=3 :
            if row.get(tot_fld3) is not None:
                tot3 = tot3+row.get(tot_fld3)
                gtot3 = gtot3 +row.get(tot_fld3)
        if max_tot_cols>=4 :
            if row.get(tot_fld4) is not None: 
                tot4 = tot4+row.get(tot_fld4)
                gtot4 = gtot4 +row.get(tot_fld4)
        if max_tot_cols>=5 : 
            if row.get(tot_fld5) is not None:
                tot5 = tot5+row.get(tot_fld5)
                gtot5 = gtot5 +row.get(tot_fld5)
        if max_tot_cols>=6 : 
            if row.get(tot_fld6) is not None:
                tot6 = tot6+row.get(tot_fld6)
                gtot6 = gtot6 +row.get(tot_fld6)
        if max_tot_cols>=7 :
            if row.get(tot_fld7) is not None:
                tot7 = tot7+row.get(tot_fld7)
                gtot7 = gtot7 +row.get(tot_fld7)
        if max_tot_cols>=8 :
            if row.get(tot_fld8) is not None:            
                tot8 = tot8+row.get(tot_fld8)
                gtot8 = gtot8 +row.get(tot_fld8)
        if max_tot_cols>=9 :
            if row.get(tot_fld9) is not None:
                tot9 = tot9+row.get(tot_fld9)
                gtot9 = gtot9 +row.get(tot_fld9)
        if max_tot_cols>=10 :
            if row.get(tot_fld10) is not None:
                tot10 = tot10+row.get(tot_fld10)
                gtot10 = gtot10 +row.get(tot_fld10)
    #     #----
    summary_data.append({'sort_order':osort_order+'zz',main_fld:'<b><i>-> Total for '+ogrp_head.upper()+ ' -></b></i>  ',"bold":1,  \
                tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7, \
                tot_fld8:tot8,tot_fld9:tot9,tot_fld10:tot10})
    #---------------
    summary_data.append({'sort_order':osort_order+'zz',main_fld:'<b>*** GRAND TOTAL '+ ' ***</b>',  \
                tot_fld1:gtot1,tot_fld2:gtot2,tot_fld3:gtot3,tot_fld4:gtot4,tot_fld5:gtot5,tot_fld6:gtot6,tot_fld7:gtot7,"bold":1, \
                tot_fld8:gtot8,tot_fld9:gtot9,tot_fld10:gtot10})
    if len(subgrp_fld)>0  :
        #============================== sub group processing 
        osort_order=''
        osubgrp_head = '' 
        #------ 
        for row in report_data : 
            if osubgrp_head=='~~~' :   #-----first loop 
                osubgrp_head=row.get(subgrp_fld)
                if osubgrp_head == None : osubgrp_head=''
                if len(osubgrp_head)>0 : 
                    row.update({subgrp_fld:'**'+osubgrp_head.upper()+'**'})
                #-----
                osort_order  = row.get('sort_order')
                nsort_order = osort_order[:4]
                if len(osubgrp_head)>0 : 
                    heading_data.append({'sort_order':nsort_order+'bb',main_fld:'<b>== '+osubgrp_head.upper()+ ' ==</b>  ', \
                        tot_fld1:'',tot_fld2:'',tot_fld3:'',tot_fld4:'',tot_fld5:''})
            elif osubgrp_head == row.get(subgrp_fld) :
                osort_order  = row.get('sort_order')
                osubgrp_head  = row.get(subgrp_fld)
                if osubgrp_head == None : osubgrp_head=''
                row.update({subgrp_fld:''})
            else :  
                if len(osubgrp_head)>0 : 
                    summary_data.append({'sort_order':osort_order+'yy',main_fld:'<b><i> * Sub Total for '+osubgrp_head.upper()+ ' *</b></i>  ', \
                        tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7, \
                        tot_fld8:tot8,tot_fld9:tot9,tot_fld10:tot10})
                osubgrp_head=row.get(subgrp_fld)
                #-----
                osubgrp_head  = row.get(subgrp_fld)
                if osubgrp_head == None : osubgrp_head=''
                if len(osubgrp_head)>0 : 
                    row.update({subgrp_fld:'**'+osubgrp_head.upper()+'**'})
                #-----
                osort_order  = row.get('sort_order')
                #-----
                nsort_order = osort_order[:4]
                if len(osubgrp_head)>0 : 
                    heading_data.append({'sort_order':nsort_order+'bb',main_fld:'<b>== '+osubgrp_head.upper()+ ' ==</b>  ', \
                        tot_fld1:0,tot_fld2:0})
                #------ 
                tot1 = 0
                tot2 = tot3 = tot4=tot5=tot6=tot7=tot8=tot9=tot10=tot1 
            #----
            if row.get(tot_fld1) is not None:
                tot1 = tot1+row.get(tot_fld1)
                gtot1 = gtot1 +row.get(tot_fld1)
            if max_tot_cols>=2 :
                if row.get(tot_fld2) is not None:
                    tot2 = tot2+row.get(tot_fld2)
                    gtot2 = gtot2 +row.get(tot_fld2)
            if max_tot_cols>=3 :
                if row.get(tot_fld3) is not None:
                    tot3 = tot3+row.get(tot_fld3)
                    gtot3 = gtot3 +row.get(tot_fld3)
            if max_tot_cols>=4 :
                if row.get(tot_fld4) is not None: 
                    tot4 = tot4+row.get(tot_fld4)
                    gtot4 = gtot4 +row.get(tot_fld4)
            if max_tot_cols>=5 : 
                if row.get(tot_fld5) is not None:
                    tot5 = tot5+row.get(tot_fld5)
                    gtot5 = gtot5 +row.get(tot_fld5)
            if max_tot_cols>=6 : 
                if row.get(tot_fld6) is not None:
                    tot6 = tot6+row.get(tot_fld6)
                    gtot6 = gtot6 +row.get(tot_fld6)
            if max_tot_cols>=7 :
                if row.get(tot_fld7) is not None:
                    tot7 = tot7+row.get(tot_fld7)
                    gtot7 = gtot7 +row.get(tot_fld7)
            if max_tot_cols>=8 :
                if row.get(tot_fld8) is not None:            
                    tot8 = tot8+row.get(tot_fld8)
                    gtot8 = gtot8 +row.get(tot_fld8)
            if max_tot_cols>=9 :
                if row.get(tot_fld9) is not None:
                    tot9 = tot9+row.get(tot_fld9)
                    gtot9 = gtot9 +row.get(tot_fld9)
            if max_tot_cols>=10 :
                if row.get(tot_fld10) is not None:
                    tot10 = tot10+row.get(tot_fld10)
                    gtot10 = gtot10 +row.get(tot_fld10)
            #----
        if len(osort_order) > 0 : 
            summary_data.append({'sort_order':osort_order+'yy',main_fld:'<b><i> * Sub Total for '+osubgrp_head.upper()+ ' *</b></i>', "bold":1, \
                    tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7, \
                    tot_fld8:tot8,tot_fld9:tot9,tot_fld10:tot10})
        #---------------
        #summary_data.append({'sort_order':osort_order+'zz',main_fld:'<b><i> ** Grand Total '+ ' ===></b></i>  ',  \
        #            tot_fld1:gtot1,tot_fld2:gtot2,tot_fld3:gtot3,tot_fld4:gtot4,tot_fld5:gtot5,tot_fld6:gtot6,tot_fld7:gtot7, \
        #            tot_fld8:gtot8,tot_fld9:gtot9,tot_fld10:gtot10})
        
        
    #=====================================
    report_data = report_data+summary_data+heading_data
    if mode == 'merged_grp_column'  : 
        for row in report_data :
            if grp_fld in row : 
                del row[grp_fld]
    #--------- 
    report_data =  sorted(report_data , key=lambda item: item['sort_order'])
    new_report_data = report_data           
    return new_report_data