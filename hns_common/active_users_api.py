# apps/hns_common/hns_common/active_users_api.py
"""
Presence tracking (Frappe v15 / v16) - one record PER BROWSER TAB.

Every open tab sends a heartbeat with its own tab_id and current route.
Records live in one Redis hash; stale ones (no heartbeat for TTL_SECONDS)
are ignored and cleaned up automatically.
"""

import time

import frappe
from frappe.utils import now

# Only these roles can SEE the active users list (everyone still sends heartbeats)
ALLOWED_ROLES = ["System Manager"]

CACHE_KEY = "hns_active_users_tabs"
# Background tabs are throttled by browsers (can be ~1 call/min), so keep this generous.
# Must be much bigger than the heartbeat interval (30s in JS).
TTL_SECONDS = 150


def _cache():
	# v15: frappe.cache() is a function, v16: frappe.cache is an object
	cache = frappe.cache
	return cache() if callable(cache) else cache


def _field(user, tab_id):
	return f"{user}||{tab_id}"


@frappe.whitelist(methods=["POST"])
def heartbeat(route=None, tab_id=None, visible=1):
	"""Called by every open tab of every logged-in user."""
	user = frappe.session.user
	if user == "Guest" or not tab_id:
		return

	tab_id = str(tab_id)[:40]
	route = frappe.parse_json(route) if route else []
	if not isinstance(route, list):
		route = []
	route = [str(part)[:140] for part in route[:4]]

	cache = _cache()
	field = _field(user, tab_id)
	previous = cache.hget(CACHE_KEY, field) or {}

	# keep "since" unchanged while this tab stays on the same screen
	since = previous.get("since") if previous.get("route") == route else now()

	cache.hset(
		CACHE_KEY,
		field,
		{
			"user": user,
			"tab_id": tab_id,
			"route": route,
			"since": since,
			"last_seen": now(),
			"ts": time.time(),
			"visible": 1 if frappe.utils.cint(visible) else 0,
		},
	)


@frappe.whitelist(methods=["POST"])
def close_tab(tab_id=None):
	"""Called when a tab is closed / reloaded so it disappears immediately."""
	user = frappe.session.user
	if user == "Guest" or not tab_id:
		return
	_cache().hdel(CACHE_KEY, _field(user, str(tab_id)[:40]))


@frappe.whitelist()
def get_active_users():
	"""Returns users (with all their open tabs) seen in the last TTL_SECONDS."""
	frappe.only_for(ALLOWED_ROLES)

	cache = _cache()
	raw = cache.hgetall(CACHE_KEY) or {}
	now_ts = time.time()

	by_user = {}
	for field, data in raw.items():
		field = frappe.safe_decode(field)
		if not isinstance(data, dict) or now_ts - (data.get("ts") or 0) > TTL_SECONDS:
			cache.hdel(CACHE_KEY, field)  # cleanup stale tab
			continue
		by_user.setdefault(data.get("user"), []).append(data)

	result = []
	tab_count = 0
	for user, tabs in by_user.items():
		if not user or user == "Guest":
			continue

		info = frappe.get_cached_value("User", user, ["full_name", "user_image"], as_dict=True) or {}
		tabs.sort(key=lambda t: t.get("since") or "")
		tab_count += len(tabs)

		result.append(
			{
				"user": user,
				"full_name": info.get("full_name") or user,
				"user_image": info.get("user_image"),
				"last_seen": max((t.get("last_seen") or "") for t in tabs),
				"tabs": [
					{
						"route": t.get("route") or [],
						"since": t.get("since"),
						"visible": t.get("visible", 1),
					}
					for t in tabs
				],
			}
		)

	result.sort(key=lambda d: d.get("last_seen") or "", reverse=True)
	return {"count": len(result), "tab_count": tab_count, "users": result}


def clear_presence(login_manager=None, **kwargs):
	"""on_logout hook: remove ALL tabs of the user immediately."""
	try:
		user = getattr(login_manager, "user", None) or frappe.session.user
		cache = _cache()
		for field, data in (cache.hgetall(CACHE_KEY) or {}).items():
			if isinstance(data, dict) and data.get("user") == user:
				cache.hdel(CACHE_KEY, frappe.safe_decode(field))
	except Exception:
		frappe.log_error(title="hns_common: clear_presence failed")
