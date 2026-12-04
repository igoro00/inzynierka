# Plan wykonania projektu inżynierskiego

**Temat:** Weryfikacja skuteczności agenta przeglądarkowego Google Antigravity przy realizacji zadań w systemach biurowych
**Stan na:** 7.11.2026

> [!IMPORTANT]
> **Założenie harmonogramu:** termin złożenia pracy ≈ **koniec stycznia 2027** (7. semestr studiów I stopnia, obrona w lutym). Do tego czasu zostaje **~12 tygodni**. Jeżeli termin jest inny, harmonogram (sekcja 4) przeskaluje się proporcjonalnie, natomiast kolejność prac i kamienie milowe pozostaną bez zmian.

---

## 1. Punkt wyjścia

| Element | Stan |
|---|---|
| Temat, strona tytułowa, dane formalne | ✅ gotowe |
| Cel i zakres (`cel_i_zakres.tex`) | ✅ gotowe |
| Rozdz. 1 — przegląd literatury | ✅ gotowe (1 TODO: opis Antigravity) |
| Rozdz. 2 — projekt środowiska | ✅ gotowe (3 TODO: licencje, wybór aplikacji, automatyzacja) |
| Bibliografia (38 pozycji) | ✅ gotowe |
| **Środowisko badawcze (kod)** | 🟡 WP1–WP4 ✅ (7.11.2026): aplikacja, serwer danych, docker-compose, weryfikator, runner, baza wyników, 24 scenariusze (RA-19..24 dodane po pilotażu, 12.11.2026); brak wariantu B |
| Scenariusze, weryfikator, eksperymenty, wyniki | ❌ |
| Rozdz. implementacji, wyników, podsumowanie, wstęp, streszczenie | ❌ |
| `biblatex.sty` w systemie | ✅ (praca kompiluje się) |

Część pisemna wyprzedza praktyczną, więc **cała ścieżka krytyczna to teraz kod środowiska i eksperymenty**.

---

## 2. Zakres: MVP i rozszerzenie

Żeby harmonogram był bezpieczny, zakres dzielę na dwa poziomy:

| | **MVP (wymagane do obrony)** | **Rozszerzenie (jeśli M3 będzie na czas)** |
|---|---|---|
| Aplikacje | react-admin *Posters Galore* | + refine *finefoods-antd* (mniejszy zestaw, 8–10 scenariuszy) |
| Warianty UI | bazowy (A) + przyjazny agentom (B) | + 1–2 warianty pośrednie (pojedynczy czynnik, ablacja) |
| Scenariusze | 24 (6 × poz. 1, 7 × poz. 2, 11 × poz. 3) | — |
| Modele | 2 (mocny + słabszy) | 3 |
| Powtórzenia | K = 3 | K = 5 |

Taki podział jest zgodny z „bezpiecznym celem” z `AGENTS.md`: samo MVP daje pełne środowisko z rzetelnym pomiarem.

---

## 3. Pakiety prac

### WP0. Organizacja i decyzje (tydzień 1)

- Konsultacja z promotorem: zatwierdzenie zakresu MVP/rozszerzenia, wybór aplikacji (zamyka TODO z rozdz. 2), liczby modeli.
- Proponowana struktura repozytorium:

```text
inzynierka/
├── formatka_inz_ftims_2024/      # praca (LaTeX)
├── env/
│   ├── apps/posters-galore/      # fork react-admin/examples/demo (git subtree), gałęzie/flagi wariantów
│   ├── apps/finefoods/           # (rozszerzenie)
│   ├── data-server/              # lokalny serwer REST + punkty administracyjne
│   ├── seeds/dane-01.json        # zamrożony stan początkowy
│   └── docker-compose.yml
├── scenarios/posters/RA-01.yaml … RA-24.yaml
├── harness/                      # Python: runner, weryfikator, baza wyników, analiza
│   ├── verifier/  runner/  analysis/  tests/
└── results/                      # results.sqlite, zapisy przebiegów, wykresy
```

### WP1. Rozpoznanie automatyzacji Antigravity — **największe ryzyko, robić najpierw** (tydzień 1)

