# my_app/my_module/utils.py

import frappe
from frappe.utils import money_in_words
def get_document(amt, currency):    
    return money_in_words(amt, currency)


		

		