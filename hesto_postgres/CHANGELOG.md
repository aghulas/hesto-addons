# Journal des modifications

## 0.1.2

Première version publiée. Les versions 0.1.0 et 0.1.1 n'ont existé que sur la maquette (add-on construit sur la
machine virtuelle Home Assistant OS, 14/12/2026) ; leurs corrections sont reprises ici.

- PostgreSQL 17 officiel, sans extension. Bases et comptes déclarés dans les options : par base, un accès
  `owner`, `write` ou `read` par compte. Le super-utilisateur n'a pas d'accès réseau ; le port n'est pas publié sur
  l'automate.
- Données dans le dossier persistant du module. Avant chaque sauvegarde de Home Assistant, export logique
  (`pg_dump`) de chaque base : la sauvegarde emporte l'export, pas le dossier de données. Au démarrage sans
  dossier de données, l'export est repris ; les mots de passe sont remis depuis les options.
- Reprise après une restauration : les fichiers de l'export, rendus à root par le superviseur, sont rendus à
  postgres avant la reprise (constaté sur la maquette en 0.1.0 : « Permission denied », module arrêté sans rien
  perdre).
- L'export écrit son début, sa durée et sa taille dans le journal du module.
- Un dossier de données d'une autre version majeure est refusé sans être modifié.
