import frappe
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
from erpnext.accounts.party import get_party_account


def validate(self, method):
    mPayment_QC = read_parameter("Payment Entry","Payment Time QC Check")
    if mPayment_QC and mPayment_QC.lower() == "true":
        pInvoice = []
        for i in self.references:
            if i.reference_doctype == "Purchase Invoice" and i.reference_name:
                pInvoice.append(i.reference_name)

        if pInvoice: 
            fPinvoice = "(" + ", ".join(f"'{item}'" for item in pInvoice) + ")"
            # print("Line No 14 : ",fPinvoice) 
            sql = f"""SELECT a.parent as invoice, GROUP_CONCAT(a.item_code) as item 
                        FROM (SELECT b.name, b.parent, b.item_code
                                FROM `tabPurchase Receipt Item` AS a
                                INNER JOIN `tabPurchase Invoice Item` AS b ON b.purchase_receipt = a.parent
                                INNER JOIN `tabItem` AS c ON b.item_code = c.name
                                WHERE b.parent IN {fPinvoice}
                                AND a.quality_inspection is NULL
                                AND c.quality_inspection_template is NOT NULL
                                GROUP BY b.name, b.parent) as a
                        GROUP BY a.parent"""
            # print("Line no 25 : ", sql)
            res = frappe.db.sql(sql, as_dict=True)
            # print("Line no 27 : ", res)
            if res:
                msg = ""
                for j in res:
                    if j.invoice and j.item:
                        msg += '"Quality Check" if pending for item {0} and invoice no {1}, so payment could not be processed.<br />'.format(frappe.bold(j.item), frappe.bold(j.invoice))
                if msg:
                    frappe.throw(msg)
                
@frappe.whitelist()
def hns_notes(self,method):
    ref_name = ''
    if self.custom_edit_hns_notes == 0:
        for i in self.references:
            if i.reference_doctype == 'Purchase Invoice' and i.reference_name:
                pidoc = frappe.db.get_value("Purchase Invoice",i.reference_name,"bill_no") 
                if pidoc:
                    ref_name += pidoc + ", "
                else:
                    ref_name += i.reference_name + ", "
            if i.reference_doctype == 'Sales Invoice' and i.reference_name:
                pidoc = frappe.db.get_value("Sales Invoice",i.reference_name,"custom_bill_no") 
                if pidoc:
                    ref_name += str(pidoc) + ", "
                else:
                    ref_name += i.reference_name + ", "
        
        self.custom_hns_notes = ref_name
    
    if self.party_type == "Customer" or self.party_type == "Supplier":
        number = frappe.db.get_value(self.party_type,self.party,['custom_hns_whatsapp'])
        if number:
            self.custom_hns_whatsapp = number
    elif self.party_type == "Employee":
        number = frappe.db.get_value(self.party_type,self.party,['cell_number'])
        if number:
            self.custom_hns_whatsapp = number

