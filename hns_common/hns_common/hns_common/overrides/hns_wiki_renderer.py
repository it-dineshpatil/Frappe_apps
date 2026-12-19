import re
from urllib.parse import quote

import frappe
from frappe.website.page_renderers.document_page import DocumentPage
from frappe.website.utils import build_response

from wiki.wiki.doctype.wiki_page.wiki_page import get_sidebar_for_page
from wiki.wiki.doctype.wiki_page.wiki_renderer import WikiPageRenderer as Wiki_Renderer
from frappe.core.doctype.activity_log.activity_log import add_authentication_log

reg = re.compile("<!--sidebar-->")

class WikiPageRenderer(DocumentPage):
    def render(self):
        aa = frappe.get_doc(
            {
                "doctype": "Activity Log",
                "status": "Success",
                "subject": self.path,
                "ip_address" : frappe.local.request_ip,
                "operation": "",
            }
        ).insert(ignore_permissions=True, ignore_links=True)
        frappe.db.commit()

        return Wiki_Renderer.render(self)

    def add_sidebar(self, html):
        if frappe.db.exists("Wiki Page",{"name":self.docname}):
            return reg.sub(get_sidebar_for_page(self.docname), html)

    # def render(self):
    #     html = self.get_html()
    #     modal_html = """
    #         <style>
    #             .modal-backdrop.show {
    #                 opacity: 1 !important;
    #             }
    #         </style>
    #         <div class="modal fade" id="myModal" role="dialog" data-backdrop="static" data-keyboard="false">
    #             <div class="modal-dialog modal-xs">
    #                 <div class="modal-content">
    #                     <div class="modal-header" style="display:block !important; padding:1px !important; border-bottom:1px solid #f4f5f6;">
    #                         <div class="text-center">
    #                             <h4 class="modal-title">Login to Wiki</h4>
    #                         </div>
    #                     </div>

    #                     <div class="modal-body ui-front" style="padding-bottom:0px !important; padding-top:5px !important;">
    #                         <form id="loginForm">
    #                             <div class="form-group">
    #                                 <label class="control-label">Username</label>
    #                                 <input type="text" class="form-control" id="username" name="username" required>
    #                             </div>
    #                             <div class="form-group">
    #                                 <label class="control-label">Password</label>
    #                                 <input type="password" class="form-control" id="password" name="password" required>
    #                             </div>
    #                         </form>
    #                         <div id="loginError" class="text-danger small" style="display:none;">Invalid login. Please try again.</div>
    #                     </div>

    #                     <div class="modal-footer" style="padding-top: 0px !important">
    #                         <button type="button" class="btn btn-primary btn-sm" id="loginButton">Login</button>
    #                     </div>
    #                 </div>
    #             </div>
    #         </div>

    #         <script>
    #         $(document).ready(function () {
    #             $('#myModal').modal('show');

    #             $('#loginButton').click(function () {
    #                 const username = $('#username').val().trim();
    #                 const password = $('#password').val().trim();

    #                 if (!username || !password) {
    #                     $('#loginError').text('Please enter username and password.').show();
    #                     return;
    #                 }

    #                 frappe.call({
    #                     method: 'hns_common.utils.utils.wiki_login',
    #                     args: {
    #                         usr: username,
    #                         pwd: password
    #                     },
    #                     callback: function (r) {
    #                         console.log(r.message);
    #                         if (r.message === true) {
    #                             $('#myModal').modal('hide');
    #                         } else {
    #                             $('#loginError').text('Invalid username or password.').show();
    #                         }
    #                     },
    #                     error: function () {
    #                         $('#loginError').text('Server error. Try again later.').show();
    #                     }
    #                 });
    #             });
    #         });
    #         </script>
    #     """
    #     html += modal_html

    #     html = self.add_csrf_token(html)
    #     html = self.add_sidebar(html)
    #     return build_response(self.path, html, self.http_status_code or 200, self.headers)

    