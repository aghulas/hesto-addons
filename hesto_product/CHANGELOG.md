# Journal des modifications

## 0.2.0

- Collecteur : section facultative `meters`, relevés de compteur par intervalle (gaz, électricité, eau, degrés-jours),
  rangés dans deux tables à part (migration `0005_compteurs.sql`). L'état publié compte les relevés (`meter_values`,
  `meters_pending`).
- Rapport : consommation des compteurs déclarés (`report.energy`), comparée à une période de référence à climat et types de
  jour égaux ; ventilation, quand le rôle `air_handler` est déclaré. Sans ces sections, le rapport ne change pas. Une
  configuration qui les porte est refusée par les versions précédentes : la déposer après la mise à jour.
- Collecteur : une date hors bornes dans un message (« 0001-01-01 ») n'arrête plus le collecteur ; l'heure de réception
  la remplace.
- Retour à la 0.1.2 possible sans toucher à la base : elle ignore les deux nouvelles tables. Remettre alors l'ancien
  `accord.yaml`.

## 0.1.2

- Collecteur : un réglage dont le descripteur énumère les valeurs (`value_labels`) n'est plus journalisé pour une
  valeur hors de la liste (nombre brut lu à la place du nom, valeur de remplacement du bus). La valeur reste relevée
  en série ; la dernière valeur admise reste la référence, si bien que le retour à la valeur d'avant n'est pas un
  changement. L'état publié du collecteur compte ces lectures (`out_of_labels`).
- Accord : nouveau rôle facultatif d'un circuit, `room_setpoint` (consigne d'ambiance que vise son régulateur). Quand
  une tête grande ouverte reste sous sa consigne alors que son circuit vise plus bas (vacances, hors-gel), le
  désaccord est dit « programmes non accordés » plutôt que « manque en amont ». Une configuration qui déclare ce
  rôle est refusée par les versions précédentes : la déposer sur un automate après la mise à jour.
- Rapport : le résumé ne compte plus parmi les réglages les allers-retours regroupés (valeur rétablie, pas un geste).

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
