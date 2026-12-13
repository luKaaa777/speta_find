#!/usr/bin/env bash
# Instalează Arhiva Notarială: construiește aplicația, descarcă modelul local de limbaj,
# pornește totul și creează o scurtătură. Rulați din nou oricând; nu se pierd date.
source "$(dirname "${BASH_SOURCE[0]}")/_comun.sh"

verifica_docker

if [[ ! -f .env ]]; then
  cp .env.example .env
  ok "Am creat fișierul de configurare .env"
fi

# Pe Linux, aplicația din container scrie în arhive/ ca utilizatorul 1000. Dacă utilizatorul
# acestui calculator are alt număr, folderul trebuie să-i permită să scrie.
if [[ "$(uname)" == "Linux" && "$(id -u)" != "1000" ]]; then
  chmod a+rwx arhive
fi

info "Se construiește aplicația (prima dată: 10–30 de minute, necesită internet)..."
docker compose up -d --build

info "Se verifică modelul local de limbaj ($MODEL_IMPLICIT)..."
asteapta_ollama
if docker compose exec -T ollama ollama list | awk 'NR>1 {print $1}' | grep -qx "$MODEL_IMPLICIT"; then
  ok "Modelul $MODEL_IMPLICIT este deja descărcat"
else
  info "Se descarcă modelul $MODEL_IMPLICIT (aproximativ 3,3 GB, o singură dată)..."
  docker compose exec -T ollama ollama pull "$MODEL_IMPLICIT"
  ok "Modelul $MODEL_IMPLICIT a fost descărcat"
fi

asteapta_aplicatia

# Scurtătură care deschide aplicația în browser.
if [[ "$(uname)" == "Darwin" ]]; then
  cat >"$HOME/Desktop/Arhiva Notarială.webloc" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict><key>URL</key><string>$ADRESA</string></dict></plist>
EOF
  ok "Scurtătură creată pe Desktop"
else
  aplicatii="$HOME/.local/share/applications"
  mkdir -p "$aplicatii"
  cat >"$aplicatii/arhiva-notariala.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Arhiva Notarială
Comment=Arhiva de documente a biroului notarial
Exec=xdg-open $ADRESA
Icon=folder-documents
Terminal=false
Categories=Office;
EOF
  chmod +x "$aplicatii/arhiva-notariala.desktop"
  birou="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
  if [[ -d "$birou" ]]; then
    cp "$aplicatii/arhiva-notariala.desktop" "$birou/"
    chmod +x "$birou/arhiva-notariala.desktop"
  fi
  ok "Scurtătură creată în meniul de aplicații"
fi

echo
ok "Instalare încheiată. Arhiva Notarială este la $ADRESA"
echo "   Aplicația pornește automat odată cu Docker. Ghidul de utilizare: docs/GHID-UTILIZARE.md"
deschide_browser
