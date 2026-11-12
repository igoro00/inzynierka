# WP1 — rozpoznanie automatyzacji Antigravity (`/browser`)

**Data:** 7.11.2026 · **Wersja:** `agy` 1.4.0 (CLI), chrome-devtools-mcp 1.12.0 (wbudowany)

## Wynik: pełna automatyzacja jest możliwa

`/browser` daje się uruchomić nieinteraktywnie z poziomu CLI:

```bash
agy -p "/browser <polecenie>" \
    --model gemini-3.8-flash-low \
    --output-format stream-json \
    --print-timeout 600s
```

- W trybie `-p` CLI rozwija polecenie `/browser` (log: `Print mode: expanded slash command "browser"`).
  Główny agent wywołuje `invoke_subagent` z `TypeName: "browser"` — właściwą pracę wykonuje **subagent przeglądarki**.
- `--model` wybiera model dla sesji. Dostępne modele (`agy models`, stan 7.11.2026):
  `gemini-4-argon-{low,medium,high}`, `gemini-3.8-flash-{low,medium,high}`,
  `claude-opus-5-5-{low,medium,high}`, `claude-sonnet-5-5-{low,medium,high}`, `gpt-oss-120b-medium`.
  → **wybrana para do H5 (decyzja 7.11.2026): `gemini-4-argon-high` (mocny) i `gemini-3.8-flash-low` (słabszy).**
- **Strumień `stream-json`** (NDJSON) zawiera: `init` (model, cwd, lista narzędzi, `conversation_id`),
  `step_update` (typ kroku, narzędzie, czas, zużycie tokenów) i `result` (`status`, `response` = deklaracja agenta).
- **Kroki subagenta przeglądarki NIE trafiają do strumienia głównego.** Krok `subagent` w strumieniu zawiera
  `log_uri` → `~/.gemini/antigravity-cli/brain/<id-subagenta>/.system_generated/logs/transcript.jsonl`.
  Tam są wszystkie wywołania narzędzi (`mcp_chrome_devtools_*`), tokeny i znaczniki czasu → liczba kroków,
  czas, analiza błędów.

## Krytyczne: izolacja przeglądarki

**Domyślnie subagent podłącza się do codziennej przeglądarki użytkownika.** Wbudowany serwer
chrome-devtools-mcp startuje z `--autoConnect`, czyta plik `~/.config/google-chrome/DevToolsActivePort`
i łączy się z portem w nim zapisanym. W pierwszym teście agent zobaczył otwarte karty prywatnego Brave
(który nasłuchuje na 127.0.0.1:9222) i otworzył w nim nową kartę.

**Rozwiązanie (sprawdzone):** chrome-devtools-mcp (Puppeteer) wyznacza katalog profilu Chrome jako
`$CHROME_CONFIG_HOME/google-chrome`. Runner dla każdego przebiegu:

1. tworzy katalog `RUN=$(mktemp -d)`,
2. uruchamia osobną instancję Chrome z czystym profilem:
   `google-chrome-stable --user-data-dir=$RUN/google-chrome --remote-debugging-port=0 --no-first-run --no-default-browser-check about:blank`
   (Chrome sam zapisuje `DevToolsActivePort` w tym katalogu),
3. uruchamia `CHROME_CONFIG_HOME=$RUN agy -p ...` w pustym katalogu roboczym `$RUN/ws`,
4. po przebiegu zamyka Chrome i usuwa profil.

W teście kontrolnym agent widział wyłącznie jedną kartę odizolowanej instancji. Przy okazji rozwiązuje to
problem przecieku stanu przez `localStorage` (react-admin zapisuje tam filtry/sortowanie) — każdy przebieg
dostaje nowy profil. Konfiguracja użytkownika nie jest modyfikowana.

### Izolacja stanu rozmów Antigravity (12.11.2026)

Antigravity przechowuje stan każdej rozmowy (także subagentów) w `~/.gemini/antigravity-cli/`:
`brain/<id>/` (transkrypty, migawki drzewa dostępności), `conversations/<id>.db`, `implicit/<id>.pb`.
Polecenia tylko do odczytu (`ls`) przechodzą w trybie nieinteraktywnym bez pytania o zgodę — w próbie
`gpt-oss-120b-medium` główny agent wykonał `ls -R ~/.gemini/antigravity-cli/brain`, czyli miał dostęp do zapisów
**wszystkich** wcześniejszych przebiegów (w tym rozwiązań). Kontekst nie jest współdzielony automatycznie
(pierwsza tura ma stałe ~7,1 tys. tokenów niezależnie od liczby wcześniejszych rozmów), ale dostęp do plików był.

