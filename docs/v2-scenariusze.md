# Zestaw v2.0 — scenariusze RA-25..RA-227 (24 i 26.11.2026)

**Powód rozszerzenia:** w pilotażu `v1.0` słabszy model (`gemini-3.8-flash-low`) wykonał 21/24 zadań. Przy
tak małej liczbie porażek różnicy między wariantami A i B nie da się zmierzyć. Cel `v2.0`: **≥ 50 porażek
słabszego modelu na wariancie A**.

**Zasady:**
- RA-01..RA-24 pozostają bez zmian. Nowe scenariusze RA-25..RA-128 (104 szt.) generuje skrypt
  [`harness/narzedzia/generuj_v2.py`](../harness/narzedzia/generuj_v2.py), który wybiera cele ze zbioru
  `dane-01` w sposób deterministyczny.
- Scenariusze **nie są wybierane według wyniku agenta**. Do zestawu trafia każdy wygenerowany scenariusz,
  który zalicza `bench kontrola`. Przebiegi próbne służą wyłącznie wykryciu niejednoznacznych poleceń.
- Trudność wynika z interfejsu, a nie ze złożoności logicznej zadania. Każda rodzina celuje w mechanizm porażki
  udokumentowany w pilotażu ([`WP5-pilotaz.md`](WP5-pilotaz.md)) albo w cechę interfejsu z tej samej klasy.
- **Kontrola jednoznaczności celu:**
  - brak remisów według wartości **wyświetlanej** (kwota do dwóch miejsc po przecinku, sama data);
  - zakresy dat dają ten sam zbiór celów w strefie UTC i Europe/Warsaw;
  - plakat, którego dotyczy zadanie, występuje tylko w jednym zamówieniu danego klienta.
- **Odrzucona rodzina:** „najstarszy klient segmentu” (ukryta kolumna *Birthday*). W `dane-01` wszystkie daty
  urodzenia przypadają na IX–XI 2026 (artefakt generatora danych), a kilka z nich wypada tego samego dnia,
  więc w interfejsie występują remisy. Kolumnę ukrytą bada zamiast tego rodzina O7 (*Delivery fees*).

## Rodziny

| Rodzina | Liczba | Zadanie | Mechanizm trudności (wariant A) |
|---|---|---|---|
| R1 | 3 | Odrzuć zaakceptowane recenzje plakatu z oceną 1–2 | ocena tylko jako gwiazdki (brak w drzewie dostępności), checkboxy bez nazw |
| R2 | 8 | Usuń recenzje klienta z oceną 1 | j.w. + potwierdzenie, zapis z cofnięciem |
| R3 | 8 | Odrzuć jedyną najwyżej ocenioną recenzję plakatu | ocena graficzna, zakładka *Reviews* w edycji plakatu, szuflada |
| R4 | 3 | Zaakceptuj/odrzuć wszystkie oczekujące recenzje z oceną N | ocena graficzna + stronicowanie (51 oczekujących) + akcje zbiorcze |
| R5 | 5 | Zaakceptuj oczekujące recenzje z danego dnia | checkboxy bez nazw w płaskiej liście wierszy (obs. 8) |
| R6 | 4 | Zmień komentarz recenzji | szuflada edycji, przycisk zamknięcia bez nazwy |
| R7 | 4 | Utwórz recenzję z oceną N | autouzupełnianie (wspólne nazwiska), pole oceny gwiazdkowej |
| C1 | 8 | Klient segmentu o skrajnej wartości kolumny → newsletter | filtr w panelu bocznym, sortowanie bez stanu (`aria-sort`, obs. 9) |
| C3 | 4 | Usuń segment i wypisz z newslettera | usuwanie chipa w wyborze wielokrotnym, lista Yes/No |
| C4 | 2 | Klient z największą liczbą (odrzuconych) recenzji | liczenie na wielu stronach, brak kolumny z liczbą |
| O1 | 4 | Najtańsze dostarczone zamówienie miesiąca → zwrot | zakładki statusów, filtr dat za przyciskiem, sortowanie |
| O2 | 3 | Anulowane zamówienie roku z największą liczbą pozycji → ordered | zakładka *cancelled*, sortowanie |
| O3 | 8 | Zamówienia klienta rozproszone po statusach | zakładki bez widoku „wszystkie” (obs. 2), filtr klienta (autouzupełnianie) |
| O4 | 8 | Zamówienie klienta zawierające plakat → zwrot/anulowanie | koszyk widoczny tylko w szczegółach zamówienia |
| O5 | 2 | Skrajne oczekujące zamówienie → zmiana statusu | sortowanie, pulpit |
| O6 | 4 | Dostarczone zamówienia klienta powyżej kwoty → zwrot | filtr kwoty za przyciskiem filtrów, wiele edycji |
| O7 | 5 | Dostarczone zamówienie miesiąca z najwyższą opłatą za dostawę → zwrot | kolumna domyślnie ukryta (*ColumnsButton*) |
| I1 | 6 | Faktura z najwyższą/najniższą kwotą miesiąca → akcja na zamówieniu/kliencie | kwoty bez waluty, panel rozwijany ikoną, przejście do innego zasobu |
| I2 | 3 | Usuń faktury z danego dnia | checkboxy bez nazw, usuwanie zbiorcze |
| P1 | 8 | Plakat kategorii z największą sprzedażą/stanem → cena/stan | siatka kafelków bez tabeli, sortowanie przez menu, wartości niewidoczne na kafelkach |
| P2 | 4 | Najszerszy plakat kategorii → cena | wymiar tylko w podpisie kafelka, brak sortowania |

