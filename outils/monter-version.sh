#!/bin/sh
# Monte la version d'un add-on : « version: » de config.yaml et nouvelle section en tête de CHANGELOG.md.
# Usage : outils/monter-version.sh <dossier de l'add-on> <X.Y.Z> <fichier de notes>
# Appelé par la CI de chaque brique, sur une branche maj/<add-on>-<version>.
set -eu
cd "$(dirname "$0")/.."

addon="$1"; version="$2"; notes="$3"
case "$notes" in /*) ;; *) notes="$OLDPWD/$notes" ;; esac

printf '%s' "$version" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$' || { echo "Version invalide : $version" >&2; exit 1; }
[ -f "$addon/config.yaml" ] || { echo "Add-on inconnu : $addon" >&2; exit 1; }
[ -s "$notes" ] || { echo "Notes de version vides : $notes" >&2; exit 1; }

if grep -q "^## $version\$" "$addon/CHANGELOG.md"; then
    echo "$addon est déjà en $version."
    exit 0
fi

sed -E "s/^version: .*/version: \"$version\"/" "$addon/config.yaml" > "$addon/config.yaml.tmp"
mv "$addon/config.yaml.tmp" "$addon/config.yaml"

# La nouvelle section se place avant la première section existante.
awk -v version="$version" -v notes="$notes" '
    /^## / && !fait {
        print "## " version "\n"
        vides = 0
        while ((getline ligne < notes) > 0) {
            if (ligne == "") { vides++; continue }
            while (vides > 0) { print ""; vides-- }
            print ligne
        }
        print ""
        fait = 1
    }
    { print }
' "$addon/CHANGELOG.md" > "$addon/CHANGELOG.md.tmp"
mv "$addon/CHANGELOG.md.tmp" "$addon/CHANGELOG.md"
echo "$addon : version $version."