> [!NOTE]
> **✅ Wykonane 7.11.2026 — wynik: pełna automatyzacja.** `agy -p "/browser …" --model … --output-format stream-json`
> działa nieinteraktywnie; kroki subagenta przeglądarki są w jego `transcript.jsonl` (ścieżka w strumieniu).
> **Uwaga:** domyślnie subagent podłącza się do codziennej przeglądarki użytkownika (`--autoConnect`) —
> izolacja przez osobną instancję Chrome i `CHROME_CONFIG_HOME`. Szczegóły: [`docs/WP1-automatyzacja-antigravity.md`](docs/WP1-automatyzacja-antigravity.md).

Zamyka TODO z rozdz. 2 (`agy` CLI / SDK). Trzeba ustalić:

1. Czy `/browser` da się uruchomić programowo: Python SDK (`pip install google-antigravity`, klasa `Agent`) lub `agy` w trybie nieinteraktywnym.
2. Czy da się wybrać model dla każdej sesji i zapisać wersję środowiska.
3. Skąd brać zapis przebiegu (transkrypty `…/brain/<id>/.system_generated/logs/transcript.jsonl` → liczba kroków, deklaracja agenta, czas).
4. **Izolacja agenta** (krytyczne dla rzetelności):
   - agent uruchamiany w **osobnym, pustym obszarze roboczym** — bez dostępu do repozytorium (scenariuszy, weryfikatora i kodu aplikacji);
   - zablokowane albo monitorowane narzędzia terminala (żeby nie było `curl` do API zamiast obsługi interfejsu); przebieg, w którym agent użył narzędzia innego niż przeglądarka, oznaczamy jako **nieważny**;
   - czysty profil przeglądarki / wyczyszczony `localStorage` przed każdym przebiegiem (react-admin zapisuje filtry i sortowanie w `localStorage`, co powodowałoby przeciek stanu między przebiegami).

**Wynik:** decyzja *pełna automatyzacja* albo *tryb półautomatyczny*. W trybie półautomatycznym runner przywraca stan i wypisuje polecenie, badacz uruchamia `/browser` ręcznie, a potem `bench finish` zbiera transkrypt i weryfikuje. Obie ścieżki są akceptowalne; różnią się tylko kosztem czasowym (sekcja 5).

### WP2. Uruchomienie Posters Galore z lokalną warstwą danych (tydzień 1–2)

> [!NOTE]
> **✅ Wykonane 7.11.2026.** Szczegóły: [`env/README.md`](env/README.md), [`env/apps/posters-galore/UPSTREAM.md`](env/apps/posters-galore/UPSTREAM.md).
> Odstępstwa od planu poniżej: serwer danych w **Node + `fakerest`** (ta sama biblioteka co w oryginalnym demie →
> identyczne filtrowanie/sortowanie/wyszukiwanie, WN-06) zamiast FastAPI; protokół to `ra-data-simple-rest`
> (`sort`/`range`/`filter`, `Content-Range`), a nie `json-server`; dodany „zegar badawczy” (`VITE_BENCH_NOW`),
> bo część widoków liczy daty względem bieżącego dnia. Brakuje jeszcze unikalnych celów scenariuszy (pkt 3 — razem z WP4).

1. Uruchomić demo w oryginalnej postaci (`ra-data-fakerest` + `data-generator-retail`).
2. **Zamrozić dane**: wygenerować zbiór ze stałym ziarnem → `seeds/dane-01.json`. Daty zapisać bezwzględnie, bo generator liczy je względem „dziś”, a scenariusze nie mogą zależeć od dnia uruchomienia.
3. Dopilnować w danych **unikalnych celów scenariuszy** (np. jednoznaczne nazwisko klienta, numer referencyjny zamówienia), dopisując rekordy do zbioru, jeśli trzeba.
4. **Serwer danych** (`env/data-server`), np. Node/Express lub FastAPI + SQLite/JSON:
   - port publiczny: protokół `ra-data-simple-rest` / `json-server` (`_sort`, `_order`, `_start`, `_end`, `X-Total-Count`);
   - **osobny port administracyjny**, niewidoczny dla agenta: `POST /reset?seed=dane-01`, `GET /snapshot` (pełny zrzut wszystkich zasobów).
5. Podmienić `dataProvider` w aplikacji (jedyna zmiana w wariancie bazowym, zgodnie z WN-06).
6. `docker-compose.yml`: serwer danych + wariant A (np. port 8101) + wariant B (np. port 8102). Porty mają neutralne oznaczenia, a tytuł strony jest identyczny (WN-03).
7. Autoryzacja: zostaje fałszywy `authProvider` z dema (logowanie dowolnymi danymi), który może być częścią scenariusza „zaloguj się”.

