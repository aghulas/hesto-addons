# Journal des modifications

## 0.1.1

- Le collecteur lit le **descripteur de régulation** des ponts (`descriptor: {topic: …}` par source, facultatif) et
  en tire les réglages à journaliser. Les métadonnées (`metadata`) restent le repli d'une source sans descripteur,
  ou qui le perd ; le journal du collecteur dit laquelle des deux est en service.
- Chaque version reçue d'un descripteur est gardée en base (migration `0004_descripteur_pont.sql`, table
  `bridge_descriptor`).
- L'état publié du collecteur dit, par source, d'où viennent ses réglages (`described`).
- Rapport minimal, après un premier passage sur les séries d'un vrai site : les degrés-jours et « ce qui a suivi »
  ne comptent plus de temps après le dernier relevé quand la base s'arrête avant la fin de la période ; sans journée
  comptée, les degrés-jours sont « non disponibles » ; le résumé des consignes écrit les états en toutes lettres.

## 0.1.0

- Première version de l'add-on de l'étage produit. Premier service : le collecteur, qui ne publie rien sur le bus
  quand `status_topic` est vide.
- Configuration du site lue dans le dossier de configuration de l'add-on ; adresse de la base et mot de passe du
  broker saisis dans les options.
- Au démarrage : contrôle de la configuration, attente de la base, migrations, mise en service du modèle du
  bâtiment. Un fichier de site illisible ou qui n'est pas en UTF-8 est signalé sans faire tomber le lanceur.
