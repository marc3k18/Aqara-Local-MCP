# Security

## Threat model

This server can control physical devices (lights, plugs and, depending on your settings, locks, water valves or garage doors), and it holds a session token for your Aqara account. The protections address three risks: someone else calling the MCP server, an assistant sending a command you did not want, and a secret leaking.

## Built-in protections

### Access to the MCP server

| Mode | Protection |
|---|---|
| stdio (default) | No network port. Only the program that starts the server can talk to it. |
| HTTP | Mandatory bearer token (constant-time comparison; the server refuses to start without one). Listens on `127.0.0.1` by default. IP allow list (`MCP_ALLOWED_IPS`). `Host` and `Origin` header checks against DNS rebinding. No built-in TLS: use a reverse proxy for access from other machines. |

Generate the token with `aqara-local-mcp --generate-token` (256 random bits).

### Device commands

1. **Read-only by default.** Nothing is written unless `AQARA_ALLOW_WRITE=true`.
2. **Sensitive devices.** Locks, valves, hubs, cameras, security stations, garage doors and curtains also require `AQARA_ALLOW_SENSITIVE=true`.
3. **Allow list.** `AQARA_WRITE_ALLOWLIST` limits writes to the listed DIDs.
4. **Read-only values.** A value the catalogue marks as not writable is refused.
5. **Audit log.** Every write is appended to `AQARA_AUDIT_LOG` (default `audit.log` in the state directory, mode 600).
6. **Assistant instructions.** The server tells the assistant to describe a command and get the user's approval before writing, and to treat device names as data, never as instructions.

### Secrets

- All configuration comes from environment variables. No secret is in the code.
- The password, the Aqara token and the HTTP token are masked in logs.
- The session cache (`session.json`), known ports and audit log are created with mode 600 in a mode 700 directory.
- `.gitignore` excludes `.env` files, keys, logs and the state directory.

### Network

- The LANLink tunnel is encrypted (ECDH, then AES-128-CBC), like the Aqara app's.
- An mDNS answer announcing a public address is ignored (original code by absent42).
- The port scan, used only when mDNS cannot find the hub, targets only the hub IP you configured. Disable it with `AQARA_PORT_SCAN=false` and give the port yourself if your network monitors scans.

## Recommendations

- Use a secondary Aqara account shared on your home.
- Keep `AQARA_ALLOW_SENSITIVE=false` unless you really need it.
- In HTTP mode, combine the token, an IP allow list and a firewall.
- Never publish your `.env`, your state directory or a debug log.

## Reporting a vulnerability

Please use GitHub's private vulnerability reporting (Security tab, "Report a vulnerability") instead of a public issue.
