# NOTICE : origine du code

Aqara Local MCP est une **copie adaptée** d'[Aqara LANLink](https://github.com/absent42/Aqara-LANLink), l'intégration Home Assistant de **Dan Gibson (absent42)**, publiée sous licence MIT.

Version reprise : commit `7ddd5314019d8fde8d29d090d93165f3196c7df7` (intégration 0.5.3).

## Ce qui vient d'Aqara LANLink

| Ici | Origine | Modifications |
|---|---|---|
| `src/aqara_local_mcp/lanlink/tunnel.py` | `custom_components/aqara_lanlink/hub/tunnel.py` | En-tête de provenance seulement |
| `src/aqara_local_mcp/lanlink/crypto.py` | `hub/crypto.py` | En-tête de provenance seulement |
| `src/aqara_local_mcp/lanlink/ecc.py` | `hub/ecc.py` | En-tête de provenance seulement |
| `src/aqara_local_mcp/lanlink/protocol.py` | `hub/protocol.py` | En-tête de provenance seulement |
| `src/aqara_local_mcp/lanlink/session.py` | `hub/session.py` | En-tête de provenance seulement |
| `src/aqara_local_mcp/lanlink/topology.py` | `hub/topology.py` | En-tête de provenance seulement |
| `src/aqara_local_mcp/lanlink/activation.py` | `hub/activation.py` | En-tête de provenance seulement |
| `src/aqara_local_mcp/lanlink/mdns.py` | `hub/mdns.py` | En-tête de provenance seulement (il fonctionne déjà sans Home Assistant) |
| `src/aqara_local_mcp/lanlink/coordinator.py` | `hub/coordinator.py` | `HomeAssistantError` importé de `_compat.py` au lieu de Home Assistant |
| `src/aqara_local_mcp/lanlink/cloud_client.py` | `hub/cloud_client.py` | `Effect` et `LightDescriptor` importés de `_compat.py`; en-tête `Phone-Model` renommé |
| `src/aqara_local_mcp/data/catalogue.json` | `device/models/*/data.json` | Regroupé en un seul fichier par `scripts/generer_catalogue.py` (noms, codes, unités, valeurs, droits d'écriture) |

## Ce qui est nouveau ici

- `src/aqara_local_mcp/lanlink/_compat.py` : remplacements minimaux des classes de Home Assistant.
- `config.py`, `security.py`, `catalogue.py`, `service.py`, `server.py` : serveur MCP, sessions avec plusieurs hubs, découverte du port par balayage quand mDNS ne traverse pas les VLAN, état en mémoire, garde-fous d'écriture, protection HTTP, journal d'audit.
- `scripts/generer_catalogue.py`, `tests/`, la documentation et les exemples de déploiement.

Le reste de l'intégration d'origine (entités Home Assistant, caméras, PTZ, réglages, flux de configuration, réparations) n'est pas repris.

## Licence d'origine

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

Aqara est une marque de Lumi United Technology. Ce projet n'est ni affilié à Aqara ni approuvé par Aqara.
