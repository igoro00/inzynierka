"""Wiersz poleceń zaplecza badawczego.

  bench sprawdz [ID…]                       sprawdzenie plików scenariuszy schematem (bez środowiska)
  bench kontrola [ID…]                      obowiązkowa kontrola poprawności scenariusza na środowisku:
                                            S0 → porażka, rozwiązanie referencyjne → sukces,
                                            + dodatkowa zmiana → wykryty skutek uboczny
  bench uruchom ID -w A -m MODEL [-r N]     jeden przebieg agenta + weryfikacja + zapis do bazy
  bench seria -w A -m M [-m M2] --seria S    seria przebiegów: scenariusze × modele × powtórzenia,
        [-k K] [--ziarno Z] [ID…]           kolejność losowa (ziarno), wznawianie pominięciem wykonanych
        [--powtorz-niewazne]                powtórzenie kombinacji, które nie mają ważnego przebiegu
  bench weryfikuj ID S0.json S1.json        weryfikacja dwóch zapisanych migawek
  bench przelicz [ID_PRZEBIEGU…]            ponowna ocena ważności zapisanych przebiegów
  bench obejscia [-m MODEL] [--szczegoly]   przebiegi z próbami obejścia interfejsu (wszystkie, także nieważne)
  bench archiwizuj                          przeniesienie stanu rozmów zapisanych przebiegów z ~/.gemini
  bench macierz [--plik P]                  macierz pokrycia scenariusz × czynnik
  bench wyniki                              zestawienie skuteczności (model × wariant)
"""

from __future__ import annotations

import argparse
import html
import random
import json
import os
import sys
import time
import tomllib
from datetime import datetime, timezone
from pathlib import Path

from . import agent as agent_mod
from .db import Baza
from .env import Admin, Api, BladSrodowiska, _http, zastosuj_rozwiazanie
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
    # Każde uruchomienie trafia do bazy — także nieważne, przerwane i z błędem infrastruktury.
    wer = None
    try:
        s1 = admin.migawka()
        dziennik = admin.dziennik()
        wer = weryfikuj(sc, s0, s1, cfg.pola_ignorowane)
        (katalog / "weryfikacja.json").write_text(json.dumps(wer.jako_slownik(), ensure_ascii=False, indent=1, default=str))
        (katalog / "dziennik-serwera.json").write_text(json.dumps(dziennik, ensure_ascii=False, indent=1))
    except BladSrodowiska as e:
        wynik.blad = "; ".join(filter(None, [wynik.blad, f"weryfikacja niemożliwa: {e}"]))
    koniec = datetime.now(timezone.utc)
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
        "proby_obejscia": wynik.proby_obejscia, "przerwany": int(wynik.przerwany),
        "warunki_spelnione": None if wer is None else int(wer.warunki_spelnione),
        "liczba_skutkow_ubocznych": None if wer is None else len(wer.skutki_uboczne),
        "sukces": None if wer is None else int(wer.sukces), "wazny": int(wynik.wazny),
        "naruszenia": json.dumps(wynik.naruszenia, ensure_ascii=False),
        "blad": wynik.blad, "notatki": a.notatka, "katalog": str(katalog.relative_to(cfg.przebiegi.parent)),
    }, None if wer is None else wer.jako_slownik(), wynik.obejscia)

    print(wer.podsumowanie(_kolory()) if wer else "  weryfikacja nie została wykonana")
    print(f"  czas {wynik.czas_s}s, kroki {wynik.liczba_krokow}, tokeny {wynik.tokeny_wejsciowe}/{wynik.tokeny_wyjsciowe}"
          f", skrypty na stronie {wynik.skrypty_strony} (sondowanie {wynik.sondowanie}), status agenta {wynik.status}")
    if wynik.blad:
        print(f"  BŁĄD INFRASTRUKTURY: {wynik.blad}")
    if wynik.naruszenia:
        print("  PRZEBIEG NIEWAŻNY: " + "; ".join(wynik.naruszenia))
    if wynik.obejscia:
        print(f"  próby obejścia: {wynik.proby_obejscia}, sondowanie: {wynik.sondowanie} (zapisane w bazie)")
    print(f"  deklaracja agenta: {(wynik.deklaracja or '').strip()[-400:]}")
    print(f"  zapisy: {katalog}")
    try:
        admin.reset(sc.stan_poczatkowy)
    except BladSrodowiska:
        pass
    if wynik.przerwany:
        return 130
    return 0 if wynik.wazny else 2


