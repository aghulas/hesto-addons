# Dépôt d'add-ons (privé)

Ce dépôt est **cloné en entier par le Supervisor de chaque automate abonné**. Il ne porte donc que des
métadonnées : aucun `Dockerfile`, aucune source. Le code de chaque brique vit dans son dépôt privé, dont la CI
pousse une image précompilée sur le registre privé ; `config.yaml` la désigne par sa clé `image:`.

```
repository.yaml
<slug>/
  config.yaml      métadonnées, options, `image:` (sans étiquette : le Supervisor ajoute `version:`)
  DOCS.md  CHANGELOG.md  translations/{fr,en}.yaml
  icon.png  logo.png   (à fournir par le kit de marque)
outils/            contrôles et montée de version, utilisés par la CI
```

## Deux canaux, deux branches

| Branche | Suivie par | Reçoit |
|---|---|---|
| `pilote` | l'automate pilote (`…/hesto-addons#pilote`) | les pull requests automatiques de montée de version |
| `parc` (branche par défaut) | tous les autres automates | une pull request `pilote` → `parc`, ouverte à la main après le délai d'observation |

Un seul dépôt et deux branches plutôt que deux dépôts : un seul endroit pour les jetons, les clés de déploiement
et la CI, et promouvoir une version au parc est une fusion relisible (`gh pr create --base parc --head pilote`).
Un automate ajouté sans préciser de branche suit la branche par défaut, donc le canal prudent.

## Montée de version

1. Une étiquette `vX.Y.Z` sur le dépôt d'une brique : sa CI publie l'image puis pousse ici une branche
   `maj/<slug>-X.Y.Z` (clé de déploiement propre à la brique), préparée par `outils/monter-version.sh`.
2. La CI de ce dépôt (`.github/workflows/valider.yml`) valide la branche et ouvre la pull request vers `pilote`.
3. Fusionner la pull request, c'est publier la version sur le canal pilote.

La première déclaration d'un add-on (dossier, documentation, traductions) se fait à la main.

## Ce que la CI vérifie

- `outils/verifier.py` : métadonnées seulement, slug, version `X.Y.Z`, section du journal, traductions ;
- le linter d'add-ons `frenck/action-addon-linter`, sur chaque `config.yaml` ;
- `outils/verifier-registre.sh` : l'image de la version annoncée existe au registre pour chaque architecture.

Aucun secret, aucune donnée de site dans ce dépôt.
