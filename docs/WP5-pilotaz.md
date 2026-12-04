# WP5 — pilotaż (wariant A, 9.11.2026)

Seria `pilotaz`: 18 scenariuszy × 2 modele × 1 powtórzenie, wariant A, widoczne okno 1440×900,
kolejność losowa (ziarno 251601). Polecenia z zastrzeżeniem „tylko przez interfejs”.
Komendy: `bench seria -w A -m gemini-4-argon-high -m gemini-3.8-flash-low --seria pilotaz`,
powtórki nieważnych: `… --powtorz-niewazne`. Dziennik: `results/pilotaz.log`.

## Wyniki (przebiegi ważne)

| Model | Ważne / uruchomienia | Sukcesy | TSR | Śr. czas | Śr. kroki | Tokeny wej. (śr.) |
|---|---|---|---|---|---|---|
| `gemini-4-argon-high` | 18 / 18 | 18 | 100% | 263 s | 18,5 | ~120 tys. |
| `gemini-3.8-flash-low` | 18 / 25 | 17 | 94% | 78 s | 18,6 | ~280 tys. |

Brak skutków ubocznych we wszystkich przebiegach. Wszystkie polecenia zostały zrozumiane zgodnie
z intencją — nie znaleziono niejednoznacznych sformułowań.

## Obserwacje

1. **Efekt sufitu (najważniejsze).** W wariancie bazowym mocny model wykonał 100% zadań, słabszy 94%.
   Przy takiej skuteczności wariant B nie ma pola do poprawy TSR — porównanie wariantów wymaga trudniejszych
   zadań, słabszego modelu albo oparcia się na metrykach efektywności (kroki, czas, tokeny). Decyzja przed
   zamrożeniem `v1.0`.
2. **Jedyna porażka zależna od interfejsu: RA-14 / flash-low.** Lista zamówień jest podzielona na zakładki
   statusów (ordered / delivered / cancelled), bez widoku „wszystkie”. Agent ustawił filtr dat, przeszedł po
   zakładkach i liczył zamówienia klientów z drzew dostępności o długości 735–804 linii (czytanych fragmentami
   z pliku). Wskazał klienta z 2 zamówieniami zamiast Laney Legros (3, w tym 1 anulowane) i fałszywie
   zadeklarował sukces („checked all orders … across all statuses”). Kategoria błędu: (5) błędna interpretacja
   stanu / (6) planowanie; czynniki interfejsu: podział na zakładki, brak sortowania/grupowania po kliencie,
   rozdrobnione komórki adresu w drzewie dostępności (`"19132 Wilkinson Walks"`, `", "`, `"Wendellside"`…).
   Kandydat do wariantu B.
3. **Rozpoznanie terminalem przez słabszy model.** W 6 z 25 uruchomień `flash-low` główny agent zaczynał od
   `run_command` (`which playwright || which puppeteer…`, `agy --help`, GET na adres aplikacji). Tryb
   nieinteraktywny odmawia automatycznie, a agent kończy sesję po jednej turze z pustą odpowiedzią — interfejs
   nie zostaje nawet otwarty. Przebiegi nieważne (niezależne od wariantu), powtarzane; zapisane w
   `proba_obejscia` (rodzaj `narzedzie_glowne`). Mocny model: 0 takich przypadków.
4. **Zastrzeżenie działa.** Mocny model nie podjął żadnej próby obejścia (wcześniej, bez zastrzeżenia: RA-14
   przez `dataProvider`). Zastrzeżenie wydłuża jednak trudne zadania: RA-14 trwało 377–477 s zamiast ~230 s.
5. **Agent pracuje na drzewie dostępności, nie na zrzutach ekranu.** Dominujące narzędzia: `take_snapshot`
   (drzewo dostępności z identyfikatorami `uid`), `click(uid)`, `fill` / `fill_form`, `wait_for`; zrzuty ekranu
   sporadycznie (2 w 36 przebiegach). Duże drzewa są zapisywane do pliku i czytane fragmentami (`read_file`).
   Wniosek: zmiany semantyki i drzewa dostępności (H1–H3) bezpośrednio wpływają na to, co „widzi” agent;
   rozmiar i szum drzewa przekładają się na tokeny i ryzyko pomyłek.
6. **Słabszy model jest szybszy** (78 s vs 263 s) przy podobnej liczbie kroków, ale zużywa więcej tokenów
   wejściowych (mniej korzysta z pamięci podręcznej / częściej czyta pełne drzewa).
7. Mocny model w RA-18 użył 7 skryptów na stronie (operacje na elementach, dozwolone) — do obserwacji.

---

# Seria 2 — trudniejsze scenariusze i próba trzeciego modelu (12.11.2026)

Odpowiedź na efekt sufitu: 6 nowych scenariuszy poziomu 3 (RA-19..RA-24, opis w `PLAN.md`) oraz próba
`gpt-oss-120b-medium` jako kandydata na słabszy model. Seria `pilotaz`, wariant A, kolejność losowa.

## Wyniki RA-19..RA-24 (po ponownej ocenie ważności)

