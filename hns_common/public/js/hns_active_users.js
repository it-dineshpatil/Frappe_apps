// apps/hns_common/hns_common/public/js/hns_active_users.js
// Works on Frappe v15 and v16 - shows EVERY open tab of every user

(function () {
	const HEARTBEAT_MS = 30 * 1000; // must be much lower than TTL_SECONDS in active_users_api.py
	const DIALOG_REFRESH_MS = 10 * 1000;
	const ALLOWED_ROLES = ["System Manager"]; // keep same as active_users_api.py
	const API = "hns_common.active_users_api.";

	let dialog = null;
	let dialog_timer = null;
	let last_sent = 0;

	// unique id for THIS page load / tab.
	// NOTE: do not store it in sessionStorage - browsers copy sessionStorage into tabs
	// opened from a link (ctrl+click, duplicate), which made two tabs share one id.
	const TAB_ID = Math.random().toString(36).slice(2, 12) + Date.now().toString(36);

	const USERS_ICON = `
		<svg class="icon icon-md" width="18" height="18" viewBox="0 0 24 24" fill="none"
			stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
			<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>
			<circle cx="9" cy="7" r="4"></circle>
			<path d="M23 21v-2a4 4 0 0 0-3-3.87"></path>
			<path d="M16 3.13a4 4 0 0 1 0 7.75"></path>
		</svg>`;

	function can_view() {
		return ALLOWED_ROLES.some((role) => frappe.user.has_role(role));
	}

	// ---------- 1. Heartbeat: tell the server where THIS TAB is ----------
	function send_heartbeat(force) {
		if (!frappe.session.user || frappe.session.user === "Guest") return;

		const now = Date.now();
		if (!force && now - last_sent < 5000) return; // throttle route-change bursts
		last_sent = now;

		frappe.call({
			method: API + "heartbeat",
			type: "POST",
			args: {
				route: JSON.stringify(frappe.get_route() || []),
				tab_id: TAB_ID,
				visible: document.hidden ? 0 : 1,
			},
			no_spinner: true,
			silent: true,
		});
	}

	// remove this tab from the list as soon as it is closed / reloaded
	function send_close() {
		try {
			fetch("/api/method/" + API + "close_tab", {
				method: "POST",
				keepalive: true,
				credentials: "same-origin",
				headers: {
					"Content-Type": "application/x-www-form-urlencoded",
					"X-Frappe-CSRF-Token": frappe.csrf_token,
				},
				body: "tab_id=" + encodeURIComponent(TAB_ID),
			});
		} catch (e) {
			/* ignore */
		}
	}

	// ---------- 2. Describe a route as Doctype / Document ----------
	const DOCTYPE_VIEWS = [
		"List", "Report", "Tree", "Kanban", "Calendar", "Dashboard", "Gantt", "Image", "Inbox", "Map",
	];

	function describe(route) {
		route = route || [];
		const [a, b, c] = route;

		if (a === "Form") return { doctype: b, target: c || __("New") };
		if (DOCTYPE_VIEWS.includes(a)) return { doctype: b, target: __("{0} view", [a]) };
		if (a === "query-report") return { doctype: __("Report"), target: b };
		if (a === "Workspaces") return { doctype: __("Workspace"), target: b || "" };
		return { doctype: "-", target: route.join(" / ") || "-" };
	}

	function same_place(route) {
		return JSON.stringify(route) === JSON.stringify(frappe.get_route() || []);
	}

	// ---------- 3. Fetch + UI (search, user cards, expand for details) ----------
	const esc = (v) => frappe.utils.escape_html(v == null ? "" : String(v));
	const CHEVRON = `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor"
		stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 12 15 18 9"></polyline></svg>`;
	const SEARCH_ICON = `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor"
		stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle>
		<line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>`;

	// UI state (kept between auto refreshes)
	const ui = { data: { users: [], count: 0, tab_count: 0 }, query: "", sort: "recent", expanded: new Set() };

	function fetch_users() {
		return frappe.xcall(API + "get_active_users");
	}

	function update_badge(count) {
		$("#active-users-btn .active-users-badge").text(count || 0);
	}

	// highlight search words inside a text (safe: escapes every character)
	function hl(text, tokens) {
		text = text == null ? "" : String(text);
		if (!tokens.length) return esc(text);
		const lower = text.toLowerCase();
		const marks = new Array(text.length).fill(false);
		tokens.forEach((tok) => {
			let i = lower.indexOf(tok);
			while (i > -1) {
				for (let k = i; k < i + tok.length; k++) marks[k] = true;
				i = lower.indexOf(tok, i + tok.length);
			}
		});
		let out = "";
		let open = false;
		for (let i = 0; i < text.length; i++) {
			if (marks[i] && !open) { out += "<mark>"; open = true; }
			if (!marks[i] && open) { out += "</mark>"; open = false; }
			out += esc(text[i]);
		}
		return open ? out + "</mark>" : out;
	}

	function doctype_label(d) {
		return d.doctype && d.doctype !== "-" ? d.doctype : __("Other");
	}

	// build the list of users to show, according to search + sort
	function filter_users() {
		const tokens = ui.query.toLowerCase().split(/\s+/).filter(Boolean);
		const out = [];

		(ui.data.users || []).forEach((u) => {
			const user_text = `${u.full_name} ${u.user}`.toLowerCase();
			const all_tabs = (u.tabs || []).map((t) => ({ ...t, d: describe(t.route) }));

			if (!tokens.length) {
				out.push({ u, tabs: all_tabs, total: all_tabs.length, auto_open: false });
				return;
			}
			// every word found in user name / email -> show user with all tabs
			if (tokens.every((tok) => user_text.includes(tok))) {
				out.push({ u, tabs: all_tabs, total: all_tabs.length, auto_open: false });
				return;
			}
			// otherwise words may match user + doctype + document of a tab
			const matched = all_tabs.filter((t) => {
				const text = `${user_text} ${doctype_label(t.d)} ${t.d.target}`.toLowerCase();
				return tokens.every((tok) => text.includes(tok));
			});
			if (matched.length) {
				out.push({ u, tabs: matched, total: all_tabs.length, auto_open: true });
			}
		});

		const by = {
			recent: (a, b) => (b.u.last_seen || "").localeCompare(a.u.last_seen || ""),
			name: (a, b) => (a.u.full_name || "").localeCompare(b.u.full_name || ""),
			tabs: (a, b) => b.total - a.total,
		}[ui.sort];
		out.sort(by);
		return { rows: out, tokens };
	}

	function summary_chips(tabs) {
		const counts = {};
		tabs.forEach((t) => {
			const k = doctype_label(t.d);
			counts[k] = (counts[k] || 0) + 1;
		});
		const items = Object.entries(counts).sort((a, b) => b[1] - a[1]);
		const shown = items.slice(0, 3).map(
			([name, n]) => `<span class="au-chip">${esc(name)}${n > 1 ? ` <b>x${n}</b>` : ""}</span>`
		);
		if (items.length > 3) shown.push(`<span class="au-chip au-chip-more">+${items.length - 3} ${__("more")}</span>`);
		return shown.join("");
	}

	function render_tabs_table(tabs, tokens, is_me) {
		const rows = tabs
			.map((t) => {
				const together = !is_me && same_place(t.route)
					? ` <span class="indicator-pill green">${__("Same screen as you")}</span>` : "";
				const bg = t.visible ? "" : ` <span class="text-muted small">(${__("background tab")})</span>`;
				const target = hl(t.d.target, tokens);
				const link = t.route.length
					? `<a href="#" class="active-users-go" data-route='${esc(JSON.stringify(t.route))}'>${target}</a>`
					: target;
				return `<tr>
					<td>${hl(doctype_label(t.d), tokens)}</td>
					<td>${link}${together}${bg}</td>
					<td class="text-muted">${t.since ? frappe.datetime.prettyDate(t.since, true) : ""}</td>
				</tr>`;
			})
			.join("");

		return `<table class="table table-sm au-table">
			<thead><tr><th>${__("Doctype")}</th><th>${__("Document / Page")}</th><th>${__("Here since")}</th></tr></thead>
			<tbody>${rows}</tbody></table>`;
	}

	function render_card(row, tokens) {
		const { u, tabs, total, auto_open } = row;
		const is_me = u.user === frappe.session.user;
		const open = ui.expanded.has(u.user) || auto_open;
		const active = (u.tabs || []).some((t) => t.visible);
		const count_text = tabs.length === total
			? __("{0} tabs", [total])
			: __("{0} of {1} tabs", [tabs.length, total]);

		return `<div class="au-card ${open ? "open" : ""}" data-user="${esc(u.user)}">
			<div class="au-head">
				<div class="au-avatar">${frappe.avatar(u.user, "avatar-medium", u.full_name, u.user_image)}</div>
				<div class="au-info">
					<div class="au-name">
						<span class="au-dot ${active ? "on" : "off"}" title="${active ? __("Active") : __("Background only")}"></span>
						${hl(u.full_name, tokens)}${is_me ? ` <span class="text-muted">(${__("You")})</span>` : ""}
						<span class="au-email">${hl(u.user, tokens)}</span>
					</div>
					<div class="au-chips">${summary_chips(tabs)}</div>
				</div>
				<div class="au-meta">
					<span class="au-count">${count_text}</span>
					<span class="au-chevron">${CHEVRON}</span>
				</div>
			</div>
			${open ? `<div class="au-body">${render_tabs_table(tabs, tokens, is_me)}</div>` : ""}
		</div>`;
	}

	function paint() {
		if (!dialog) return;
		const $w = dialog.fields_dict.body.$wrapper;
		const $list = $w.find(".au-list");
		const { rows, tokens } = filter_users();
		const scroll = $list.scrollTop();

		const active_now = (ui.data.users || []).filter((u) => (u.tabs || []).some((t) => t.visible)).length;
		$w.find(".au-stats").html(
			`<b>${rows.length}</b> ${__("of")} ${ui.data.count} ${__("users")} &middot; ` +
			`${ui.data.tab_count} ${__("tabs open")} &middot; <span class="au-dot on"></span>${active_now} ${__("active now")}`
		);

		if (!ui.data.count) {
			$list.html(`<div class="au-empty">${__("No active users")}</div>`);
		} else if (!rows.length) {
			$list.html(`<div class="au-empty">${__("No match for")} <b>${esc(ui.query)}</b></div>`);
		} else {
			$list.html(rows.map((r) => render_card(r, tokens)).join(""));
		}
		$list.scrollTop(scroll);
	}

	function refresh_dialog() {
		if (!dialog || !dialog.is_visible) return;
		fetch_users().then((data) => {
			update_badge(data.count);
			ui.data = data;
			paint();
		});
	}

	function build_dialog_body() {
		const $w = dialog.fields_dict.body.$wrapper;
		$w.html(`
			<div class="au-wrap">
				<div class="au-toolbar">
					<div class="au-search">
						<span class="au-search-icon">${SEARCH_ICON}</span>
						<input type="text" class="form-control au-search-input"
							placeholder="${__("Search user, doctype or document...")}" autocomplete="off">
					</div>
					<select class="form-control au-sort">
						<option value="recent">${__("Sort: Recent")}</option>
						<option value="name">${__("Sort: Name")}</option>
						<option value="tabs">${__("Sort: Most tabs")}</option>
					</select>
				</div>
				<div class="au-subbar">
					<div class="au-stats text-muted"></div>
					<div class="au-actions">
						<a href="#" class="au-expand-all">${__("Expand all")}</a>
						<span class="text-muted">&middot;</span>
						<a href="#" class="au-collapse-all">${__("Collapse all")}</a>
					</div>
				</div>
				<div class="au-list"></div>
			</div>`);

		let timer = null;
		$w.on("input", ".au-search-input", function () {
			const val = this.value;
			clearTimeout(timer);
			timer = setTimeout(() => { ui.query = val.trim(); paint(); }, 150);
		});
		$w.on("change", ".au-sort", function () { ui.sort = this.value; paint(); });

		// click a user card header: show / hide full details
		$w.on("click", ".au-head", function () {
			const user = $(this).closest(".au-card").attr("data-user");
			if (ui.expanded.has(user)) ui.expanded.delete(user); else ui.expanded.add(user);
			paint();
		});
		$w.on("click", ".au-expand-all", (e) => {
			e.preventDefault();
			filter_users().rows.forEach((r) => ui.expanded.add(r.u.user));
			paint();
		});
		$w.on("click", ".au-collapse-all", (e) => {
			e.preventDefault();
			ui.expanded.clear();
			ui.query = "";
			$w.find(".au-search-input").val("");
			paint();
		});

		// go to the document
		$w.on("click", ".active-users-go", function (e) {
			e.preventDefault();
			e.stopPropagation();
			const route = JSON.parse($(this).attr("data-route"));
			dialog.hide();
			frappe.set_route(...route);
		});
	}

	function open_dialog() {
		if (!dialog) {
			dialog = new frappe.ui.Dialog({
				title: __("Active Users"),
				size: "large",
				fields: [{ fieldtype: "HTML", fieldname: "body" }],
				primary_action_label: __("Refresh"),
				primary_action: () => refresh_dialog(),
				onhide: () => clearInterval(dialog_timer),
			});
			dialog.$wrapper.addClass("au-dialog");
			build_dialog_body();
		}

		dialog.show();
		paint();
		refresh_dialog();
		setTimeout(() => dialog.$wrapper.find(".au-search-input").trigger("focus"), 300);
		// clearInterval(dialog_timer);
		// dialog_timer = setInterval(refresh_dialog, DIALOG_REFRESH_MS);
	}

	// ---------- 4. Navbar button (before the notification bell) ----------
	function add_button() {
		if ($("#active-users-btn").length) return true;

		const $btn = $(`
			<li class="nav-item dropdown" id="active-users-btn" title="${__("Active Users")}">
				<a class="nav-link" href="#" onclick="return false;">
					${USERS_ICON}<span class="active-users-badge">0</span>
				</a>
			</li>`);

		const $bell = $("header.navbar .dropdown-notifications").first();
		if ($bell.length) {
			$bell.before($btn);
		} else {
			const $nav = $("header.navbar .navbar-nav").first();
			if (!$nav.length) return false;
			$nav.prepend($btn);
		}

		$btn.on("click", open_dialog);
		return true;
	}

	function init() {
		// every tab (visible or background) reports presence
		send_heartbeat(true);
		setInterval(() => send_heartbeat(true), HEARTBEAT_MS);
		document.addEventListener("visibilitychange", () => send_heartbeat(true));
		window.addEventListener("pagehide", send_close);
		if (frappe.router && frappe.router.on) {
			frappe.router.on("change", () => send_heartbeat(false));
		}

		// only allowed roles get the button
		if (!can_view()) return;

		let tries = 0;
		const wait = setInterval(() => {
			if (add_button() || ++tries > 40) {
				clearInterval(wait);
				fetch_users().then((data) => update_badge(data.count));
			}
		}, 250);

		setInterval(() => {
			if (!document.hidden) fetch_users().then((data) => update_badge(data.count));
		}, HEARTBEAT_MS);
	}

	$(document).on("startup", init);
})();
