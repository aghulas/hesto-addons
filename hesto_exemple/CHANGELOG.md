# Journal des modifications

## 0.1.3

- Arrêt propre : la brique intercepte SIGTERM, le journalise et sort avec le code 0 (le Supervisor la
  signalait comme tuée par le signal, code 143).

## 0.1.2

- Version d'essai du jalon M5 : montée de version reçue par une VM Home Assistant OS sans intervention.

## 0.1.1

- Le journal de démarrage indique la version de la brique.


## 0.1.0

- Première version : la brique lit ses options (`site`, `log_level`) et journalise son démarrage.