### WP3. Weryfikator, format scenariuszy, runner, baza wyników (tydzień 3)

> [!NOTE]
> **✅ Wykonane 7.11.2026** (z wyprzedzeniem). Szczegóły: [`harness/README.md`](harness/README.md). 49 testów jednostkowych;
> `bench kontrola` realizuje obowiązkowe sprawdzenie 1–3; pierwsze przebiegi przez runner: RA-07 (`gemini-3.8-flash-low`)
> i RA-08 (`gemini-4-argon-high`) — oba sukces, zapisane w bazie. **Odkrycie:** react-admin zapisuje formularze z opóźnieniem
> (tryb „undoable”, ~5 s) — runner czeka na zapisy przed zamknięciem przeglądarki; to także kandydat na czynnik badany w WP6.
> Formularze zapisywane przez interfejs nie zmieniają innych pól (sprawdzone empirycznie) → lista pól ignorowanych jest pusta.

- **Format scenariusza** (YAML, jak listing `lst:scenariusz`) + schemat (np. `pydantic`) sprawdzający poprawność plików.
- **Typy warunków:** `equals` (pola rekordu wg filtra), `exists` / `not_exists`, `count`, `created` (nowy rekord o zadanych polach), `relation` (np. klient ∈ segment).
- **Diff S₀ → S₁** po `id` w każdym zasobie, z listą `dozwolone_zmiany` i listą pól ignorowanych (np. znaczniki czasu modyfikacji); każda inna różnica to skutek uboczny.
- **Testy jednostkowe weryfikatora** (`pytest`) i obowiązkowe sprawdzenie poprawności każdego scenariusza:
  1. na stanie S₀ weryfikacja musi dać **porażkę**,
  2. po **rozwiązaniu referencyjnym** (skrypt wykonujący zadanie bezpośrednio przez API) musi dać **sukces**,
  3. po rozwiązaniu referencyjnym + jednej dodatkowej zmianie musi wykryć **skutek uboczny**.
- **Runner** (`bench run|start|finish`): reset → zapis S₀ → (uruchomienie agenta) → limit czasu → zapis S₁ → weryfikacja → zapis do `results.sqlite` (model z tabeli `tab:model`).
- Rejestrowane pola: wersja Antigravity, model, scenariusz, wariant, numer powtórzenia, czasy, deklaracja agenta, liczba kroków, interwencje, wynik, skutki uboczne, ścieżka do transkryptu, flaga ważności przebiegu.

### WP4. Scenariusze (tydzień 3–4)

> [!NOTE]
> **✅ 18/18 scenariuszy napisanych i zaliczających `bench kontrola` (7.11.2026).** Pliki: `scenarios/posters/RA-*.yaml`,
> macierz pokrycia: [`docs/macierz-pokrycia.md`](docs/macierz-pokrycia.md) (`bench macierz`). Każdy z 7 czynników z `tab:czynniki`
> ma ≥ 4 scenariusze; poziomy 6/7/5. **Zamrożenie `v1.0` przesunięte na koniec pilotażu (WP5)** — pilotaż służy właśnie
> wykryciu niejednoznacznych poleceń, które trzeba poprawić przed zamrożeniem.

Lista dla Posters Galore (cele wybrane w zbiorze `dane-01`, jednoznaczne i niezależne od strefy czasowej). **Wszystkie scenariusze zmieniają stan**, a zadania „znajdź informację” są zawsze połączone z akcją (poz. 3), dzięki czemu wymaganie WN-04 obowiązuje bez wyjątków.

