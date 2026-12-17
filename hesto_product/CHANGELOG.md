# Journal des modifications

## 0.1.0

- Première version de l'add-on de l'étage produit. Premier service : le collecteur, qui ne publie rien sur le bus
  quand `status_topic` est vide.
- Configuration du site lue dans le dossier de configuration de l'add-on ; adresse de la base et mot de passe du
  broker saisis dans les options.
- Au démarrage : contrôle de la configuration, attente de la base, migrations, mise en service du modèle du
  bâtiment. Un fichier de site illisible ou qui n'est pas en UTF-8 est signalé sans faire tomber le lanceur.