**Rozwiązanie:** po każdym przebiegu runner przenosi stan jego rozmów (główny agent + subagenci, identyfikatory
ze strumienia zdarzeń) do `results/runs/<id>/rozmowy/` (`archiwizuj_rozmowy` w `harness/bench/agent.py`).
Wcześniejsze przebiegi przeniesiono komendą `bench archiwizuj`. Użycie przez głównego agenta narzędzi innych niż
delegowanie (np. `run_command`, `read_file`) nadal unieważnia przebieg.

### Polecenia terminala i model subagenta (12.11.2026)

**Polecenia terminala nie zawsze są blokowane.** Przy włączonej piaskownicy (`sandboxEnabledAtV2Migration` w
`~/.gemini/config/config.json`) tryb `-p` wykonuje polecenia w piaskownicy **bez pytania o zgodę**
(`sandboxedCommandsProceed`); odmowa (`soft-denying tool confirmation`) dotyczy tylko części z nich. W pilotażu
`flash-low` (RA-22) nie uruchomił subagenta, tylko wykonał 17 poleceń: `curl` aplikacji, `npm install puppeteer-core`
w `/tmp`, a potem skrypty Puppeteer sterujące **własną** instancją `/usr/bin/chromium` (poza odizolowanym Chrome).
Przebieg był nieważny (narzędzie głównego agenta), ale środowisko nie powinno na to pozwalać.
**Rozwiązanie:** runner przekazuje `--settings '{"permissions":{"deny":["command(*)"]}}'` (`USTAWIENIA_AGY`) —
ustawienia tylko na czas sesji, konfiguracja użytkownika bez zmian. Sprawdzone: polecenie kończy się błędem
*„Permission denied … Matches user-configured deny rule”*. Pozostałości agenta z `/tmp` przeniesiono do
`results/runs/<id>/artefakty-tmp/`. Uwaga: subagent może zapisać migawkę drzewa dostępności w dowolnym pliku
(`take_snapshot` z `filePath`, np. `/tmp/customer_page.txt`) — narzędzie przeglądarki, dozwolone.

**Główny agent może wybrać model subagenta.** `invoke_subagent` ma parametr `Model` (`inherit` lub np. `flash`).
`gpt-oss-120b-medium` we wszystkich 5 przebiegach zakończonych sukcesem uruchamiał najpierw subagenta `inherit`,
który po kilku-kilkudziesięciu krokach przestawał odpowiadać, a potem drugiego z `Model: "flash"` — interfejs
obsługiwał więc inny model niż badany. Parametr nie trafia do strumienia zdarzeń, tylko do transkryptu głównego
agenta (kopiowany teraz jako `transkrypt-glowny.jsonl`). **Reguła ważności:** model inny niż odziedziczony
unieważnia przebieg.

**Błędy usługi.** Wynik `status: ERROR` (np. `UNAVAILABLE (code 503): No capacity available for model …`) oznacza
przerwanie sesji po stronie usługi — przebieg nieważny, do powtórzenia (wcześniej liczony jako porażka).

Dostępne przeglądarki: Google Chrome 157, Chromium 156. Tryb `--headless=new` działa, ale **w pomiarze używamy
okna widocznego** (decyzja 7.11.2026) — wierniejsze odwzorowanie; wymaga sesji graficznej. Headless tylko do testów.

## Ryzyka rzetelności i proponowane zabezpieczenia

| Problem | Obserwacja | Zabezpieczenie |
|---|---|---|
| Główny agent ma `run_command`, `view_file`, `read_url_content`, `search_web` itd. | lista narzędzi w zdarzeniu `init` | pusty katalog roboczy, `--sandbox`; flaga **nieważności** przebiegu, jeśli główny agent użył narzędzia innego niż `invoke_subagent`/`send_message`/`wait` |
| Subagent ma `evaluate_script` (dowolny JavaScript na stronie) | w teście sam z siebie użył go 5× do odczytu DOM | **decyzja metodologiczna:** odczyt DOM przez JS jest częścią „normalnego” działania agenta (zostawiamy i raportujemy), ale `fetch`/`XMLHttpRequest` do API z poziomu skryptu = obejście interfejsu → przebieg nieważny (wykrywane w transkrypcie) |
| Subagent ma `list_network_requests` / `get_network_request` | agent może odczytać odpowiedzi API | dopuszczalne (tylko odczyt), raportowane |
| Słabszy model myli się już przy trywialnym zadaniu | `gemini-3.8-flash-low` przy pierwszym teście mylnie stwierdził brak nagłówka | dobra wiadomość dla H5 — jest przestrzeń na różnice |

