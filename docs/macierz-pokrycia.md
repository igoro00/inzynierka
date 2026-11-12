# Macierz pokrycia: scenariusz × czynnik

Wygenerowano poleceniem `bench macierz`. Czynniki z tabeli `tab:czynniki` (rozdz. 2):

- **C1** — Semantyka elementów akcji
- **C2** — Nazwy elementów akcji
- **C3** — Etykiety pól formularza
- **C4** — Złożone komponenty
- **C5** — Komunikaty o stanie
- **C6** — Nawigacja
- **C7** — Tabele danych

| Scenariusz | Poz. | Nazwa | C1 | C2 | C3 | C4 | C5 | C6 | C7 | Znaczniki |
|---|---|---|---|---|---|---|---|---|---|---|
| RA-01 | 1 | Zmiana adresu e-mail klienta |  |  | ● |  | ● |  |  | pole-tekstowe, etykiety-pol, zapis-z-cofnieciem |
| RA-02 | 1 | Zmiana stanu magazynowego plakatu |  |  | ● | ● | ● | ● |  | formularz-z-zakladkami, pole-liczbowe, zapis-z-cofnieciem |
| RA-03 | 1 | Akceptacja recenzji | ● | ● |  | ● | ● |  |  | panel-boczny, przycisk-akcji, zapis-z-cofnieciem |
| RA-04 | 1 | Oznaczenie zamówienia jako zwróconego | ● |  |  | ● | ● |  |  | przelacznik, zapis-z-cofnieciem |
| RA-05 | 1 | Zmiana ceny plakatu |  |  | ● | ● | ● | ● |  | formularz-z-zakladkami, pole-liczbowe, zapis-z-cofnieciem |
| RA-06 | 1 | Usunięcie recenzji | ● | ● |  | ● | ● |  |  | przycisk-z-ikona, okno-potwierdzenia, panel-boczny, zapis-z-cofnieciem |
| RA-07 | 2 | Zmiana statusu zamówienia |  |  |  | ● | ● |  |  | lista-rozwijana, zapis-z-cofnieciem |
| RA-08 | 2 | Utworzenie klienta |  |  | ● |  |  |  |  | formularz-wielopolowy, etykiety-pol |
| RA-09 | 2 | Ustawienie daty urodzenia klienta |  |  |  | ● | ● |  |  | wybor-daty, zapis-z-cofnieciem |
| RA-10 | 2 | Dodanie klienta do segmentu |  |  |  | ● | ● |  |  | wybor-wielokrotny, zapis-z-cofnieciem |
| RA-11 | 2 | Dodanie plakatu w kategorii |  |  | ● | ● |  | ● |  | formularz-z-zakladkami, lista-rozwijana, formularz-wielopolowy, pole-liczbowe |
| RA-12 | 2 | Zbiorcze odrzucenie recenzji klienta | ● | ● |  | ● | ● |  | ● | pola-wyboru, akcje-zbiorcze, filtrowanie, zapis-z-cofnieciem |
| RA-13 | 2 | Zmiana nazwy kategorii |  |  |  |  | ● | ● |  | nawigacja, rzadziej-uzywany-zasob, zapis-z-cofnieciem |
| RA-14 | 3 | Segment dla klienta z największą liczbą zamówień w sierpniu |  |  |  | ● | ● |  | ● | filtrowanie, zakres-dat, wnioskowanie, wybor-wielokrotny, zapis-z-cofnieciem |
| RA-15 | 3 | Anulowanie oczekujących zamówień klienta |  |  |  | ● | ● |  | ● | filtrowanie, autouzupelnianie, wiele-edycji, lista-rozwijana, zapis-z-cofnieciem |
| RA-16 | 3 | Uzupełnienie najniższego stanu w kategorii |  |  |  | ● | ● | ● | ● | filtrowanie, sortowanie, odczyt-i-akcja, formularz-z-zakladkami, zapis-z-cofnieciem |
| RA-17 | 3 | Odrzucenie oczekujących recenzji z najniższą oceną |  | ● |  |  | ● |  | ● | filtrowanie-wielokryterialne, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-18 | 3 | Zmiana adresu klienta i realizacja ostatniego zamówienia |  |  |  | ● | ● |  |  | sekwencja-na-dwoch-zasobach, odczyt-i-akcja, lista-rozwijana, zapis-z-cofnieciem |
| RA-19 | 3 | Zwrot najdroższego dostarczonego zamówienia z okresu | ● |  |  | ● | ● | ● | ● | zakladki-listy, zakres-dat, wybor-daty, sortowanie, wnioskowanie, przelacznik, zapis-z-cofnieciem |
| RA-20 | 3 | Odrzucenie nisko ocenionych recenzji z zakresu dat | ● | ● |  | ● | ● |  | ● | filtrowanie-wielokryterialne, zakres-dat, wybor-daty, ocena-graficzna, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-21 | 3 | Zapis do newslettera klienta z największej faktury |  |  |  | ● | ● | ● | ● | rzadziej-uzywany-zasob, zakres-dat, wybor-daty, sortowanie, sekwencja-na-dwoch-zasobach, odczyt-i-akcja, lista-rozwijana, zapis-z-cofnieciem |
| RA-22 | 3 | Segment dla klienta z największą liczbą anulowanych zamówień |  |  |  | ● | ● | ● | ● | zakladki-listy, stronicowanie, wnioskowanie, odczyt-i-akcja, wybor-wielokrotny, zapis-z-cofnieciem |
| RA-23 | 3 | Anulowanie zamówienia klienta zawierającego wskazany plakat |  |  |  | ● | ● |  | ● | autouzupelnianie, filtrowanie, odczyt-i-akcja, lista-rozwijana, zapis-z-cofnieciem |
| RA-24 | 3 | Uzupełnienie stanów wszystkich plakatów kategorii poniżej progu |  |  | ● | ● | ● | ● | ● | filtrowanie, wiele-edycji, formularz-z-zakladkami, pole-liczbowe, zapis-z-cofnieciem |
| **razem** | | | 6 | 5 | 6 | 20 | 22 | 9 | 11 | |

Poziomy trudności: 1 → 6, 2 → 7, 3 → 11 (razem 24).
