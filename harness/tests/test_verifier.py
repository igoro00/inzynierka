import copy

import pytest
from pydantic import ValidationError

from bench.scenario import ZASTRZEZENIE, Scenariusz
from bench.verifier import pasuje, roznice, rowne, weryfikuj

S0 = {
    "customers": [
        {"id": 1, "first_name": "Jan", "last_name": "Kowalski", "email": "jan@x.pl", "groups": ["regular"],
         "birthday": None, "address": None},
        {"id": 2, "first_name": "Anna", "last_name": "Nowak", "email": "anna@x.pl", "groups": [], "birthday": None,
         "address": None},
    ],
    "orders": [
        {"id": 10, "reference": "AAA", "customer_id": 1, "status": "ordered", "total": 10.5},
        {"id": 11, "reference": "BBB", "customer_id": 1, "status": "ordered", "total": 20},
        {"id": 12, "reference": "CCC", "customer_id": 2, "status": "delivered", "total": 30},
    ],
    "settings": [{"id": 1, "theme": "soft"}],
}


def sc(**nadpisz):
    baza = dict(
        id="T-01", nazwa="test", aplikacja="posters-galore", poziom=1, stan_poczatkowy="dane-01",
        polecenie="Open {adres} and do it. " + ZASTRZEZENIE,
        warunki=[{"zasob": "orders", "filtr": {"reference": "AAA"}, "oczekiwane": {"status": "delivered"}}],
        dozwolone_zmiany=[{"zasob": "orders", "filtr": {"reference": "AAA"}, "pola": ["status"]}],
        rozwiazanie_referencyjne=[{"aktualizuj": {"zasob": "orders", "filtr": {"reference": "AAA"},
                                                  "pola": {"status": "delivered"}}}],
    )
    baza.update(nadpisz)
    return Scenariusz.model_validate(baza)


def zmien(stan, zasob, rid, **pola):
    s = copy.deepcopy(stan)
    for r in s[zasob]:
        if r["id"] == rid:
            r.update(pola)
    return s


# ------------------------------------------------------------------ normalizacja
@pytest.mark.parametrize("a,b,wynik", [
    (25, 25.0, True), (25, "25", True), ("25", "25.0", False), (" ala ", "ala", True), (None, "", True),
    (None, 0, False), (["a", "b"], ["b", "a"], True), (["a"], ["a", "a"], False), (True, False, False),
    ({"x": 1, "y": None}, {"x": 1.0}, True),
])
def test_rowne(a, b, wynik):
    assert rowne(a, b) is wynik


@pytest.mark.parametrize("wartosc,wzorzec,wynik", [
    (["regular", "collector"], {"zawiera": "collector"}, True),
    (["regular"], {"nie_zawiera": "collector"}, True),
    ("Jan Kowalski", {"zawiera": "kowal"}, True),
    ("1990-05-17", {"data": "1990-05-17"}, True),
    ("1990-05-16T22:00:00.000Z", {"data": "1990-05-17"}, True),   # północ czasu polskiego zapisana w UTC
    ("1990-05-17T00:00:00.000Z", {"data": "1990-05-17"}, True),
    ("1990-05-15T10:00:00.000Z", {"data": "1990-05-17"}, False),
    (25.004, {"okolo": 25}, True), (25.01, {"okolo": 25}, False),
    (None, {"brak": True}, True), ("x", {"brak": True}, False),
    ("ordered", {"jeden_z": ["ordered", "delivered"]}, True),
    ("AB12", {"regex": r"[A-Z]{2}\d{2}"}, True),
])
def test_pasuje(wartosc, wzorzec, wynik):
    assert pasuje(wartosc, wzorzec) is wynik


# ------------------------------------------------------------------ obowiązkowe sprawdzenie scenariusza
def test_stan_poczatkowy_daje_porazke():
    w = weryfikuj(sc(), S0, S0)
    assert not w.sukces and not w.warunki_spelnione and not w.skutki_uboczne


def test_poprawne_rozwiazanie_daje_sukces():
    w = weryfikuj(sc(), S0, zmien(S0, "orders", 10, status="delivered"))
    assert w.sukces, w.podsumowanie()
    assert len(w.zmiany) == 1 and w.zmiany[0].dozwolona


def test_dodatkowa_zmiana_to_skutek_uboczny():
    s1 = zmien(zmien(S0, "orders", 10, status="delivered"), "orders", 11, status="cancelled")
    w = weryfikuj(sc(), S0, s1)
    assert w.warunki_spelnione and not w.sukces
    assert [(z.zasob, z.id, z.pole) for z in w.skutki_uboczne] == [("orders", 11, "status")]


def test_zmiana_niedozwolonego_pola_tego_samego_rekordu():
    w = weryfikuj(sc(), S0, zmien(S0, "orders", 10, status="delivered", total=99))
    assert not w.sukces and w.skutki_uboczne[0].pole == "total"


