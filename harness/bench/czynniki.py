"""Przypisanie znaczników `czynniki` ze scenariuszy do czynników z tabeli `tab:czynniki` (rozdz. 2)."""

CZYNNIKI_PRACY = [
    "Semantyka elementów akcji",
    "Nazwy elementów akcji",
    "Etykiety pól formularza",
    "Złożone komponenty",
    "Komunikaty o stanie",
    "Nawigacja",
    "Tabele danych",
]

ZNACZNIKI: dict[str, list[str]] = {
    "pole-tekstowe": ["Etykiety pól formularza"],
    "pole-liczbowe": ["Etykiety pól formularza"],
    "etykiety-pol": ["Etykiety pól formularza"],
    "formularz-wielopolowy": ["Etykiety pól formularza"],
    "przycisk-z-ikona": ["Nazwy elementów akcji", "Semantyka elementów akcji"],
    "przycisk-akcji": ["Nazwy elementów akcji", "Semantyka elementów akcji"],
    "pola-wyboru": ["Semantyka elementów akcji", "Złożone komponenty"],
    "przelacznik": ["Semantyka elementów akcji", "Złożone komponenty"],
    "okno-potwierdzenia": ["Złożone komponenty"],
    "panel-boczny": ["Złożone komponenty"],
    "lista-rozwijana": ["Złożone komponenty"],
    "wybor-daty": ["Złożone komponenty"],
    "wybor-wielokrotny": ["Złożone komponenty"],
    "autouzupelnianie": ["Złożone komponenty"],
    "formularz-z-zakladkami": ["Złożone komponenty", "Nawigacja"],
    "zapis-z-cofnieciem": ["Komunikaty o stanie"],
    "nawigacja": ["Nawigacja"],
    "rzadziej-uzywany-zasob": ["Nawigacja"],
    "filtrowanie": ["Tabele danych"],
    "filtrowanie-wielokryterialne": ["Tabele danych"],
    "sortowanie": ["Tabele danych"],
    "zakres-dat": ["Tabele danych", "Złożone komponenty"],
    "akcje-zbiorcze": ["Tabele danych", "Nazwy elementów akcji"],
    "zakladki-listy": ["Tabele danych", "Nawigacja"],
    "stronicowanie": ["Tabele danych"],
    "ocena-graficzna": ["Tabele danych", "Semantyka elementów akcji"],
    # dodane w v2.0 (24.11.2026)
    "kolumny-ukryte": ["Tabele danych"],
    "szczegoly-tylko-odczyt": ["Nawigacja", "Tabele danych"],
    "pulpit": ["Nawigacja"],
    "ocena-wejscie": ["Złożone komponenty"],
    # dodane w rozszerzeniu v2.0 (26.11.2026)
    "komorki-zlozone": ["Tabele danych"],
    "edytor-tekstu": ["Złożone komponenty", "Etykiety pól formularza"],
    "panel-rozwijany": ["Złożone komponenty", "Tabele danych"],
    # cechy zadania (nie interfejsu) — zmienne kontrolne poziomu trudności
    "wnioskowanie": [],
    "odczyt-i-akcja": [],
    "sekwencja-na-dwoch-zasobach": [],
    "wiele-edycji": [],
}
