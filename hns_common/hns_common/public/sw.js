// console.log("Service Worker Loaded");

self.addEventListener("push", (event) => {
    const data = event.data.json();
    // console.log("Push data received:", data);
    event.waitUntil(
        self.registration.showNotification(data.title, {
            body: data.body,
            data: { url: data.url }, // STORE THE URL
        })
    );

    self.clients.matchAll({ includeUncontrolled: true }).then(clients => { 
        for (const client of clients) { 
            client.postMessage({ type: "task-assigned", data }); 
        } 
    });
});



self.addEventListener("notificationclick", (event) => {
    event.notification.close();

    const targetUrl = event.notification.data?.url;
    if (!targetUrl) return;

    event.waitUntil(
        clients.matchAll({ type: "window", includeUncontrolled: true })
            .then((clientsArr) => {
                for (const c of clientsArr) {
                    if (c.url === targetUrl && "focus" in c) {
                        return c.focus();
                    }
                }
                return clients.openWindow(targetUrl);
            })
    );
});