@frappe.whitelist()
def on_submit(self, method):
    # and self.payment_type == "Pay"
    if not self.references and self.custom_tds_amount > 0 and self.custom_tds_account:
        account = get_party_account(self.party_type, self.party, self.company)
        if not account:
            frappe.throw("Party Account Not Found.")

        je = frappe.new_doc("Journal Entry")
        je.voucher_type = "Journal Entry"
        je.posting_date = self.posting_date
        je.company = self.company
        je.company_gstin = self.company_gstin
        je.custom_hns_notes = self.custom_tds_remark
        je.is_system_generated=1

        je.append("accounts", {
            "account": account if self.payment_type == "Pay" else self.custom_tds_account,
            "party_type": self.party_type if self.payment_type == "Pay" else "",
            "party": self.party if self.payment_type == "Pay" else "",
            "debit_in_account_currency": self.custom_tds_amount if self.payment_type == "Receive" else 0,
            "credit_in_account_currency": self.custom_tds_amount if self.payment_type == "Pay" else 0
        })

        je.append("accounts", {
            "account": self.custom_tds_account if self.payment_type == "Pay" else account,
            "party_type": self.party_type if self.payment_type == "Receive" else "",
            "party": self.party if self.payment_type == "Receive" else "",
            "debit_in_account_currency": self.custom_tds_amount if self.payment_type == "Pay" else 0,
            "credit_in_account_currency": self.custom_tds_amount if self.payment_type == "Receive" else 0
        })

        je.custom_reference_payment_entry = self.name

        je.insert(ignore_permissions=True)
        je.submit()
    
    
    if self.party and self.references:
        tds_total = 0
        wo_total = 0
        jv_details = []
        wo_details = []
        for i in self.references:
            if i.custom_tds_amount:
                tds_total += i.custom_tds_amount
                jv_details.append({
                    'reference_doctype': i.reference_doctype,
                    'sales_invoice': i.reference_name,
                    'tds_amt':i.custom_tds_amount
                })
            if i.custom_write_off_amount:
                wo_total += i.custom_write_off_amount
                wo_details.append({
                    'reference_doctype': i.reference_doctype,
                    'sales_invoice': i.reference_name,
                    'wo_amt':i.custom_write_off_amount
                })
        print("jv_details",jv_details)
        print("wo_details",wo_details)
        if tds_total and tds_total > 0 and self.custom_tds_account:
            cost_center = frappe.db.get_value("Cost Center",filters={"name" : ["like", "%Main%"],"company":self.company})
            def_withholding_ac = self.custom_tds_account

            jv = frappe.new_doc("Journal Entry")
            jv.is_system_generated = 1
            jv.company = self.company
            jv.pay_to_recd_from = self.party
            jv.posting_date=self.posting_date
            jv.voucher_type = 'Journal Entry'
            jv.custom_reference_payment_entry = self.name

            for j in jv_details:
                jv.append("accounts",{
                    "party_type": self.party_type,
                    "party":self.party,
                    "account": self.paid_from if self.payment_type == "Receive" else self.paid_to,
                    "cost_center":cost_center,
                    "credit": j.get('tds_amt'),
                    "credit_in_account_currency": j.get('tds_amt'),
                    "debit": 0,
                    "debit_in_account_currency": 0,
                    "exchange_rate":1,
                    "is_advance":'No',
                    "reference_name":j.get('sales_invoice'),
                    "reference_type":j.get('reference_doctype')
                })
                jv.append("accounts",{
                    "party_type": '',
                    "party":'',
                    "account": def_withholding_ac,
                    "cost_center":cost_center,
                    "credit": 0,
                    "credit_in_account_currency": 0,
                    "debit": j.get('tds_amt'),
                    "debit_in_account_currency": j.get('tds_amt'),
                    "exchange_rate":1,
                    "is_advance":'No',
                    "reference_name":'',
                    "reference_type":''
                })            
            if len(jv.accounts) > 1:
                frappe.log_error("Save Error",jv.as_dict())
                jv.save()
                jv.submit()
        elif tds_total > 0 and not self.custom_tds_account:
            frappe.throw("TDS Account Missing in Parameters/Entry")
            
        if self.paid_amount == self.total_allocated_amount and wo_total and wo_total > 0 and self.custom_write_off_account:
            cost_center = frappe.db.get_value("Cost Center",filters={"name" : ["like", "%Main%"],"company":self.company})
            def_withholding_ac = self.custom_write_off_account
            is_receive = self.payment_type == "Receive"

            jv = frappe.new_doc("Journal Entry")
            jv.is_system_generated = 1
            jv.company = self.company
            jv.pay_to_recd_from = self.party
            jv.posting_date=self.posting_date
            jv.voucher_type = 'Journal Entry'
            jv.custom_reference_payment_entry = self.name

            for j in wo_details:
                # wo_amt = j.get('wo_amt')
                # if wo_amt > 0 :
                amt = j.get('wo_amt') or 0   
                if amt <= 0:                 
                    continue

                # Receive: Party Cr, Write Off Dr
                # Pay:     Party Dr, Write Off Cr
                party_dr = 0 if is_receive else amt   
                party_cr = amt if is_receive else 0   
                
                jv.append("accounts",{
                    "party_type": self.party_type,
                    "party":self.party,
                    "account": self.paid_from if self.payment_type == "Receive" else self.paid_to,
                    "cost_center":cost_center,
                    "credit": party_cr,                       
                    "credit_in_account_currency": party_cr,   
                    "debit": party_dr,                        
                    "debit_in_account_currency": party_dr,    
                    "exchange_rate":1,
                    "is_advance":'No',
                    "reference_name":j.get('sales_invoice'),
                    "reference_type":j.get('reference_doctype')
                })
                jv.append("accounts",{
                    "party_type": '',
                    "party":'',
                    "account": def_withholding_ac,
                    "cost_center":cost_center,
                    "credit": party_dr,                       
                    "credit_in_account_currency": party_dr,   
                    "debit": party_cr,                        
                    "debit_in_account_currency": party_cr,    
                    "exchange_rate":1,
                    "is_advance":'No',
                    "reference_name":'',
                    "reference_type":''
                })       
                # elif  wo_amt < 0   :
                #     jv.append("accounts", {
                #         "party_type": self.party_type,
                #         "party": self.party,
                #         "account": self.paid_from,
                #         "cost_center": cost_center,
                #         "credit": 0,                           
                #         "credit_in_account_currency": 0,
                #         "debit": abs(j.get('wo_amt')),         
                #         "debit_in_account_currency": abs(j.get('wo_amt')),
                #         "exchange_rate": 1,
                #         "is_advance": 'No',
                #         "reference_name": j.get('sales_invoice'),
                #         "reference_type": j.get('reference_doctype')
                #     })
                #     jv.append("accounts", {
                #         "party_type": '',
                #         "party": '',
                #         "account": def_withholding_ac,
                #         "cost_center": cost_center,
                #         "credit": abs(j.get('wo_amt')),       
                #         "credit_in_account_currency": abs(j.get('wo_amt')),
                #         "debit": 0,                             
                #         "debit_in_account_currency": 0,
                #         "exchange_rate": 1,
                #         "is_advance": 'No',
                #         "reference_name": '',
                #         "reference_type": ''
                #     })
            if len(jv.accounts) > 1:
                jv.save()
                jv.submit()
                
        if self.paid_amount > self.total_allocated_amount and wo_total and wo_total > 0 and self.custom_write_off_account:
            jv_doc = frappe.new_doc("Journal Entry")
            jv_doc.is_system_generated = 1
            jv_doc.company = self.company
            jv_doc.pay_to_recd_from = self.party
            jv_doc.posting_date=self.posting_date
            jv_doc.voucher_type = 'Journal Entry'
            jv_doc.custom_reference_payment_entry = self.name
            
            jv_doc.append("accounts",{
                "account": self.custom_write_off_account,
                "credit": wo_total,
                "credit_in_account_currency": wo_total,
                "debit": 0,
                "debit_in_account_currency": 0
            })
            jv_doc.append("accounts",{
                "party_type": self.party_type,
                "party":self.party,
                "account": self.paid_from,
                "credit": 0,
                "credit_in_account_currency": 0,
                "debit": wo_total,
                "debit_in_account_currency": wo_total
            })
            
            if len(jv_doc.accounts) > 1:
                jv_doc.save()
                jv_doc.submit() 
            
        elif wo_total > 0 and not self.custom_write_off_account:
            frappe.throw("Write Off Account Missing in Parameters/Entry")
            
        # elif wo_total and wo_total < 0 and self.custom_write_off_account:
        #     cost_center = frappe.db.get_value("Cost Center",filters={"name" : ["like", "%Main%"],"company":self.company})
        #     def_withholding_ac = self.custom_write_off_account

        #     jv = frappe.new_doc("Journal Entry")
        #     jv.is_system_generated = 1
        #     jv.company = self.company
        #     jv.pay_to_recd_from = self.party
        #     jv.posting_date=self.posting_date
        #     jv.voucher_type = 'Journal Entry'
        #     jv.custom_reference_payment_entry = self.name

        #     for j in wo_details:
        #         wo_amt = j.get('wo_amt')
        #         if wo_amt > 0 :
        #             jv.append("accounts",{
        #                 "party_type": self.party_type,
        #                 "party":self.party,
        #                 "account": self.paid_from,
        #                 "cost_center":cost_center,
        #                 "credit": j.get('wo_amt'),
        #                 "credit_in_account_currency": j.get('wo_amt'),
        #                 "debit": 0,
        #                 "debit_in_account_currency": 0,
        #                 "exchange_rate":1,
        #                 "is_advance":'No',
        #                 "reference_name":j.get('sales_invoice'),
        #                 "reference_type":j.get('reference_doctype')
        #             })
        #             jv.append("accounts",{
        #                 "party_type": '',
        #                 "party":'',
        #                 "account": def_withholding_ac,
        #                 "cost_center":cost_center,
        #                 "credit": 0,
        #                 "credit_in_account_currency": 0,
        #                 "debit": j.get('wo_amt'),
        #                 "debit_in_account_currency": j.get('wo_amt'),
        #                 "exchange_rate":1,
        #                 "is_advance":'No',
        #                 "reference_name":'',
        #                 "reference_type":''
        #             })       
        #         elif  wo_amt < 0   :
        #             jv.append("accounts", {
        #                 "party_type": self.party_type,
        #                 "party": self.party,
        #                 "account": self.paid_from,
        #                 "cost_center": cost_center,
        #                 "credit": 0,                           
        #                 "credit_in_account_currency": 0,
        #                 "debit": abs(j.get('wo_amt')),         
        #                 "debit_in_account_currency": abs(j.get('wo_amt')),
        #                 "exchange_rate": 1,
        #                 "is_advance": 'No',
        #                 "reference_name": j.get('sales_invoice'),
        #                 "reference_type": j.get('reference_doctype')
        #             })
        #             jv.append("accounts", {
        #                 "party_type": '',
        #                 "party": '',
        #                 "account": def_withholding_ac,
        #                 "cost_center": cost_center,
        #                 "credit": abs(j.get('wo_amt')),       
        #                 "credit_in_account_currency": abs(j.get('wo_amt')),
        #                 "debit": 0,                             
        #                 "debit_in_account_currency": 0,
        #                 "exchange_rate": 1,
        #                 "is_advance": 'No',
        #                 "reference_name": '',
        #                 "reference_type": ''
        #             })
        #     if len(jv.accounts) > 1:
        #         jv.save()
        #         jv.submit()
        # elif wo_total < 0 and not self.custom_write_off_account:
        #     frappe.throw("Write Off Account Missing in Parameters/Entry")
                 
    if self.custom_hns_cheque_no and self.paid_from and self.mode_of_payment == 'Cheque':
        cdoc = frappe.get_doc("Hns Cheque Book Register",{"name":self.custom_hns_cheque_no,"account":self.paid_from})
        cdoc.db_set('amount',self.paid_amount)
        cdoc.db_set('party',self.party)
        cdoc.db_set('party_name',self.party_name)
        cdoc.db_set('status','Completed')

    if self.custom_hns_notes:
        filters = {"voucher_no":self.name,"voucher_type":"Payment Entry"}
        fields = ['name','account']
        doc = frappe.get_list("GL Entry", filters=filters, fields=fields)
        for row in doc:
            doc1 = frappe.get_doc("GL Entry", {"name": row.name})
            doc1.db_set("custom_hns_notes", self.custom_hns_notes)

