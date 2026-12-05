# Notice: origin of the code

Aqara Local MCP is an **adapted copy** of [Aqara LANLink](https://github.com/absent42/Aqara-LANLink), the Home Assistant integration by **Dan Gibson (absent42)**, released under the MIT license.

Version used: commit `7ddd5314019d8fde8d29d090d93165f3196c7df7` (integration 0.5.3).

## Copied from Aqara LANLink

| Here | Original | Changes |
|---|---|---|
| `src/aqara_local_mcp/lanlink/tunnel.py` | `custom_components/aqara_lanlink/hub/tunnel.py` | Origin header only |
| `src/aqara_local_mcp/lanlink/crypto.py` | `hub/crypto.py` | Origin header only |
| `src/aqara_local_mcp/lanlink/ecc.py` | `hub/ecc.py` | Origin header only |
| `src/aqara_local_mcp/lanlink/protocol.py` | `hub/protocol.py` | Origin header only |
| `src/aqara_local_mcp/lanlink/session.py` | `hub/session.py` | Origin header only |
| `src/aqara_local_mcp/lanlink/topology.py` | `hub/topology.py` | Origin header only |
| `src/aqara_local_mcp/lanlink/activation.py` | `hub/activation.py` | Origin header only |
| `src/aqara_local_mcp/lanlink/mdns.py` | `hub/mdns.py` | Origin header only (it already works without Home Assistant) |
| `src/aqara_local_mcp/lanlink/coordinator.py` | `hub/coordinator.py` | `HomeAssistantError` imported from `_compat.py` instead of Home Assistant |
| `src/aqara_local_mcp/lanlink/cloud_client.py` | `hub/cloud_client.py` | `Effect` and `LightDescriptor` imported from `_compat.py`; `Phone-Model` header renamed |
| `src/aqara_local_mcp/data/catalogue.json` | `device/models/*/data.json` | Merged into one file by `scripts/build_catalogue.py` (names, codes, units, values, writable flags) |

## New in this project

- `src/aqara_local_mcp/lanlink/_compat.py`: minimal stand-ins for the Home Assistant classes.
- `config.py`, `security.py`, `catalogue.py`, `service.py`, `server.py`: the MCP server, sessions with several hubs, port discovery by scanning when mDNS does not cross VLANs, in-memory state, write safeguards, HTTP protection, audit log.
- `scripts/build_catalogue.py`, `tests/`, documentation and deployment example.

The rest of the original integration (Home Assistant entities, cameras, PTZ, settings, config flow, repairs) is not included.

## Original license

```
MIT License

Copyright (c) 2026 Dan Gibson

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Aqara is a trademark of Lumi United Technology. This project is not affiliated with or endorsed by Aqara.
