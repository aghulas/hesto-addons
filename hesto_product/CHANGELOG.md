# Journal des modifications

## 2027.1.0

- Accord et rapport : même résultat, bien plus vite. Les signaux sont parcourus une seule fois au lieu d'être cherchés un
  par un à chaque instant : sur une copie de base de deux semaines, le rapport passe de 42 à 10 s sur un poste. La
  durée sur un automate reste à mesurer.
- Collecteur : un réglage booléen dont le descripteur énumère les valeurs (`value_labels` de clés « true » et « false »)
  est de nouveau journalisé quand il change ; il était compté à tort dans `out_of_labels`.
- Numéro de version : une date, `année.mois.numéro`, à la place de `0.4.0`.
- Rien à faire avant la mise à jour : aucune migration, aucune clé de configuration nouvelle. Retour à la 0.3.0 possible
  sans toucher à la base ni aux fichiers du site.

## 0.3.0

- Vue par régulation (`python -m hesto_product.view`) : un circuit de chauffage en une page autonome, en lecture seule,
  tirée du descripteur du pont et de la base. À lancer à la demande : le module ne la sert pas et ne la met pas à jour.
- Accord et rapport : un appareil qui publie lentement mais normalement n'est plus tenu pour muet au bout de
  `stale_after_min`. Le silence admis vient des délais de lecture que le descripteur du pont annonce, et seulement tant
  que la source parle ; une vraie coupure est relevée comme avant. Un désaccord n'est plus découpé en un constat par
  message de l'appareil, sa durée n'est plus sous-estimée ; la journée d'une sonde extérieure lente compte dans les
  degrés-jours. Rien ne change pour une source sans descripteur.
- Accord : une eau chaude relevée mais inconnue ne permet plus de conclure à « production en marche, têtes fermées ».
- Accord et rapport : les heures sont lues en UTC, quel que soit le réglage de la base.
- Aucune migration, aucune clé de configuration nouvelle : retour à la 0.2.0 possible sans toucher à la base ni aux
  fichiers du site.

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
