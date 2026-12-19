
frappe.ready(async function() {
    if (frappe.session.user === 'Guest') return;

    const main = document.querySelector('.main-column.doc-main');
    const markdown = document.querySelector('.from-markdown.markdown');
    const wikiFooter = document.querySelector('.wiki-footer');

    if (main) {
        main.style.paddingLeft = '10px';
        main.style.paddingRight = '10px';
    }

    if (markdown) {
        markdown.style.marginLeft = '20px';
    }    

    if (wikiFooter) {
        wikiFooter.style.marginLeft = '20px';       
    }

    if (!frappe?.web_form_doc?.name) return;
    // console.log('Loading custom list script for web form:', frappe.web_form_doc.name);

    const web_form_name = frappe.web_form_doc.name;
    // const list_script = frappe?.web_form_doc?.hns_web_form_scripts[web_form_name]
    const list_script = frappe?.web_form_doc?.hns_web_form_scripts?.[web_form_name];
    if (!list_script) return;
    try {
        eval(list_script);
    } catch(e) {
        console.error('List script error:', e);
    }
});