Poziomy trudności: 78 × poz. 3, 26 × poz. 2. Szczegóły celów są w polu `uwagi` każdego scenariusza.

## Rozszerzenie z 26.11.2026 — RA-129..RA-227 (99 szt.)

Ten sam generator, te same zasady (brak selekcji według wyniku agenta, kontrola jednoznaczności celu, każdy
scenariusz zalicza `bench kontrola`). Nowe rodziny dopisano na końcu listy `RODZINY`, więc RA-25..RA-128 nie
zmieniły się (sprawdzone sumami kontrolnymi plików). Rodziny celują w cechy interfejsu, których nie obejmowały
rodziny R1..O7:

| Rodzina | Liczba | Zadanie | Mechanizm trudności (wariant A) |
|---|---|---|---|
| A1 | 18 | Zamówienia (oczekujące / anulowane / dostarczone w miesiącu) wysyłane do stanu USA → zmiana statusu lub zwrot | stan widoczny tylko w kolumnie adresu rozbitej na osobne węzły drzewa; brak filtra po adresie |
| D1 | 14 | Dopisz zdanie do opisu plakatu / zastąp cały opis | edytor tekstu sformatowanego (contenteditable) z pustą etykietą, w trzeciej zakładce formularza |
| P3 | 10 | Plakaty kategorii bez stanu → stan 25; sprzedane w > 25 egz. → nowa cena | stan i sprzedaż niewidoczne na kafelkach; filtry panelu bocznego bez stanu zaznaczenia |
| P4 | 3 | Poziome plakaty kategorii (szerokość > wysokość) → inna kategoria | wymiary tylko w podpisie kafelka („37.59x38.99”), lista wyboru kategorii |
| K1 | 16 | Klienci segmentu z ostatnią wizytą w danym miesiącu → zapis / wypisanie z newslettera | połączenie filtrów panelu bocznego, data bez filtra miesiąca (sortowanie), wiele edycji |
| C6 | 9 | Klient segmentu (wizyta w miesiącu) z najwcześniejszą pierwszą wizytą → segment Collector / newsletter | data pierwszej wizyty tylko w panelu historii widoku edycji |
| C7 | 10 | Usuń klientów bez zamówień z ostatnią wizytą w danym miesiącu | filtr „Has ordered” w panelu bocznym, sortowanie, usuwanie z cofnięciem |
| I3 | 10 | Faktura z miesiąca, której zamówienie zawiera plakat → usunięcie / newsletter klienta | koszyk widoczny tylko po rozwinięciu wiersza faktury |
| O9 | 4 | Dostarczone zamówienie miesiąca z największą liczbą sztuk → zwrot | kolumna „Nb items” liczy pozycje, nie sztuki; ilości tylko w szczegółach (kolumna wprowadza w błąd) |
| O12 | 4 | Dostarczone zamówienie miesiąca z najwyższym / najniższym podatkiem → zwrot | kolumna Taxes domyślnie ukryta; stawki 12/17/20%, więc skrajna kwota Total wskazuje inne zamówienie |
| O10 | 1 | Anulowane zamówienia klientów segmentu → ordered | segment niewidoczny na liście zamówień (dwa zasoby) |

