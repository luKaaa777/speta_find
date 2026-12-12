#!/usr/bin/env bash
# Actualizează Arhiva Notarială la versiunea din acest folder (sau, pentru o copie
# descărcată cu git, la cea mai nouă versiune). Face mai întâi o copie de siguranță.
source "$(dirname "${BASH_SOURCE[0]}")/_comun.sh"

verifica_docker

if [[ -d .git ]] && command -v git >/dev/null 2>&1; then
  info "Se descarcă cea mai nouă versiune..."
  git pull --ff-only
fi

if docker compose ps --status running --services 2>/dev/null | grep -qx app; then
  info "Copie de siguranță înainte de actualizare..."
  "$(dirname "${BASH_SOURCE[0]}")/backup.sh"
fi

info "Se reconstruiește aplicația..."
docker compose up -d --build
# Ștergem doar imaginile vechi ale acestei aplicații, nu și pe ale altor programe.
docker image prune -f --filter "label=ro.arhiva-notariala=1" >/dev/null || true
asteapta_aplicatia
ok "Actualizare încheiată: versiunea $(curl -fs "$ADRESA/api/health" | sed -n 's/.*"version": *"\([^"]*\)".*/\1/p')"
