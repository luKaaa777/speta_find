#!/usr/bin/env bash
# Face o copie de siguranță în folderul backups/: arhivele de pe acest calculator (folderul
# arhive/) și setările aplicației. O arhivă de pe NAS se salvează pe NAS (vedeți
# docs/INSTALARE.md). Aplicația este oprită câteva secunde, ca copia să fie completă.
source "$(dirname "${BASH_SOURCE[0]}")/_comun.sh"

verifica_docker
mkdir -p backups
fisier="arhiva-$(marca_timp).tar.gz"

info "Se oprește aplicația pentru copiere..."
oprire_aplicatie
trap 'pornire_aplicatie' EXIT

info "Se copiază arhiva în backups/$fisier ..."
docker compose run --rm --no-deps -T \
  --user "$(id -u):$(id -g)" \
  -v "$PWD/backups:/backups" \
  --entrypoint tar app -czf "/backups/$fisier" -C / app/data arhive/local

ok "Copie de siguranță creată: backups/$fisier ($(du -h "backups/$fisier" | cut -f1))"
echo "   Păstrați o copie și în afara acestui calculator (disc extern, stocare criptată)."
