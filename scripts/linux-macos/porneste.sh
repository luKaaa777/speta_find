#!/usr/bin/env bash
# Pornește Arhiva Notarială și o deschide în browser.
source "$(dirname "${BASH_SOURCE[0]}")/_comun.sh"

verifica_docker
info "Se pornește Arhiva Notarială..."
docker compose up -d
asteapta_aplicatia
deschide_browser
