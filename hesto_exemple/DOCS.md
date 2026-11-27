# Brique d'exemple

Cette brique ne pilote rien. Elle sert à vérifier qu'un automate reçoit bien les modules et leurs mises à jour :
au démarrage, elle lit ses options et écrit une ligne dans son journal.

## Options

| Option | Rôle |
|---|---|
| `site` | Nom du site, repris dans le journal. |
| `log_level` | Niveau de journal : `debug`, `info`, `warning` ou `error`. |

## Vérifier qu'elle tourne

L'onglet « Journal » doit montrer une ligne « Brique d'exemple démarrée » avec le nom du site.
