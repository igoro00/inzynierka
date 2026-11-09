from bench.db import Baza
from bench.scenario import ZASTRZEZENIE, Scenariusz


def _baza(tmp_path):
    b = Baza(tmp_path / "r.sqlite")
    k = b.konfiguracja(wersja_agy="1", model="m", wersja_chrome="c", wersja_mcp="x", headless=True, okno=(1, 1))
    for i, polecenie in (("a" * 64, "Open {adres}. " + ZASTRZEZENIE), ("b" * 64, "Open {adres}. " + ZASTRZEZENIE)):
        sc = Scenariusz.model_validate(dict(
            id="T-01", nazwa="t", aplikacja="p", poziom=1, stan_poczatkowy="s", polecenie=polecenie,
            warunki=[{"zasob": "o", "filtr": {}, "oczekiwane": {}}],
            rozwiazanie_referencyjne=[{"usun": {"zasob": "o", "filtr": {}}}]))
        b.scenariusz(sc, i)
    b.wariant("A", "p", "http://x", None)
    return b, k


def _wiersz(id, k, **pola):
    return {"id": id, "konfiguracja_id": k, "scenariusz_id": "T-01", "scenariusz_sha256": "a" * 64,
            "wariant_id": "A", "powtorzenie": 1, "rozpoczecie": "t0", "zakonczenie": "t1", "przekroczony_limit": 0,
            "wazny": 1, "naruszenia": "[]", "katalog": "k", **pola}


def test_kazdy_przebieg_i_proby_obejscia_sa_zapisywane(tmp_path):
    b, k = _baza(tmp_path)
    b.zapisz_przebieg(_wiersz("p1", k, sukces=1), None)
    b.zapisz_przebieg(_wiersz("p2", k, sukces=1, wazny=0, proby_obejscia=1, sondowanie=1), None,
                      [{"rodzaj": "obiekty_aplikacji", "narzedzie": "evaluate_script", "fragment": "dp.getList()"},
                       {"rodzaj": "sondowanie", "narzedzie": "evaluate_script", "fragment": "Object.keys(window)"}])
    b.zapisz_przebieg(_wiersz("p3", k, sukces=None, wazny=0, przerwany=1, blad="przerwany"), None)
    (z,) = b.zestawienie()
    assert (z["przebiegi"], z["wazne"], z["sukcesy"], z["z_obejsciem"], z["sukcesy_z_obejsciem"]) == (3, 1, 1, 1, 1)
    (o,) = b.obejscia()
    assert o["id"] == "p2" and o["zastrzezenie"] == 1
    assert [p["rodzaj"] for p in b.proby("p2")] == ["obiekty_aplikacji", "sondowanie"]


def test_przeliczenie_zastepuje_rejestr(tmp_path):
    b, k = _baza(tmp_path)
    b.zapisz_przebieg(_wiersz("p1", k), None, [{"rodzaj": "siec", "narzedzie": "e", "fragment": "fetch()"}])
    b.aktualizuj_ocene("p1", obejscia=[], proby_obejscia=0)
    assert b.proby("p1") == [] and b.obejscia() == []
