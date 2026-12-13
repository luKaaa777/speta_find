# Funcții comune pentru scripturile Arhiva Notarială (Linux și macOS). Nu se rulează direct.
# shellcheck shell=bash

set -euo pipefail

# Toate comenzile rulează din folderul principal al aplicației.
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
# Arhivele de pe acest calculator (montat în container). Creat aici, nu de Docker, ca să
# aparțină utilizatorului, nu lui root.
mkdir -p arhive

MODEL_IMPLICIT="${MODEL:-gemma3:4b}"

port_aplicatie() {
  local port=""
  if [[ -f .env ]]; then
    port="$(grep -E '^PORT=' .env | tail -n 1 | cut -d= -f2 | tr -d '[:space:]"' || true)"
  fi
  echo "${PORT:-${port:-8000}}"
}

ADRESA="http://127.0.0.1:$(port_aplicatie)"

info() { printf '\033[1;34m==>\033[0m %s\n' "$*"; }
ok() { printf '\033[1;32m✓\033[0m %s\n' "$*"; }
eroare() { printf '\033[1;31mEroare:\033[0m %s\n' "$*" >&2; }

verifica_docker() {
  if ! command -v docker >/dev/null 2>&1; then
    eroare "Docker nu este instalat. Vedeți docs/INSTALARE.md, pasul 1."
    exit 1
  fi
  local mesaj
  if ! mesaj="$(docker info 2>&1 >/dev/null)"; then
    if grep -qi "permission denied" <<<"$mesaj"; then
      eroare "Utilizatorul curent nu are acces la Docker. Rulați: sudo usermod -aG docker \$USER, apoi deconectați-vă și reconectați-vă."
    else
      eroare "Docker nu rulează. Porniți Docker Desktop (sau serviciul docker) și încercați din nou."
    fi
    exit 1
  fi
  if ! docker compose version >/dev/null 2>&1; then
    eroare "Lipsește Docker Compose. Instalați pachetul docker-compose-plugin (vedeți docs/INSTALARE.md)."
    exit 1
  fi
}

asteapta_aplicatia() {
  info "Se așteaptă pornirea aplicației (la prima pornire poate dura un minut)..."
  local i
  for i in $(seq 1 150); do
    if curl -fs -o /dev/null "$ADRESA/api/health"; then
      ok "Aplicația rulează la $ADRESA"
      return 0
    fi
    sleep 2
  done
  eroare "Aplicația nu a pornit în 5 minute. Vedeți jurnalul cu: docker compose logs app"
  exit 1
}

asteapta_ollama() {
  local i
  for i in $(seq 1 60); do
    if docker compose exec -T ollama ollama list >/dev/null 2>&1; then
      return 0
    fi
    sleep 2
  done
  eroare "Serverul de modele (Ollama) nu a pornit. Vedeți: docker compose logs ollama"
  exit 1
}

deschide_browser() {
  if command -v open >/dev/null 2>&1 && [[ "$(uname)" == "Darwin" ]]; then
    open "$ADRESA"
  elif command -v xdg-open >/dev/null 2>&1; then
    xdg-open "$ADRESA" >/dev/null 2>&1 || true
  else
    info "Deschideți în browser: $ADRESA"
  fi
}

oprire_aplicatie() {
  docker compose stop app >/dev/null
}

pornire_aplicatie() {
  docker compose start app >/dev/null
}

marca_timp() {
  date +%Y-%m-%d_%H-%M
}
