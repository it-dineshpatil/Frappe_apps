import json
import os
import frappe
from frappe.modules import get_module_path, scrub
# from hns_common.custom_default_entry import default_entry

@frappe.whitelist()
def add_default_entry():
    ##### Hns Report Delete Default Entry Start #####
    report_json = r"""[{
        "creation": "2026-05-30 14:52:55.721278",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-05-30 14:52:55.721278",
        "modified_by": "hns.mukul@gmail.com",
        "name": "f2tr982vr0",
        "owner": "hns.mukul@gmail.com",
        "report": "Script - Delivery Note gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-05-30 14:53:35.584025",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-05-30 14:53:35.584025",
        "modified_by": "hns.mukul@gmail.com",
        "name": "ffb02j0goe",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Multi General Ledger - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-05-30 14:56:46.159111",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-05-30 14:56:46.159111",
        "modified_by": "hns.mukul@gmail.com",
        "name": "hat27n3u9t",
        "owner": "hns.mukul@gmail.com",
        "report": "Data Table Log iDashboard - HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-05-30 15:07:20.789132",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-05-30 15:07:20.789132",
        "modified_by": "hns.mukul@gmail.com",
        "name": "nh76ktemu5",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Multi General Ledger - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-01 11:52:28.408228",
        "deleted_by": "Administrator",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "error": "'NoneType' object is not callable",
        "idx": 0,
        "modified": "2026-06-01 12:04:26.945569",
        "modified_by": "Administrator",
        "name": "srcf4qno19",
        "owner": "Administrator",
        "report": "Script Multi General Ledger - HnsReport - Demo",
        "status": "Success"
        },{
        "creation": "2026-06-02 12:43:09.005744",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:43:09.005744",
        "modified_by": "hns.mukul@gmail.com",
        "name": "69i0dsvc0a",
        "owner": "hns.mukul@gmail.com",
        "report": "aa",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:43:29.509790",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:43:29.509790",
        "modified_by": "hns.mukul@gmail.com",
        "name": "6fvp23mgd4",
        "owner": "hns.mukul@gmail.com",
        "report": "aaaa",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:44:03.123808",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:44:03.123808",
        "modified_by": "hns.mukul@gmail.com",
        "name": "6qffpt6vhm",
        "owner": "hns.mukul@gmail.com",
        "report": "AKB - Grey Inward Detail iDashBoard - HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:44:13.916984",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:44:13.916984",
        "modified_by": "hns.mukul@gmail.com",
        "name": "6tr6tmqctd",
        "owner": "hns.mukul@gmail.com",
        "report": "AKB - Item + Grade Wise Stock Report  - CrossTab",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:44:25.949420",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:44:25.949420",
        "modified_by": "hns.mukul@gmail.com",
        "name": "71j8i0aucb",
        "owner": "hns.mukul@gmail.com",
        "report": "AKB - Sales Invoice - gDashboard - HnsRep - DomTexTrade",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:45:56.738801",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:45:56.738801",
        "modified_by": "hns.mukul@gmail.com",
        "name": "7tvqihi8o8",
        "owner": "hns.mukul@gmail.com",
        "report": "AKB - Sales Invoice Details - aDashboard - HnsRep - DomSolar",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:46:08.311381",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:46:08.311381",
        "modified_by": "hns.mukul@gmail.com",
        "name": "81j5q3tk7p",
        "owner": "hns.mukul@gmail.com",
        "report": "AKB Financial Reporting iDashboard - HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:48:07.360882",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:48:07.360882",
        "modified_by": "hns.mukul@gmail.com",
        "name": "96pumaoonf",
        "owner": "hns.mukul@gmail.com",
        "report": "AKB Multi General Ledger - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:50:18.406287",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:50:18.406287",
        "modified_by": "hns.mukul@gmail.com",
        "name": "aforo0l763",
        "owner": "hns.mukul@gmail.com",
        "report": "AKB TEST - aDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:50:31.963841",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:50:31.963841",
        "modified_by": "hns.mukul@gmail.com",
        "name": "ajvgfm0o43",
        "owner": "hns.mukul@gmail.com",
        "report": "AKB Testing - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:50:46.277130",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:50:46.277130",
        "modified_by": "hns.mukul@gmail.com",
        "name": "aoep0dvpp5",
        "owner": "hns.mukul@gmail.com",
        "report": "Ashish Script Multi General Ledger - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:50:57.515916",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:50:57.515916",
        "modified_by": "hns.mukul@gmail.com",
        "name": "arvg49p1em",
        "owner": "hns.mukul@gmail.com",
        "report": "Backup Script Interest Report - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:51:08.340206",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:51:08.340206",
        "modified_by": "hns.mukul@gmail.com",
        "name": "avb822lhmv",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - AKB Financial Reporting iDashboard - HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:51:18.864488",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:51:18.864488",
        "modified_by": "hns.mukul@gmail.com",
        "name": "b2kr0f3huk",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - AKB Multi General Ledger - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:52:12.173473",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:52:12.173473",
        "modified_by": "hns.mukul@gmail.com",
        "name": "bj90gg9g92",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Dashboard List Data Generator - HnsTool",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:52:21.575591",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:52:21.575591",
        "modified_by": "hns.mukul@gmail.com",
        "name": "bm7rl7b395",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Day Book - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:52:31.302594",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:52:31.302594",
        "modified_by": "hns.mukul@gmail.com",
        "name": "bp9v8iokef",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Multiple Entry Account Head Update - HnsTool",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:52:45.456394",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:52:45.456394",
        "modified_by": "hns.mukul@gmail.com",
        "name": "btmgf0nutf",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Purchase Invoice gDashboard - HnsReport - DomCommon",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:52:59.657992",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:52:59.657992",
        "modified_by": "hns.mukul@gmail.com",
        "name": "c24p1hfer1",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Sales Invoice Posting Updation - HnsTool",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:53:08.967814",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:53:08.967814",
        "modified_by": "hns.mukul@gmail.com",
        "name": "c51h8h8ers",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Script - Account Confirmation - DynaRep Dom Tex Trade",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:53:30.166961",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:53:30.166961",
        "modified_by": "hns.mukul@gmail.com",
        "name": "cblh80c7fo",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Script - Limit Report - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:53:41.088179",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:53:41.088179",
        "modified_by": "hns.mukul@gmail.com",
        "name": "cf2sqjbdn7",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Script Average Payment Days  - iDashBoard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:53:48.082992",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:53:48.082992",
        "modified_by": "hns.mukul@gmail.com",
        "name": "ch8itj2ab1",
        "owner": "hns.mukul@gmail.com",
        "report": "Bak - Script Bank Statement - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:54:10.801165",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:54:10.801165",
        "modified_by": "hns.mukul@gmail.com",
        "name": "cocj29b2h7",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Script Batch Number Missing List - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:54:20.512937",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:54:20.512937",
        "modified_by": "hns.mukul@gmail.com",
        "name": "crd8vosge3",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Script Data Table Log iDashboard - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:54:38.081714",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:54:38.081714",
        "modified_by": "hns.mukul@gmail.com",
        "name": "d0snedj87f",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Script Doctype Wise Data Entry Monitoring - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:54:46.944845",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:54:46.944845",
        "modified_by": "hns.mukul@gmail.com",
        "name": "d3l0i9b3li",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Script Dynamic Multi Ledger - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:54:56.895574",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:54:56.895574",
        "modified_by": "hns.mukul@gmail.com",
        "name": "d6oublu88i",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Script Financial Reporting iDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:55:46.533614",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:55:46.533614",
        "modified_by": "hns.mukul@gmail.com",
        "name": "dm9m6tpf6a",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Script General Ledger - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:55:53.826242",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:55:53.826242",
        "modified_by": "hns.mukul@gmail.com",
        "name": "doi5kre9m0",
        "owner": "hns.mukul@gmail.com",
        "report": "Bak - Script Hns Bank UnReconciliation - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:55:59.115611",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:55:59.115611",
        "modified_by": "hns.mukul@gmail.com",
        "name": "dq7umc1ocn",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Script Interest Report - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:56:07.742017",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:56:07.742017",
        "modified_by": "hns.mukul@gmail.com",
        "name": "dsteh547va",
        "owner": "hns.mukul@gmail.com",
        "report": "Bak - Script Multi General Ledger - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:56:14.124707",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:56:14.124707",
        "modified_by": "hns.mukul@gmail.com",
        "name": "dutjptmlnu",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Script System Process Monitoring - HnsTool",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:56:23.171943",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:56:23.171943",
        "modified_by": "hns.mukul@gmail.com",
        "name": "e1nqkdnqm8",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Script Tool for Item Rate update - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:56:36.143390",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:56:36.143390",
        "modified_by": "hns.mukul@gmail.com",
        "name": "e5pghhlcs5",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Script Tool to Update Field Within Self - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:56:48.299209",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:56:48.299209",
        "modified_by": "hns.mukul@gmail.com",
        "name": "e9j545pvuo",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Script Trial Balance - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:56:56.919186",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:56:56.919186",
        "modified_by": "hns.mukul@gmail.com",
        "name": "ec9m8m4bpe",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Script Unified Infocenter - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:57:05.990647",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:57:05.990647",
        "modified_by": "hns.mukul@gmail.com",
        "name": "ef3dos4ejt",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - Tool to Search Text in any Field - HnsTool",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:57:37.412759",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:57:37.412759",
        "modified_by": "hns.mukul@gmail.com",
        "name": "eouhdkqdhg",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - User Login Password Management - HnsTool",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:57:44.729213",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:57:44.729213",
        "modified_by": "hns.mukul@gmail.com",
        "name": "er7m5mm8le",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK - User Update - HnsTool",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:57:50.632020",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:57:50.632020",
        "modified_by": "hns.mukul@gmail.com",
        "name": "et25ta36dp",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK AKB Financial Reporting iDashboard - HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:57:56.158837",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:57:56.158837",
        "modified_by": "hns.mukul@gmail.com",
        "name": "eupt86c5du",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK Financial Reports - HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:58:02.190617",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:58:02.190617",
        "modified_by": "hns.mukul@gmail.com",
        "name": "f0l63qqhpq",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK Script Audit List for Cancelled but not Amended Document - HnsTool",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:58:07.734931",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:58:07.734931",
        "modified_by": "hns.mukul@gmail.com",
        "name": "f2db7rj5ol",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK Script Financial Reporting iDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:58:14.515043",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:58:14.515043",
        "modified_by": "hns.mukul@gmail.com",
        "name": "f4hnt5i8ie",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK Script Supplier - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:58:21.346648",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:58:21.346648",
        "modified_by": "hns.mukul@gmail.com",
        "name": "f6lp5r4sir",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK Tool to update Item Rates - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:58:26.487898",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:58:26.487898",
        "modified_by": "hns.mukul@gmail.com",
        "name": "f88kbegdv9",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK Trial Balance - HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:58:32.206258",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:58:32.206258",
        "modified_by": "hns.mukul@gmail.com",
        "name": "fa27g0u5s2",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK1 - AKB Financial Reporting iDashboard - HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 12:58:37.926511",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 12:58:37.926511",
        "modified_by": "hns.mukul@gmail.com",
        "name": "fbr0t1it1p",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK1 - Script Data Table Log iDashboard - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:01:34.368153",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:01:34.368153",
        "modified_by": "hns.mukul@gmail.com",
        "name": "h2vn97i58b",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK1 - Script Financial Reporting iDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:01:39.098845",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:01:39.098845",
        "modified_by": "hns.mukul@gmail.com",
        "name": "h4fkg8nek6",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK1 - Script General Ledger - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:01:43.136057",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:01:43.136057",
        "modified_by": "hns.mukul@gmail.com",
        "name": "h5n7hkletf",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK1 - Script Multi General Ledger - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:01:50.665901",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:01:50.665901",
        "modified_by": "hns.mukul@gmail.com",
        "name": "h82imcsu3f",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK1 - Script Multi General Ledger - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:01:57.310717",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:01:57.310717",
        "modified_by": "hns.mukul@gmail.com",
        "name": "ha5a5kajvt",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK1 - Script Tool for Item Rate update - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:02:11.442771",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:02:11.442771",
        "modified_by": "hns.mukul@gmail.com",
        "name": "heiphpah8r",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK1 - Script Tool to Update Field Within Self - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:02:16.074447",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:02:16.074447",
        "modified_by": "hns.mukul@gmail.com",
        "name": "hg0mpp7s7m",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK1 - Script Trial Balance - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:02:20.142331",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:02:20.142331",
        "modified_by": "hns.mukul@gmail.com",
        "name": "hh9daajqm1",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK11 - Script General Ledger - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:02:33.817130",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:02:33.817130",
        "modified_by": "hns.mukul@gmail.com",
        "name": "hli1ob1t76",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK2 - Dashboard Number Card Data Generator - HnsTool",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:02:39.251046",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:02:39.251046",
        "modified_by": "hns.mukul@gmail.com",
        "name": "hn86ukafbv",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK2 - Script Financial Reporting iDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:02:44.672306",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:02:44.672306",
        "modified_by": "hns.mukul@gmail.com",
        "name": "houp001rdj",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK2 - Script Interest Report - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:12:04.718999",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:12:04.718999",
        "modified_by": "hns.mukul@gmail.com",
        "name": "n7vu4pokqv",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK2 - Script Tool to Update Field Within Self - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:12:11.190020",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:12:11.190020",
        "modified_by": "hns.mukul@gmail.com",
        "name": "n9vj7sccjb",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK2- Script Trial Balance - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:12:17.344784",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:12:17.344784",
        "modified_by": "hns.mukul@gmail.com",
        "name": "nbtm2k5301",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK8 - Script Financial Reporting iDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:14:58.952481",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:14:58.952481",
        "modified_by": "hns.mukul@gmail.com",
        "name": "oudvdqnik3",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK2 - Script Tool to Update Field Within Self - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:15:05.181553",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:15:05.181553",
        "modified_by": "hns.mukul@gmail.com",
        "name": "p0br707uqd",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK2- Script Trial Balance - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:15:10.877631",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:15:10.877631",
        "modified_by": "hns.mukul@gmail.com",
        "name": "p24kb3vflb",
        "owner": "hns.mukul@gmail.com",
        "report": "BAK8 - Script Financial Reporting iDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:15:16.706613",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:15:16.706613",
        "modified_by": "hns.mukul@gmail.com",
        "name": "p3v6sl3kv0",
        "owner": "hns.mukul@gmail.com",
        "report": "Beta - Sales Invoice - gDashboard - HnsRep - DomTexTrade",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:15:21.180711",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:15:21.180711",
        "modified_by": "hns.mukul@gmail.com",
        "name": "p5baj0e2ga",
        "owner": "hns.mukul@gmail.com",
        "report": "Beta Item DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:15:25.086315",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:15:25.086315",
        "modified_by": "hns.mukul@gmail.com",
        "name": "p6imtgakpk",
        "owner": "hns.mukul@gmail.com",
        "report": "Console Report - Timeline Test",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:15:30.383350",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:15:30.383350",
        "modified_by": "hns.mukul@gmail.com",
        "name": "p87boo0eu0",
        "owner": "hns.mukul@gmail.com",
        "report": "dfbh",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:15:34.223548",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:15:34.223548",
        "modified_by": "hns.mukul@gmail.com",
        "name": "p9e3io8gm7",
        "owner": "hns.mukul@gmail.com",
        "report": "Employee Checkin Data Update Tool - Nakib",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:15:41.879118",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:15:41.879118",
        "modified_by": "hns.mukul@gmail.com",
        "name": "pbq77rmvsh",
        "owner": "hns.mukul@gmail.com",
        "report": "Financial Reporting iDashboard - HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:16:15.566608",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:16:15.566608",
        "modified_by": "hns.mukul@gmail.com",
        "name": "pmbrsnp1mo",
        "owner": "hns.mukul@gmail.com",
        "report": "Grey Inward Detail iDashBoard -HnsRep backup",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:16:22.683889",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:16:22.683889",
        "modified_by": "hns.mukul@gmail.com",
        "name": "poi6djves0",
        "owner": "hns.mukul@gmail.com",
        "report": "Grey Inward Detail iDashBoard -HnsRep test",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:16:28.394419",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:16:28.394419",
        "modified_by": "hns.mukul@gmail.com",
        "name": "pqb51rle4q",
        "owner": "hns.mukul@gmail.com",
        "report": "Grey Inward Detail iDashBoard -HnsRep xx",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:32:37.456187",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:32:37.456187",
        "modified_by": "hns.mukul@gmail.com",
        "name": "396sfgme45",
        "owner": "hns.mukul@gmail.com",
        "report": "Grey Inward Detail iDashBoard -HnsRep test",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:32:43.652339",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:32:43.652339",
        "modified_by": "hns.mukul@gmail.com",
        "name": "3b4di8e0ql",
        "owner": "hns.mukul@gmail.com",
        "report": "Grey Inward Detail iDashBoard -HnsRep xx",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:32:51.025223",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:32:51.025223",
        "modified_by": "hns.mukul@gmail.com",
        "name": "3de5121fl6",
        "owner": "hns.mukul@gmail.com",
        "report": "Grey Inward Detail iDashBoard -HnsRep-Vikram",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:34:45.202685",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:34:45.202685",
        "modified_by": "hns.mukul@gmail.com",
        "name": "4h4njvsam0",
        "owner": "hns.mukul@gmail.com",
        "report": "Hns Employee Atendance Reprot",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:35:34.073245",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:35:34.073245",
        "modified_by": "hns.mukul@gmail.com",
        "name": "50chtai0g0",
        "owner": "hns.mukul@gmail.com",
        "report": "hns test",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:35:56.653056",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:35:56.653056",
        "modified_by": "hns.mukul@gmail.com",
        "name": "57e5j2o133",
        "owner": "hns.mukul@gmail.com",
        "report": "hns test-Column and Data Dictionery",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:36:22.966821",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:36:22.966821",
        "modified_by": "hns.mukul@gmail.com",
        "name": "5flmcs40v5",
        "owner": "hns.mukul@gmail.com",
        "report": "INA - Tool to update Item Rates - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:36:34.853087",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:36:34.853087",
        "modified_by": "hns.mukul@gmail.com",
        "name": "5jcl9sb5cn",
        "owner": "hns.mukul@gmail.com",
        "report": "IS Multi Group Grey Inward Detail iDashBoard -HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:36:44.224626",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:36:44.224626",
        "modified_by": "hns.mukul@gmail.com",
        "name": "5ma41ef542",
        "owner": "hns.mukul@gmail.com",
        "report": "ISHA Multi Group Grey Inward Detail iDashBoard -HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:36:51.611358",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:36:51.611358",
        "modified_by": "hns.mukul@gmail.com",
        "name": "5ok70oc250",
        "owner": "hns.mukul@gmail.com",
        "report": "jagruti test",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:36:57.467391",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:36:57.467391",
        "modified_by": "hns.mukul@gmail.com",
        "name": "5qe70mtcng",
        "owner": "hns.mukul@gmail.com",
        "report": "kuig",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:37:35.357087",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:37:35.357087",
        "modified_by": "hns.mukul@gmail.com",
        "name": "6691decdit",
        "owner": "hns.mukul@gmail.com",
        "report": "NEW Purchase Invoice Details gDashboard - HnsRep - DomSolar",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:37:55.207629",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:37:55.207629",
        "modified_by": "hns.mukul@gmail.com",
        "name": "6cg8njbf27",
        "owner": "hns.mukul@gmail.com",
        "report": "NEW Script - Doctype Wise Manual Entry - iDashboard",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:38:01.604598",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:38:01.604598",
        "modified_by": "hns.mukul@gmail.com",
        "name": "6eg439mvn1",
        "owner": "hns.mukul@gmail.com",
        "report": "New Script Sales Invoice - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:38:13.201567",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:38:13.201567",
        "modified_by": "hns.mukul@gmail.com",
        "name": "6i4nn8m975",
        "owner": "hns.mukul@gmail.com",
        "report": "new test hns",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:38:21.161251",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:38:21.161251",
        "modified_by": "hns.mukul@gmail.com",
        "name": "6kj1neeoaa",
        "owner": "hns.mukul@gmail.com",
        "report": "New Undr Dev INA Multy Stage Production iDashboard HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:40:02.159457",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:40:02.159457",
        "modified_by": "hns.mukul@gmail.com",
        "name": "7k50ok3jmo",
        "owner": "hns.mukul@gmail.com",
        "report": "OLD - Script Financial Reporting iDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:40:08.021688",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:40:08.021688",
        "modified_by": "hns.mukul@gmail.com",
        "name": "7m03p7dhm7",
        "owner": "hns.mukul@gmail.com",
        "report": "OLDBAK - Purchase Invoice Detail gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:40:12.306410",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:40:12.306410",
        "modified_by": "hns.mukul@gmail.com",
        "name": "7nbjtsds5i",
        "owner": "hns.mukul@gmail.com",
        "report": "OLDBAK - Purchase Invoice gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:40:17.844358",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:40:17.844358",
        "modified_by": "hns.mukul@gmail.com",
        "name": "7p2ruh1vaq",
        "owner": "hns.mukul@gmail.com",
        "report": "OLDBAK - Sales Invoice Detail gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:40:23.289809",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:40:23.289809",
        "modified_by": "hns.mukul@gmail.com",
        "name": "7qoeql5p0i",
        "owner": "hns.mukul@gmail.com",
        "report": "OLDBAK - Sales Invoice gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.422278",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.422278",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j00nkno327",
        "owner": "hns.mukul@gmail.com",
        "report": "ISHA Multi Group Grey Inward Detail iDashBoard -HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.452620",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.452620",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j00aq09q7k",
        "owner": "hns.mukul@gmail.com",
        "report": "jagruti test",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.469714",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.469714",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j00vbuemib",
        "owner": "hns.mukul@gmail.com",
        "report": "kuig",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.483035",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.483035",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j002u59mro",
        "owner": "hns.mukul@gmail.com",
        "report": "OLD - Script Financial Reporting iDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.505260",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.505260",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j019dehfql",
        "owner": "hns.mukul@gmail.com",
        "report": "OLDBAK - Purchase Invoice Detail gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.520107",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.520107",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j01igdfet4",
        "owner": "hns.mukul@gmail.com",
        "report": "OLDBAK - Purchase Invoice gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.535807",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.535807",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j01bfna5kt",
        "owner": "hns.mukul@gmail.com",
        "report": "OLDBAK - Sales Invoice Detail gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.552513",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.552513",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0127dgm3e",
        "owner": "hns.mukul@gmail.com",
        "report": "OLDBAK - Sales Invoice gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.569829",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.569829",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j01nr7jb65",
        "owner": "hns.mukul@gmail.com",
        "report": "outstanding test",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.581796",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.581796",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j01d2l7pt3",
        "owner": "hns.mukul@gmail.com",
        "report": "Pivot Report Test",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.594395",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.594395",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j012811214",
        "owner": "hns.mukul@gmail.com",
        "report": "PMatReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.622053",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.622053",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j02q697uav",
        "owner": "hns.mukul@gmail.com",
        "report": "Purchase Invoice Details gDashboard - HnsReport - DomCommon",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.642835",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.642835",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j02r89kcjn",
        "owner": "hns.mukul@gmail.com",
        "report": "Purchase Invoice gDashboard - HnsReport - DomCommon",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.656696",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.656696",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j02b2u9clh",
        "owner": "hns.mukul@gmail.com",
        "report": "Purchase Order Details - DynaRep - DomTexPh",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.669169",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.669169",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j02p7inki0",
        "owner": "hns.mukul@gmail.com",
        "report": "Purchase order report shiv",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.712943",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.712943",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j03ifenhu1",
        "owner": "hns.mukul@gmail.com",
        "report": "sa",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.725808",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.725808",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j03oghsvuo",
        "owner": "hns.mukul@gmail.com",
        "report": "Sales Invoice - gDashboard - HnsRep - DomTexTrade",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.738362",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.738362",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j03iefjjuh",
        "owner": "hns.mukul@gmail.com",
        "report": "Sales Invoice Details - DynaRep - DomTexPh",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.770017",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.770017",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j034bd27d5",
        "owner": "hns.mukul@gmail.com",
        "report": "Sales Invoice Test",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.782134",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.782134",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j03ga8dkce",
        "owner": "hns.mukul@gmail.com",
        "report": "Sales Report-Alp",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.794161",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.794161",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j03pkm69mv",
        "owner": "hns.mukul@gmail.com",
        "report": "Sales Report-Ash",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.806797",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.806797",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j047ae37q4",
        "owner": "hns.mukul@gmail.com",
        "report": "sales test",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.818771",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.818771",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j04a8ldetq",
        "owner": "hns.mukul@gmail.com",
        "report": "Script - Account Confirmation - DynaRep Dom Tex Trade",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.831681",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.831681",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j04o7185i0",
        "owner": "hns.mukul@gmail.com",
        "report": "Script - All in One 360 Analytics",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.846539",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.846539",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j04hnon5en",
        "owner": "hns.mukul@gmail.com",
        "report": "Script - Delivery Note gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.862857",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.862857",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j04iei7k2m",
        "owner": "hns.mukul@gmail.com",
        "report": "Script - Doctype Link and List - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.874691",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.874691",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j045krn3uo",
        "owner": "hns.mukul@gmail.com",
        "report": "Script - Limit Report - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.887589",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.887589",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j04gdcu8jf",
        "owner": "hns.mukul@gmail.com",
        "report": "Script - List of Parties Greater Than x Amount - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.899079",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.899079",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j052cvkmvp",
        "owner": "hns.mukul@gmail.com",
        "report": "Script - Monthly Trial Balance - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.911875",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.911875",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j05ekq96i4",
        "owner": "hns.mukul@gmail.com",
        "report": "Script - New - Tool to Update Field Within Self - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.923663",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.923663",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j05r379n87",
        "owner": "hns.mukul@gmail.com",
        "report": "Script - Product Base Account Interest - iDashboard",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.936865",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.936865",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j05dshmdq6",
        "owner": "hns.mukul@gmail.com",
        "report": "Script - Tool to Diagnose Party Balance Discrepancy - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.949709",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.949709",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j05p4j5ff9",
        "owner": "hns.mukul@gmail.com",
        "report": "Script - Tool to Search Text in any Field - HnsTool",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.961693",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.961693",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j055ecn6c1",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Account - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.973436",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.973436",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j05ho0fbg4",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Account Monthly Breakup Summary - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.984937",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.984937",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0569gfj39",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Account Summary  - iDashBoard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:26.996316",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:26.996316",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j057cegri8",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Audit List for Cancelled but not Amended Document - HnsTool",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.007796",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.007796",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j06k30qgti",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Audit List for Missing Voucher Number - HnsTool",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.019138",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.019138",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j06u1dl0qb",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Average Payment Days  - iDashBoard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.030279",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.030279",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j06tc8m39d",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Bank Statement - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.041555",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.041555",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j06a79gm0g",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Batch Number Missing List - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.052755",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.052755",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j06ie6d5fo",
        "owner": "hns.mukul@gmail.com",
        "report": "Script BOM - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.068935",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.068935",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j06djsnovn",
        "owner": "hns.mukul@gmail.com",
        "report": "Script BOM Details - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.084140",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.084140",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j06pqedgnb",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Contact - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.096093",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.096093",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j06lab2cfo",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Customer - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.107891",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.107891",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j07enaolla",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Customer Timeline Report - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.119913",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.119913",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j07gin58df",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Daily Production - aDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.131476",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.131476",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j07ca6g0di",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Daily Production - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.142115",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.142115",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j07efsl2fj",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Daily Production - DynaRep - DomSolar",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.153146",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.153146",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j07bps79de",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Data Operator Productivity gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.164480",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.164480",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j078254799",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Data Table Log iDashboard - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.178576",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.178576",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j07uphtnha",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Day Book - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.190038",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.190038",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j07pi85qrt",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Delivery Note - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.200724",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.200724",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j08qqbjiq7",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Delivery Note Details - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.211365",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.211365",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j08mceepiv",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Delivery Note Details gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.231704",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.231704",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j08uo07uck",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Doctype Wise Data Entry Monitoring - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.244709",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.244709",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j08d2mban0",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Dynamic Multi Ledger - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.257500",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.257500",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j085v0333g",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Employee Productivity gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.269849",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.269849",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j08p8mpvc4",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Financial Ratio Analysis - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.282013",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.282013",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j08m8pbb66",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Financial Reporting iDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.297308",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.297308",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j08agvj50q",
        "owner": "hns.mukul@gmail.com",
        "report": "Script General Ledger - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.311387",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.311387",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j093c5fc17",
        "owner": "hns.mukul@gmail.com",
        "report": "Script GL Based TDS/TCS iDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.323241",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.323241",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0976jo2hk",
        "owner": "hns.mukul@gmail.com",
        "report": "Script GL Entry - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.334626",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.334626",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j098fmjua4",
        "owner": "hns.mukul@gmail.com",
        "report": "Script GL Entry gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.346433",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.346433",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0965svtmh",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Hns Bank UnReconciliation - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.357709",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.357709",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j094r2q5v4",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Inactive Customer  - iDashBoard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.369614",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.369614",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j09e5rdaai",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Interest Report - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.382531",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.382531",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j09ad5j4qm",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Landed Cost - aDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.395987",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.395987",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j099t5gad6",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Lead - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.408783",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.408783",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0apo8aogd",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Master Duplicate Search - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.421272",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.421272",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0aguk21hg",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Master Sanitisation Tool",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.440344",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.440344",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0a97mctan",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Multi Company Multi Ledger - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.456265",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.456265",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0aqum9qvf",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Multi General Ledger - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.471952",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.471952",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0aatmoatl",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Opportunity - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.488637",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.488637",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0a4a00g35",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Party Monthly - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.504634",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.504634",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0bdmb8svb",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Payable and Receivable - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.516839",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.516839",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0bggv97d8",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Payment Entry - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.530615",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.530615",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0bn080a27",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Payment Entry Details - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.543718",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.543718",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0bf1robc7",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Purchase Invoice - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.556570",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.556570",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0bvtbud3e",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Purchase Invoice Details - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.568853",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.568853",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0b23jv6g0",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Purchase Invoice Details gDashboard - HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.580856",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.580856",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0bb82td5i",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Purchase Invoice gDashboard - HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.594899",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.594899",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0bjvmhmnn",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Purchase Order - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.608625",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.608625",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0cr21j1qk",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Purchase Order Details - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.622226",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.622226",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0c4aeb3bn",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Purchase Order Details gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.637165",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.637165",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0cafpitsq",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Purchase Order gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.652450",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.652450",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0cbkmu5rb",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Purchase Receipt - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.664819",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.664819",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0ckd1er6k",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Purchase Receipt Details - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.677840",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.677840",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0ce721f1f",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Purchase Receipt Details gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.696443",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.696443",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0co6n8qbe",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Purchase Receipt gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.711948",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.711948",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0dovhfu1r",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Quotation - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.724819",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.724819",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0dp9ejig4",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Receipt Entry - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.737082",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.737082",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0dqs67beb",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Receipt Entry Details - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.752129",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.752129",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0du3n169u",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Sales Invoice - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.767304",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.767304",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0dcbl0ntq",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Sales Invoice - gDashboard - HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.781263",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.781263",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0dbnj06dq",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Sales Invoice Compaliance Validation - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.795065",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.795065",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0dd3u10n4",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Sales Invoice Details - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.807448",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.807448",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0egcse2lv",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Sales Invoice Details - gDashboard - HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.820142",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.820142",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0eeu314nl",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Sales Order - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.831269",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.831269",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0eehismhh",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Sales Order Detail gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.844883",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.844883",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0emtob97p",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Sales Order Details - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.857664",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.857664",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0eh8oqvln",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Sales Order gDashboard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.870424",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.870424",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0e10vqtum",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Serial Number Stock Ageing - DynaRep - DomSolar",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.881780",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.881780",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0eee1317c",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Serial Number Transactions - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.892934",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.892934",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0e22ahm1l",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Serial Number Transactions - DynaRep - DomSolar",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.903838",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.903838",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0fc6hre3o",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Stock Entry - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.915055",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.915055",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0ftismmuj",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Summary Account Analysis for Customers - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.927155",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.927155",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0forc00sc",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Summary Account Analysis for Suppliers - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.939930",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.939930",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0f4ljhkcc",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Supplier - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.953347",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.953347",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0fobccdd0",
        "owner": "hns.mukul@gmail.com",
        "report": "Script System Process Monitoring - HnsTool",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.967578",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.967578",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0fn967o5j",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Time Office - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.979296",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.979296",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0fmtr92nf",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Tool for Item Rate update - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:27.998285",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:27.998285",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0ff7c491g",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Tool to Replace Field from Master - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.010801",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.010801",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0g9bc5d8b",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Tool to Update Field Within Self - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.022940",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.022940",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0gsbnvd4k",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Top N Party - iDashBoard - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.035279",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.035279",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0gqrhcird",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Trial Balance - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.049317",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.049317",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0gclmfvip",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Unified Infocenter - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.061631",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.061631",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0g6iv3kq2",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Unreconciled Entry For Party - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.072571",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.072571",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0guf54cod",
        "owner": "hns.mukul@gmail.com",
        "report": "Script Un-wanted Report List - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.083552",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.083552",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0grqk1dc7",
        "owner": "hns.mukul@gmail.com",
        "report": "Script User wise Report Access Analysis - DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.094890",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.094890",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0gasirc07",
        "owner": "hns.mukul@gmail.com",
        "report": "SK - Sales Invoice Details iDashboard - HnsRep - DomApparel",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.107301",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.107301",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0ho18p6nt",
        "owner": "hns.mukul@gmail.com",
        "report": "sk Testing sales reg",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.118895",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.118895",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0h4of15nt",
        "owner": "hns.mukul@gmail.com",
        "report": "sk Testing sales reg 11",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.137299",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.137299",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0hklj6dtc",
        "owner": "hns.mukul@gmail.com",
        "report": "Sql Table Log",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.149155",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.149155",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0hvtcnaus",
        "owner": "hns.mukul@gmail.com",
        "report": "Stock Entry - DynaReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.160564",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.160564",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0h7v12dtv",
        "owner": "hns.mukul@gmail.com",
        "report": "test",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.171834",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.171834",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0h4sa2k2l",
        "owner": "hns.mukul@gmail.com",
        "report": "Test - I",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.192227",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.192227",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0hv795jo8",
        "owner": "hns.mukul@gmail.com",
        "report": "Test - Script Unreconciled Entry For Party - HnsTools",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.205706",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.205706",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0ivvtbufk",
        "owner": "hns.mukul@gmail.com",
        "report": "test 123",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.217311",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.217311",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0ihh0f5ou",
        "owner": "hns.mukul@gmail.com",
        "report": "Test AKB",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.229406",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.229406",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0i0locbbg",
        "owner": "hns.mukul@gmail.com",
        "report": "Test AKB Customer",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.240935",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.240935",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0i86rn565",
        "owner": "hns.mukul@gmail.com",
        "report": "Test AKB example of how to reve row from a dictionery",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.254016",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.254016",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0irc11q22",
        "owner": "hns.mukul@gmail.com",
        "report": "test akb1",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.265108",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.265108",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0iuju72o1",
        "owner": "hns.mukul@gmail.com",
        "report": "Test DynaRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.276437",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.276437",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0id7rm5ec",
        "owner": "hns.mukul@gmail.com",
        "report": "Test FR - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.296706",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.296706",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0iubsqahj",
        "owner": "hns.mukul@gmail.com",
        "report": "test hns",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.307770",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.307770",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0jfglu16l",
        "owner": "hns.mukul@gmail.com",
        "report": "test hns-a",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.319541",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.319541",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0jsd0v4rr",
        "owner": "hns.mukul@gmail.com",
        "report": "TEST Multi Group Grey Inward Detail iDashBoard -HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.338761",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.338761",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0jj9hhucj",
        "owner": "hns.mukul@gmail.com",
        "report": "Test Sales Invoice Detail iDashBoard -HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.353126",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.353126",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0jgrjv6i1",
        "owner": "hns.mukul@gmail.com",
        "report": "test test",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.363824",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.363824",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0jrofr043",
        "owner": "hns.mukul@gmail.com",
        "report": "test_a",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.374892",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.374892",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0jkpuuido",
        "owner": "hns.mukul@gmail.com",
        "report": "test-11",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.386435",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.386435",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0juiob1hp",
        "owner": "hns.mukul@gmail.com",
        "report": "testing",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.398089",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.398089",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0j2vjnk8p",
        "owner": "hns.mukul@gmail.com",
        "report": "test-Script Multi General Ledger - HnsReport",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.410415",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.410415",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0k8fhoh9c",
        "owner": "hns.mukul@gmail.com",
        "report": "Yash-HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.422790",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.422790",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0kot79iq8",
        "owner": "hns.mukul@gmail.com",
        "report": "Yogi Grey Inward Detail iDashBoard -HnsRep",
        "status": "Pending"
        },{
        "creation": "2026-06-02 13:59:28.434396",
        "docstatus": 0,
        "doctype": "Hns Report Delete",
        "idx": 0,
        "modified": "2026-06-02 13:59:28.434396",
        "modified_by": "hns.mukul@gmail.com",
        "name": "j0k7jl1h8n",
        "owner": "hns.mukul@gmail.com",
        "report": "Yogi Sales Invoice - DynaRep",
        "status": "Pending"
    }]"""
    if frappe.db.exists("DocType", "Hns Report Delete"):
        doctype = "Hns Report Delete"
        # print("Line no 18 : ", json_data)
        data = json.loads(report_json)
        if isinstance(data, dict):
            data = [data]
        # print("Line no 35 : ", data)
        for item in data:
            if doctype == item.get("doctype"):            
                json_doctype = item.get("doctype")
                json_docname = item.get("name")
                
                if "company" in item:
                    item["company"] = frappe.defaults.get_user_default("company")
                
                if frappe.db.exists(json_doctype, json_docname):
                    continue

                if not frappe.db.exists("Report", item.get("report")):
                    continue

                report_doc = frappe.get_doc("Report", item.get("report"))
                module_name = report_doc.module
                
                if not module_name:
                    continue
                
                if not frappe.db.exists("Module Def", module_name):
                    continue
                
                try:
                    module_path = get_module_path(module_name)
                except Exception as e:
                    continue
                
                if not module_path:
                    continue
                
                if not os.path.exists(module_path):
                    continue
                
                report_file_path = os.path.join(module_path, "report", scrub(item.get("report")))
                
                should_insert = False
                if report_doc.is_standard == "No":
                    should_insert = True
                elif not os.path.exists(report_file_path):
                    should_insert = True
                
                if should_insert:
                    new_doc = frappe.new_doc(json_doctype)
                    new_doc.update(item)
                    new_set_name = json_docname if json_docname else new_doc.name
                    new_doc.insert(
                        set_name=new_set_name,
                        ignore_permissions=True,
                        ignore_links=True
                    )
    ##### Item : Hns Report Delete Default Entry End #####