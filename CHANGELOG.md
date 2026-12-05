# Changements

## 0.1.0 (5 décembre 2026)

Première version.

- Reprise du protocole LANLink et du catalogue d'Aqara LANLink (absent42, commit `7ddd531`), sortis de Home Assistant.
- Serveur MCP avec 6 outils : `aqara_status`, `aqara_list_devices`, `aqara_get_device`, `aqara_recent_events`, `aqara_set_value`, `aqara_refresh_inventory`.
- Sessions avec plusieurs hubs, reconnexion automatique, réarmement des abonnements push à chaque reconnexion.
- Découverte du port LANLink par mDNS ou par balayage (hubs sur un autre VLAN), port gardé en cache.
- Sécurité : stdio par défaut, HTTP avec jeton Bearer obligatoire, liste d'IP, contrôle Host et Origin, lecture seule par défaut, second interrupteur pour les appareils sensibles, liste blanche, journal d'audit, secrets masqués.
- Testé avec deux Hub M3 (firmware 4.5.90_0011).
