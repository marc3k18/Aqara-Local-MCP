# Sécurité

## Modèle de menace

Ce serveur peut commander des appareils physiques (lumières, prises, et selon votre configuration serrures, vannes d'eau ou portes de garage). Il garde aussi un jeton de session de votre compte Aqara. Les protections visent donc trois risques : qu'un tiers appelle le MCP, qu'un assistant envoie une commande non voulue, et qu'un secret fuie.

## Protections intégrées

### Accès au MCP

| Mode | Protection |
|---|---|
| stdio (défaut) | Aucun port réseau. Seul le programme qui lance le serveur peut lui parler. |
| HTTP | Jeton Bearer obligatoire (comparaison en temps constant; le serveur refuse de démarrer sans jeton). Écoute sur `127.0.0.1` par défaut. Liste d'IP permises (`MCP_ALLOWED_IPS`). Vérification des en-têtes Host et Origin contre le DNS rebinding. Pas de TLS intégré : mettez un proxy devant pour un accès hors de la machine. |

Générez le jeton avec `aqara-local-mcp --generate-token` (256 bits aléatoires).

### Commandes aux appareils

1. **Lecture seule par défaut.** Rien ne s'écrit tant que `AQARA_ALLOW_WRITE=true` n'est pas réglé.
2. **Appareils sensibles.** Serrures, vannes, hubs, caméras, stations de sécurité, portes de garage et rideaux demandent en plus `AQARA_ALLOW_SENSITIVE=true`.
3. **Liste blanche.** `AQARA_WRITE_ALLOWLIST` limite les écritures aux DID listés.
4. **Valeurs en lecture seule.** Une valeur que le catalogue marque non modifiable est refusée.
5. **Journal d'audit.** Chaque écriture est ajoutée à `AQARA_AUDIT_LOG` (par défaut `audit.log` dans le dossier d'état, permissions 600).
6. **Consigne à l'assistant.** Le serveur demande à l'assistant de décrire la commande et d'obtenir l'accord de l'utilisateur avant d'écrire, et de traiter les noms d'appareils comme des données, jamais comme des consignes.

### Secrets

- Toute la configuration passe par des variables d'environnement. Rien de secret n'est dans le code.
- Le mot de passe, le jeton Aqara et le jeton HTTP sont masqués dans les journaux.
- Le cache de session (`session.json`), les ports connus et le journal d'audit sont créés avec les permissions 600, dans un dossier en 700.
- Le `.gitignore` exclut les `.env`, les clés, les journaux et le dossier d'état.

### Réseau

- Le tunnel LANLink est chiffré (ECDH puis AES-128-CBC), comme dans l'appli Aqara.
- Une réponse mDNS qui annonce une adresse publique est ignorée (code d'origine d'absent42).
- Le balayage de ports, utilisé seulement quand mDNS ne trouve pas le hub, vise uniquement l'IP du hub que vous avez configurée. Désactivez-le avec `AQARA_PORT_SCAN=false` et donnez le port vous-même si votre réseau le surveille.

## Recommandations

- Créez au besoin un compte Aqara secondaire, partagé sur votre maison, pour ce serveur.
- Gardez `AQARA_ALLOW_SENSITIVE=false` sauf besoin réel.
- En HTTP, combinez le jeton, une liste d'IP et un pare-feu.
- Ne publiez jamais votre `.env`, votre dossier d'état ou un journal de débogage.

## Signaler une faille

Ouvrez un avis de sécurité privé sur GitHub (onglet Security, « Report a vulnerability ») plutôt qu'une issue publique.