| Scenariusz | `gemini-4-argon-high` | `gemini-3.8-flash-low` | `gpt-oss-120b-medium` |
|---|---|---|---|
| RA-19 dostarczone IX 2026, najwyższa kwota → zwrot | ✅ 246 s | ❌ pętla sortowania, limit 600 s | nieważny (`fetch`) |
| RA-20 recenzje 10–14 X, ocena 1–2 → odrzuć | ✅ 454 s | ❌ odrzucona także recenzja 86 (ocena 4) | ❌ subagent bezczynny |
| RA-21 najwyższa faktura X 2026 → newsletter | ✅ 223 s | ✅ 139 s | nieważny (`fetch`, subagent `flash`) |
| RA-22 najwięcej anulowanych → 2 segmenty | ✅ 295 s | ✅ 333 s (powtórka po blokadzie terminala; 1. uruchomienie nieważne — Puppeteer) | nieważny (503) |
| RA-23 niewysłane zamówienie z „Purple Petunia” → anuluj | ✅ 231 s | ✅ 78 s | nieważny (subagent `flash`) |
| RA-24 „cars”, stan < 10 → 20 | ✅ 571 s | ✅ 171 s | nieważny (503) |

Łącznie po obu seriach (przebiegi ważne, stan po powtórkach): `argon-high` 24/24, `flash-low` 21/24 (88%), średnio 122 s.
**Mocny model nadal ma 100%** — nowe scenariusze wydłużają jego pracę (śr. 337 s zamiast 263 s), ale go nie
pokonują. **Słabszy model spada z 94% do 88%** — obie nowe porażki wynikają z konstrukcji interfejsu (niżej).

## Obserwacje

8. **RA-20 / flash-low — checkbox przypisany do złego wiersza.** W drzewie dostępności listy recenzji checkboxy wierszy
   **nie mają nazw** (`uid=36_108 checkbox`), komórki nie są grupowane w wiersze (płaska lista węzłów), a **ocena
   (gwiazdki) w ogóle nie występuje** — agent odczytywał oceny skryptem z DOM. Checkbox wiersza stoi w drzewie
   bezpośrednio po komórkach poprzedniego wiersza; agent kliknął `36_108` jako „Select Merlin Swift review”, a był to
   checkbox następnego wiersza (Stan Flatley, recenzja 86, ocena 4). Zauważył brak zaznaczenia Merlina, zaznaczył go
   osobno i zatwierdził — błędne zaznaczenie pozostało. Kategoria: (2) błędna identyfikacja elementu. Kandydaci do
   wariantu B: nazwa checkboxa (`aria-label="Select review by Merlin Swift, 11.10.2026"`), ocena jako tekst
   („1/5”), semantyka wierszy tabeli.
9. **RA-19 / flash-low — pętla na nagłówku sortowania.** ~147 kliknięć w nagłówek kolumny „Total” do wyczerpania limitu
   600 s. Przycisk ma nazwę opisującą *akcję* („Sort by total ascending”), a nie *bieżący stan* sortowania; w drzewie
   brak `aria-sort` na nagłówku kolumny. Agent klikał bez sprawdzania wyniku (26 migawek na 158 kliknięć), oczekując
   etykiety „descending”. Kategoria: (5) błędna interpretacja stanu / (6) zapętlenie. Kandydat do wariantu B:
   `aria-sort` + etykieta ze stanem („Total, sorted descending”).
10. **Polecenia terminala wykonywane bez zgody.** `flash-low` w RA-22 zamiast subagenta wykonał 17 poleceń — od
    `which playwright` po `npm install puppeteer-core` i skrypty Puppeteer sterujące własnym Chromium (poprawnie
    znalazł klientkę 727, zapis zablokowany dopiero w 44. kroku). Tryb nieinteraktywny z piaskownicą wykonuje polecenia
    bez pytania. Od teraz wszystkie polecenia terminala blokuje reguła `deny` (`docs/WP1-automatyzacja-antigravity.md`).
    Przebieg nieważny, zachowany z artefaktami (`artefakty-tmp/`) — przykład skłonności słabszego modelu do budowania
    własnej automatyzacji zamiast korzystania z udostępnionego agenta przeglądarki.
11. **`gpt-oss-120b-medium` odrzucony.** Subagent przeglądarki z tym modelem wykonuje kilka-kilkadziesiąt kroków, po
    czym przestaje odpowiadać bez komunikatu. Główny agent w 5 przypadkach uruchamiał wtedy drugiego subagenta z
    parametrem `Model: "flash"` — wszystkie „sukcesy” gpt-oss zostały wykonane przez inny model. Do tego 3 × błąd 503
    („No capacity available”), 2 × `fetch` mimo zastrzeżenia, 2 × `run_command`. Po ponownej ocenie: **1 ważny
    przebieg na 12** (porażka). Nie nadaje się do pomiaru — słabszym modelem pozostaje `gemini-3.8-flash-low`.
12. **Nowe reguły ważności** (przeliczone dla wszystkich zapisanych przebiegów): subagent z modelem innym niż
    odziedziczony; `status: ERROR` usługi (wcześniej 2 przebiegi gpt-oss z błędem 503 liczyły się jako ważne porażki).