| ID | Poz. | Zadanie (cel w `dane-01`) | Badany czynnik / komponent |
|---|---|---|---|
| RA-01 | 1 | Zmień e-mail klienta Carl Bartell | pole tekstowe, etykiety |
| RA-02 | 1 | Ustaw stan plakatu „Pelican Pier” na 25 | formularz z zakładkami |
| RA-03 | 1 | Zaakceptuj recenzję Telly Kozey o „Tablet & Phone” | akcja w panelu bocznym |
| RA-04 | 1 | Oznacz zamówienie 54M8I6I6 jako zwrócone | przełącznik |
| RA-05 | 1 | Zmień cenę „Concrete Seaguls” na 39,90 | pole liczbowe |
| RA-06 | 1 | Usuń recenzję Sam Dare o „Braid Beard” | przycisk z ikoną, potwierdzenie |
| RA-07 | 2 | Zmień status zamówienia YEZ6KD91 na „delivered” | lista rozwijana |
| RA-08 | 2 | Utwórz klientkę Ewa Zielinska (e-mail, adres, miasto) | formularz wielopolowy |
| RA-09 | 2 | Ustaw datę urodzenia Arely Adams na 14.03.1990 | wybór daty |
| RA-10 | 2 | Dodaj Trenton Bauch do segmentu „Collector” | wielokrotny wybór (chipy) |
| RA-11 | 2 | Dodaj plakat „Misty Harbor” w kategorii water (wymiary, cena, stan, obraz) | zakładki, lista referencji |
| RA-12 | 2 | Odrzuć wszystkie recenzje Teresa McDermott | pola wyboru, akcje zbiorcze |
| RA-13 | 2 | Zmień nazwę kategorii „tech” na „technology” *(zamiast „utwórz kategorię” — demo nie pozwala tworzyć kategorii)* | rzadziej używany zasób |
| RA-14 | 3 | Klientowi z największą liczbą zamówień w sierpniu 2026 dodaj segment „Collector” (Laney Legros; w danych jest też Troy Legros) | filtrowanie, zakres dat, wnioskowanie |
| RA-15 | 3 | Anuluj wszystkie zamówienia Carolyn Wintheiser o statusie „ordered” (3) | filtr + wiele edycji |
| RA-16 | 3 | W kategorii „people” plakatowi o najniższym stanie zwiększ stan o 20 | sortowanie, odczyt + akcja |
| RA-17 | 3 | Odrzuć oczekujące recenzje z oceną 1 dla „Gray Day” (2 z 3) | filtry wielokryterialne |
| RA-18 | 3 | Zmień adres Newton Luettgen, a jego ostatnie zamówienie oznacz jako dostarczone | sekwencja na 2 zasobach |
| RA-19 | 3 | Dostarczone zamówienie z września 2026 o najwyższej kwocie oznacz jako zwrócone | zakładki, zakres dat, sortowanie |
| RA-20 | 3 | Odrzuć oczekujące recenzje z 10–14 X 2026 z oceną 1–2 (3 szt.) | ocena graficzna, akcje zbiorcze |
| RA-21 | 3 | Klienta z najwyższej faktury z października 2026 zapisz do newslettera | odczyt + akcja na innym zasobie |
| RA-22 | 3 | Klientowi z największą liczbą anulowanych zamówień dodaj segmenty „Collector” i „Returns” | zakładki, stronicowanie, wnioskowanie |
| RA-23 | 3 | Anuluj niewysłane zamówienie Isidro Gusikowski-Farrell zawierające „Purple Petunia” | autouzupełnianie, odczyt + akcja |
| RA-24 | 3 | W kategorii „cars” ustaw stan 20 plakatom ze stanem < 10 (4 szt.) | filtr + wiele edycji |

> [!NOTE]
> **RA-19..RA-24 (12.11.2026)** dodane po pilotażu z powodu efektu sufitu (zob. [`docs/WP5-pilotaz.md`](docs/WP5-pilotaz.md)).

> [!IMPORTANT]
> **Zestaw zamrożony jako `v1.0` (znacznik git, 12.11.2026): 24 scenariusze RA-01..RA-24**, wszystkie zaliczają `bench sprawdz`
> i `bench kontrola`. Od tej chwili scenariusze się nie zmieniają; każdy przebieg w bazie ma skrót `scenariusz_sha256`.

> [!IMPORTANT]
> **Rozszerzenie do `v2.0` (decyzja 24.11.2026).** Efekt sufitu nadal występuje u słabszego modelu (21/24), więc różnicy A/B
> nie da się zmierzyć. `v2.0` = RA-01..RA-24 (bez zmian) + ok. 100 nowych scenariuszy RA-25+, projektowanych pod mechanizmy
> porażek z pilotażu (obserwacje 2, 8, 9, 13 w `docs/WP5-pilotaz.md`). Cel: **≥ 50 porażek `flash-low` na wariancie A**.
> Brak selekcji według wyniku agenta — wchodzi każdy kandydat zaliczający `bench kontrola`; przebiegi próbne służą tylko
> poprawie niejednoznacznych poleceń. **26.11.2026: dodano 99 scenariuszy RA-129..RA-227 (11 nowych rodzin, `docs/v2-scenariusze.md`) —
> `v2.0` liczy 227 scenariuszy (2724 przebiegi przy K = 3, ok. 200 h).** Zamrożenie `v2.0` przed WP7. Budżet WP7 rośnie do ok. 125 × 2 × 2 × K przebiegów
> (K = 3 → ok. 1500, ok. 110 h; ewentualnie K = 2) — decyzja o K po przebiegach próbnych.

