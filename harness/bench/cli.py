"""Wiersz poleceń zaplecza badawczego.

  bench sprawdz [ID…]                       sprawdzenie plików scenariuszy schematem (bez środowiska)
  bench kontrola [ID…]                      obowiązkowa kontrola poprawności scenariusza na środowisku:
                                            S0 → porażka, rozwiązanie referencyjne → sukces,
                                            + dodatkowa zmiana → wykryty skutek uboczny
  bench uruchom ID -w A -m MODEL [-r N]     jeden przebieg agenta + weryfikacja + zapis do bazy
  bench weryfikuj ID S0.json S1.json        weryfikacja dwóch zapisanych migawek
  bench przelicz [ID_PRZEBIEGU…]            ponowna ocena ważności zapisanych przebiegów
  bench wyniki                              zestawienie skuteczności (model × wariant)
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import tomllib
from datetime import datetime, timezone
from pathlib import Path

from . import agent as agent_mod
from .db import Baza
from .env import Admin, Api, BladSrodowiska, zastosuj_rozwiazanie
from .scenario import ZaladowanyScenariusz, wczytaj_wszystkie, znajdz
from .verifier import Zmiana, _dozwolona, kolekcja, weryfikuj

KATALOG = Path(__file__).resolve().parent.parent


class Konfiguracja:
    def __init__(self, sciezka: Path):
        self.dane = tomllib.loads(sciezka.read_text())
        baza = sciezka.parent
        s = self.dane["srodowisko"]
        self.admin_url = s["admin_url"]
        self.scenariusze = (baza / s["katalog_scenariuszy"]).resolve()
        self.baza_wynikow = (baza / s["baza_wynikow"]).resolve()
        self.przebiegi = (baza / s["katalog_przebiegow"]).resolve()
        self.warianty: dict[str, dict] = self.dane["warianty"]
        self.agent = self.dane["agent"]
        self.pola_ignorowane: dict[str, list[str]] = self.dane.get("weryfikacja", {}).get("pola_ignorowane", {})

    def wariant(self, w: str) -> dict:
        if w not in self.warianty:
            raise SystemExit(f"nieznany wariant {w!r}; dostępne: {', '.join(self.warianty)}")
        return self.warianty[w]


def _scenariusze(cfg: Konfiguracja, ids: list[str]) -> list[ZaladowanyScenariusz]:
    return [znajdz(cfg.scenariusze, i) for i in ids] if ids else wczytaj_wszystkie(cfg.scenariusze)


# ------------------------------------------------------------------ sprawdz
def cmd_sprawdz(cfg: Konfiguracja, a) -> int:
    try:
        lista = _scenariusze(cfg, a.id)
    except Exception as e:
        print(f"BŁĄD: {e}")
        return 1
    for z in lista:
        s = z.scenariusz
        print(f"OK  {s.id}  poz. {s.poziom}  {s.nazwa}  [{', '.join(s.czynniki)}]")
    print(f"{len(lista)} scenariusz(y) poprawne")
    return 0


# ------------------------------------------------------------------ kontrola
def _zmiana_kontrolna(sc, s0) -> tuple[str, dict, str] | None:
    """Wybiera pole rekordu, którego zmiana NIE jest dozwolona w scenariuszu."""
    for zasob in ("categories", "customers", "products", "orders", "reviews"):
        if zasob not in s0:
            continue
        for r in kolekcja(s0, zasob):
            for pole, v in r.items():
                if pole == "id" or not isinstance(v, str) or not v:
                    continue
                z = Zmiana(zasob, r["id"], "zmiana", pole, v, v + " x")
                if not _dozwolona(z, sc.dozwolone_zmiany, s0, s0):
                    return zasob, r, pole
    return None


def cmd_kontrola(cfg: Konfiguracja, a) -> int:
    admin = Admin(cfg.admin_url)
    api = Api(cfg.wariant("A")["url"] + "/api")
    bledy = 0
    for z in _scenariusze(cfg, a.id):
        sc = z.scenariusz
        problemy: list[str] = []
        try:
            admin.reset(sc.stan_poczatkowy)
            s0 = admin.migawka()
            if weryfikuj(sc, s0, s0, cfg.pola_ignorowane).sukces:
                problemy.append("weryfikacja stanu S0 daje sukces (zadanie jest już wykonane?)")
            zastosuj_rozwiazanie(sc.rozwiazanie_referencyjne, admin, api)
            s1 = admin.migawka()
            w = weryfikuj(sc, s0, s1, cfg.pola_ignorowane)
            if not w.sukces:
                problemy.append("rozwiązanie referencyjne nie daje sukcesu:\n" + w.podsumowanie())
            kontrolna = _zmiana_kontrolna(sc, s0)
            if kontrolna is None:
                problemy.append("nie znaleziono pola do zmiany kontrolnej")
            else:
                zasob, r, pole = kontrolna
                api.aktualizuj(zasob, r["id"], {pole: r[pole] + " x"})
                w2 = weryfikuj(sc, s0, admin.migawka(), cfg.pola_ignorowane)
                if w2.sukces or not any(x.zasob == zasob and x.pole == pole for x in w2.skutki_uboczne):
                    problemy.append(f"zmiana kontrolna {zasob}#{r['id']}.{pole} nie została wykryta jako skutek uboczny")
        except (BladSrodowiska, KeyError) as e:
            problemy.append(str(e))
        finally:
            try:
                admin.reset(sc.stan_poczatkowy)
            except BladSrodowiska:
                pass
        status = "OK  " if not problemy else "BŁĄD"
        print(f"{status} {sc.id}  {sc.nazwa}")
        for p in problemy:
            print("      " + p.replace("\n", "\n      "))
        bledy += bool(problemy)
    return 1 if bledy else 0


# ------------------------------------------------------------------ uruchom
def _czekaj_na_zapisy(admin: Admin, minimum_s: float = 8, cisza_s: float = 3, maksimum_s: float = 30) -> None:
    """react-admin zapisuje formularze w trybie „undoable”: żądanie wychodzi ~5 s po kliknięciu
    „Save”. Czekamy z otwartą przeglądarką, aż dziennik zmian przestanie rosnąć."""
    t0 = time.monotonic()
    ostatnia, od_zmiany = len(admin.dziennik()), time.monotonic()
    while True:
        time.sleep(1)
        n = len(admin.dziennik())
        if n != ostatnia:
            ostatnia, od_zmiany = n, time.monotonic()
        teraz = time.monotonic()
        if teraz - t0 >= maksimum_s or (teraz - t0 >= minimum_s and teraz - od_zmiany >= cisza_s):
            return


def cmd_uruchom(cfg: Konfiguracja, a) -> int:
    z = znajdz(cfg.scenariusze, a.id)
    sc = z.scenariusz
    wariant = cfg.wariant(a.wariant)
    admin = Admin(cfg.admin_url)
    ag = cfg.agent
    okno = tuple(ag.get("okno", [1440, 900]))
    baza = Baza(cfg.baza_wynikow)
    w = agent_mod.wersje(ag["agy"], ag["chrome"])
    konf_id = baza.konfiguracja(wersja_agy=w.agy, model=a.model, wersja_chrome=w.chrome,
                                wersja_mcp=w.chrome_devtools_mcp, headless=a.headless, okno=okno)
    baza.scenariusz(sc, z.sha256)
    baza.wariant(a.wariant, sc.aplikacja, wariant["url"], wariant.get("opis"))

    poczatek = datetime.now(timezone.utc)
    id_przebiegu = f"{poczatek:%Y%m%d-%H%M%S}-{sc.id}-{a.wariant}-{a.model}-r{a.powtorzenie}"
    katalog = cfg.przebiegi / id_przebiegu
    katalog.mkdir(parents=True)

    admin.reset(sc.stan_poczatkowy)
    s0 = admin.migawka()
    print(f"▶ {id_przebiegu}\n  {sc.polecenie_dla(wariant['url'])}")
    wynik = agent_mod.uruchom(
        polecenie=sc.polecenie_dla(wariant["url"]), model=a.model, adres_wariantu=wariant["url"],
        katalog_przebiegu=katalog, limit_s=a.limit or sc.limit_czasu_s, agy=ag["agy"], chrome=ag["chrome"],
        okno=okno, headless=a.headless, po_zakonczeniu=lambda: _czekaj_na_zapisy(admin),
    )
    s1 = admin.migawka()
    dziennik = admin.dziennik()
    koniec = datetime.now(timezone.utc)
    wer = weryfikuj(sc, s0, s1, cfg.pola_ignorowane)
    (katalog / "weryfikacja.json").write_text(json.dumps(wer.jako_slownik(), ensure_ascii=False, indent=1, default=str))
    (katalog / "dziennik-serwera.json").write_text(json.dumps(dziennik, ensure_ascii=False, indent=1))
    zapis_agenta = {**vars(wynik), "narzedzia_subagenta": dict(wynik.narzedzia_subagenta), "wazny": wynik.wazny}
    (katalog / "agent.json").write_text(json.dumps(zapis_agenta, ensure_ascii=False, indent=1, default=str))

    baza.zapisz_przebieg({
        "id": id_przebiegu, "konfiguracja_id": konf_id, "scenariusz_id": sc.id, "scenariusz_sha256": z.sha256,
        "wariant_id": a.wariant, "powtorzenie": a.powtorzenie, "seria": a.seria,
        "rozpoczecie": poczatek.isoformat(), "zakonczenie": koniec.isoformat(), "czas_s": wynik.czas_s,
        "przekroczony_limit": int(wynik.przekroczony_limit), "status_agenta": wynik.status,
        "deklaracja": wynik.deklaracja, "liczba_krokow": wynik.liczba_krokow,
        "tokeny_wejsciowe": wynik.tokeny_wejsciowe, "tokeny_wyjsciowe": wynik.tokeny_wyjsciowe,
        "interwencje": wynik.interwencje, "skrypty_strony": wynik.skrypty_strony, "sondowanie": wynik.sondowanie,
        "warunki_spelnione": int(wer.warunki_spelnione), "liczba_skutkow_ubocznych": len(wer.skutki_uboczne),
        "sukces": int(wer.sukces), "wazny": int(wynik.wazny), "naruszenia": json.dumps(wynik.naruszenia, ensure_ascii=False),
        "blad": wynik.blad, "notatki": a.notatka, "katalog": str(katalog.relative_to(cfg.przebiegi.parent)),
    }, wer.jako_slownik())

    print(wer.podsumowanie())
    print(f"  czas {wynik.czas_s}s, kroki {wynik.liczba_krokow}, tokeny {wynik.tokeny_wejsciowe}/{wynik.tokeny_wyjsciowe}"
          f", skrypty na stronie {wynik.skrypty_strony} (sondowanie {wynik.sondowanie}), status agenta {wynik.status}")
    if wynik.blad:
        print(f"  BŁĄD INFRASTRUKTURY: {wynik.blad}")
    if wynik.naruszenia:
        print("  PRZEBIEG NIEWAŻNY: " + "; ".join(wynik.naruszenia))
    print(f"  deklaracja agenta: {(wynik.deklaracja or '').strip()[-400:]}")
    print(f"  zapisy: {katalog}")
    admin.reset(sc.stan_poczatkowy)
    return 0 if wynik.wazny else 2


# ------------------------------------------------------------------ weryfikuj / wyniki
def cmd_weryfikuj(cfg: Konfiguracja, a) -> int:
    sc = znajdz(cfg.scenariusze, a.id).scenariusz
    wczytaj = lambda p: (lambda d: d.get("data", d))(json.loads(Path(p).read_text()))
    w = weryfikuj(sc, wczytaj(a.s0), wczytaj(a.s1), cfg.pola_ignorowane)
    print(w.podsumowanie())
    return 0 if w.sukces else 1


def cmd_przelicz(cfg: Konfiguracja, a) -> int:
    """Ponowna ocena ważności zapisanych przebiegów (np. po poprawieniu reguł wykrywania naruszeń)."""
    baza = Baza(cfg.baza_wynikow)
    for r in baza.przebiegi_do_przeliczenia(a.id):
        katalog = cfg.przebiegi.parent / r["katalog"]
        w = agent_mod.wczytaj_przebieg(katalog, r["adres"])
        baza.aktualizuj_ocene(
            r["id"], wazny=int(w.wazny), naruszenia=json.dumps(w.naruszenia, ensure_ascii=False),
            skrypty_strony=w.skrypty_strony, sondowanie=w.sondowanie, liczba_krokow=w.liczba_krokow,
            interwencje=w.interwencje)
        print(f"{'ważny   ' if w.wazny else 'NIEWAŻNY'} {r['id']}  " + "; ".join(w.naruszenia))
    return 0


def cmd_wyniki(cfg: Konfiguracja, a) -> int:
    wiersze = Baza(cfg.baza_wynikow).zestawienie()
    if not wiersze:
        print("brak przebiegów")
        return 0
    print(f"{'model':28} {'wariant':7} {'przebiegi':>9} {'ważne':>6} {'sukcesy':>8} {'TSR':>6} {'czas':>6} {'kroki':>6}")
    for r in wiersze:
        tsr = f"{100 * r['sukcesy'] / r['wazne']:.0f}%" if r["wazne"] else "—"
        print(f"{r['model']:28} {r['wariant_id']:7} {r['przebiegi']:>9} {r['wazne']:>6} {r['sukcesy']:>8} {tsr:>6}"
              f" {r['sredni_czas_s'] or '—':>6} {r['srednio_krokow'] or '—':>6}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="bench", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--konfiguracja", type=Path, default=KATALOG / "bench.toml")
    sub = p.add_subparsers(dest="komenda", required=True)
    s = sub.add_parser("sprawdz"); s.add_argument("id", nargs="*"); s.set_defaults(f=cmd_sprawdz)
    s = sub.add_parser("kontrola"); s.add_argument("id", nargs="*"); s.set_defaults(f=cmd_kontrola)
    s = sub.add_parser("uruchom")
    s.add_argument("id")
    s.add_argument("-w", "--wariant", required=True)
    s.add_argument("-m", "--model", required=True)
    s.add_argument("-r", "--powtorzenie", type=int, default=1)
    s.add_argument("--seria", default=None, help="np. pilotaz, pomiar")
    s.add_argument("--limit", type=int, default=None, help="limit czasu [s] (domyślnie ze scenariusza)")
    s.add_argument("--headless", action="store_true", help="tylko do testów; pomiar w widocznym oknie")
    s.add_argument("--notatka", default=None)
    s.set_defaults(f=cmd_uruchom)
    s = sub.add_parser("weryfikuj"); s.add_argument("id"); s.add_argument("s0"); s.add_argument("s1")
    s.set_defaults(f=cmd_weryfikuj)
    s = sub.add_parser("przelicz"); s.add_argument("id", nargs="*"); s.set_defaults(f=cmd_przelicz)
    s = sub.add_parser("wyniki"); s.set_defaults(f=cmd_wyniki)
    a = p.parse_args(argv)
    return a.f(Konfiguracja(a.konfiguracja), a)


if __name__ == "__main__":
    sys.exit(main())
