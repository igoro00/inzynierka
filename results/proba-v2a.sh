#!/bin/sh
# Seria próbna v2.0 (RA-25..RA-128), Chrome bez okna. Wznowienie: uruchomić ponownie ten sam skrypt
# (przebiegi zapisane w serii są pomijane). Log dopisywany do results/proba-v2a.log.
cd "$(dirname "$0")/../harness" || exit 1
export PYTHONUNBUFFERED=1
xargs -a ../results/proba-v2a.ids uv run bench seria -w A -m gemini-3.8-flash-low --seria proba-v2a --headless --powtorz-niewazne \
  --notatka "przebieg próbny v2.0 (RA-25..RA-128), tylko wykrywanie niejednoznacznych poleceń" 2>&1 \
  | tee -a ../results/proba-v2a.log