Nowe znaczniki czynników: `komorki-zlozone` (Tabele danych), `edytor-tekstu` (Złożone komponenty, Etykiety pól
formularza), `panel-rozwijany` (Złożone komponenty, Tabele danych). Poziomy: 81 × poz. 3, 18 × poz. 2.

Warunek D1 sprawdza opis wyrażeniem regularnym, dopuszczając znaczniki `<p>` dodawane przez edytor: przy
dopisaniu opis musi zaczynać się od dotychczasowego tekstu i kończyć nowym zdaniem, przy zastąpieniu — składać się
wyłącznie z nowego tekstu.

**Budżet:** `v2.0` liczy teraz 227 scenariuszy. Przy 2 wariantach × 2 modelach × K = 3 to 2724 przebiegi
(ok. 200 h), czyli więcej niż okno WP7. Decyzja o K (lub o podzbiorze do pomiaru) — po przebiegu próbnym.

## Seria próbna RA-129..RA-227 (`proba-v2b`, 26–27.11.2026)

`gemini-3.8-flash-low`, wariant A, 1 przebieg na scenariusz, `agy` 1.5.18. Po usunięciu przebiegów uciętych
przez zmianę uprawnień w `agy` (opis: `docs/WP5-pilotaz.md`, p. 16) i ich powtórzeniu każdy z 99 scenariuszy ma
jeden ważny przebieg. **Wynik: 93 sukcesy, 6 porażek (6%)**, średnio 138 s i 37 kroków.

| Rodzina | Sukcesy | Porażki | Przebieg porażki |
|---|---|---|---|
| A1 | 18 | 0 | |
| C6 | 8 | 1 | RA-193: agent wskazał właściwą klientkę, ale zapisał zmianę u innego klienta |
| C7 | 10 | 0 | |
| D1 | 14 | 0 | |
| I3 | 8 | 2 | RA-215, RA-216: zaznaczony checkbox bez nazwy w sąsiednim wierszu, usunięta sąsiednia faktura (agent deklaruje właściwą) |
| K1 | 14 | 2 | RA-180: data 09.08.2026 odczytana jako sierpień 2025; RA-181: pominięty klient na liście |
| O9 | 3 | 1 | RA-222: wybrane zamówienie z największą liczbą pozycji (9, 14 szt.) zamiast sztuk (19) |
| O10, O12, P3, P4 | 18 | 0 | |

**Niejednoznaczne polecenia: brak.** We wszystkich 6 porażkach agent zrozumiał polecenie zgodnie z intencją
(potwierdzają to jego deklaracje), a błąd powstał przy odczycie lub obsłudze interfejsu. Żadnego polecenia nie
zmieniono.

**Wnioski:**
- Rozszerzenie jest łatwiejsze, niż zakładano: 6% porażek wobec 12% w pilotażu (RA-01..RA-24). Adres rozbity na
  węzły (A1), edytor tekstu (D1) i filtry panelu bocznego (P3, C7) nie sprawiły kłopotu. Porażki powtarzają
  mechanizmy znane z pilotażu: checkbox bez nazwy, praca na długiej liście, kolumna wprowadzająca w błąd.
- Przy K = 3 i podobnej częstości cały zestaw `v2.0` dałby na wariancie A ok. 40–60 porażek `flash-low` (zależnie
  od RA-25..RA-128, których nie objęła seria próbna), czyli na granicy celu ≥ 50.
- **Zużycie limitu Antigravity:** przebieg `flash-low` kosztuje ok. 0,15% limitu tygodniowego modeli Gemini
  (ok. 650 przebiegów na tydzień). Sam `flash-low` w pełnym pomiarze (1362 przebiegi) zająłby ok. 2 tygodnie
  limitu; koszt `argon-high` trzeba zmierzyć osobno. To ogranicza wybór K bardziej niż czas.