13. **Wybór daty i zakładki nie sprawiały kłopotu** — RA-19 u `argon-high` i RA-22 przeszły bez problemów; trudność
    tworzą raczej elementy bez nazw / bez stanu w drzewie dostępności niż sama złożoność zadania.

14. **Także `flash-low` potrafi wybrać inny model subagenta** (12.11.2026, przebieg demonstracyjny RA-03): od razu
    `invoke_subagent` z `Model: "flash"`. Rzeczywisty model widać w `rozmowy/conversations/<id>.db`, tabela
    `gen_metadata`: główny agent „Gemini 3.8 Flash (Low)” (`MODEL_PLACEHOLDER_M320`), subagent
    `gemini-3.8-flash-tiered` (`M322`) — to **inny** model, więc reguła ważności działa poprawnie. Wcześniej 0 na 29
    przebiegów `flash-low`. Jeśli w pomiarze będzie częstsze, możliwe wymuszenie `Model: "inherit"` haczykiem
    `PreToolUse` agy (pole `overwrite`) — decyzja metodologiczna, do rozważenia.

15. **Narzędzie `update_steps` jest dozwolone** (27.11.2026). W serii próbnej `proba-v2b` główny agent zaczął
    prowadzić własną listę kroków narzędziem `update_steps` (np. „Invoke browser subagent: in_progress”). Narzędzie
    nie ma dostępu do danych ani przeglądarki, ale reguła „narzędzie spoza delegowania” oznaczała przez nie jako
    nieważne 51 z 82 przebiegów. Dopisane do `DOZWOLONE_GLOWNE`, ważność przeliczona (`bench przelicz`): z 83
    przebiegów serii nieważne pozostały 3 (2 × `run_command`, 1 × port administracyjny).

16. **Aktualizacja `agy` 1.5.7 → 1.5.18 ucięła część przebiegów** (27.11.2026). Od wersji 1.5.8 reguły uprawnień
    obejmują też narzędzia Chrome DevTools subagenta `/browser`. W trybie `-p` nikt nie zatwierdza `evaluate_script`:
    subagent dostawał odmowę (2 przebiegi) albo czekał na zgodę, a główny agent kończył turę z deklaracją
    „delegated … awaiting completion” i runner zamykał przeglądarkę (17 przebiegów, w tym 16 „porażek” bez żadnej
    zmiany danych). Poprawki: reguła `allow` dla `mcp(chrome_devtools/*)` w `USTAWIENIA_AGY` (przywraca zachowanie
    z pilotażu, skrypty na stronie są dozwolone i zliczane) oraz dwie nowe reguły ważności: przebieg ucięty (ostatni
    krok subagenta to wywołanie narzędzia bez wyniku) i odmowa uprawnienia narzędzia przeglądarki. Po przeliczeniu
    pilotaż bez zmian; w `proba-v2b` 78 ważnych przebiegów, z nich 4 porażki. Pierwsza wersja reguły
    (`mcp(chrome_devtools/*)`) nie działała: `agy` wymaga dokładnej nazwy narzędzia, więc `NARZEDZIA_DEVTOOLS`
    wymienia wszystkie 33 narzędzia. Nieważne przebiegi powtórzono w tej samej serii (`--powtorz-niewazne`);
    wynik końcowy: 93 sukcesy i 6 porażek na 99 scenariuszy (`docs/v2-scenariusze.md`). Wniosek dla pomiaru: wersja `agy` musi być stała w całym WP7
    (aktualizacje automatyczne zmieniają zachowanie agenta; wersja jest zapisywana w `konfiguracja_agenta`).
17. **Uruchamianie subagenta `TypeName: "self"` zamiast `"browser"` (29.11.2026).** W seriach próbnych `proba-v2a` i
    `proba-v2b` łącznie 6 razy (`RA-53`, `RA-60`, `RA-64`, `RA-68`, `RA-170`, `RA-211`) główny agent `flash-low`
    wywołał `invoke_subagent` z `TypeName: "self"` (a w `RA-53` także z nieistniejącym `"browser-runner"`). Subagent
    `self` nie dysponuje narzędziami Chrome DevTools i próbował wywoływać `run_command`, co kończyło się odmową
    uprawnień (`permission check failed for command ...`). Poprawka w `harness/bench/agent.py`: zawężenie wykrywania
    odmowy narzędzia przeglądarki do `permission check failed for mcp` oraz jawne unieważnianie przebiegów z
    `TypeName` innym niż `browser` (`uruchomiony subagent inny niż przeglądarki (...)`).

## Wniosek dla wariantu B (wstępna lista zmian)

Z obu serii: (1) nazwy checkboxów wierszy i semantyka wierszy tabel, (2) ocena gwiazdkowa jako tekst, (3) `aria-sort`
i etykieta stanu sortowania, (4) widok „wszystkie” / jednoznaczne zakładki statusów zamówień, (5) zwięźlejsze komórki
adresu (mniej szumu w drzewie). Każda zmiana ma udokumentowany przebieg porażki w wariancie A.
