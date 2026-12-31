# Pont des équipements

Ce module lit des équipements du bâtiment (centrales de traitement d'air, extracteurs, régulateurs) en Modbus TCP et publie
leurs valeurs sur le broker de l'automate. **Il est en lecture seule** : il n'a pas de sujet de commande, et son client Modbus
ne sait pas écrire.

Il ne contient ni profil, ni adresse, ni compte. Il n'a pas d'option : tout est dans des fichiers.

## Mise en service

1. Installer et démarrer l'add-on **Mosquitto broker**. Le compte est donné par le superviseur : rien à saisir.
2. Démarrer le module une première fois. Il refuse la configuration absente et s'arrête sans rien contacter : ce démarrage
   crée son dossier, `<identifiant>_fieldbus2mqtt`, dans le partage Samba `app_configs` (`addon_configs` avant Samba 12.10).
3. Y déposer les fichiers :

| Fichier | Rôle |
|---|---|
| `fieldbus2mqtt.toml` | Obligatoire, **sous ce nom exact** : le module n'en lit pas d'autre. Broker (`core-mosquitto`), appareils, cadences. Un mot de passe y est refusé. |
| déclaration du site | Nommée par `bridge.site`. Adresse, identité et empreinte du profil de chaque appareil. |
| profils | Nommés par `devices.<nom>.profile`. À copier tels quels : le module contrôle leur empreinte. |

Le détail des réglages et des sujets publiés est dans le [dépôt du pont](https://github.com/aghulas/fieldbus2mqtt).

4. Compter les connexions : certains régulateurs n'en acceptent que très peu, et une de trop en coupe une existante. Le
   module en ouvre une par appareil et la rend après chaque passage.
5. Démarrer le module et lire son journal (ci-dessous).
6. Une fois les valeurs contrôlées, activer **Démarrer au démarrage**, sinon le module reste arrêté après un redémarrage
   de la machine, et **Chien de garde**, qui le relance s'il s'arrête sur une erreur.

## Vérifier qu'il tourne

Le journal doit montrer « Connected to the broker », puis « <appareil> answers » pour chacun.

| Message | Que faire |
|---|---|
| `Configuration refused: …` | Le module s'est arrêté. Corriger ce que dit le message, puis redémarrer le module. |
| `… fingerprint of the profile different …` | Le profil déposé n'est pas celui que la déclaration du site attend : remettre le bon fichier, sans le modifier. |
| `Waiting for the broker: …` | Démarrer Mosquitto ; le module continue seul. |
| `Broker: … Not authorized …` | Le compte a changé depuis le démarrage (Mosquitto réinstallé) : redémarrer le module. Le chien de garde ne le voit pas. |
| `<appareil> does not answer any more` | L'appareil ou le réseau. Le module réessaie seul. |

Un changement de fichier n'est pris en compte qu'au redémarrage du module.

## Le retirer

Arrêter puis désinstaller le module. Ses derniers messages restent sur le broker, avec leur heure de lecture ; son sujet
`<base>/bridge/state` y vaut `offline`.
