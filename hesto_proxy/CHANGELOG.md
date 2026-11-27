# Journal des modifications

## 0.1.0

- Première version : sert la configuration de réécriture de marque posée par le provisionnement dans `/share`,
  WebSocket compris, et la recharge quand elle change.
- Joint Home Assistant sous le nom `homeassistant`, au port annoncé par le Supervisor (`/core/info`).
- HTTPS sur 443 dès qu'un certificat est présent dans `/ssl` (rechargé à chaque renouvellement), redirection depuis
  80 ; sans certificat, interface en HTTP sur 80.