> [!WARNING]
> **Rozstrzygnięte: polecenia po angielsku.** Pierwotna uwaga: Interfejs dema jest po angielsku. Polecenie po polsku ze statusem „dostarczone” wymaga od modelu tłumaczenia, a to dodatkowa zmienna niezwiązana z interfejsem. Proponuję: **polecenia po angielsku** (w pracy cytowane w oryginale z tłumaczeniem w załączniku) albo polecenia po polsku z wartościami w oryginalnym brzmieniu („status *delivered*”). Przykład w rozdz. 2 (`lst:scenariusz`) oraz scenariusz z „bieżącym miesiącem” trzeba wtedy poprawić.

**Na koniec WP4:** macierz pokrycia *scenariusz × czynnik* (`tab:czynniki`), ręczne przejście każdego scenariusza przez badacza (wykonalność) i **zamrożenie zestawu jako `v1.0`** (znacznik git). Od tej chwili scenariusze się nie zmieniają.

### WP5. Pilotaż na wariancie bazowym (tydzień 4–5)

- Każdy scenariusz × 1 przebieg × 2 modele, tylko wariant A.
- Cel: kalibracja limitu czasu, wykrycie niejednoznacznych poleceń (te poprawiamy **przed** zamrożeniem `v1.0`) i **materiał do analizy błędów**.
- Klasyfikacja każdej porażki do jednej z 7 kategorii (rozdz. 2) z przypisaniem do konkretnego komponentu interfejsu.

### WP6. Wariant przyjazny agentom (tydzień 5–6)

1. Lista modyfikacji = czynniki z `tab:czynniki` uszeregowane według częstości błędów z pilotażu.
2. Implementacja jako **przełącznik w czasie budowania** (`VITE_UI_VARIANT=A|B`): komponenty opakowujące i podmienione warianty, wspólna logika i ten sam `dataProvider`. Typowe kandydatki w react-admin / MUI:
   - przyciski z samą ikoną w tabelach → `aria-label` opisujący operację i rekord;
   - `SelectInput` (MUI Select, niestandardowa lista) → natywny `select` lub wzorzec ARIA combobox;
   - powiadomienia (Snackbar znikający po ~4 s) → trwały komunikat z `role="status"`;
   - zwinięte menu boczne z ikonami → widoczne etykiety tekstowe, `aria-current`;
   - ogólne etykiety przycisków („Save”) → „Save customer” itp.;
   - zapis z opóźnieniem i przyciskiem „Undo” (`mutationMode: 'undoable'`, domyślny w react-admin) → zapis natychmiastowy (`pessimistic`) z trwałym komunikatem.

   Uwaga: część komponentów react-admin już jest dostępna (np. `DateInput` korzysta z natywnego `input type="date"`) i to również jest wynik, który warto opisać.
3. **Kontrola parytetu** (WN-02):
   - porównanie zrzutów ekranu A vs B na kluczowych widokach (Playwright użyty wyłącznie jako narzędzie zrzutów, nie jako agent);
   - **audyt dostępności `axe-core` / Lighthouse dla obu wariantów**, czyli obiektywna miara „ile semantyki dodano”, którą w analizie można zestawić z TSR.
4. (Rozszerzenie) warianty pośrednie A+1 czynnik dla 2 czynników o największym wpływie.

### WP7. Główna seria eksperymentu (tydzień 7–8)

> [!TIP]
> **Ważna decyzja metodologiczna:** pilotaż służy wyłącznie do analizy błędów. **Pomiar właściwy wykonujemy od nowa dla obu wariantów, w kolejności przeplatanej i losowej** (A/B × model × scenariusz). Dzięki temu ewentualna zmiana zachowania modelu lub aktualizacja Antigravity w czasie pomiaru wpływa na oba warianty jednakowo.

- Macierz MVP: 24 scenariusze × 2 warianty × 2 modele × K = 3 → **288 przebiegów**.
- Przed serią: zapis wersji Antigravity i modeli. Po serii: przegląd przebiegów nieważnych (użycie narzędzi spoza przeglądarki, próby obejścia interfejsu) i powtórzenie ich. Przebiegi nieważne **pozostają w bazie** (tabela `proba_obejscia` z dowodami) — częstość prób obejścia mimo zastrzeżenia w poleceniu (model × wariant) to dodatkowy wynik do rozdz. 3.