# @frappe.whitelist()
def on_cancel(self,method):
    print("line 316")
    je_list = frappe.get_all("Journal Entry",filters={"custom_reference_payment_entry": self.name,"docstatus": 1},pluck="name")

    for je_name in je_list:
        je_doc = frappe.get_doc("Journal Entry", je_name)
        je_doc.cancel()

    if self.custom_hns_cheque_no and self.paid_from and self.mode_of_payment == 'Cheque':
        cdoc = frappe.get_doc("Hns Cheque Book Register",{"name":self.custom_hns_cheque_no,"account":self.paid_from})
        cdoc.db_set('amount',0)
        cdoc.db_set('party','')
        cdoc.db_set('party_name','')
        cdoc.db_set('status','Pending')
        
    if self.custom_hns_cheque_no and self.paid_from and self.mode_of_payment == 'Cheque':
        cdoc = frappe.get_doc("Hns Cheque Book Register",{"name":self.custom_hns_cheque_no,"account":self.paid_from})
        cdoc.db_set('amount',0)
        cdoc.db_set('party','')
        cdoc.db_set('party_name','')
        cdoc.db_set('status','Pending')

    if self.party and self.references:
        total_net_outstanding = 0
        net_outstanding = 0
        
        for i in self.references:
            if i.custom_tds_amount:
                net_outstanding = i.outstanding_amount - i.custom_tds_amount
                i.db_set("custom_hns_net_outstanding_amt", net_outstanding, update_modified=False)
                total_net_outstanding += net_outstanding

        if total_net_outstanding > 0:
            self.db_set("custom_hns_total_outstanding_amount", total_net_outstanding, update_modified=False)        


@frappe.whitelist()
def set_cheque(company,account):
    scheque_no =frappe.db.sql(
        """
        Select name from `tabHns Cheque Book Register` where company = '{com}' and account = '{acc}' and status = 'Pending' ORDER BY cheque_no ASC LIMIT 1
        """.format(
            com=company,
            acc=account
        ),
        as_dict=0,
    )
    return scheque_no