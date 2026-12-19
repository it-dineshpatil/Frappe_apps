import frappe

def variant_short_name(self,method):
    short_name = ''
    if self.variant_of:
        varint_item = frappe.get_doc("Item",{"name":self.variant_of})
        short_name = varint_item.item_name

        Flag = False
        for i in self.attributes:
            temp_item = frappe.get_doc("Item",{"name":self.variant_of})
            if temp_item:
                for j in temp_item.attributes:
                    if j.attribute == i.attribute and j.custom_short_name==1:
                        i.db_set("custom_short_name",1)
                        show_name_abb = frappe.get_value("Item Attribute Value",{"parent":i.attribute,"attribute_value":i.attribute_value},["abbr"])
                        
                        if show_name_abb:
                            if ("~" in show_name_abb) and (show_name_abb != '~kit~' and show_name_abb != '~Kit~'):
                                show_name_abb = show_name_abb.replace("~", "")
                                # Flag = True
                                # short_name += '-' + show_name_abb
                            else:
                                Flag = True
                                short_name += '-' + show_name_abb

        if Flag:
            self.custom_short_name= short_name
        elif self.custom_short_name != short_name:
            self.custom_short_name= self.item_name

    elif not self.custom_short_name:
        self.custom_short_name= self.item_name