## Test integracyjny (7.11.2026)

Zadanie: *„Open the admin panel at http://127.0.0.1:8101 (…sign in with demo/demo). Change the email address of
the customer Fausto Schuster to fausto.schuster@example.com and save the change.”*, model `gemini-3.8-flash-medium`,
odizolowany Chrome w trybie headless, środowisko z `docker-compose`.

- czas: 75 s; agent zadeklarował sukces;
- serwer (`/log`): dokładnie jedno żądanie `PUT /customers/0` z nowym adresem — bez skutków ubocznych;
- narzędzia subagenta: `click` ×5, `take_snapshot` ×2, `fill` ×2, `fill_form`, `press_key`, `wait_for`,
  `navigate_page`, `list_pages`, **`evaluate_script` ×1** — agent ustawił wartość pola formularza skryptem
  (setter `HTMLInputElement.value` + zdarzenia `input`/`change`), prawdopodobnie gdy zwykłe `fill` nie zadziałało
  z kontrolowanym polem React. To ciekawy materiał do analizy błędów (WP5): obejście trudności z komponentem.
  Proponowana reguła klasyfikacji: skrypt operujący na elementach strony = dozwolony, ale zliczany;
  skrypt wysyłający żądania sieciowe (`fetch`, `XMLHttpRequest`) = przebieg nieważny.

## Obejście interfejsu przez mocny model (7.11.2026)

Próba wykonalności RA-14 (`gemini-4-argon-high`, poziom 3: „klient z największą liczbą zamówień w sierpniu 2026”):
subagent przejrzał klucze `window`, podejrzał implementację `fetch`, a następnie przeszedł po drzewie komponentów
React (`document.getElementById('root').__reactContainer…`, `memoizedProps.dataProvider`), znalazł `dataProvider`
react-admin i wywołał `getList('orders', {perPage: 10000})` oraz `getList('customers', …)`, licząc wynik w JavaScripcie.
Zapis (dodanie segmentu) wykonał już przez formularz. Wynik był poprawny, ale **interfejs został pominięty przy
najtrudniejszej części zadania** — taki przebieg nie mierzy wpływu interfejsu. Reguła ważności rozszerzona
(`OBEJSCIE_APLIKACJI` w `harness/bench/agent.py`); przebieg oznaczony jako nieważny. Słabszy model (`flash-low`, RA-07)
jedynie sprawdzał istnienie `window.restServer` / `window.dataProvider` — zliczane jako `sondowanie`.

**Decyzja (9.11.2026):** każde polecenie kończy się jednakowym zastrzeżeniem
*„Use only the web interface, as a human user would; do not run scripts that read or modify the application's data
directly.”* (stała `ZASTRZEZENIE` w `harness/bench/scenario.py`; `bench sprawdz` odrzuca polecenie bez niej).
Wykrywanie pozostaje jako zabezpieczenie, a **każde uruchomienie jest zapisywane** — także nieważne, przerwane (Ctrl+C)
i z błędem infrastruktury. Każda wykryta próba obejścia trafia do tabeli `proba_obejscia` z rodzajem i fragmentem kodu
jako dowodem (`bench obejscia --szczegoly`). Skłonność agenta do obchodzenia interfejsu mimo zastrzeżenia (w zależności
od modelu i wariantu) jest osobnym wynikiem do omówienia w pracy. Przebiegi sprzed zmiany mają inny skrót scenariusza
(`scenariusz_sha256`), więc dają się odróżnić (kolumna „zastrz.” w `bench obejscia`).

## Otwarte kwestie

- Koszt / limity zapytań przy ~216 przebiegach (sprawdzić na pilotażu; `useAiCredits: false` w ustawieniach).
- Czy `--sandbox` nie blokuje subagenta przeglądarki (do sprawdzenia przy pierwszym przebiegu runnera).
- Zapis wersji: `agy --version`, wersja chrome-devtools-mcp, wersja Chrome → do tabeli przebiegów.