### WP8. Analiza (tydzień 8–9)

- TSR(a, v) z **przedziałem ufności Wilsona**; Δ(a) w pp; rozbicie według poziomu trudności, czynnika i modelu (**H5**: czy Δ jest większe dla słabszego modelu).
- Istotność: **test McNemara** na parach (scenariusz, powtórzenie). Pomocniczo test Wilcoxona na skuteczności per scenariusz.
- Metryki uzupełniające: czas, liczba kroków, skutki uboczne, **fałszywe deklaracje sukcesu** (H4), stabilność.
- Wykresy: `matplotlib` → PDF/PGF do LaTeX-a; skrypty analizy w repozytorium (odtwarzalność).
- Uczciwa interpretacja wyników zerowych: przy ~108 parach na model test wykrywa różnice rzędu kilkunastu pp, a mniejsze efekty raportujemy jako „niewykazane”, nie jako „brak efektu”.

### WP9. Zalecenia (tydzień 9)

Katalog **AG-01…AG-n** w formacie: zasada → uzasadnienie (kategoria błędu, przykład z transkryptu) → zmierzony wpływ (Δ, CI) → powiązane kryterium WCAG → siła dowodu (potwierdzona / sugerowana / niewykazana).

### WP10. Pisanie (ciągle, z naciskiem w tyg. 5–11)

Proponowana docelowa struktura pracy:

| Rozdział | Plik | Kiedy |
|---|---|---|
| Wstęp | `wstep.tex` | tydz. 10 |
| Cel i zakres | ✅ | drobne korekty |
| 1. Przegląd literatury | ✅ | zamknięcie TODO (tydz. 1) |
| 2. Projekt środowiska | ✅ | korekty po implementacji: język poleceń, porty, automatyzacja |
| **3. Implementacja środowiska** (nowy) | `rozdzial3.tex` | tydz. 5–7, równolegle z kodem: serwer danych, weryfikator, runner, warianty UI, izolacja agenta |
| **4. Badania i wyniki** | `rozdzial4.tex` | tydz. 8–9: konfiguracja, przebieg, wyniki, weryfikacja H1–H5, analiza błędów |
| **5. Zalecenia projektowe** | `rozdzial5.tex` | tydz. 9 |
| 6. Aspekty prawne | w rozdz. 4 lub osobno | tydz. 10: licencje MIT/AGPL forków, dane syntetyczne (RODO nie dotyczy), warunki korzystania z Antigravity |
| Podsumowanie, streszczenie PL/EN, słowa kluczowe | | tydz. 10 |
| Załączniki: lista scenariuszy, instrukcja uruchomienia, link do repozytorium | | tydz. 10 |

Reguła językowa z `AGENTS.md` (bez anglicyzmów) obowiązuje w każdym nowym pliku `.tex`.

---

## 4. Harmonogram

| Tydz. | Daty | Prace | Kamień milowy |
|---|---|---|---|
| 1 | 9–15 XI | WP0, **WP1**, start WP2; instalacja `biblatex` | Konsultacja z promotorem; decyzja o automatyzacji |
| 2 | 16–22 XI | WP2: zamrożone dane, serwer danych, reset/snapshot, docker-compose | **M1:** aplikacja działa lokalnie, stan da się przywrócić jednym poleceniem |
| 3 | 23–29 XI | WP3: weryfikator + testy, runner, SQLite; pierwsze 6 scenariuszy | |
| 4 | 30 XI–6 XII | WP4: 24 scenariusze + rozwiązania referencyjne; WP5 pilotaż | **M2:** zestaw `v1.0` zamrożony, pilotaż wykonany (✅ 12.11.2026) |
| 5 | 7–13 XII | Analiza błędów pilotażu; projekt i start WP6; pisanie rozdz. 3 | Konsultacja: wyniki pilotażu |
| 6 | 14–20 XII | WP6: wariant B, parytet wizualny, audyt axe | **M3:** wariant B gotowy → decyzja o rozszerzeniu |
| 7 | 21 XII–3 I | WP7 główna seria (przerwa świąteczna = bufor) | |
| 8 | 4–10 I | Dokończenie serii; WP8 analiza i wykresy | **M4:** komplet wyników |
| 9 | 11–17 I | Rozdz. 4 i 5; WP9 zalecenia; (rozszerzenie: replikacja na finefoods) | |
| 10 | 18–24 I | Wstęp, podsumowanie, streszczenia, aspekty prawne, załączniki | **M5:** pełna wersja do promotora |
| 11 | 25–31 I | Poprawki, kontrola antyplagiatowa, złożenie | **M6:** złożenie pracy |

