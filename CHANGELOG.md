# Changelog

## 0.2.0 (2026-12-05)

- `aqara_list_devices` with `only_lan=false` now lists the whole Aqara account. Entries that LANLink cannot reach (groups, Matter devices, IR remotes, virtual sensors, speakers) were dropped before; they are now kept apart and shown with `access: "cloud only"` and a `kind`. They are listed only, never read or written.
- Every row has `access` (`lan` or `cloud only`) and `kind`.
- `aqara_status` adds `cloud_only_devices` and `account_devices`.
- `aqara_refresh_inventory` reports the LANLink and cloud-only counts.

## 0.1.0 (2026-12-05)

First release.

- LANLink protocol and device catalogue taken from Aqara LANLink (absent42, commit `7ddd531`) and decoupled from Home Assistant.
- MCP server with 6 tools: `aqara_status`, `aqara_list_devices`, `aqara_get_device`, `aqara_recent_events`, `aqara_set_value`, `aqara_refresh_inventory`.
- Sessions with several hubs, automatic reconnect, push subscriptions armed again on every reconnect.
- LANLink port discovery by mDNS or by port scan (hubs on another VLAN), with a port cache.
- Security: stdio by default; HTTP with mandatory bearer token, IP allow list, Host and Origin checks; read-only by default; second switch for sensitive devices; write allow list; audit log; secrets masked in logs.
- Tested with two Hub M3 (firmware 4.5.90_0011).
