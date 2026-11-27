#!/bin/sh
# Vérifie que l'image de la version annoncée par chaque add-on existe au registre, pour chaque architecture
# déclarée. Suppose une session « docker login » ouverte sur le registre (la CI s'en charge).
set -eu
cd "$(dirname "$0")/.."

plateforme() { case "$1" in aarch64) echo linux/arm64 ;; amd64) echo linux/amd64 ;; *) echo "inconnue/$1" ;; esac; }

echecs=0
python3 outils/verifier.py --images > /tmp/images.txt
while read -r image version archs; do
    for arch in $archs; do
        ref="$(printf '%s' "$image" | sed "s/{arch}/$arch/"):$version"
        if ! brut="$(docker buildx imagetools inspect --raw "$ref" 2>/tmp/erreur.txt)"; then
            echo "ÉCHEC  $ref introuvable ou inaccessible : $(tr '\n' ' ' < /tmp/erreur.txt)"
            echecs=$((echecs + 1)); continue
        fi
        # Manifeste multi-architecture : la plate-forme doit y figurer. Image simple ({arch} dans le nom) : elle existe.
        if printf '%s' "$brut" | jq -e '.manifests' >/dev/null 2>&1; then
            if printf '%s' "$brut" | jq -r '.manifests[].platform | "\(.os)/\(.architecture)"' | grep -qx "$(plateforme "$arch")"; then
                echo "ok     $ref ($arch)"
            else
                echo "ÉCHEC  $ref existe, sans la plate-forme $(plateforme "$arch")"
                echecs=$((echecs + 1))
            fi
        else
            echo "ok     $ref ($arch, image simple)"
        fi
    done
done < /tmp/images.txt
if [ "$echecs" -ne 0 ]; then
    echo "$echecs image(s) manquante(s) ou illisible(s) : ne pas fusionner."
    echo "Si l'image existe : ce dépôt n'a pas encore le droit de la lire. Sur GitHub, ouvrir le paquet,"
    echo "« Package settings » > « Manage Actions access » > ajouter ce dépôt avec le rôle « Read »."
    exit 1
fi
