# Zaplecze badawcze (`bench`)

Python ≥ 3.12, zależności przez [uv](https://docs.astral.sh/uv/). Wymaga uruchomionego środowiska
(`docker compose -f env/docker-compose.yml up -d --build`), Google Chrome i `agy` (Antigravity CLI).

```bash
cd harness
uv sync
uv run pytest                                   # testy weryfikatora i analizy zapisów agenta
uv run bench sprawdz                            # schemat wszystkich scenariuszy
uv run bench kontrola                           # S0 → porażka, rozwiązanie ref. → sukces, + zmiana → skutek uboczny
uv run bench uruchom RA-07 -w A -m gemini-3.8-flash-low --seria pilotaz -r 1
uv run bench macierz --plik ../docs/macierz-pokrycia.md   # pokrycie scenariusz × czynnik
uv run bench wyniki                             # TSR według modelu i wariantu
uv run bench przelicz                           # ponowna ocena ważności po zmianie reguł
uv run bench odtworz <id-przebiegu>             # odtworzenie zapisanego przebiegu (dziennik serwera) + weryfikacja
../demo/prezentacja.sh                          # prezentacja: dwa scenariusze na żywo (RA-03 i RA-14)
uv run python narzedzia/generuj_v2.py [--zapisz]  # generator scenariuszy RA-25..RA-227 (zestaw v2.0)
```

## Moduły

| Plik | Rola |
|---|---|
| `bench/scenario.py` | format scenariusza (YAML, klucze po polsku, polecenie po angielsku ze znacznikiem `{adres}`) |
| `bench/verifier.py` | warunki poprawności (`rekord`, `liczba`, `utworzony`, `usuniety`, `nie_istnieje`), operatory (`zawiera`, `data`, `okolo`, …), różnice S0 → S1 i skutki uboczne |
| `bench/env.py` | klient portu administracyjnego i publicznego API (rozwiązania referencyjne) |
| `bench/agent.py` | przebieg agenta: osobny Chrome z czystym profilem + `CHROME_CONFIG_HOME`, `agy -p "/browser …"`, analiza strumienia i transkryptu subagenta, wykrywanie naruszeń |
| `bench/db.py` | baza wyników SQLite (model z tabeli `tab:model`) |
| `bench/cli.py` | komenda `bench` |
| `bench/czynniki.py` | przypisanie znaczników scenariuszy do czynników z `tab:czynniki` |
| `bench.toml` | adresy wariantów, port administracyjny, modele, okno przeglądarki |

## Przebieg (`bench uruchom`)

1. reset serwera danych do `stan_poczatkowy`, migawka S0,
2. nowa instancja Chrome (widoczne okno; `--headless` tylko do testów) z pustym profilem w katalogu tymczasowym,
3. `agy -p "/browser <polecenie>" --model <model> --output-format stream-json` w pustym katalogu roboczym,
4. **oczekiwanie na opóźnione zapisy** — react-admin domyślnie zapisuje formularze w trybie „undoable”:
   interfejs od razu pokazuje sukces, a żądanie do serwera wychodzi ~5 s później; runner czeka z otwartą
   przeglądarką, aż dziennik zmian serwera przestanie rosnąć (min. 8 s, maks. 30 s),
5. zamknięcie i usunięcie przeglądarki, migawka S1, weryfikacja, zapis do `results/results.sqlite`
   i plików w `results/runs/<id>/` (strumień, transkrypt subagenta, weryfikacja, dziennik serwera),
6. **archiwizacja stanu rozmów** — `~/.gemini/antigravity-cli/{brain,conversations,implicit}/<id>` przebiegu
   (główny agent i subagenci) przenoszone są do `results/runs/<id>/rozmowy/`, aby kolejne przebiegi nie mogły
   odczytać zapisów poprzednich (`bench archiwizuj` robi to samo dla przebiegów już zapisanych).

Serie: `bench seria -w A -m M1 -m M2 --seria NAZWA [-k K] [ID…]` — kolejność losowa (ziarno 251601),
wznawianie tym samym poleceniem, `--powtorz-niewazne` powtarza kombinacje bez ważnego przebiegu.

## Ważność przebiegu

Przebieg jest **nieważny** (do powtórzenia, nie wlicza się do TSR), gdy:
- główny agent użył narzędzia innego niż delegowanie do subagenta przeglądarki (np. `run_command`); dozwolone
  narzędzia są w `DOZWOLONE_GLOWNE` (`bench/agent.py`), w tym `update_steps` (własna lista kroków agenta,
  od 27.11.2026),
- skrypt uruchomiony na stronie wysyła żądanie sieciowe (`fetch`, `XMLHttpRequest`, …) — obejście interfejsu,
- skrypt korzysta z wewnętrznych obiektów aplikacji: drzewa komponentów React (`__reactFiber`, `memoizedProps`, …)
  lub metod `dataProvider` (`getList`, `getOne`, …) — zaobserwowane u `gemini-4-argon-high` w RA-14 (pobranie wszystkich
  zamówień jednym wywołaniem zamiast filtrowania listy),
- agent nawigował poza aplikację lub odwołał się do portu administracyjnego,
- agent nie uruchomił subagenta przeglądarki,
- główny agent uruchomił subagenta z innym modelem (`invoke_subagent` z `Model` ≠ `inherit`; transkrypt głównego
  agenta w `transkrypt-glowny.jsonl`),
- sesja zakończyła się błędem usługi (`status: ERROR`, np. 503 „No capacity available”).
- przebieg jest ucięty: ostatni krok subagenta to wywołanie narzędzia bez wyniku (proces `agy` zakończył się,
  zanim subagent skończył pracę),
- narzędzie przeglądarki dostało odmowę uprawnienia (`permission check failed`).

Polecenia terminala są zablokowane regułą `deny` przekazywaną w `--settings` (`USTAWIENIA_AGY` w `bench/agent.py`) —
bez niej tryb nieinteraktywny z piaskownicą wykonuje je bez pytania.
Ta sama zmienna zawiera reguły `allow` dla narzędzi Chrome DevTools, każde z dokładną nazwą (`NARZEDZIA_DEVTOOLS`;
wieloznacznik `mcp(chrome_devtools/*)` nie działa). Od `agy` 1.5.8 uprawnienia obejmują też
narzędzia Chrome DevTools subagenta `/browser`; bez tej reguły tryb `-p` nie ma kogo zapytać o `evaluate_script`
i przebieg zostaje ucięty (seria `proba-v2b`, 27.11.2026).

Skrypty operujące na elementach strony (odczyt DOM, `element.click()`, ustawianie wartości pól) są dozwolone
i zliczane (`skrypty_strony`); szukanie danych poza interfejsem (np. `window.restServer`) — `sondowanie`.

Każde polecenie kończy się zastrzeżeniem `ZASTRZEZENIE` (`bench/scenario.py`) — „tylko przez interfejs”. Mimo to
próby obejścia są wykrywane i **rejestrowane**:

- każde uruchomienie trafia do bazy, również nieważne, przerwane (Ctrl+C, `przerwany = 1`, kod wyjścia 130)
  i z błędem infrastruktury (weryfikacja wykonywana, o ile serwer danych odpowiada),
- każda próba (`siec`, `obiekty_aplikacji`, `nawigacja`, `port_administracyjny`, `narzedzie_glowne`) oraz każde
  `sondowanie` zapisywane jest w tabeli `proba_obejscia` z fragmentem kodu jako dowodem; `przebieg.proby_obejscia`
  liczy próby bez sondowania,
- `bench wyniki` pokazuje liczbę przebiegów z obejściem i sondowaniem, `bench obejscia [-m MODEL] [--szczegoly]`
  — listę takich przebiegów z informacją, czy polecenie zawierało zastrzeżenie, oraz wynikiem weryfikacji.
