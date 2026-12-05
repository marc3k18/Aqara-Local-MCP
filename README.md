# Aqara Local MCP

Serveur MCP (Model Context Protocol) qui parle **en local** aux hubs Aqara (Hub M3 et autres hubs compatibles LANLink) pour qu'un assistant comme Claude puisse lire l'état de vos appareils Aqara, suivre les événements en direct et, si vous l'autorisez, envoyer des commandes.

*English version below.*

> **Ce projet est une copie adaptée d'[Aqara LANLink](https://github.com/absent42/Aqara-LANLink), de Dan Gibson ([absent42](https://github.com/absent42)).**
> Tout le travail difficile, c'est-à-dire la rétro-ingénierie du protocole LANLink (tunnel chiffré, échange de clés, messages, découverte) et le catalogue des appareils, vient de son intégration Home Assistant, publiée sous licence MIT. Ici, on a repris son code de protocole (dossier `src/aqara_local_mcp/lanlink/`) et son catalogue d'appareils, puis on les a sortis de Home Assistant pour les servir sous forme de MCP. Si ce projet vous est utile, allez donner une étoile au sien. Le détail de ce qui a été repris et modifié est dans [NOTICE.md](NOTICE.md).

Aqara n'appuie pas ce projet et n'y est pas associé. Le protocole a été trouvé par rétro-ingénierie : une mise à jour du firmware des hubs peut le briser sans avertissement.

## Ce que ça fait

- Ouvre une session LANLink chiffrée avec chacun de vos hubs, sur votre réseau local.
- Reçoit en direct (push) chaque changement : mouvement, ouverture, puissance, température, lumière allumée, etc.
- Donne les noms lisibles des valeurs grâce au catalogue d'environ 380 modèles hérité d'Aqara LANLink.
- Envoie des commandes aux appareils par le hub, en local, **seulement si vous l'activez**.

### Ce qui passe encore par le nuage Aqara

Il faut être honnête là-dessus :