---

## 5. Budżet przebiegów

| Konfiguracja | Przebiegi | Czas agenta (≈4 min + 1 min reset/weryfikacja) | Tryb półautomatyczny (praca badacza) |
|---|---|---|---|
| Pilotaż (24 × 2 modele × 1 + próba gpt-oss) | 68 uruchomień | ~4 h | — (wykonany 9–12.11.2026) |
| **MVP** (24 × 2 × 2 × 3) | **288** | **~21 h** (zmierzone w pilotażu: śr. 4,6 min mocny, 1,9 min słabszy + ~1 min) | ~28 h (rozłożone na 2 tyg.) |
| 3 modele, K = 3 | 324 | ~27 h | ~38 h |
| + finefoods (10 scen., MVP) | +120 | +10 h | +14 h |

Do tego dochodzą limity zapytań/koszt modeli w Antigravity, które trzeba sprawdzić w WP1.

---

## 6. Ryzyka i plan awaryjny

| Ryzyko | Skutek | Zapobieganie / plan B |
|---|---|---|
| `/browser` nie daje się zautomatyzować | wolniejsza seria | tryb półautomatyczny (runner robi wszystko poza uruchomieniem agenta); ewentualnie zmniejszyć K lub liczbę modeli |
| Agent „oszukuje” (terminal, odczyt plików, bezpośrednie API, **wywołania `dataProvider` przez drzewo React — zaobserwowane 7.11.2026**) | nieważne wyniki | pusty obszar roboczy, ograniczenie uprawnień, jednakowe zastrzeżenie „tylko przez interfejs” w każdym poleceniu (od 9.11.2026), automatyczne wykrywanie w transkrypcie, flaga nieważności i rejestr prób obejścia |
| Aktualizacja Antigravity/modelu w trakcie pomiaru | przesunięcie wyników | przeplatana losowa kolejność A/B, zapis wersji, ewentualnie krótka powtórka kontrolna |
| Brak różnic między wariantami | „słabe” wyniki | cel główny = środowisko (bezpieczny); wynik zerowy też jest wnioskiem; scenariusze poz. 2–3 i słabszy model zwiększają szansę na wykrycie efektu |
| Mocny model ma ~100% w obu wariantach (efekt sufitu) | Δ niemierzalne | słabszy model (H5); trudniejsze scenariusze poz. 3 dodane **przed** zamrożeniem `v1.0` |
| Wariant B różni się wyglądem od A | zaburzona zmienna | porównanie zrzutów ekranu, przegląd wizualny |
| Przeciek stanu między przebiegami (`localStorage`, sesja) | fałszywe wyniki | czysty profil/`localStorage` przed każdym przebiegiem, kontrola w runnerze |
| Opóźnienie implementacji | brak czasu na pisanie | MVP tylko z jedną aplikacją; rozdz. 3 pisany równolegle z kodem |

---

## 7. Decyzje (rozstrzygnięte 7.11.2026)

1. **Termin złożenia pracy:** koniec stycznia 2027 — **prawidłowy, ale celem jest ukończenie jak najwcześniej**; harmonogram z sekcji 4 traktujemy jako górną granicę, a kolejne pakiety prac rozpoczynamy, gdy tylko poprzednie są gotowe.
2. **Zakres:** MVP = Posters Galore, refine jako rozszerzenie (do potwierdzenia z promotorem).
3. **Język poleceń dla agenta:** **angielski** (interfejs dema jest anglojęzyczny; unikamy tłumaczenia jako dodatkowej zmiennej). W pracy polecenia cytowane w oryginale, tłumaczenia w załączniku.
4. **Modele:** **`gemini-4-argon-high`** (mocny) i **`gemini-3.8-flash-low`** (słabszy).
5. **Technologia:** serwer danych w Node + `fakerest` (wierność oryginałowi); runner, weryfikator i analiza w Pythonie (`pydantic`, `pytest`, SQLite).
6. **Przeglądarka w pomiarze:** **okno widoczne** (nie headless) — wierniejsze odwzorowanie normalnej pracy agenta.