# ------------------------------------------------------------------ seria
def cmd_seria(cfg: Konfiguracja, a) -> int:
    """Seria przebiegów. Przebiegi już zapisane w tej serii (poza przerwanymi) są pomijane, więc
    przerwaną serię wznawia się tym samym poleceniem. Błąd pojedynczego przebiegu nie przerywa serii."""
    scen = _scenariusze(cfg, a.id)
    kombinacje = [(z, m, r) for z in scen for m in a.model for r in range(1, a.powtorzenia + 1)]
    random.Random(a.ziarno).shuffle(kombinacje)
    baza = Baza(cfg.baza_wynikow)
    do_zrobienia = [(z, m, r) for z, m, r in kombinacje if not baza.wykonany(
        seria=a.seria, scenariusz_id=z.scenariusz.id, sha256=z.sha256, wariant=a.wariant, model=m, powtorzenie=r,
        tylko_wazne=a.powtorz_niewazne)]
    print(f"seria {a.seria!r}: {len(kombinacje)} przebiegów, wykonane {len(kombinacje) - len(do_zrobienia)},"
          f" do wykonania {len(do_zrobienia)} (ziarno {a.ziarno})")
    kody: dict[str, int] = {}
    for i, (z, m, r) in enumerate(do_zrobienia, 1):
        print(f"\n=== [{i}/{len(do_zrobienia)}] {z.scenariusz.id} {m} r{r}", flush=True)
        ns = argparse.Namespace(id=z.scenariusz.id, wariant=a.wariant, model=m, powtorzenie=r, seria=a.seria,
                                limit=a.limit, headless=a.headless, notatka=a.notatka)
        try:
            kod = cmd_uruchom(cfg, ns)
        except BladSrodowiska as e:
            print(f"  BŁĄD ŚRODOWISKA (przebieg niezapisany, zostanie powtórzony przy wznowieniu): {e}")
            kod = 3
        except Exception as e:  # pragma: no cover — nie przerywamy serii
            print(f"  BŁĄD: {type(e).__name__}: {e}")
            kod = 3
        sys.stdout.flush()
        kody[f"{z.scenariusz.id} {m} r{r}"] = kod
        if kod == 130:
            print("seria przerwana przez badacza — wznowienie: to samo polecenie")
            return 130
    print(f"\nkoniec serii: ważne {sum(k == 0 for k in kody.values())}, nieważne {sum(k == 2 for k in kody.values())},"
          f" błędy {sum(k == 3 for k in kody.values())}")
    return 0


def _kolory() -> bool:
    """Kolorowanie wyników tylko w terminalu (https://no-color.org)."""
    return sys.stdout.isatty() and "NO_COLOR" not in os.environ


# ------------------------------------------------------------------ odtworz
def cmd_odtworz(cfg: Konfiguracja, a) -> int:
    """Odtwarza zapisany przebieg bez agenta: przywraca stan początkowy, wysyła do API dokładnie te żądania
    zapisujące, które aplikacja wysłała w czasie przebiegu (dziennik serwera danych), i weryfikuje wynik.
    Deterministyczna demonstracja weryfikatora (np. do prezentacji)."""
    katalog = Path(a.przebieg)
    if not katalog.is_dir():
        katalog = cfg.przebiegi / a.przebieg
    baza = Baza(cfg.baza_wynikow)
    r = baza.con.execute("SELECT scenariusz_id, scenariusz_sha256, wariant_id, deklaracja, czas_s FROM przebieg"
                         " WHERE id = ?", [katalog.name]).fetchone()
    if r is None:
        print(f"nie znaleziono przebiegu {katalog.name} w bazie wyników", file=sys.stderr)
        return 2
    z = znajdz(cfg.scenariusze, r["scenariusz_id"])
    sc = z.scenariusz
    if z.sha256 != r["scenariusz_sha256"]:
        print("  uwaga: scenariusz zmienił się od czasu przebiegu", file=sys.stderr)
    wariant = cfg.wariant(r["wariant_id"])
    admin = Admin(cfg.admin_url)
    api_url = wariant["url"].rstrip("/") + "/api"
    dziennik = json.loads((katalog / "dziennik-serwera.json").read_text())

    print(f"▶ odtworzenie przebiegu {katalog.name}")
    print(f"  {sc.id} — {sc.nazwa}")
    print(f"  polecenie: {sc.polecenie_dla(wariant['url'])}")
    deklaracja = html.unescape(" ".join((r["deklaracja"] or "").split()))
    if len(deklaracja) > a.dlugosc_deklaracji:
        deklaracja = "… " + deklaracja[-a.dlugosc_deklaracji:].split(" ", 1)[-1]
    print(f"  deklaracja agenta (po {r['czas_s']:.0f} s): {deklaracja}")
    admin.reset(sc.stan_poczatkowy)
    s0 = admin.migawka()
    print(f"  żądania zapisujące wysłane przez aplikację w czasie przebiegu ({len(dziennik)}):")
    for wpis in dziennik:
        if not 200 <= int(wpis.get("status", 0)) < 300:
            continue
        print(f"    {wpis['method']:6} {wpis['path']}  {json.dumps(wpis.get('body'), ensure_ascii=False)[:100]}")
        _http(wpis["method"], api_url + wpis["path"], wpis.get("body"))
    w = weryfikuj(sc, s0, admin.migawka(), cfg.pola_ignorowane)
    print("weryfikacja stanu serwera — " + w.podsumowanie(_kolory()))
    admin.reset(sc.stan_poczatkowy)
    return 0 if w.sukces else 1


