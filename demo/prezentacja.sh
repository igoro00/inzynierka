#!/usr/bin/env bash
# Prezentacja: dwa scenariusze wykonywane na żywo przez agenta Antigravity (okno Chrome jest widoczne).
#
# Model: zmienna MODEL (domyślnie gemini-4-hydrogen-low — słabszy model badania od 4.12.2026).
# Opis zachowania poniżej dotyczy wycofanego gemini-3.8-flash-low; dla nowego modelu jeszcze niezweryfikowany.
#
# 1. RA-03 (poziom 1) — akceptacja recenzji; gemini-3.8-flash-low wykonywał go poprawnie.
# 2. RA-14 (poziom 3) — segment dla klienta z największą liczbą zamówień w sierpniu 2026; ten model
#    zwykle wybiera złego klienta (Dominic Roberts zamiast Laney Legros), bo lista zamówień jest podzielona
#    na zakładki statusów. Agent działa niedeterministycznie: w 4 przebiegach ważnych porażka wystąpiła 2 razy.
#
# Wymaga działającego środowiska: docker compose -f env/docker-compose.yml up -d

set -uo pipefail
cd "$(dirname "$0")/../harness"
MODEL="${MODEL:-gemini-4-hydrogen-low}"

run() {
    echo "\$ $*"
    "$@"
    echo
}

echo "Przypadek 1: RA-03"
run uv run bench uruchom RA-03 -w A -m "$MODEL" --seria prezentacja

read -rp "Enter, aby przejść do przypadku 2..."
echo

echo "Przypadek 2: RA-14"
run uv run bench uruchom RA-14 -w A -m "$MODEL" --seria prezentacja
