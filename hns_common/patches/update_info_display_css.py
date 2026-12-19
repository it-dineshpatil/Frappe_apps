import frappe

def execute():
    d_doc = frappe.get_all("HNS Info Display")
    for i in d_doc:
        ndoc = frappe.get_doc("HNS Info Display", i.name)
        if ndoc.mode == "Information Display" and ndoc.display_field:
            if ndoc.docevent == "Before Validate":
                ndoc.docevent = "Validate"
            str_input = ndoc.display_field
            parts = str_input.split("_")
            dNumber = int(parts[-1])
            cssInfo = """:root {
  --info-color: #fff;
}

.hns-info-"""+str(dNumber)+""" table{
    padding:5px;
    border-radius: 8px; 
    border-style: hidden; 
    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; 
    margin-bottom: 15px;
}

.hns-info-"""+str(dNumber)+""" table thead tr th{
    padding:5px; 
    border:1px solid #cfcfcf;
    background-color: #007dfd;
    color:var(--info-color);
    text-align: center;
    font-weight: bold;
}

.ficon{
    padding-left:5px;
    color:var(--info-color);
}

.hns-info-"""+str(dNumber)+""" table tbody tr td{
    padding:5px; 
    border:1px solid #cfcfcf;
}

.hns-info-"""+str(dNumber)+""" table tr:hover {background-color: #fff;}

.hns-info-"""+str(dNumber)+""" table thead th:first-child{
    border-top-left-radius: 8px;
}

.hns-info-"""+str(dNumber)+""" table thead th:last-child{
    border-top-right-radius: 8px;
}

.showicon{
    display:none;
}

.hns-info-"""+str(dNumber)+""" :hover .showicon{
    display:block;
}"""
            ndoc.css = cssInfo
            ndoc.save()