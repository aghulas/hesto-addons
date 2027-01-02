# Journal des modifications

## 2027.1.2

Corrections de la collecte : un seul message anormal reçu sur le bus pouvait la bloquer ou l'arrêter.

À faire avant la mise à jour :

- **Rien depuis la 2027.1.1** : ni option, ni fichier, ni migration. Le retour à la 2027.1.1 ne demande rien non plus,
  mais ramène ces défauts.
- **Depuis la 2027.1.0** : lire aussi la section 2027.1.1, ses deux migrations s'appliquent.

Changements :

- **Un message reçu ne peut plus bloquer ni arrêter la collecte.** Un texte qui contenait un caractère nul empêchait
  toutes les écritures suivantes, et ce qui attendait en mémoire était perdu à l'arrêt ; un descripteur qui contenait
  une moitié de paire UTF-16, un entier démesuré ou un message trop imbriqué arrêtaient le collecteur. Un sujet ou
  une grandeur au nom démesuré bloquait aussi les écritures : au-delà de 300 caractères, il n'est plus collecté.
  Défauts présents depuis les premières versions. Ces caractères sont remplacés par « � » dès la réception. Même
  protection pour les textes du pont que le service de commandes garde en base.
- Un descripteur qui contient un nombre invalide (`NaN`, infini) est gardé en base, ce nombre devenant `null`. Il servait
  déjà, mais sa version n'était jamais enregistrée. Un numéro de format `true` est refusé.

## 2027.1.1

Première version qui contient le service de commandes bornées. **Il ne démarre pas** tant que `commands.yaml` n'est pas
déposé, et rien ne demande de le déposer pour mettre à jour.

À faire avant la mise à jour :

- **Rien pour un site qui ne fait que collecter** : aucune option obligatoire, aucun fichier à changer. Les migrations
  0006 et 0007 ajoutent des tables, sans toucher aux existantes.
- **Accord et rapport avec un compte aux droits donnés table par table** : sans rien faire, ils marchent comme
  avant. Pour qu'ils voient les maintiens demandés, une fois le service en marche :
  `GRANT SELECT ON command, command_path, command_change, command_linked TO compte;`. Les comptes de l'add-on
  `hesto-postgres` ont déjà ce droit.
- **Garder une copie de `building.yaml`.** La 2027.1.0 refuse un fichier qui porte la nouvelle clé `commands`. Elle
  continue alors de collecter, mais son accord, son rapport et sa vue ne savent plus lire le modèle en service.
- **Pour revenir à la 2027.1.0** après avoir servi les commandes : couper l'interrupteur, attendre que tous les
  maintiens soient rendus, remettre l'ancien `building.yaml`, puis installer l'ancienne version. La base n'est pas à
  toucher ; `commands.yaml` et les nouvelles options sont ignorés.
- **Pour lancer le service de commandes** : un compte de base et un compte du broker à lui, puis `commands.yaml`
  (voir la documentation du module).

Changements :

- Commandes bornées (`python -m hesto_product.commands`) : tenir une pièce à une valeur jusqu'à une heure donnée,
  par le coordinateur de pièces. Le module lance le service et sa surveillance **seulement si `commands.yaml` est
  déposé** ; sinon il fait exactement la même chose que la 2027.1.0. L'interrupteur est coupé à l'installation et
  aucune pièce n'est ouverte. Essayé hors site seulement.
- Chaque service a son processus et ses secrets. Une mauvaise configuration, un secret absent ou un plantage du
  service ne touche pas la collecte. Un seul service par base.
- Journal du module : si le mot de passe de la base contient un « @ » ou un « / » non encodé, l'adresse n'est plus
  affichée, car sa fin passait pour un nom d'hôte. L'attente de la base ne change pas.
- Options facultatives : `commands_database_dsn`, `commands_mqtt_password`, `alert_smtp_password`.
- Alertes en base, une seule ouverte par problème, prises en charge avec un nom (`prendre`). Avis par e-mail chiffré,
  **coupé par défaut**.
- Droits de base par compte : `scripts/droits-service.sql`, `scripts/droits-interface.sql`.
- Une commande est refusée si le circuit configuré pour la pièce n'est pas celui qui alimente ses têtes dans le modèle.
- Versions d'aiomqtt (2.5.1) et de paho-mqtt (2.2.0) figées.
- Migration `0006_commandes_bornees.sql` : tables des commandes, ajoutées même si le service ne sert pas. Aucune
  table existante n'est modifiée. Aucune clé de configuration nouvelle pour les services en place.
- Migration `0007_fermetures_liens_alertes.sql` : fermetures déclarées, équipements tenus, liens avec les
  changements relevés, alertes. Des tables en plus, aucune table existante modifiée.
- Modèle du bâtiment : clé facultative `commands: true` sur une liaison de tête, le chemin des commandes bornées.
  Sans elle, l'empreinte du modèle ne change pas. Un rechargement qui changerait le chemin d'une pièce tenue est
  refusé ; la collecte continue.
- Commandes bornées : trois sources de fermeture (coordinateur, vacances du circuit lues en base, déclaration du
  technicien), contrôlées sur toute la durée demandée ; inconnu refuse. Actions `fermer` et `rouvrir`.
- Accord et rapport : un maintien demandé est dit « demandé », et les changements qu'une commande a causés ne sont
  plus comptés comme des gestes. Sans commande en base, les sorties sont identiques à celles de la 2027.1.0.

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
