setTimeout(() => {
    let allowed_users = ["Administrator"];

    const extra_users = (
        frappe.boot["Global~Allow User For Download Backup~Allow User For Download Backup"] || ""
    )
        .split(",")
        .map(user => user.trim())
        .filter(Boolean);

    allowed_users.push(...extra_users);

    if (!allowed_users.includes(frappe.session.user)) {
        $(".download-backups").hide();
    }
}, 200);