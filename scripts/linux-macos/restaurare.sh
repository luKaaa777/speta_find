#!/usr/bin/env bash
# Înlocuiește arhiva curentă cu o copie de siguranță.
#   scripts/linux-macos/restaurare.sh                       -> alegeți din backups/
#   scripts/linux-macos/restaurare.sh /cale/arhiva-....tar.gz
# Arhiva curentă este salvată mai întâi automat în backups/.
source "$(dirname "${BASH_SOURCE[0]}")/_comun.sh"

verifica_docker

sursa="${1:-}"
if [[ -z "$sursa" ]]; then
  shopt -s nullglob
  copii=(backups/*.tar.gz)
  if [[ ${#copii[@]} -eq 0 ]]; then
    eroare "Nu există copii de siguranță în backups/. Dați calea fișierului: $0 /cale/fisier.tar.gz"
    exit 1
  fi
  echo "Copii de siguranță disponibile:"
  PS3="Alegeți numărul copiei de restaurat: "
  select ales in "${copii[@]}"; do
    [[ -n "$ales" ]] && { sursa="$ales"; break; }
  done
fi
if [[ ! -f "$sursa" ]]; then
  eroare "Fișierul nu există: $sursa"
  exit 1
fi

folder="$(cd "$(dirname "$sursa")" && pwd)"
nume="$(basename "$sursa")"

echo
echo "ATENȚIE: arhiva curentă va fi înlocuită cu $nume."
echo "(Înainte de asta se face automat o copie de siguranță a arhivei curente.)"
read -r -p "Scrieți DA pentru a continua: " confirmare
if [[ "$confirmare" != "DA" ]]; then
  echo "Anulat. Nu s-a schimbat nimic."
  exit 0
fi

"$(dirname "${BASH_SOURCE[0]}")/backup.sh"

info "Se oprește aplicația..."
oprire_aplicatie
trap 'pornire_aplicatie' EXIT

info "Se restaurează $nume ..."
docker compose run --rm --no-deps -T --user 0 \
  -v "$folder:/restaurare:ro" \
  --entrypoint sh app -c '
    set -e
    tar -tzf "/restaurare/$1" >/tmp/continut
    find /app/data /arhive/local -mindepth 1 -delete
    if grep -q "^app/data/" /tmp/continut; then
      tar -xzf "/restaurare/$1" -C /
    else
      # copie făcută de versiunea 1.0: doar folderul de date (mutat în arhivă la pornire)
      tar -xzf "/restaurare/$1" -C /app/data
    fi
    chown -R 1000:1000 /app/data /arhive/local
  ' sh "$nume"

pornire_aplicatie
trap - EXIT
asteapta_aplicatia
ok "Restaurare încheiată."