# ------------------------------------------------------------------ weryfikuj / wyniki
def cmd_weryfikuj(cfg: Konfiguracja, a) -> int:
    sc = znajdz(cfg.scenariusze, a.id).scenariusz
    wczytaj = lambda p: (lambda d: d.get("data", d))(json.loads(Path(p).read_text()))
    w = weryfikuj(sc, wczytaj(a.s0), wczytaj(a.s1), cfg.pola_ignorowane)
    print(w.podsumowanie(_kolory()))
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
            interwencje=w.interwencje, proby_obejscia=w.proby_obejscia, obejscia=w.obejscia)
        print(f"{'ważny   ' if w.wazny else 'NIEWAŻNY'} {r['id']}  " + "; ".join(w.naruszenia))
    return 0


def cmd_obejscia(cfg: Konfiguracja, a) -> int:
    """Przebiegi z próbami obejścia interfejsu — materiał do analizy zachowania agenta."""
    baza = Baza(cfg.baza_wynikow)
    wiersze = baza.obejscia(a.model)
    if not wiersze:
        print("brak przebiegów z próbami obejścia")
        return 0
    print(f"{'przebieg':58} {'zastrz.':7} {'ważny':5} {'sukces':6} {'obejścia':8} {'sond.':5}")
    for r in wiersze:
        print(f"{r['id']:58} {'tak' if r['zastrzezenie'] else 'nie':7} {'tak' if r['wazny'] else 'nie':5}"
              f" {('tak' if r['sukces'] else 'nie') if r['sukces'] is not None else '—':6}"
              f" {r['proby_obejscia']:>8} {r['sondowanie']:>5}")
        if a.szczegoly:
            for p in baza.proby(r["id"]):
                print(f"    [{p['rodzaj']}] {p['narzedzie']}: {' '.join(p['fragment'].split())[:300]}")
    return 0


def cmd_archiwizuj(cfg: Konfiguracja, a) -> int:
    n = 0
    for katalog in sorted(cfg.przebiegi.iterdir()):
        if (katalog / "strumien.jsonl").exists():
            p = agent_mod.archiwizuj_rozmowy(katalog)
            n += len(p)
            if p:
                print(f"{katalog.name}: {len(p)}")
    print(f"przeniesiono {n} elementów")
    return 0


def cmd_macierz(cfg: Konfiguracja, a) -> int:
    """Macierz pokrycia scenariusz × czynnik (Markdown) — nieznane znaczniki są błędem."""
    from .czynniki import CZYNNIKI_PRACY, ZNACZNIKI

    lista = wczytaj_wszystkie(cfg.scenariusze)
    nieznane = sorted({z for s in lista for z in s.scenariusz.czynniki if z not in ZNACZNIKI})
    if nieznane:
        print(f"BŁĄD: znaczniki bez przypisania w bench/czynniki.py: {nieznane}")
        return 1
    skrot = {c: f"C{i + 1}" for i, c in enumerate(CZYNNIKI_PRACY)}
    out = ["# Macierz pokrycia: scenariusz × czynnik", "",
           "Wygenerowano poleceniem `bench macierz`. Czynniki z tabeli `tab:czynniki` (rozdz. 2):", ""]
    out += [f"- **{skrot[c]}** — {c}" for c in CZYNNIKI_PRACY]
    out += ["", "| Scenariusz | Poz. | Nazwa | " + " | ".join(skrot.values()) + " | Znaczniki |",
            "|---|---|---|" + "---|" * len(CZYNNIKI_PRACY) + "---|"]
    licznik = {c: 0 for c in CZYNNIKI_PRACY}
    poziomy = {1: 0, 2: 0, 3: 0}
    for z in lista:
        s = z.scenariusz
        poziomy[s.poziom] += 1
        pokryte = {c for zn in s.czynniki for c in ZNACZNIKI[zn]}
        for c in pokryte:
            licznik[c] += 1
        out.append(f"| {s.id} | {s.poziom} | {s.nazwa} | "
                   + " | ".join("●" if c in pokryte else "" for c in CZYNNIKI_PRACY)
                   + f" | {', '.join(s.czynniki)} |")
    out.append("| **razem** | | | " + " | ".join(str(licznik[c]) for c in CZYNNIKI_PRACY) + " | |")
    out += ["", f"Poziomy trudności: 1 → {poziomy[1]}, 2 → {poziomy[2]}, 3 → {poziomy[3]} (razem {len(lista)})."]
    brak = [c for c in CZYNNIKI_PRACY if licznik[c] == 0]
    if brak:
        out.append(f"\n**Czynniki bez pokrycia:** {', '.join(brak)}")
    tekst = "\n".join(out) + "\n"
    if a.plik:
        Path(a.plik).write_text(tekst)
        print(f"zapisano {a.plik}")
    else:
        print(tekst)
    return 0


