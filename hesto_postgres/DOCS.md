# Base de données

Ce module fait tourner la base PostgreSQL 17 du produit sur l'automate : séries, journal des réglages, modèle du
bâtiment. Il ne contient ni marque, ni base, ni compte : tout se déclare dans ses options.

## Options

| Option | Rôle |
|---|---|
| `databases` | Bases à créer. Une base retirée de la liste n'est jamais supprimée : le journal le signale. |
| `logins` | Un compte par module client : `username`, `password` (12 caractères au moins), `database`, `access`. |

Trois accès, par base :

| `access` | Peut | Pour |
|---|---|---|
| `owner` | créer et modifier le schéma, lire, écrire | le module qui applique les migrations (collecteur) |
| `write` | lire, écrire, effacer des lignes | un module qui écrit sans toucher au schéma |
| `read` | lire | rapport, supervision |

Un compte retiré de la liste ne peut plus se connecter ; il n'est pas supprimé. Un mot de passe changé ici est
appliqué au démarrage suivant du module. Le super-utilisateur `postgres` n'a pas de mot de passe et n'est pas
joignable par le réseau.

Les mots de passe des options sont lisibles par un administrateur de l'automate et figurent, chiffrés, dans ses
sauvegardes.

## Comment un autre module s'y connecte

Par le réseau interne des modules, port 5432, au nom que le superviseur donne à ce module : `<dépôt>-hesto-postgres`
(l'identifiant du dépôt, puis le slug, `_` remplacé par `-`). Le module client reçoit ce nom et son mot de passe
dans ses propres options. Le port n'est pas publié sur l'automate ; le technicien peut l'ouvrir le temps d'un
diagnostic, dans l'onglet « Réseau ».

Un module client qui applique un schéma (`CREATE TABLE`, même `IF NOT EXISTS`) a besoin de l'accès `owner` ; un
module qui lit seulement, de l'accès `read`.

Chaque mise à jour, redémarrage ou restauration de ce module coupe les connexions quelques secondes (environ une
seconde mesurée sur la maquette) : le module client doit attendre la base à son démarrage, puis se reconnecter et
rejouer ce qu'il n'a pas pu écrire.

## Sauvegardes

Avant chaque sauvegarde de Home Assistant, le module exporte ses bases (`pg_dump`, format compressé) dans
`/data/export`. La sauvegarde emporte cet export, pas le dossier de données : une copie de fichiers d'une base en
service ne se restaure pas à coup sûr, un export si, et il est plusieurs fois plus petit.

À la restauration, le superviseur remet l'export ; au démarrage, faute de dossier de données, le module crée une
base neuve et y reprend l'export, puis remet les mots de passe des options. Le journal donne la durée de la reprise.

Ce que la sauvegarde ne fait pas : la copie hors de l'automate. Elle se règle côté Home Assistant (emplacement de
sauvegarde réseau) ou par le poste d'exploitation.

## Désinstaller

**Désinstaller le module efface la base** (dossier de données et export). Faire et récupérer une sauvegarde avant.

## Mises à jour

Une mise à jour du module change la version mineure de PostgreSQL 17 et son image ; les données restent. Un passage
à une autre version majeure ne se fait pas par une simple mise à jour : le module refuse de démarrer sur un dossier
de données d'une autre version et le dit dans son journal.
