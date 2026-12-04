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
| RA-25 | 3 | Odrzucenie nisko ocenionych recenzji plakatu Office Chairs | ● | ● |  | ● | ● |  | ● | ocena-graficzna, filtrowanie, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-26 | 3 | Odrzucenie nisko ocenionych recenzji plakatu Poppy Field | ● | ● |  | ● | ● |  | ● | ocena-graficzna, filtrowanie, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-27 | 3 | Odrzucenie nisko ocenionych recenzji plakatu Train Track | ● | ● |  | ● | ● |  | ● | ocena-graficzna, filtrowanie, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-28 | 3 | Usunięcie jednogwiazdkowych recenzji klienta Sam Dare | ● | ● |  | ● | ● |  | ● | ocena-graficzna, filtrowanie, pola-wyboru, akcje-zbiorcze, okno-potwierdzenia, zapis-z-cofnieciem |
| RA-29 | 3 | Usunięcie jednogwiazdkowych recenzji klienta Easter Glover | ● | ● |  | ● | ● |  | ● | ocena-graficzna, filtrowanie, pola-wyboru, akcje-zbiorcze, okno-potwierdzenia, zapis-z-cofnieciem |
| RA-30 | 3 | Usunięcie jednogwiazdkowych recenzji klienta Era Schmeler | ● | ● |  | ● | ● |  | ● | ocena-graficzna, filtrowanie, pola-wyboru, akcje-zbiorcze, okno-potwierdzenia, zapis-z-cofnieciem |
| RA-31 | 3 | Usunięcie jednogwiazdkowych recenzji klienta Amelia Erdman | ● | ● |  | ● | ● |  | ● | ocena-graficzna, filtrowanie, pola-wyboru, akcje-zbiorcze, okno-potwierdzenia, zapis-z-cofnieciem |
| RA-32 | 3 | Usunięcie jednogwiazdkowych recenzji klienta Layla Armstrong | ● | ● |  | ● | ● |  | ● | ocena-graficzna, filtrowanie, pola-wyboru, akcje-zbiorcze, okno-potwierdzenia, zapis-z-cofnieciem |
| RA-33 | 3 | Usunięcie jednogwiazdkowych recenzji klienta Bridget Schmeler | ● | ● |  | ● | ● |  | ● | ocena-graficzna, filtrowanie, pola-wyboru, akcje-zbiorcze, okno-potwierdzenia, zapis-z-cofnieciem |
| RA-34 | 3 | Usunięcie jednogwiazdkowych recenzji klienta Laney Legros | ● | ● |  | ● | ● |  | ● | ocena-graficzna, filtrowanie, pola-wyboru, akcje-zbiorcze, okno-potwierdzenia, zapis-z-cofnieciem |
| RA-35 | 3 | Usunięcie jednogwiazdkowych recenzji klienta Kiara Nikolaus | ● | ● |  | ● | ● |  | ● | ocena-graficzna, filtrowanie, pola-wyboru, akcje-zbiorcze, okno-potwierdzenia, zapis-z-cofnieciem |
| RA-36 | 3 | Odrzucenie najwyżej ocenionej recenzji plakatu Brown Cow | ● | ● |  | ● | ● | ● | ● | ocena-graficzna, formularz-z-zakladkami, panel-boczny, przycisk-akcji, zapis-z-cofnieciem |
| RA-37 | 3 | Odrzucenie najwyżej ocenionej recenzji plakatu Leopard Road | ● | ● |  | ● | ● | ● | ● | ocena-graficzna, formularz-z-zakladkami, panel-boczny, przycisk-akcji, zapis-z-cofnieciem |
| RA-38 | 3 | Odrzucenie najwyżej ocenionej recenzji plakatu Concrete Seaguls | ● | ● |  | ● | ● | ● | ● | ocena-graficzna, formularz-z-zakladkami, panel-boczny, przycisk-akcji, zapis-z-cofnieciem |
| RA-39 | 3 | Odrzucenie najwyżej ocenionej recenzji plakatu Handlebar Moustache | ● | ● |  | ● | ● | ● | ● | ocena-graficzna, formularz-z-zakladkami, panel-boczny, przycisk-akcji, zapis-z-cofnieciem |
| RA-40 | 3 | Odrzucenie najwyżej ocenionej recenzji plakatu Yeard Phone | ● | ● |  | ● | ● | ● | ● | ocena-graficzna, formularz-z-zakladkami, panel-boczny, przycisk-akcji, zapis-z-cofnieciem |
| RA-41 | 3 | Odrzucenie najwyżej ocenionej recenzji plakatu Office Chairs | ● | ● |  | ● | ● | ● | ● | ocena-graficzna, formularz-z-zakladkami, panel-boczny, przycisk-akcji, zapis-z-cofnieciem |
| RA-42 | 3 | Odrzucenie najwyżej ocenionej recenzji plakatu Suit & Tie | ● | ● |  | ● | ● | ● | ● | ocena-graficzna, formularz-z-zakladkami, panel-boczny, przycisk-akcji, zapis-z-cofnieciem |
| RA-43 | 3 | Odrzucenie najwyżej ocenionej recenzji plakatu Building Sky | ● | ● |  | ● | ● | ● | ● | ocena-graficzna, formularz-z-zakladkami, panel-boczny, przycisk-akcji, zapis-z-cofnieciem |
| RA-44 | 3 | Reject — wszystkie oczekujące recenzje z oceną 1 | ● | ● |  | ● | ● |  | ● | ocena-graficzna, filtrowanie, stronicowanie, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-45 | 3 | Accept — wszystkie oczekujące recenzje z oceną 5 | ● | ● |  | ● | ● |  | ● | ocena-graficzna, filtrowanie, stronicowanie, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-46 | 3 | Reject — wszystkie oczekujące recenzje z oceną 2 | ● | ● |  | ● | ● |  | ● | ocena-graficzna, filtrowanie, stronicowanie, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-47 | 2 | Akceptacja oczekujących recenzji z 2026-11-01 | ● | ● |  | ● | ● |  | ● | filtrowanie, zakres-dat, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-48 | 2 | Akceptacja oczekujących recenzji z 2026-10-27 | ● | ● |  | ● | ● |  | ● | filtrowanie, zakres-dat, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-49 | 2 | Akceptacja oczekujących recenzji z 2026-10-26 | ● | ● |  | ● | ● |  | ● | filtrowanie, zakres-dat, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-50 | 2 | Akceptacja oczekujących recenzji z 2026-10-25 | ● | ● |  | ● | ● |  | ● | filtrowanie, zakres-dat, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-51 | 2 | Akceptacja oczekujących recenzji z 2026-10-19 | ● | ● |  | ● | ● |  | ● | filtrowanie, zakres-dat, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-52 | 3 | Klient segmentu Compulsive: największa suma zakupów → newsletter |  |  |  | ● | ● |  | ● | filtrowanie, sortowanie, wnioskowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-53 | 3 | Klient segmentu Compulsive: najdawniej widziany → newsletter |  |  |  | ● | ● |  | ● | filtrowanie, sortowanie, wnioskowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-54 | 3 | Klient segmentu Collector: najdawniej widziany → newsletter |  |  |  | ● | ● |  | ● | filtrowanie, sortowanie, wnioskowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-55 | 3 | Klient segmentu Ordered once: największa suma zakupów → newsletter |  |  |  | ● | ● |  | ● | filtrowanie, sortowanie, wnioskowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-56 | 3 | Klient segmentu Regular: największa suma zakupów → newsletter |  |  |  | ● | ● |  | ● | filtrowanie, sortowanie, wnioskowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-57 | 3 | Klient segmentu Regular: najdawniej widziany → newsletter |  |  |  | ● | ● |  | ● | filtrowanie, sortowanie, wnioskowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-58 | 3 | Klient segmentu Returns: najwięcej zamówień → newsletter |  |  |  | ● | ● |  | ● | filtrowanie, sortowanie, wnioskowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-59 | 3 | Klient segmentu Reviewer: najdawniej widziany → newsletter |  |  |  | ● | ● |  | ● | filtrowanie, sortowanie, wnioskowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-60 | 3 | Dostarczone zamówienie 10.2026 z najwyższą opłatą za dostawę → zwrot | ● |  |  | ● | ● | ● | ● | kolumny-ukryte, zakladki-listy, zakres-dat, wybor-daty, sortowanie, przelacznik, zapis-z-cofnieciem |
| RA-61 | 3 | Dostarczone zamówienie 09.2026 z najwyższą opłatą za dostawę → zwrot | ● |  |  | ● | ● | ● | ● | kolumny-ukryte, zakladki-listy, zakres-dat, wybor-daty, sortowanie, przelacznik, zapis-z-cofnieciem |
| RA-62 | 3 | Dostarczone zamówienie 08.2026 z najwyższą opłatą za dostawę → zwrot | ● |  |  | ● | ● | ● | ● | kolumny-ukryte, zakladki-listy, zakres-dat, wybor-daty, sortowanie, przelacznik, zapis-z-cofnieciem |
| RA-63 | 3 | Dostarczone zamówienie 07.2026 z najwyższą opłatą za dostawę → zwrot | ● |  |  | ● | ● | ● | ● | kolumny-ukryte, zakladki-listy, zakres-dat, wybor-daty, sortowanie, przelacznik, zapis-z-cofnieciem |
| RA-64 | 3 | Dostarczone zamówienie 05.2026 z najwyższą opłatą za dostawę → zwrot | ● |  |  | ● | ● | ● | ● | kolumny-ukryte, zakladki-listy, zakres-dat, wybor-daty, sortowanie, przelacznik, zapis-z-cofnieciem |
| RA-65 | 3 | Najtańsze dostarczone zamówienie 10.2026 → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, zakres-dat, wybor-daty, sortowanie, przelacznik, zapis-z-cofnieciem |
| RA-66 | 3 | Najtańsze dostarczone zamówienie 09.2026 → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, zakres-dat, wybor-daty, sortowanie, przelacznik, zapis-z-cofnieciem |
| RA-67 | 3 | Najtańsze dostarczone zamówienie 07.2026 → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, zakres-dat, wybor-daty, sortowanie, przelacznik, zapis-z-cofnieciem |
| RA-68 | 3 | Najtańsze dostarczone zamówienie 05.2026 → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, zakres-dat, wybor-daty, sortowanie, przelacznik, zapis-z-cofnieciem |
| RA-69 | 3 | Anulowane zamówienie z 2026 z największą liczbą pozycji → ordered |  |  |  | ● | ● | ● | ● | zakladki-listy, zakres-dat, sortowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-70 | 3 | Anulowane zamówienie z 2025 z największą liczbą pozycji → ordered |  |  |  | ● | ● | ● | ● | zakladki-listy, zakres-dat, sortowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-71 | 3 | Anulowane zamówienie z 2024 z największą liczbą pozycji → ordered |  |  |  | ● | ● | ● | ● | zakladki-listy, zakres-dat, sortowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-72 | 2 | Przywrócenie anulowanego zamówienia klienta Stan Flatley |  |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie, autouzupelnianie, lista-rozwijana, zapis-z-cofnieciem |
| RA-73 | 3 | Najdroższe dostarczone zamówienie klienta Justice Spinka → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie, autouzupelnianie, sortowanie, przelacznik, zapis-z-cofnieciem |
| RA-74 | 2 | Przywrócenie anulowanego zamówienia klienta Olen Crooks |  |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie, autouzupelnianie, lista-rozwijana, zapis-z-cofnieciem |
| RA-75 | 3 | Najdroższe dostarczone zamówienie klienta Matt Schmeler → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie, autouzupelnianie, sortowanie, przelacznik, zapis-z-cofnieciem |
| RA-76 | 2 | Przywrócenie anulowanego zamówienia klienta Felipa Turner |  |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie, autouzupelnianie, lista-rozwijana, zapis-z-cofnieciem |
| RA-77 | 3 | Najdroższe dostarczone zamówienie klienta Newton Luettgen → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie, autouzupelnianie, sortowanie, przelacznik, zapis-z-cofnieciem |
| RA-78 | 2 | Przywrócenie anulowanego zamówienia klienta Giuseppe Collier |  |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie, autouzupelnianie, lista-rozwijana, zapis-z-cofnieciem |
| RA-79 | 3 | Najdroższe dostarczone zamówienie klienta Layla Armstrong → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie, autouzupelnianie, sortowanie, przelacznik, zapis-z-cofnieciem |
| RA-80 | 3 | Zamówienie klienta Shelley Crona z plakatem Tablet & Phone → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie, odczyt-i-akcja, szczegoly-tylko-odczyt, przelacznik, zapis-z-cofnieciem |
| RA-81 | 3 | Zamówienie klienta Isidro Gusikowski-Farrell z plakatem Mud Hug → anulowanie |  |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie, odczyt-i-akcja, szczegoly-tylko-odczyt, lista-rozwijana, zapis-z-cofnieciem |
| RA-82 | 3 | Zamówienie klienta Floy Fay z plakatem Red Onions → anulowanie |  |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie, odczyt-i-akcja, szczegoly-tylko-odczyt, lista-rozwijana, zapis-z-cofnieciem |
| RA-83 | 3 | Zamówienie klienta Olen Crooks z plakatem Rainy Day → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie, odczyt-i-akcja, szczegoly-tylko-odczyt, przelacznik, zapis-z-cofnieciem |
| RA-84 | 3 | Zamówienie klienta Flo Turner z plakatem Orange Rose → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie, odczyt-i-akcja, szczegoly-tylko-odczyt, przelacznik, zapis-z-cofnieciem |
| RA-85 | 3 | Zamówienie klienta Easter Glover z plakatem Mud Tracks → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie, odczyt-i-akcja, szczegoly-tylko-odczyt, przelacznik, zapis-z-cofnieciem |
| RA-86 | 3 | Zamówienie klienta Britney Johns z plakatem Make Over → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie, odczyt-i-akcja, szczegoly-tylko-odczyt, przelacznik, zapis-z-cofnieciem |
| RA-87 | 3 | Zamówienie klienta Moses Dooley z plakatem Bridge Lights → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie, odczyt-i-akcja, szczegoly-tylko-odczyt, przelacznik, zapis-z-cofnieciem |
| RA-88 | 2 | Oczekujące zamówienie: najstarsze → cancelled |  |  |  | ● | ● | ● | ● | sortowanie, zakladki-listy, lista-rozwijana, pulpit, zapis-z-cofnieciem |
| RA-89 | 2 | Oczekujące zamówienie: najwyższa kwota → delivered |  |  |  | ● | ● | ● | ● | sortowanie, zakladki-listy, lista-rozwijana, pulpit, zapis-z-cofnieciem |
| RA-90 | 3 | Faktura 10.2026 (najwyższa kwota) → newsletter |  |  |  | ● | ● |  | ● | zakres-dat, wybor-daty, sortowanie, odczyt-i-akcja, lista-rozwijana, zapis-z-cofnieciem |
| RA-91 | 3 | Faktura 10.2026 (najniższa kwota) → newsletter |  |  |  | ● | ● |  | ● | zakres-dat, wybor-daty, sortowanie, odczyt-i-akcja, lista-rozwijana, zapis-z-cofnieciem |
| RA-92 | 3 | Faktura 07.2026 (najwyższa kwota) → newsletter |  |  |  | ● | ● |  | ● | zakres-dat, wybor-daty, sortowanie, odczyt-i-akcja, lista-rozwijana, zapis-z-cofnieciem |
| RA-93 | 3 | Faktura 07.2026 (najniższa kwota) → newsletter |  |  |  | ● | ● |  | ● | zakres-dat, wybor-daty, sortowanie, odczyt-i-akcja, lista-rozwijana, zapis-z-cofnieciem |
| RA-94 | 3 | Faktura 03.2026 (najwyższa kwota) → newsletter |  |  |  | ● | ● |  | ● | zakres-dat, wybor-daty, sortowanie, odczyt-i-akcja, lista-rozwijana, zapis-z-cofnieciem |
| RA-95 | 3 | Faktura 03.2026 (najniższa kwota) → segment Collector |  |  |  | ● | ● |  | ● | zakres-dat, wybor-daty, sortowanie, odczyt-i-akcja, wybor-wielokrotny, zapis-z-cofnieciem |
| RA-96 | 2 | Usunięcie faktur z 2026-11-01 | ● | ● |  | ● | ● |  | ● | zakres-dat, wybor-daty, pola-wyboru, akcje-zbiorcze, okno-potwierdzenia, zapis-z-cofnieciem |
| RA-97 | 2 | Usunięcie faktur z 2026-10-30 | ● | ● |  | ● | ● |  | ● | zakres-dat, wybor-daty, pola-wyboru, akcje-zbiorcze, okno-potwierdzenia, zapis-z-cofnieciem |
| RA-98 | 2 | Usunięcie faktur z 2026-10-24 | ● | ● |  | ● | ● |  | ● | zakres-dat, wybor-daty, pola-wyboru, akcje-zbiorcze, okno-potwierdzenia, zapis-z-cofnieciem |
| RA-99 | 3 | Najlepiej sprzedający się plakat kategorii animals → cena |  |  | ● | ● | ● | ● | ● | sortowanie, filtrowanie, pole-liczbowe, formularz-z-zakladkami, wnioskowanie, zapis-z-cofnieciem |
| RA-100 | 3 | Plakat kategorii beard z największym stanem → stan 5 |  |  | ● | ● | ● | ● | ● | sortowanie, filtrowanie, pole-liczbowe, formularz-z-zakladkami, wnioskowanie, zapis-z-cofnieciem |
| RA-101 | 3 | Najlepiej sprzedający się plakat kategorii business → cena |  |  | ● | ● | ● | ● | ● | sortowanie, filtrowanie, pole-liczbowe, formularz-z-zakladkami, wnioskowanie, zapis-z-cofnieciem |
| RA-102 | 3 | Plakat kategorii city z największym stanem → stan 5 |  |  | ● | ● | ● | ● | ● | sortowanie, filtrowanie, pole-liczbowe, formularz-z-zakladkami, wnioskowanie, zapis-z-cofnieciem |
| RA-103 | 3 | Najlepiej sprzedający się plakat kategorii flowers → cena |  |  | ● | ● | ● | ● | ● | sortowanie, filtrowanie, pole-liczbowe, formularz-z-zakladkami, wnioskowanie, zapis-z-cofnieciem |
| RA-104 | 3 | Plakat kategorii food z największym stanem → stan 5 |  |  | ● | ● | ● | ● | ● | sortowanie, filtrowanie, pole-liczbowe, formularz-z-zakladkami, wnioskowanie, zapis-z-cofnieciem |
| RA-105 | 3 | Najlepiej sprzedający się plakat kategorii nature → cena |  |  | ● | ● | ● | ● | ● | sortowanie, filtrowanie, pole-liczbowe, formularz-z-zakladkami, wnioskowanie, zapis-z-cofnieciem |
| RA-106 | 3 | Plakat kategorii sports z największym stanem → stan 5 |  |  | ● | ● | ● | ● | ● | sortowanie, filtrowanie, pole-liczbowe, formularz-z-zakladkami, wnioskowanie, zapis-z-cofnieciem |
| RA-107 | 3 | Najszerszy plakat kategorii water → cena |  |  | ● | ● | ● | ● | ● | filtrowanie, wnioskowanie, pole-liczbowe, formularz-z-zakladkami, zapis-z-cofnieciem |
| RA-108 | 3 | Najszerszy plakat kategorii travel → cena |  |  | ● | ● | ● | ● | ● | filtrowanie, wnioskowanie, pole-liczbowe, formularz-z-zakladkami, zapis-z-cofnieciem |
| RA-109 | 3 | Najszerszy plakat kategorii tech → cena |  |  | ● | ● | ● | ● | ● | filtrowanie, wnioskowanie, pole-liczbowe, formularz-z-zakladkami, zapis-z-cofnieciem |
| RA-110 | 3 | Najszerszy plakat kategorii sports → cena |  |  | ● | ● | ● | ● | ● | filtrowanie, wnioskowanie, pole-liczbowe, formularz-z-zakladkami, zapis-z-cofnieciem |
| RA-111 | 2 | Zmiana komentarza recenzji Caden Kulas o Desert Jeep |  |  | ● | ● | ● |  | ● | panel-boczny, filtrowanie, pole-tekstowe, zapis-z-cofnieciem |
| RA-112 | 2 | Zmiana komentarza recenzji Sam Dare o Yeard Phone |  |  | ● | ● | ● |  | ● | panel-boczny, filtrowanie, pole-tekstowe, zapis-z-cofnieciem |
| RA-113 | 2 | Zmiana komentarza recenzji Era Schmeler o Train Track |  |  | ● | ● | ● |  | ● | panel-boczny, filtrowanie, pole-tekstowe, zapis-z-cofnieciem |
| RA-114 | 2 | Zmiana komentarza recenzji Easter Glover o Eroded Fractals |  |  | ● | ● | ● |  | ● | panel-boczny, filtrowanie, pole-tekstowe, zapis-z-cofnieciem |
| RA-115 | 2 | Nowa recenzja klienta Stan Flatley (4 gw.) |  |  | ● | ● | ● |  |  | autouzupelnianie, ocena-wejscie, formularz-wielopolowy, zapis-z-cofnieciem |
| RA-116 | 2 | Nowa recenzja klienta Eddie Murray (1 gw.) |  |  | ● | ● | ● |  |  | autouzupelnianie, ocena-wejscie, formularz-wielopolowy, zapis-z-cofnieciem |
| RA-117 | 2 | Nowa recenzja klienta Maximillia Wintheiser (5 gw.) |  |  | ● | ● | ● |  |  | autouzupelnianie, ocena-wejscie, formularz-wielopolowy, zapis-z-cofnieciem |
| RA-118 | 2 | Nowa recenzja klienta Hellen Torphy (3 gw.) |  |  | ● | ● | ● |  |  | autouzupelnianie, ocena-wejscie, formularz-wielopolowy, zapis-z-cofnieciem |
| RA-119 | 2 | Klient Ethel O'Connell: usunięcie segmentu Regular i wypisanie z newslettera |  |  | ● | ● | ● |  |  | wybor-wielokrotny, lista-rozwijana, etykiety-pol, zapis-z-cofnieciem |
| RA-120 | 2 | Klient Chad Cronin: usunięcie segmentu Regular i wypisanie z newslettera |  |  | ● | ● | ● |  |  | wybor-wielokrotny, lista-rozwijana, etykiety-pol, zapis-z-cofnieciem |
| RA-121 | 2 | Klient Dominique Harvey: usunięcie segmentu Regular i wypisanie z newslettera |  |  | ● | ● | ● |  |  | wybor-wielokrotny, lista-rozwijana, etykiety-pol, zapis-z-cofnieciem |
| RA-122 | 2 | Klient Caden Kulas: usunięcie segmentu Regular i wypisanie z newslettera |  |  | ● | ● | ● |  |  | wybor-wielokrotny, lista-rozwijana, etykiety-pol, zapis-z-cofnieciem |
| RA-123 | 3 | Klient z największą liczbą recenzji → newsletter |  |  |  | ● | ● |  | ● | stronicowanie, sortowanie, wnioskowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-124 | 3 | Klient z największą liczbą odrzuconych recenzji → bez segmentu Reviewer |  |  |  | ● | ● |  | ● | filtrowanie, stronicowanie, sortowanie, wnioskowanie, wybor-wielokrotny, zapis-z-cofnieciem |
| RA-125 | 3 | Dostarczone zamówienia klienta Shelley Crona powyżej 300 → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie-wielokryterialne, autouzupelnianie, przelacznik, wiele-edycji, zapis-z-cofnieciem |
| RA-126 | 3 | Dostarczone zamówienia klienta Olen Crooks powyżej 350 → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie-wielokryterialne, autouzupelnianie, przelacznik, wiele-edycji, zapis-z-cofnieciem |
| RA-127 | 3 | Dostarczone zamówienia klienta Flo Turner powyżej 260 → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie-wielokryterialne, autouzupelnianie, przelacznik, wiele-edycji, zapis-z-cofnieciem |
| RA-128 | 3 | Dostarczone zamówienia klienta Easter Glover powyżej 480 → zwrot | ● |  |  | ● | ● | ● | ● | zakladki-listy, filtrowanie-wielokryterialne, autouzupelnianie, przelacznik, wiele-edycji, zapis-z-cofnieciem |
| RA-129 | 3 | Oczekujące zamówienia wysyłane do stanu AR → delivered |  |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-130 | 3 | Oczekujące zamówienia wysyłane do stanu GA → cancelled |  |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-131 | 3 | Oczekujące zamówienia wysyłane do stanu HI → delivered |  |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-132 | 3 | Oczekujące zamówienia wysyłane do stanu IL → cancelled |  |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-133 | 3 | Oczekujące zamówienia wysyłane do stanu IN → delivered |  |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-134 | 3 | Oczekujące zamówienia wysyłane do stanu KY → cancelled |  |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-135 | 3 | Anulowane zamówienia wysyłane do stanu WY → ordered |  |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, stronicowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-136 | 3 | Anulowane zamówienia wysyłane do stanu WI → ordered |  |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, stronicowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-137 | 3 | Anulowane zamówienia wysyłane do stanu UT → ordered |  |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, stronicowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-138 | 3 | Anulowane zamówienia wysyłane do stanu TN → ordered |  |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, stronicowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-139 | 3 | Dostarczone zamówienia 10.2026 do stanu AZ → zwrot | ● |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, zakres-dat, wybor-daty, przelacznik, zapis-z-cofnieciem |
| RA-140 | 3 | Dostarczone zamówienia 10.2026 do stanu LA → zwrot | ● |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, zakres-dat, wybor-daty, przelacznik, zapis-z-cofnieciem |
| RA-141 | 3 | Dostarczone zamówienia 09.2026 do stanu CO → zwrot | ● |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, zakres-dat, wybor-daty, przelacznik, wiele-edycji, zapis-z-cofnieciem |
| RA-142 | 3 | Dostarczone zamówienia 09.2026 do stanu FL → zwrot | ● |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, zakres-dat, wybor-daty, przelacznik, zapis-z-cofnieciem |
| RA-143 | 3 | Dostarczone zamówienia 08.2026 do stanu CT → zwrot | ● |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, zakres-dat, wybor-daty, przelacznik, zapis-z-cofnieciem |
| RA-144 | 3 | Dostarczone zamówienia 08.2026 do stanu KS → zwrot | ● |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, zakres-dat, wybor-daty, przelacznik, zapis-z-cofnieciem |
| RA-145 | 3 | Dostarczone zamówienia 07.2026 do stanu ID → zwrot | ● |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, zakres-dat, wybor-daty, przelacznik, zapis-z-cofnieciem |
| RA-146 | 3 | Dostarczone zamówienia 07.2026 do stanu MA → zwrot | ● |  |  | ● | ● | ● | ● | komorki-zlozone, zakladki-listy, wnioskowanie, zakres-dat, wybor-daty, przelacznik, zapis-z-cofnieciem |
| RA-147 | 2 | Dopisanie zdania do opisu plakatu Sad Dog |  |  | ● | ● | ● | ● |  | edytor-tekstu, formularz-z-zakladkami, etykiety-pol, zapis-z-cofnieciem |
| RA-148 | 2 | Zastąpienie opisu plakatu White Beard |  |  | ● | ● | ● | ● |  | edytor-tekstu, formularz-z-zakladkami, etykiety-pol, zapis-z-cofnieciem |
| RA-149 | 2 | Dopisanie zdania do opisu plakatu White Clock |  |  | ● | ● | ● | ● |  | edytor-tekstu, formularz-z-zakladkami, etykiety-pol, zapis-z-cofnieciem |
| RA-150 | 2 | Zastąpienie opisu plakatu Asian Plates |  |  | ● | ● | ● | ● |  | edytor-tekstu, formularz-z-zakladkami, etykiety-pol, zapis-z-cofnieciem |
| RA-151 | 2 | Dopisanie zdania do opisu plakatu Bridge Lights |  |  | ● | ● | ● | ● |  | edytor-tekstu, formularz-z-zakladkami, etykiety-pol, zapis-z-cofnieciem |
| RA-152 | 2 | Zastąpienie opisu plakatu Rainy Glass |  |  | ● | ● | ● | ● |  | edytor-tekstu, formularz-z-zakladkami, etykiety-pol, zapis-z-cofnieciem |
| RA-153 | 2 | Dopisanie zdania do opisu plakatu California Poppy |  |  | ● | ● | ● | ● |  | edytor-tekstu, formularz-z-zakladkami, etykiety-pol, zapis-z-cofnieciem |
| RA-154 | 2 | Zastąpienie opisu plakatu Brewing Tea |  |  | ● | ● | ● | ● |  | edytor-tekstu, formularz-z-zakladkami, etykiety-pol, zapis-z-cofnieciem |
| RA-155 | 2 | Dopisanie zdania do opisu plakatu Drif Wood |  |  | ● | ● | ● | ● |  | edytor-tekstu, formularz-z-zakladkami, etykiety-pol, zapis-z-cofnieciem |
| RA-156 | 2 | Zastąpienie opisu plakatu Meeting Bench |  |  | ● | ● | ● | ● |  | edytor-tekstu, formularz-z-zakladkami, etykiety-pol, zapis-z-cofnieciem |
| RA-157 | 2 | Dopisanie zdania do opisu plakatu Baseball Night |  |  | ● | ● | ● | ● |  | edytor-tekstu, formularz-z-zakladkami, etykiety-pol, zapis-z-cofnieciem |
| RA-158 | 2 | Zastąpienie opisu plakatu No Battery |  |  | ● | ● | ● | ● |  | edytor-tekstu, formularz-z-zakladkami, etykiety-pol, zapis-z-cofnieciem |
| RA-159 | 2 | Dopisanie zdania do opisu plakatu White Lime |  |  | ● | ● | ● | ● |  | edytor-tekstu, formularz-z-zakladkami, etykiety-pol, zapis-z-cofnieciem |
| RA-160 | 2 | Zastąpienie opisu plakatu Reed Line |  |  | ● | ● | ● | ● |  | edytor-tekstu, formularz-z-zakladkami, etykiety-pol, zapis-z-cofnieciem |
| RA-161 | 2 | Plakaty kategorii animals bez stanu → stan 25 |  |  | ● | ● | ● | ● | ● | filtrowanie-wielokryterialne, pole-liczbowe, formularz-z-zakladkami, zapis-z-cofnieciem |
| RA-162 | 2 | Plakaty kategorii beard bez stanu → stan 25 |  |  | ● | ● | ● | ● | ● | filtrowanie-wielokryterialne, pole-liczbowe, formularz-z-zakladkami, wiele-edycji, zapis-z-cofnieciem |
| RA-163 | 3 | Plakaty kategorii beard sprzedane w ponad 25 egz. → cena 54.90 |  |  | ● | ● | ● | ● | ● | filtrowanie-wielokryterialne, pole-liczbowe, formularz-z-zakladkami, wiele-edycji, zapis-z-cofnieciem |
| RA-164 | 2 | Plakaty kategorii business bez stanu → stan 25 |  |  | ● | ● | ● | ● | ● | filtrowanie-wielokryterialne, pole-liczbowe, formularz-z-zakladkami, wiele-edycji, zapis-z-cofnieciem |
| RA-165 | 3 | Plakaty kategorii business sprzedane w ponad 25 egz. → cena 54.90 |  |  | ● | ● | ● | ● | ● | filtrowanie-wielokryterialne, pole-liczbowe, formularz-z-zakladkami, wiele-edycji, zapis-z-cofnieciem |
| RA-166 | 3 | Plakaty kategorii city sprzedane w ponad 25 egz. → cena 44.90 |  |  | ● | ● | ● | ● | ● | filtrowanie-wielokryterialne, pole-liczbowe, formularz-z-zakladkami, wiele-edycji, zapis-z-cofnieciem |
| RA-167 | 2 | Plakaty kategorii flowers bez stanu → stan 25 |  |  | ● | ● | ● | ● | ● | filtrowanie-wielokryterialne, pole-liczbowe, formularz-z-zakladkami, zapis-z-cofnieciem |
| RA-168 | 3 | Plakaty kategorii flowers sprzedane w ponad 25 egz. → cena 44.90 |  |  | ● | ● | ● | ● | ● | filtrowanie-wielokryterialne, pole-liczbowe, formularz-z-zakladkami, wiele-edycji, zapis-z-cofnieciem |
| RA-169 | 3 | Plakaty kategorii food sprzedane w ponad 25 egz. → cena 54.90 |  |  | ● | ● | ● | ● | ● | filtrowanie-wielokryterialne, pole-liczbowe, formularz-z-zakladkami, wiele-edycji, zapis-z-cofnieciem |
| RA-170 | 3 | Plakaty kategorii nature sprzedane w ponad 25 egz. → cena 44.90 |  |  | ● | ● | ● | ● | ● | filtrowanie-wielokryterialne, pole-liczbowe, formularz-z-zakladkami, wiele-edycji, zapis-z-cofnieciem |
| RA-171 | 3 | Poziome plakaty kategorii water → kategoria travel |  |  |  | ● | ● | ● | ● | filtrowanie, wnioskowanie, lista-rozwijana, formularz-z-zakladkami, wiele-edycji, zapis-z-cofnieciem |
| RA-172 | 3 | Poziome plakaty kategorii tech → kategoria travel |  |  |  | ● | ● | ● | ● | filtrowanie, wnioskowanie, lista-rozwijana, formularz-z-zakladkami, wiele-edycji, zapis-z-cofnieciem |
| RA-173 | 3 | Poziome plakaty kategorii sports → kategoria travel |  |  |  | ● | ● | ● | ● | filtrowanie, wnioskowanie, lista-rozwijana, formularz-z-zakladkami, wiele-edycji, zapis-z-cofnieciem |
| RA-174 | 3 | Segment Collector, ostatnia wizyta 10.2026 → newsletter nie |  |  |  | ● | ● |  | ● | filtrowanie-wielokryterialne, zakres-dat, sortowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-175 | 3 | Segment Ordered once, ostatnia wizyta 10.2026 → newsletter tak |  |  |  | ● | ● |  | ● | filtrowanie-wielokryterialne, zakres-dat, sortowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-176 | 3 | Segment Returns, ostatnia wizyta 10.2026 → newsletter nie |  |  |  | ● | ● |  | ● | filtrowanie-wielokryterialne, zakres-dat, sortowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-177 | 3 | Segment Ordered once, ostatnia wizyta 09.2026 → newsletter tak |  |  |  | ● | ● |  | ● | filtrowanie-wielokryterialne, zakres-dat, sortowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-178 | 3 | Segment Ordered once, ostatnia wizyta 09.2026 → newsletter nie |  |  |  | ● | ● |  | ● | filtrowanie-wielokryterialne, zakres-dat, sortowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-179 | 3 | Segment Ordered once, ostatnia wizyta 08.2026 → newsletter nie |  |  |  | ● | ● |  | ● | filtrowanie-wielokryterialne, zakres-dat, sortowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-180 | 3 | Segment Regular, ostatnia wizyta 08.2026 → newsletter tak |  |  |  | ● | ● |  | ● | filtrowanie-wielokryterialne, zakres-dat, sortowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-181 | 3 | Segment Returns, ostatnia wizyta 08.2026 → newsletter tak |  |  |  | ● | ● |  | ● | filtrowanie-wielokryterialne, zakres-dat, sortowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-182 | 3 | Segment Returns, ostatnia wizyta 08.2026 → newsletter nie |  |  |  | ● | ● |  | ● | filtrowanie-wielokryterialne, zakres-dat, sortowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-183 | 3 | Segment Reviewer, ostatnia wizyta 08.2026 → newsletter nie |  |  |  | ● | ● |  | ● | filtrowanie-wielokryterialne, zakres-dat, sortowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-184 | 3 | Segment Collector, ostatnia wizyta 07.2026 → newsletter tak |  |  |  | ● | ● |  | ● | filtrowanie-wielokryterialne, zakres-dat, sortowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-185 | 3 | Segment Collector, ostatnia wizyta 07.2026 → newsletter nie |  |  |  | ● | ● |  | ● | filtrowanie-wielokryterialne, zakres-dat, sortowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-186 | 3 | Segment Regular, ostatnia wizyta 07.2026 → newsletter tak |  |  |  | ● | ● |  | ● | filtrowanie-wielokryterialne, zakres-dat, sortowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-187 | 3 | Segment Returns, ostatnia wizyta 07.2026 → newsletter tak |  |  |  | ● | ● |  | ● | filtrowanie-wielokryterialne, zakres-dat, sortowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-188 | 3 | Segment Returns, ostatnia wizyta 07.2026 → newsletter nie |  |  |  | ● | ● |  | ● | filtrowanie-wielokryterialne, zakres-dat, sortowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-189 | 3 | Segment Reviewer, ostatnia wizyta 07.2026 → newsletter tak |  |  |  | ● | ● |  | ● | filtrowanie-wielokryterialne, zakres-dat, sortowanie, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| RA-190 | 3 | Segment Collector, wizyta 10.2026: najwcześniejsza pierwsza wizyta → newsletter |  |  |  | ● | ● | ● | ● | szczegoly-tylko-odczyt, filtrowanie, zakres-dat, wnioskowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-191 | 3 | Segment Ordered once, wizyta 10.2026: najwcześniejsza pierwsza wizyta → Collector |  |  |  | ● | ● | ● | ● | szczegoly-tylko-odczyt, filtrowanie, zakres-dat, wnioskowanie, wybor-wielokrotny, zapis-z-cofnieciem |
| RA-192 | 3 | Segment Returns, wizyta 10.2026: najwcześniejsza pierwsza wizyta → Collector |  |  |  | ● | ● | ● | ● | szczegoly-tylko-odczyt, filtrowanie, zakres-dat, wnioskowanie, wybor-wielokrotny, zapis-z-cofnieciem |
| RA-193 | 3 | Segment Collector, wizyta 09.2026: najwcześniejsza pierwsza wizyta → newsletter |  |  |  | ● | ● | ● | ● | szczegoly-tylko-odczyt, filtrowanie, zakres-dat, wnioskowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-194 | 3 | Segment Ordered once, wizyta 09.2026: najwcześniejsza pierwsza wizyta → Collector |  |  |  | ● | ● | ● | ● | szczegoly-tylko-odczyt, filtrowanie, zakres-dat, wnioskowanie, wybor-wielokrotny, zapis-z-cofnieciem |
| RA-195 | 3 | Segment Returns, wizyta 09.2026: najwcześniejsza pierwsza wizyta → Collector |  |  |  | ● | ● | ● | ● | szczegoly-tylko-odczyt, filtrowanie, zakres-dat, wnioskowanie, wybor-wielokrotny, zapis-z-cofnieciem |
| RA-196 | 3 | Segment Ordered once, wizyta 08.2026: najwcześniejsza pierwsza wizyta → Collector |  |  |  | ● | ● | ● | ● | szczegoly-tylko-odczyt, filtrowanie, zakres-dat, wnioskowanie, wybor-wielokrotny, zapis-z-cofnieciem |
| RA-197 | 3 | Segment Returns, wizyta 08.2026: najwcześniejsza pierwsza wizyta → Collector |  |  |  | ● | ● | ● | ● | szczegoly-tylko-odczyt, filtrowanie, zakres-dat, wnioskowanie, wybor-wielokrotny, zapis-z-cofnieciem |
| RA-198 | 3 | Segment Collector, wizyta 07.2026: najwcześniejsza pierwsza wizyta → newsletter |  |  |  | ● | ● | ● | ● | szczegoly-tylko-odczyt, filtrowanie, zakres-dat, wnioskowanie, lista-rozwijana, zapis-z-cofnieciem |
| RA-199 | 3 | Usunięcie klientów bez zamówień z ostatnią wizytą 06.2023 | ● | ● |  |  | ● |  | ● | filtrowanie-wielokryterialne, sortowanie, stronicowanie, przycisk-akcji, zapis-z-cofnieciem, wiele-edycji |
| RA-200 | 3 | Usunięcie klientów bez zamówień z ostatnią wizytą 09.2023 | ● | ● |  |  | ● |  | ● | filtrowanie-wielokryterialne, sortowanie, stronicowanie, przycisk-akcji, zapis-z-cofnieciem |
| RA-201 | 3 | Usunięcie klientów bez zamówień z ostatnią wizytą 10.2023 | ● | ● |  |  | ● |  | ● | filtrowanie-wielokryterialne, sortowanie, stronicowanie, przycisk-akcji, zapis-z-cofnieciem, wiele-edycji |
| RA-202 | 3 | Usunięcie klientów bez zamówień z ostatnią wizytą 11.2023 | ● | ● |  |  | ● |  | ● | filtrowanie-wielokryterialne, sortowanie, stronicowanie, przycisk-akcji, zapis-z-cofnieciem, wiele-edycji |
| RA-203 | 3 | Usunięcie klientów bez zamówień z ostatnią wizytą 12.2023 | ● | ● |  |  | ● |  | ● | filtrowanie-wielokryterialne, sortowanie, stronicowanie, przycisk-akcji, zapis-z-cofnieciem |
| RA-204 | 3 | Usunięcie klientów bez zamówień z ostatnią wizytą 01.2024 | ● | ● |  |  | ● |  | ● | filtrowanie-wielokryterialne, sortowanie, stronicowanie, przycisk-akcji, zapis-z-cofnieciem, wiele-edycji |
| RA-205 | 3 | Usunięcie klientów bez zamówień z ostatnią wizytą 04.2024 | ● | ● |  |  | ● |  | ● | filtrowanie-wielokryterialne, sortowanie, stronicowanie, przycisk-akcji, zapis-z-cofnieciem, wiele-edycji |
| RA-206 | 3 | Usunięcie klientów bez zamówień z ostatnią wizytą 05.2024 | ● | ● |  |  | ● |  | ● | filtrowanie-wielokryterialne, sortowanie, stronicowanie, przycisk-akcji, zapis-z-cofnieciem, wiele-edycji |
| RA-207 | 3 | Usunięcie klientów bez zamówień z ostatnią wizytą 06.2024 | ● | ● |  |  | ● |  | ● | filtrowanie-wielokryterialne, sortowanie, stronicowanie, przycisk-akcji, zapis-z-cofnieciem |
| RA-208 | 3 | Usunięcie klientów bez zamówień z ostatnią wizytą 07.2024 | ● | ● |  |  | ● |  | ● | filtrowanie-wielokryterialne, sortowanie, stronicowanie, przycisk-akcji, zapis-z-cofnieciem |
| RA-209 | 3 | Faktura 10.2026 z plakatem White Lime → usunięcie | ● | ● |  | ● | ● |  | ● | panel-rozwijany, zakres-dat, wybor-daty, odczyt-i-akcja, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-210 | 3 | Faktura 10.2026 z plakatem Gray Day → usunięcie | ● | ● |  | ● | ● |  | ● | panel-rozwijany, zakres-dat, wybor-daty, odczyt-i-akcja, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-211 | 3 | Faktura 10.2026 z plakatem Handlebar Moustache → newsletter klienta |  |  |  | ● | ● |  | ● | panel-rozwijany, zakres-dat, wybor-daty, odczyt-i-akcja, lista-rozwijana, zapis-z-cofnieciem |
| RA-212 | 3 | Faktura 07.2026 z plakatem White Clock → usunięcie | ● | ● |  | ● | ● |  | ● | panel-rozwijany, zakres-dat, wybor-daty, odczyt-i-akcja, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-213 | 3 | Faktura 07.2026 z plakatem White Peony → usunięcie | ● | ● |  | ● | ● |  | ● | panel-rozwijany, zakres-dat, wybor-daty, odczyt-i-akcja, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-214 | 3 | Faktura 03.2026 z plakatem Asian Plates → newsletter klienta |  |  |  | ● | ● |  | ● | panel-rozwijany, zakres-dat, wybor-daty, odczyt-i-akcja, lista-rozwijana, zapis-z-cofnieciem |
| RA-215 | 3 | Faktura 04.2026 z plakatem Sailor Man → usunięcie | ● | ● |  | ● | ● |  | ● | panel-rozwijany, zakres-dat, wybor-daty, odczyt-i-akcja, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-216 | 3 | Faktura 08.2026 z plakatem Bridge Lights → usunięcie | ● | ● |  | ● | ● |  | ● | panel-rozwijany, zakres-dat, wybor-daty, odczyt-i-akcja, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-217 | 3 | Faktura 02.2026 z plakatem Color Dots → newsletter klienta |  |  |  | ● | ● |  | ● | panel-rozwijany, zakres-dat, wybor-daty, odczyt-i-akcja, lista-rozwijana, zapis-z-cofnieciem |
| RA-218 | 3 | Faktura 11.2025 z plakatem Sand Caravan → usunięcie | ● | ● |  | ● | ● |  | ● | panel-rozwijany, zakres-dat, wybor-daty, odczyt-i-akcja, pola-wyboru, akcje-zbiorcze, zapis-z-cofnieciem |
| RA-219 | 3 | Dostarczone zamówienie 10.2026 z największą liczbą sztuk → zwrot | ● |  |  | ● | ● | ● | ● | szczegoly-tylko-odczyt, zakladki-listy, zakres-dat, wybor-daty, wnioskowanie, przelacznik, zapis-z-cofnieciem |
| RA-220 | 3 | Dostarczone zamówienie 09.2026 z największą liczbą sztuk → zwrot | ● |  |  | ● | ● | ● | ● | szczegoly-tylko-odczyt, zakladki-listy, zakres-dat, wybor-daty, wnioskowanie, przelacznik, zapis-z-cofnieciem |
| RA-221 | 3 | Dostarczone zamówienie 08.2026 z największą liczbą sztuk → zwrot | ● |  |  | ● | ● | ● | ● | szczegoly-tylko-odczyt, zakladki-listy, zakres-dat, wybor-daty, wnioskowanie, przelacznik, zapis-z-cofnieciem |
| RA-222 | 3 | Dostarczone zamówienie 05.2026 z największą liczbą sztuk → zwrot | ● |  |  | ● | ● | ● | ● | szczegoly-tylko-odczyt, zakladki-listy, zakres-dat, wybor-daty, wnioskowanie, przelacznik, zapis-z-cofnieciem |
| RA-223 | 3 | Dostarczone zamówienie 09.2026 z najniższym podatkiem → zwrot | ● |  |  | ● | ● | ● | ● | kolumny-ukryte, zakladki-listy, zakres-dat, wybor-daty, sortowanie, przelacznik, zapis-z-cofnieciem |
| RA-224 | 3 | Dostarczone zamówienie 06.2026 z najniższym podatkiem → zwrot | ● |  |  | ● | ● | ● | ● | kolumny-ukryte, zakladki-listy, zakres-dat, wybor-daty, sortowanie, przelacznik, zapis-z-cofnieciem |
| RA-225 | 3 | Dostarczone zamówienie 05.2026 z najwyższym podatkiem → zwrot | ● |  |  | ● | ● | ● | ● | kolumny-ukryte, zakladki-listy, zakres-dat, wybor-daty, sortowanie, przelacznik, zapis-z-cofnieciem |
| RA-226 | 3 | Dostarczone zamówienie 02.2026 z najwyższym podatkiem → zwrot | ● |  |  | ● | ● | ● | ● | kolumny-ukryte, zakladki-listy, zakres-dat, wybor-daty, sortowanie, przelacznik, zapis-z-cofnieciem |
| RA-227 | 3 | Anulowane zamówienia klientów segmentu Ordered once → ordered |  |  |  | ● | ● | ● | ● | zakladki-listy, stronicowanie, sekwencja-na-dwoch-zasobach, lista-rozwijana, wiele-edycji, zapis-z-cofnieciem |
| **razem** | | | 92 | 52 | 54 | 213 | 225 | 126 | 192 | |

Poziomy trudności: 1 → 6, 2 → 51, 3 → 170 (razem 227).