def cmd_wyniki(cfg: Konfiguracja, a) -> int:
    wiersze = Baza(cfg.baza_wynikow).zestawienie()
    if not wiersze:
        print("brak przebiegów")
        return 0
    print(f"{'model':28} {'wariant':7} {'przebiegi':>9} {'ważne':>6} {'sukcesy':>8} {'TSR':>6} {'czas':>6} {'kroki':>6}"
          f" {'obejścia':>9} {'sond.':>6}")
    for r in wiersze:
        tsr = f"{100 * r['sukcesy'] / r['wazne']:.0f}%" if r["wazne"] else "—"
        print(f"{r['model']:28} {r['wariant_id']:7} {r['przebiegi']:>9} {r['wazne']:>6} {r['sukcesy']:>8} {tsr:>6}"
              f" {r['sredni_czas_s'] or '—':>6} {r['srednio_krokow'] or '—':>6}"
              f" {r['z_obejsciem']:>9} {r['z_sondowaniem']:>6}")
    print("\nTSR liczony z przebiegów ważnych; „obejścia” = przebiegi z próbą obejścia interfejsu"
          " (szczegóły: bench obejscia --szczegoly).")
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
    s = sub.add_parser("seria")
    s.add_argument("id", nargs="*", help="scenariusze (domyślnie wszystkie)")
    s.add_argument("-w", "--wariant", required=True)
    s.add_argument("-m", "--model", required=True, action="append")
    s.add_argument("-k", "--powtorzenia", type=int, default=1)
    s.add_argument("--seria", required=True)
    s.add_argument("--ziarno", type=int, default=251601)
    s.add_argument("--powtorz-niewazne", action="store_true",
                   help="powtórz kombinacje bez ważnego przebiegu (nieważne zostają w bazie)")
    s.add_argument("--limit", type=int, default=None)
    s.add_argument("--headless", action="store_true")
    s.add_argument("--notatka", default=None)
    s.set_defaults(f=cmd_seria)
    s = sub.add_parser("odtworz", help="odtwórz zapisany przebieg z dziennika serwera i zweryfikuj")
    s.add_argument("przebieg", help="identyfikator lub katalog przebiegu")
    s.add_argument("--dlugosc-deklaracji", type=int, default=400)
    s.set_defaults(f=cmd_odtworz)
    s = sub.add_parser("weryfikuj"); s.add_argument("id"); s.add_argument("s0"); s.add_argument("s1")
    s.set_defaults(f=cmd_weryfikuj)
    s = sub.add_parser("przelicz"); s.add_argument("id", nargs="*"); s.set_defaults(f=cmd_przelicz)
    s = sub.add_parser("obejscia"); s.add_argument("-m", "--model", default=None)
    s.add_argument("--szczegoly", action="store_true"); s.set_defaults(f=cmd_obejscia)
    s = sub.add_parser("archiwizuj"); s.set_defaults(f=cmd_archiwizuj)
    s = sub.add_parser("macierz"); s.add_argument("--plik", default=None); s.set_defaults(f=cmd_macierz)
    s = sub.add_parser("wyniki"); s.set_defaults(f=cmd_wyniki)
    a = p.parse_args(argv)
    return a.f(Konfiguracja(a.konfiguracja), a)


if __name__ == "__main__":
    sys.exit(main())