| Étape | Où |
|---|---|
| Connexion au compte (jeton de session, une fois puis mis en cache) | Nuage Aqara |
| Liste des appareils (noms, pièces, modèles) | Nuage Aqara |
| Valeurs de départ et armement des abonnements push | Nuage Aqara (même appel que l'appli) |
| Événements en direct | **Local** (LANLink) |
| Commandes | **Local** (LANLink) |

Les lectures directes d'un sous-appareil Zigbee par LANLink ne répondent pas sur le firmware actuel des M3 : c'est pour ça que les valeurs de départ viennent du nuage, puis tout le reste arrive en local.

## Outils MCP

| Outil | Rôle |
|---|---|
| `aqara_status` | État des hubs (connecté, port LANLink, dernier événement), chargement, mode écriture |
| `aqara_list_devices` | Liste des appareils (recherche par nom ou par pièce) |
| `aqara_get_device` | Valeurs d'un appareil avec noms, unités, source (`lan` ou `cloud`) et si elles sont modifiables |
| `aqara_recent_events` | Derniers changements reçus en direct |
| `aqara_set_value` | Écrit une valeur (refusé tant que l'écriture n'est pas activée) |
| `aqara_refresh_inventory` | Recharge la liste des appareils du compte |

## Sécurité

La sécurité est intégrée et active par défaut. Le détail est dans [SECURITY.md](SECURITY.md).

- **Mode stdio par défaut** : aucun port réseau n'est ouvert.
- **Mode HTTP verrouillé** : jeton Bearer obligatoire (le serveur refuse de démarrer sans), écoute sur `127.0.0.1` par défaut, liste d'IP permises en option, vérification des en-têtes Host et Origin contre le DNS rebinding.
- **Lecture seule par défaut** : `AQARA_ALLOW_WRITE=true` pour permettre les commandes.
- **Appareils sensibles à part** : serrures, vannes d'eau, hubs, caméras, portes de garage, rideaux et stations de sécurité demandent en plus `AQARA_ALLOW_SENSITIVE=true`.
- **Liste blanche en option** : `AQARA_WRITE_ALLOWLIST` limite les écritures à certains appareils.
- **Journal d'audit** : chaque écriture est notée (heure, appareil, valeur, hub).
- **Secrets masqués** : le mot de passe, le jeton Aqara et le jeton HTTP sont masqués dans les journaux. Le cache de session est créé avec les permissions 600.

## Installation

Il faut Python 3.11 ou plus, un compte Aqara (région où vos hubs sont inscrits) et un hub avec le **contrôle LAN** activé dans l'appli Aqara Home.

```bash
git clone https://github.com/marc3k18/Aqara-Local-MCP.git
cd Aqara-Local-MCP
python3 -m venv .venv
.venv/bin/pip install .
cp .env.example .env
chmod 600 .env
# remplir .env (voir plus bas)
```

### Trouver le DID et l'IP de vos hubs

- **IP** : dans votre routeur, ou dans l'appli Aqara Home (Hub, Paramètres, Informations sur le réseau). Donnez une IP fixe au hub.
- **DID** : il commence par `lumi1.` suivi de l'adresse MAC du hub en minuscules, sans les deux-points (ex. `lumi1.54ef44xxxxxx`). Il est aussi affiché par `aqara_list_devices` (`only_lan=false`).
- **Port** : facultatif. Le port LANLink change à chaque redémarrage du hub. Le serveur le trouve tout seul par mDNS, et sinon (hub sur un autre VLAN) en balayant les ports du hub puis en testant la poignée de main LANLink. Le dernier port connu est gardé en cache.

### Vérifier

```bash
set -a; . ./.env; set +a
.venv/bin/aqara-local-mcp --check
```

### Brancher sur Claude Desktop ou Claude Code (stdio)

```json
{
  "mcpServers": {
    "aqara-local": {
      "command": "/chemin/vers/Aqara-Local-MCP/.venv/bin/aqara-local-mcp",
      "env": {
        "AQARA_EMAIL": "vous@exemple.com",
        "AQARA_PASSWORD": "...",
        "AQARA_REGION": "US",
        "AQARA_HUBS": "lumi1.54ef44xxxxxx=192.168.1.20"
      }
    }
  }
}
```

### Mode HTTP (serveur ou passerelle MCP)

```bash
.venv/bin/aqara-local-mcp --generate-token   # à mettre dans MCP_HTTP_TOKEN
.venv/bin/aqara-local-mcp --transport http
```

Le client doit envoyer `Authorization: Bearer <jeton>` à `http://<hôte>:<port>/mcp`. Pour un accès hors de la machine, mettez `MCP_HTTP_HOST` sur l'IP du serveur, limitez `MCP_ALLOWED_IPS` à votre passerelle, et ajoutez TLS ou OAuth avec un proxy devant (Caddy, Cloudflare Access, MetaMCP). Un exemple de service systemd est dans [deploy/](deploy/).

## Configuration

Toutes les variables sont décrites dans [.env.example](.env.example).

| Variable | Défaut | Rôle |
|---|---|---|
| `AQARA_EMAIL`, `AQARA_PASSWORD` | | Compte Aqara (obligatoire) |
| `AQARA_REGION` | `US` | `US`, `EU`, `CN`, `RU`, `KR`, `JP`, `AU`, `ME`, `HMT`, `AF`, `OTHER` |
| `AQARA_HUBS` | | `did=ip[:port]`, séparés par des virgules (obligatoire) |
| `AQARA_ALLOW_WRITE` | `false` | Permet les commandes |
| `AQARA_ALLOW_SENSITIVE` | `false` | Permet aussi serrures, vannes, hubs, caméras, garages |
| `AQARA_WRITE_ALLOWLIST` | | DID permis en écriture (vide : tous) |
| `AQARA_PORT_SCAN` | `true` | Balayage des ports si mDNS ne trouve pas le hub |
| `AQARA_STATE_DIR` | `~/.local/state/aqara-local-mcp` | Cache de session, ports, journal d'audit |
| `MCP_HTTP_HOST` / `MCP_HTTP_PORT` | `127.0.0.1` / `8790` | Écoute en mode HTTP |
| `MCP_HTTP_TOKEN` | | Jeton Bearer, obligatoire en HTTP |
| `MCP_ALLOWED_IPS` | | IP ou réseaux permis (vide : tous) |
| `MCP_ALLOWED_HOSTS` / `MCP_ALLOWED_ORIGINS` | | En-têtes Host et Origin acceptés |

## Limites connues

- Testé avec deux Hub M3 (firmware 4.5.90). Les autres hubs `lumi1.` peuvent fonctionner, sans garantie.
- Les appareils Matter, les groupes et les appareils d'autres marques ne passent pas par LANLink et ne sont pas listés.
- Les commandes à un appareil relié à un hub sans session ouverte (ex. un M2 non configuré) ne passent pas.
- Les caméras (vidéo, PTZ) et les scènes ne sont pas reprises pour l'instant.

## Développement

```bash
.venv/bin/pip install -e . pytest
.venv/bin/python -m pytest -q
python3 scripts/generer_catalogue.py <Aqara-LANLink>/custom_components/aqara_lanlink/device/models src/aqara_local_mcp/data/catalogue.json <commit>
```

## Licence

MIT, voir [LICENSE](LICENSE). Le code du protocole et le catalogue restent © Dan Gibson (absent42), sous licence MIT.

---

## English

**Aqara Local MCP** is an MCP server that talks **locally** to Aqara hubs (Hub M3 and other LANLink hubs), so an assistant such as Claude can read your Aqara devices, follow live events and, if you allow it, send commands.

> **This project is an adapted copy of [Aqara LANLink](https://github.com/absent42/Aqara-LANLink) by Dan Gibson ([absent42](https://github.com/absent42)).** The LANLink protocol reverse engineering (encrypted tunnel, key exchange, messages, discovery) and the device catalogue come from his MIT-licensed Home Assistant integration. This project takes that protocol code (`src/aqara_local_mcp/lanlink/`) and catalogue out of Home Assistant and serves them as an MCP server. Please star the original project. See [NOTICE.md](NOTICE.md) for exactly what was copied and changed.

Not affiliated with or endorsed by Aqara. The protocol was reverse engineered and a firmware update may break it.

- **Local:** live push events and commands over the encrypted LANLink session.
- **Cloud:** account login (token cached), device list, initial values and push subscription (same call as the Aqara app).
- **Tools:** `aqara_status`, `aqara_list_devices`, `aqara_get_device`, `aqara_recent_events`, `aqara_set_value`, `aqara_refresh_inventory`.
- **Security by default:** stdio transport (no port); HTTP requires a bearer token, binds to 127.0.0.1, optional IP allow-list, Host/Origin checks; read-only unless `AQARA_ALLOW_WRITE=true`; locks, valves, hubs, cameras, garage doors need `AQARA_ALLOW_SENSITIVE=true`; optional `AQARA_WRITE_ALLOWLIST`; audit log; secrets masked in logs. See [SECURITY.md](SECURITY.md).
- **Setup:** `pip install .`, copy `.env.example` to `.env` (chmod 600), set `AQARA_EMAIL`, `AQARA_PASSWORD`, `AQARA_REGION`, `AQARA_HUBS=lumi1.<mac>=<ip>`, then run `aqara-local-mcp --check`. The LANLink port rotates on every hub reboot; it is found by mDNS or, across VLANs, by a port scan plus handshake test, and cached.