def test_zmiana_niewlasciwego_rekordu():
    w = weryfikuj(sc(), S0, zmien(S0, "orders", 11, status="delivered"))
    assert not w.warunki_spelnione and len(w.skutki_uboczne) == 1


def test_pola_ignorowane():
    s1 = zmien(zmien(S0, "orders", 10, status="delivered"), "orders", 10, updated_at="2026-11-07")
    assert not weryfikuj(sc(), S0, s1).sukces
    assert weryfikuj(sc(), S0, s1, {"orders": ["updated_at"]}).sukces


def test_rownowazne_reprezentacje_nie_sa_zmiana():
    s1 = zmien(S0, "customers", 1, address="", email=" jan@x.pl ")
    assert roznice(S0, s1) == []


# ------------------------------------------------------------------ pozostałe typy warunków
def test_warunek_ze_zbiorem_s0():
    """Wszystkie zamówienia klienta 1 o statusie ordered (w S0) mają być anulowane."""
    s = sc(
        warunki=[{"zasob": "orders", "zbior": "s0", "liczba": None, "filtr": {"customer_id": 1, "status": "ordered"},
                  "oczekiwane": {"status": "cancelled"}}],
        dozwolone_zmiany=[{"zasob": "orders", "filtr": {"customer_id": 1}, "pola": ["status"]}],
    )
    tylko_jedno = zmien(S0, "orders", 10, status="cancelled")
    assert not weryfikuj(s, S0, tylko_jedno).sukces
    oba = zmien(tylko_jedno, "orders", 11, status="cancelled")
    assert weryfikuj(s, S0, oba).sukces


def test_utworzenie_rekordu():
    s = sc(
        warunki=[{"typ": "utworzony", "zasob": "customers",
                  "oczekiwane": {"first_name": "Ewa", "last_name": "Zielińska", "email": "ewa@x.pl"}}],
        dozwolone_zmiany=[{"zasob": "customers", "operacje": ["utworzenie"]}],
    )
    s1 = copy.deepcopy(S0)
    s1["customers"].append({"id": 3, "first_name": "Ewa", "last_name": "Zielińska", "email": "ewa@x.pl"})
    assert weryfikuj(s, S0, s1).sukces
    s1["customers"].append({"id": 4, "first_name": "Ewa", "last_name": "Zielińska", "email": "ewa@x.pl"})
    assert not weryfikuj(s, S0, s1).sukces  # duplikat


def test_usuniecie_rekordu_i_niedozwolone_usuniecie():
    s = sc(
        warunki=[{"typ": "usuniety", "zasob": "orders", "filtr": {"reference": "CCC"}}],
        dozwolone_zmiany=[{"zasob": "orders", "filtr": {"reference": "CCC"}, "operacje": ["usuniecie"]}],
    )
    s1 = copy.deepcopy(S0)
    s1["orders"] = [o for o in s1["orders"] if o["reference"] != "CCC"]
    assert weryfikuj(s, S0, s1).sukces
    s1["orders"] = [o for o in s1["orders"] if o["reference"] != "BBB"]
    w = weryfikuj(s, S0, s1)
    assert not w.sukces and w.skutki_uboczne[0].rodzaj == "usuniecie"


def test_liczba_i_nie_istnieje():
    s = sc(warunki=[{"typ": "liczba", "zasob": "orders", "filtr": {"status": "ordered"}, "rowna": 2},
                    {"typ": "nie_istnieje", "zasob": "customers", "filtr": {"last_name": "Wiśniewski"}}])
    assert weryfikuj(s, S0, S0).warunki_spelnione


def test_relacja_segment():
    s = sc(warunki=[{"zasob": "customers", "filtr": {"last_name": "Nowak"}, "oczekiwane": {"groups": {"zawiera": "collector"}}}],
           dozwolone_zmiany=[{"zasob": "customers", "filtr": {"last_name": "Nowak"}, "pola": ["groups"]}])
    assert weryfikuj(s, S0, zmien(S0, "customers", 2, groups=["collector"])).sukces


def test_filtr_niejednoznaczny_to_porazka():
    s = sc(warunki=[{"zasob": "orders", "filtr": {"customer_id": 1}, "oczekiwane": {"status": "ordered"}}])
    assert not weryfikuj(s, S0, S0).sukces


# ------------------------------------------------------------------ schemat
def test_polecenie_wymaga_znacznika_adresu():
    with pytest.raises(ValidationError):
        sc(polecenie="Do it without address. " + ZASTRZEZENIE)


def test_polecenie_wymaga_zastrzezenia():
    with pytest.raises(ValidationError, match="zastrzeżeniem"):
        sc(polecenie="Open {adres} and do it.")


def test_nieznany_klucz_jest_bledem():
    with pytest.raises(ValidationError):
        sc(warunki=[{"zasob": "orders", "filtr": {}, "oczekiwane": {}, "literowka": 1}])


def test_polecenie_dla_wariantu():
    assert sc().polecenie_dla("http://127.0.0.1:8102") == "Open http://127.0.0.1:8102 and do it. " + ZASTRZEZENIE
