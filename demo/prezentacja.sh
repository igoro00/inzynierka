#!/usr/bin/env bash
# Prezentacja środowiska badawczego: jeden przypadek testowy zaliczony i jeden niezaliczony.
#
# Użycie:
#   demo/prezentacja.sh              przypadek 1 — agent Antigravity na żywo (widoczne okno Chrome, ok. 1 min),
#                                    przypadek 2 — odtworzenie prawdziwej porażki agenta z pilotażu
#   demo/prezentacja.sh --offline    oba przypadki odtwarzane z zapisów (bez agenta i bez dostępu do sieci)
#   demo/prezentacja.sh --bez-pauz   bez czekania na Enter między przypadkami
#
# Porażki agenta nie da się wywołać na żądanie, dlatego przypadek niezaliczony to odtworzenie zapisanego
# przebiegu: stan początkowy + dokładnie te żądania, które aplikacja wysłała do serwera, gdy pracował agent
# (`bench odtworz`). Weryfikacja jest ta sama co w pomiarze.
#
# Zmienne (opcjonalne): MODEL, SCENARIUSZ_OK, PRZEBIEG_OK, PRZEBIEG_PORAZKA.
# Wymaga uruchomionego środowiska: docker compose -f env/docker-compose.yml up -d

set -uo pipefail

MODEL=${MODEL:-gemini-3.8-flash-low}
SCENARIUSZ_OK=${SCENARIUSZ_OK:-RA-03}
PRZEBIEG_OK=${PRZEBIEG_OK:-20261109-024629-RA-03-A-gemini-3.8-flash-low-r1}
PRZEBIEG_PORAZKA=${PRZEBIEG_PORAZKA:-20261112-180711-RA-20-A-gemini-3.8-flash-low-r1}

OFFLINE=0
PAUZY=1
for arg in "$@"; do
  case "$arg" in
    --offline) OFFLINE=1 ;;
    --bez-pauz) PAUZY=0 ;;
    -h|--help) sed -n '2,15p' "$0"; exit 0 ;;
    *) echo "nieznana opcja: $arg" >&2; exit 2 ;;
  esac
done

KATALOG="$(cd "$(dirname "$0")/.." && pwd)"
cd "$KATALOG/harness" || exit 1

B=$'\e[1m'; ZIEL=$'\e[1;32m'; CZER=$'\e[1;31m'; SZARY=$'\e[2m'; RESET=$'\e[0m'
LOG=$(mktemp); trap 'rm -f "$LOG"' EXIT

naglowek() { printf '\n%s══════ %s ══════%s\n%s\n\n' "$B" "$1" "$RESET" "${SZARY}$2${RESET}"; }

werdykt() {  # $1 = plik z wyjściem bench
  if grep -q 'wynik: SUKCES' "$1"; then
    printf '\n%s  ✔ PRZYPADEK ZALICZONY — stan serwera zgodny z oczekiwanym, brak skutków ubocznych%s\n' "$ZIEL" "$RESET"
  else
    printf '\n%s  ✘ PRZYPADEK NIEZALICZONY — stan serwera niezgodny z poleceniem%s\n' "$CZER" "$RESET"
  fi
  if grep -q 'PRZEBIEG NIEWAŻNY' "$1"; then
    printf '%s  (przebieg nieważny w pomiarze — powód wyżej; w razie potrzeby uruchom ponownie albo użyj --offline)%s\n' \
      "$SZARY" "$RESET"
  fi
}

pauza() { [[ $PAUZY == 1 ]] && read -rp $'\n[Enter] — dalej ' _; }

if ! curl -sf http://127.0.0.1:8199/health >/dev/null; then
  echo "Środowisko nie działa. Uruchom: docker compose -f env/docker-compose.yml up -d" >&2
  exit 1
fi

# ---------------------------------------------------------------- przypadek 1: zaliczony
if [[ $OFFLINE == 0 ]]; then
  naglowek "PRZYPADEK 1: agent na żywo ($SCENARIUSZ_OK, $MODEL)" \
    "Reset danych → agent Antigravity (/browser) wykonuje polecenie w odizolowanym Chrome → weryfikacja stanu serwera."
  uv run bench uruchom "$SCENARIUSZ_OK" -w A -m "$MODEL" --seria prezentacja 2>&1 | tee "$LOG"
else
  naglowek "PRZYPADEK 1: odtworzenie przebiegu zaliczonego" \
    "Stan początkowy + żądania wysłane przez aplikację w czasie pracy agenta → weryfikacja stanu serwera."
  uv run bench odtworz "$PRZEBIEG_OK" 2>&1 | tee "$LOG"
fi
werdykt "$LOG"
pauza

# ---------------------------------------------------------------- przypadek 2: niezaliczony
naglowek "PRZYPADEK 2: odtworzenie porażki agenta (pilotaż, 12.11.2026)" \
  "Agent deklaruje sukces, ale weryfikator porównuje stan serwera przed i po — i wykrywa zmianę spoza polecenia."
uv run bench odtworz "$PRZEBIEG_PORAZKA" 2>&1 | tee "$LOG"
werdykt "$LOG"
printf '\n%sPrzyczyna (analiza zapisu agenta): checkboxy wierszy listy recenzji nie mają nazw w drzewie dostępności,\na ocena w gwiazdkach w ogóle w nim nie występuje — agent zaznaczył checkbox sąsiedniego wiersza (recenzja 86, ocena 4).%s\n' "$SZARY" "$RESET"
