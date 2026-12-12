#!/usr/bin/env bash
# Oprește Arhiva Notarială. Datele rămân neatinse; porniți din nou cu porneste.sh.
source "$(dirname "${BASH_SOURCE[0]}")/_comun.sh"

verifica_docker
info "Se oprește Arhiva Notarială..."
docker compose stop
ok "Aplicația este oprită. Pentru a o porni din nou: scripts/linux-macos/porneste.sh"
