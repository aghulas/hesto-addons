# Proxy de l'interface

Ce module est la seule porte d'entrée des exploitants : il sert l'interface de l'automate au nom et aux couleurs du
produit, WebSocket compris. Il ne contient aucune marque lui-même : il sert la configuration que le provisionnement
du site pose dans `/share/<dossier de configuration>`, et la recharge seul quand elle change.

Ce n'est pas un contrôle d'accès : l'accès se règle par les comptes, le pare-feu du site et les règles du tunnel.

## Options

| Option | Rôle |
|---|---|
| `config_folder` | Sous-dossier de `/share` où le provisionnement pose la configuration (défaut `branding-proxy`). |

## Ports

| Port du module | Port de l'automate (défaut) | Rôle |
|---|---|---|
| 443 | 443 | Interface en HTTPS, avec le certificat du site (`/ssl/fullchain.pem`, `/ssl/privkey.pem`). |
| 80 | 8080 | Sans certificat : interface en HTTP. Avec certificat : redirection vers HTTPS. |

Le certificat est pris en compte dès qu'il apparaît ou change dans `/ssl` (renouvellement), sans redémarrage.

## Comment il joint l'automate

Par le réseau interne des modules, sous le nom `homeassistant`, au port que le superviseur annonce
(`/core/info`). Ce port est relu régulièrement : un changement de port est suivi sans intervention.

## Vérifier qu'il tourne

L'onglet « Journal » doit montrer « Proxy démarré ». Tant que la configuration manque ou est invalide, il le dit et
attend ; une configuration invalide arrivée plus tard est refusée et l'ancienne reste servie.
