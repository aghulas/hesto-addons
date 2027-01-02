# Collecte et analyse

Ce module porte l'étage du produit sur l'automate. Son premier service est le **collecteur** : abonné aux sujets
d'état des ponts sur le broker de l'automate, il écrit les mesures dans la base du site et tient le journal des
changements de réglages et de consignes. Il **ne publie rien** vers les équipements.

Il peut aussi lancer le **service de commandes bornées**, qui tient une pièce à une valeur jusqu'à une heure donnée.
Ce service ne démarre que si `commands.yaml` est déposé ; l'interrupteur est alors encore coupé, et aucune pièce
n'est ouverte sans y être écrite. Il n'a pas encore servi sur un site.

Il ne contient ni configuration de site ni secret : la configuration se dépose dans son dossier, les secrets
se saisissent dans ses options.

## Avant de le démarrer

1. **La base** : une base PostgreSQL joignable depuis l'automate, et un compte qui y crée ses tables.
2. **Le compte du broker** : un compte propre au collecteur, dont le nom est dans `collector.yaml`. La lecture seule
   sur le bus est tenue par le collecteur (`status_topic` vide : il ne publie rien). Ne pas compter sur le broker
   pour la tenir : lors d'un essai sur la maquette (add-on Mosquitto officiel 7.1.3, 14/12/2026), ce compte a pu
   publier alors que la liste de contrôle d'accès personnalisée de l'add-on était active. Constat à contre-vérifier.
3. **La configuration du site**, déposée dans le dossier de configuration de ce module (sur l'hôte
   `app_configs/<identifiant>_hesto_product`, monté en lecture seule sur `/config` ; partage Samba `addon_configs`
   *à valider*) :

| Fichier | Rôle |
|---|---|
| `collector.yaml` | Obligatoire. Broker, sources à collecter, grandeurs surveillées, sujet des compteurs (`meters`, facultatif). `password_env` vaut `HESTO_MQTT_PASSWORD`, `dsn_env` vaut `HESTO_DB_DSN`. `status_topic` vide : le collecteur ne publie rien, pas même son état. |
| `building.yaml` | Facultatif. Modèle du bâtiment, mis en service dans la base à chaque démarrage (sans effet s'il n'a pas changé). |
| `accord.yaml` | Facultatif. Configuration de la supervision de l'accord et du rapport : contrôlée au démarrage, lue à la demande. |
| `commands.yaml` | Facultatif. Sa présence fait lancer le service de commandes et sa surveillance. `dsn_env` vaut `HESTO_COMMANDS_DB_DSN`, `mqtt.password_env` vaut `HESTO_COMMANDS_MQTT_PASSWORD`, `alerts.email.password_env` vaut `HESTO_COMMANDS_SMTP_PASSWORD`, `collector` vaut `collector.yaml`. |

## Options

| Option | Rôle |
|---|---|
| `database_dsn` | Adresse de la base, compte et mot de passe compris : `postgresql://compte:motdepasse@hôte:5432/base`. Dans le mot de passe, « @ », « / », « : » et « % » s'écrivent `%40`, `%2F`, `%3A` et `%25`. Obligatoire : le module ne démarre pas tant qu'elle n'est pas saisie. Sans `connect_timeout` dans l'adresse, le module en pose un de 5 s : à l'arrêt, une tentative de connexion vers une base injoignable ne dure pas plus. |
| `mqtt_password` | Mot de passe du compte du broker. Vide si le broker n'en demande pas. |
| `log_level` | `info` en service, `debug` pour un dépannage. |
| `commands_database_dsn` | Facultatif, sert avec `commands.yaml`. Adresse de la base avec un **autre compte** que celui de `database_dsn`, mot de passe écrit de la même façon ; sinon le service n'est pas lancé, et la collecte continue. |
| `commands_mqtt_password` | Facultatif, sert avec `commands.yaml`. Mot de passe du compte du broker réservé aux commandes, différent de celui du collecteur. |
| `alert_smtp_password` | Facultatif. Mot de passe du serveur de courrier, si `commands.yaml` active l'avis par e-mail. |

Les options sont lisibles par un administrateur de l'automate et font partie de ses sauvegardes. Une option peut
aussi valoir `!secret <nom>` : le superviseur la lit alors dans le `secrets.yaml` de l'automate.

## Ce qu'il fait au démarrage

1. Il contrôle `collector.yaml` ; une erreur l'arrête, et le journal dit quoi corriger (fichier attendu en
   UTF-8).
2. Il attend la base, sans limite et en le disant, puis applique les migrations du schéma.
3. Il met en service le modèle du bâtiment s'il est déposé. Un modèle invalide n'arrête pas la collecte : le
   précédent reste en service.
4. Il collecte. Si la base tombe ensuite, les mesures attendent en mémoire et sont écrites à son retour ; si le
   broker tombe, il s'y reconnecte seul.

Pour qu'un changement de configuration soit pris en compte, redémarrer le module.

## Le service de commandes

À préparer avant de déposer `commands.yaml` :

1. **Un compte de base à lui.** Avec le module PostgreSQL du site, lui ajouter un compte d'accès `write`.
2. **Un compte du broker à lui**, limité à l'écriture sur `danfoss_rooms/bridge/request/room/hold` et
   `danfoss_rooms/bridge/request/room/release-hold`, et à la lecture de `danfoss_rooms/#` et `zigbee2mqtt/#`. Vérifier
   que le broker refuse vraiment le reste (voir plus haut).
3. **`building.yaml`** : `commands: true` sur une seule liaison de chaque tête, celle de la source `zigbee2mqtt/+`.

Une erreur dans `commands.yaml`, une option vide ou un plantage ne coupent que ce service : la collecte continue, et
le journal dit « service de commandes coupé » ou « relance dans … ». L'interrupteur est dans la base ; seul un
technicien le remet.

**Couper tout de suite** : action `interrupteur coupe` de l'entrée du technicien. Arrêter le module ne rend pas les
maintiens en cours : le coordinateur de pièces les rend à leur heure.

**Revenir à la 2027.1.0** : couper l'interrupteur, attendre que chaque maintien soit rendu (`etat`), remettre
l'ancien `building.yaml` (sans `commands`), puis installer l'ancienne version. La base n'est pas à toucher.

## Vérifier qu'il tourne

L'onglet « Journal » doit montrer, dans l'ordre : « base jointe », « abonné à … », puis « aucun état publié : le
collecteur est en lecture seule stricte sur le bus » quand `status_topic` est vide.

## Le retirer

Arrêter puis désinstaller le module, en cochant la suppression de son dossier de configuration. Les mesures déjà
écrites restent dans la base, qui ne lui appartient pas.
