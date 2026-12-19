// console.log("line 1");

function urlBase64ToUint8Array(base64String) {
    const padding = '='.repeat((4 - (base64String?.length % 4)) % 4);
    const base64 = (base64String + padding)
        .replace(/-/g, '+')
        .replace(/_/g, '/');

    const raw = atob(base64);
    const output = new Uint8Array(raw.length);

    for (let i = 0; i < raw.length; ++i) {
        output[i] = raw.charCodeAt(i);
    }
    return output;
}

async function getVapidPublicKey() {
    const res = await frappe.call("hns_common.hns_common.doctype.hns_push_subscription.hns_push_subscription.get_vapid_public_key");
    return res.message;
}

if ("serviceWorker" in navigator && "PushManager" in window) {
    navigator.serviceWorker.register("/assets/hns_common/sw.js").then(async function(reg) {
        // console.log("SW registered:", reg)
        const vapidKey = await getVapidPublicKey();
        const appServerKey = urlBase64ToUint8Array(vapidKey);

        const subscription = await reg.pushManager.subscribe({
            userVisibleOnly: true,
            applicationServerKey: appServerKey
        });

        frappe.call("hns_common.hns_common.doctype.hns_push_subscription.hns_push_subscription.save_subscription", {
            subscription: JSON.stringify(subscription)
        });
    });
}


navigator.serviceWorker.addEventListener("message", (event) => { 
    if (event.data?.type === "task-assigned") { 
        // console.log("SW MESSAGE RECEIVED:", event.data); 
        const audio = new Audio("/assets/hns_common/notify.mp3"); 
        audio.play(); 
    } 
});