## Seria próbna RA-25..RA-128 (`proba-v2a`, 27–29.11.2026)

`gemini-3.8-flash-low`, wariant A, 1 przebieg na scenariusz, `agy` 1.5.18–1.5.20, Chrome 158.0.8127.88 (`--headless=new`
od 5. przebiegu). Po powtórzeniu 6 przebiegów nieważnych (1 przerwany przez badacza, 4 z błędnym typem subagenta
`self` zamiast `browser` i 1 z wywołaniem `run_command` przez głównego agenta — łącznie 110 uruchomień) każdy ze 104
scenariuszy ma jeden ważny przebieg. **Wynik: 104 sukcesy, 0 porażek (100%)**, średnio 122,0 s i 33,3 kroku.
Wszystkie polecenia były jednoznaczne; nie odnotowano skutków ubocznych.

**Kluczowa obserwacja — kompensacja braków UI przez `evaluate_script`:**
Mimo braku ocen gwiazdkowych i nazw checkboxów w drzewie dostępności słabszy model nie poniósł ani jednej porażki
zadaniowej, ponieważ w **27 ze 104** przebiegów (w tym w **20 z 35** scenariuszy recenzji `R1`–`R7` z oceną
gwiazdkową) ratował się wykonywaniem doraźnych skryptów JavaScript w DOM (`evaluate_script` — np. zliczanie elementów
`svg` w komórkach tabeli albo programowe klikanie etykiet). W pozostałych przypadkach używał zrzutów ekranu (`RA-34`,
`RA-37`) lub klawiatury (`RA-115`). Wykorzystanie skryptów DOM wiąże się z dużym narzutem kosztu wykonania:

| Tryb wykonania w `proba-v2a` | Przebiegi | Śr. czas | Śr. kroki | Śr. `evaluate_script` | Śr. tokeny (wej. / wyj.) |
|---|---|---|---|---|---|
| Bez skryptów (`skrypty_strony = 0`) | 77 | 104,5 s | 28,7 | 0,0 | 125,3 tys. / 2,1 tys. |
| Ze skryptami (`skrypty_strony > 0`) | 27 | 172,1 s | 46,3 | 11,9 | 171,5 tys. / 4,2 tys. |

Przebiegi wspomagane skryptami DOM trwały średnio o **65% dłużej** i wymagały o **61% więcej kroków** (maksymalnie
46 skryptów w `RA-119`, 45 w `RA-42`, 31 w `RA-44`).

## Łączny bilans serii próbnych `v2.0` (wariant A, `gemini-3.8-flash-low`)

- `pilotaz` (`RA-01`..`RA-24`): **21 / 24** sukcesów (87,5%), śr. 121,7 s i 27,2 kroku (4 przebiegi ze skryptami DOM).
- `proba-v2a` (`RA-25`..`RA-128`): **104 / 104** sukcesów (100,0%), śr. 122,0 s i 33,3 kroku (27 ze skryptami DOM).
- `proba-v2b` (`RA-129`..`RA-227`): **93 / 99** sukcesów (93,9%), śr. 137,7 s i 37,1 kroku (3 ze skryptami DOM).
- **Razem cały zestaw `v2.0`:** **218 / 227** sukcesów (**TSR 96,0%**, 9 porażek: 3 w `pilotaz`, 6 w `proba-v2b`).

## Dalsze kroki

1. ~~Przebieg próbny RA-129..RA-227~~ (wykonany, wyżej).
2. ~~Przebieg próbny RA-25..RA-128~~ (wykonany 27–29.11.2026, wyżej).
3. ~~Poprawa niejednoznacznych poleceń~~ — nie była potrzebna w żadnej z obu serii próbnych.
4. **Decyzje przed WP6/WP7:** rozstrzygnięcie polityki wobec `evaluate_script` w pomiarze właściwym (dozwolone jako
   kompensacja agenta vs zablokowane przez `deny` w `USTAWIENIA_AGY`) oraz zakresu/budżetu pomiaru `v2.0`
   (2724 przebiegi przy K = 3 wobec limitu tygodniowego i niezmierzonego jeszcze kosztu `argon-high`).
5. Zamrożenie `v2.0` (znacznik git) przed WP7, przy stałej wersji `agy`.
