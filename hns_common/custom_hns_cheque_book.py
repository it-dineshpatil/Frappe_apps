import frappe

@frappe.whitelist()
def add_cheque_entry(company,cheque_no,up_to,account):
    not_generated = []
    for i in range(int(cheque_no),int(up_to)+1):
        if not frappe.db.exists("Hns Cheque Book Register",{"account":account,"cheque_no":str(i).zfill(6)}):
            new = frappe.new_doc("Hns Cheque Book Register")
            new.company = company
            new.cheque_no = str(i).zfill(6)
            new.account = account
            new.save()
        else:
            not_generated.append(str(i).zfill(6))
        
    return not_generated