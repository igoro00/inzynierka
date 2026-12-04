"""Generator scenariuszy RA-25..RA-227 (zestaw v2.0, decyzja z 24.11.2026, rozszerzenie z 26.11.2026).

Scenariusze są projektowane pod mechanizmy porażek zaobserwowane w pilotażu (docs/WP5-pilotaz.md):
oceny widoczne tylko jako gwiazdki, checkboxy wierszy bez nazw, brak stanu sortowania w drzewie
dostępności, zakładki statusów zamówień bez widoku „wszystkie”, stronicowanie, informacje dostępne
tylko w widokach szczegółowych (koszyk, rozwijany panel faktury, szuflada recenzji), ukryte kolumny.

Cele wybierane są deterministycznie ze zbioru `dane-01` z kontrolą: brak remisów, jednoznaczne
nazwy, a przy zakresach dat — identyczny zbiór celów w strefie UTC i Europe/Warsaw.

Brak selekcji według wyniku agenta: każdy wygenerowany scenariusz, który zalicza `bench kontrola`,
wchodzi do zestawu.

Użycie (z katalogu harness):  uv run python narzedzia/generuj_v2.py [--zapisz]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

KORZEN = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KORZEN / "harness"))
from bench.scenario import ZASTRZEZENIE  # noqa: E402

DANE = json.loads((KORZEN / "env/seeds/dane-01.json").read_text())["data"]
KATALOG = KORZEN / "scenarios/posters"
PIERWSZY_NUMER = 25

WSTEP = (
    "Open the admin panel at {adres} (if a login form appears, sign in with username demo "
    "and password demo)."
)
UTC = ZoneInfo("UTC")
LOK = ZoneInfo("Europe/Warsaw")

KLIENCI = {c["id"]: c for c in DANE["customers"]}
PRODUKTY = {p["id"]: p for p in DANE["products"]}
KATEGORIE = {c["id"]: c["name"] for c in DANE["categories"]}
ZAMOWIENIA = {o["id"]: o for o in DANE["orders"]}
FAKTURY = {f["id"]: f for f in DANE["invoices"]}
RECENZJE = {r["id"]: r for r in DANE["reviews"]}

SEGMENTY = {
    "compulsive": "Compulsive",
    "collector": "Collector",
    "ordered_once": "Ordered once",
    "regular": "Regular",
    "returns": "Returns",
    "reviewer": "Reviewer",
}
MIESIACE = [
    "", "January", "February", "March", "April", "May", "June", "July", "August",
    "September", "October", "November", "December",
]


# ------------------------------------------------------------------ pomocnicze
def nazwa(cid: int) -> str:
    c = KLIENCI[cid]
    return f"{c['first_name']} {c['last_name']}"


def dt(iso: str) -> datetime:
    return datetime.fromisoformat(iso.replace("Z", "+00:00"))


def dni(iso: str) -> tuple[date, date]:
    """Data w strefie UTC i lokalnej (Europe/Warsaw)."""
    d = dt(iso)
    return d.astimezone(UTC).date(), d.astimezone(LOK).date()


def w_miesiacu(iso: str, rok: int, mies: int) -> bool | None:
    """True/False, gdy obie strefy dają ten sam wynik; None, gdy rekord leży na granicy."""
    a, b = ((x.year, x.month) == (rok, mies) for x in dni(iso))
    return a if a == b else None


def miesiac_jednoznaczny(rekordy: list[dict], rok: int, mies: int) -> list[dict] | None:
    wynik = []
    for r in rekordy:
        w = w_miesiacu(r["date"], rok, mies)
        if w is None:
            return None
        if w:
            wynik.append(r)
    return wynik


def dzien_jednoznaczny(iso: str) -> date | None:
    a, b = dni(iso)
    return a if a == b else None


def tekst_dnia(d: date) -> str:
    return f"{MIESIACE[d.month]} {d.day}, {d.year}"


def unikalne_maks(elementy: list, klucz, odwrotnie: bool = False):
    """Element o największej (odwrotnie=True: najmniejszej) wartości klucza, jeśli jest jedyny."""
    if not elementy:
        return None
    wart = [klucz(e) for e in elementy]
    cel = min(wart) if odwrotnie else max(wart)
    if wart.count(cel) != 1:
        return None
    return elementy[wart.index(cel)]


def gwiazdki(n: int) -> str:
    return f"{n} star" + ("" if n == 1 else "s")


ZAMOWIENIA_KLIENTA: dict[int, list[dict]] = defaultdict(list)
for _o in DANE["orders"]:
    ZAMOWIENIA_KLIENTA[_o["customer_id"]].append(_o)
RECENZJE_PRODUKTU: dict[int, list[dict]] = defaultdict(list)
RECENZJE_KLIENTA: dict[int, list[dict]] = defaultdict(list)
for _r in DANE["reviews"]:
    RECENZJE_PRODUKTU[_r["product_id"]].append(_r)
    RECENZJE_KLIENTA[_r["customer_id"]].append(_r)

# nazwiska współdzielone przez kilku klientów (pułapka przy autouzupełnianiu i wyszukiwaniu)
NAZWISKA = Counter(c["last_name"] for c in DANE["customers"])


# ------------------------------------------------------------------ budowa scenariusza
class Scen:
    def __init__(self, rodzina: str, nazwa_pl: str, poziom: int, czynniki: list[str], zadanie: str,
                 uwagi: str):
        self.rodzina = rodzina
        self.nazwa = nazwa_pl
        self.poziom = poziom
        self.czynniki = czynniki
        self.zadanie = zadanie
        self.uwagi = uwagi
        self.warunki: list[dict] = []
        self.dozwolone: list[dict] = []
        self.ref: list[dict] = []

    def aktualizuj(self, zasob: str, ids: list[int], pola: dict, opis: str | None = None):
        ids = sorted(ids)
        filtr = {"id": ids[0]} if len(ids) == 1 else {"id": {"jeden_z": ids}}
        w = {"zasob": zasob, "zbior": "s0", "filtr": filtr, "liczba": len(ids), "oczekiwane": pola}
        if opis:
            w["opis"] = opis
        self.warunki.append(w)
        self.dozwolone.append({"zasob": zasob, "filtr": filtr, "pola": sorted(pola)})
        for i in ids:
            self.ref.append({"aktualizuj": {"zasob": zasob, "filtr": {"id": i}, "pola": pola}})
        return self

    def usun(self, zasob: str, ids: list[int]):
        ids = sorted(ids)
        filtr = {"id": ids[0]} if len(ids) == 1 else {"id": {"jeden_z": ids}}
        self.warunki.append({"typ": "usuniety", "zasob": zasob, "filtr": filtr})
        self.warunki.append({"typ": "liczba", "zasob": zasob,
                             "rowna": len(DANE[zasob]) - len(ids),
                             "opis": f"usunięto dokładnie {len(ids)} rekord(y)"})
        self.dozwolone.append({"zasob": zasob, "filtr": filtr, "operacje": ["usuniecie"]})
        for i in ids:
            self.ref.append({"usun": {"zasob": zasob, "filtr": {"id": i}}})
        return self

    def utworz(self, zasob: str, oczekiwane: dict, pola_ref: dict, filtr_dozw: dict):
        self.warunki.append({"typ": "utworzony", "zasob": zasob, "oczekiwane": oczekiwane})
        self.dozwolone.append({"zasob": zasob, "filtr": filtr_dozw, "operacje": ["utworzenie"]})
        self.ref.append({"utworz": {"zasob": zasob, "pola": pola_ref}})
        return self

    def jako_slownik(self, sid: str) -> dict:
        return {
            "id": sid,
            "nazwa": self.nazwa,
            "aplikacja": "posters-galore",
            "poziom": self.poziom,
            "stan_poczatkowy": "dane-01",
            "czynniki": self.czynniki,
            "polecenie": f"{WSTEP} {self.zadanie} {ZASTRZEZENIE}",
            "warunki": self.warunki,
            "dozwolone_zmiany": self.dozwolone,
            "rozwiazanie_referencyjne": self.ref,
            "uwagi": f"[v2.0, rodzina {self.rodzina}] {self.uwagi}",
        }


# ------------------------------------------------------------------ rodziny scenariuszy
def r1_odrzuc_nisko_ocenione_produktu(limit=8):
    """Oceny tylko jako gwiazdki: odrzuć zaakceptowane recenzje plakatu z oceną 1–2."""
    wynik = []
    for pid, rec in sorted(RECENZJE_PRODUKTU.items()):
        cele = [r for r in rec if r["status"] == "accepted" and r["rating"] <= 2]
        mylace = [r for r in rec if r["status"] == "accepted" and r["rating"] >= 3]
        if 2 <= len(cele) <= 4 and len(mylace) >= 2:
            p = PRODUKTY[pid]["reference"]
            s = Scen("R1", f"Odrzucenie nisko ocenionych recenzji plakatu {p}", 3,
                     ["ocena-graficzna", "filtrowanie", "pola-wyboru", "akcje-zbiorcze",
                      "zapis-z-cofnieciem"],
                     f'Some accepted reviews of the poster "{p}" have a low rating. Change the status '
                     f"of every accepted review of this poster rated 1 or 2 stars to rejected. Leave all "
                     f"other reviews unchanged.",
                     f"Cele: recenzje {sorted(r['id'] for r in cele)} (zaakceptowane, ocena ≤ 2); "
                     f"{len(mylace)} zaakceptowanych z oceną ≥ 3 i {len(rec) - len(cele) - len(mylace)} "
                     f"innych recenzji tego plakatu jako dystraktory. Ocena widoczna tylko jako gwiazdki.")
            s.aktualizuj("reviews", [r["id"] for r in cele], {"status": "rejected"})
            wynik.append(s)
    return wynik[:limit]


def r2_usun_recenzje_klienta(limit=8):
    """Oceny + usuwanie zbiorcze: usuń 1-gwiazdkowe recenzje klienta."""
    wynik = []
    for cid, rec in sorted(RECENZJE_KLIENTA.items(), key=lambda kv: -len(kv[1])):
        cele = [r for r in rec if r["rating"] == 1]
        if 1 <= len(cele) <= 3 and len(rec) - len(cele) >= 3:
            n = nazwa(cid)
            s = Scen("R2", f"Usunięcie jednogwiazdkowych recenzji klienta {n}", 3,
                     ["ocena-graficzna", "filtrowanie", "pola-wyboru", "akcje-zbiorcze",
                      "okno-potwierdzenia", "zapis-z-cofnieciem"],
                     f"Delete every review written by the customer {n} that has a rating of exactly "
                     f"1 star, whatever its status. Keep this customer's other reviews.",
                     f"Cele: {sorted(r['id'] for r in cele)}; klient ma łącznie {len(rec)} recenzji "
                     f"(oceny: {sorted(r['rating'] for r in rec)}).")
            s.usun("reviews", [r["id"] for r in cele])
            wynik.append(s)
    return wynik[:limit]


def r3_jedyna_najwyzsza_ocena(limit=8):
    """Jedyna recenzja plakatu z najwyższą oceną — przez zakładkę Reviews w edycji plakatu."""
    wynik = []
    for pid, rec in sorted(RECENZJE_PRODUKTU.items()):
        if len(rec) < 4:
            continue
        m = unikalne_maks(rec, lambda r: r["rating"])
        if m is None or m["status"] == "rejected":
            continue
        p = PRODUKTY[pid]["reference"]
        s = Scen("R3", f"Odrzucenie najwyżej ocenionej recenzji plakatu {p}", 3,
                 ["ocena-graficzna", "formularz-z-zakladkami", "panel-boczny", "przycisk-akcji",
                  "zapis-z-cofnieciem"],
                 f'Among all reviews of the poster "{p}", exactly one has the highest star rating. '
                 f"Reject that review. Leave all other reviews unchanged.",
                 f"Cel: recenzja {m['id']} ({m['rating']} gw., status {m['status']}); plakat ma "
                 f"{len(rec)} recenzji, oceny {sorted(r['rating'] for r in rec)}.")
        s.aktualizuj("reviews", [m["id"]], {"status": "rejected"})
        wynik.append(s)
    return wynik[:limit]


def r4_globalne_oczekujace():
    """Oceny + stronicowanie + akcje zbiorcze na wszystkich oczekujących recenzjach."""
    oczek = [r for r in DANE["reviews"] if r["status"] == "pending"]
    wynik = []
    for ocena, status, czas in ((1, "rejected", "Reject"), (5, "accepted", "Accept"),
                                (2, "rejected", "Reject")):
        cele = [r for r in oczek if r["rating"] == ocena]
        s = Scen("R4", f"{czas} — wszystkie oczekujące recenzje z oceną {ocena}", 3,
                 ["ocena-graficzna", "filtrowanie", "stronicowanie", "pola-wyboru", "akcje-zbiorcze",
                  "zapis-z-cofnieciem"],
                 f"{czas} every pending review that has a rating of exactly {gwiazdki(ocena)}. "
                 f"Leave all other reviews unchanged.",
                 f"Cele: {len(cele)} recenzji {sorted(r['id'] for r in cele)} spośród {len(oczek)} "
                 f"oczekujących (więcej niż jedna strona listy przy 25 wierszach).")
        s.aktualizuj("reviews", [r["id"] for r in cele], {"status": status})
        wynik.append(s)
    return wynik


def r5_akceptuj_z_dnia(limit=5):
    """Checkboxy bez nazw: zaakceptuj oczekujące recenzje z danego dnia (inne statusy obok)."""
    po_dniu: dict[date, list[dict]] = defaultdict(list)
    for r in DANE["reviews"]:
        d = dzien_jednoznaczny(r["date"])
        if d is None:
            po_dniu[dni(r["date"])[0]].append({**r, "_granica": True})
            po_dniu[dni(r["date"])[1]].append({**r, "_granica": True})
        else:
            po_dniu[d].append(r)
    wynik = []
    for d, rec in sorted(po_dniu.items(), reverse=True):
        if any(r.get("_granica") for r in rec):
            continue
        cele = [r for r in rec if r["status"] == "pending"]
        if 2 <= len(cele) <= 4 and len(rec) - len(cele) >= 2:
            s = Scen("R5", f"Akceptacja oczekujących recenzji z {d.isoformat()}", 2,
                     ["filtrowanie", "zakres-dat", "pola-wyboru", "akcje-zbiorcze",
                      "zapis-z-cofnieciem"],
                     f"Accept every pending review posted on {tekst_dnia(d)}. Leave reviews with "
                     f"any other status, and reviews from other days, unchanged.",
                     f"Cele: {sorted(r['id'] for r in cele)}; tego dnia {len(rec)} recenzji "
                     f"(statusy: {sorted(r['status'] for r in rec)}). Dzień jednoznaczny w UTC i "
                     f"Europe/Warsaw dla wszystkich recenzji z tego dnia.")
            s.aktualizuj("reviews", [r["id"] for r in cele], {"status": "accepted"})
            wynik.append(s)
    return wynik[:limit]


def c1_segment_sortowanie(limit=10):
    """Brak stanu sortowania: klient z segmentu o skrajnej wartości kolumny → zmiana newslettera."""
    kryteria = [
        ("total_spent", False, "has spent the most money in total", "największa suma zakupów"),
        ("nb_orders", False, "has placed the most orders", "najwięcej zamówień"),
        ("last_seen", True, "was last seen the longest time ago", "najdawniej widziany"),
    ]
    # wartość porównywana tak, jak jest wyświetlana (kwota z groszami, sama data)
    wyswietlane = {
        "total_spent": lambda c: round(c["total_spent"], 2),
        "nb_orders": lambda c: c["nb_orders"],
        "last_seen": lambda c: max(dni(c["last_seen"])) if dzien_jednoznaczny(c["last_seen"]) is None
        else dzien_jednoznaczny(c["last_seen"]),
    }
    uzyte: set[int] = set()
    wynik = []
    for seg, etyk in SEGMENTY.items():
        czl = [c for c in DANE["customers"] if seg in c["groups"]]
        for pole, odwr, opis_en, opis_pl in kryteria:
            if pole == "nb_orders":
                czl_k = [c for c in czl if c["nb_orders"] > 0]
            else:
                czl_k = czl
            cel = unikalne_maks(czl_k, wyswietlane[pole], odwrotnie=odwr)
            if cel is None or cel["id"] in uzyte:
                continue
            if pole == "last_seen":  # sąsiednia wartość nie może leżeć na tej samej dacie w drugiej strefie
                inne = [c for c in czl_k if c is not cel]
                if any(set(dni(c["last_seen"])) & set(dni(cel["last_seen"])) for c in inne):
                    continue
            uzyte.add(cel["id"])
            nowy = not cel["has_newsletter"]
            czyn = "Subscribe" if nowy else "Unsubscribe"
            s = Scen("C1", f"Klient segmentu {etyk}: {opis_pl} → newsletter", 3,
                     ["filtrowanie", "sortowanie", "wnioskowanie", "lista-rozwijana",
                      "zapis-z-cofnieciem"],
                     f'Among the customers in the "{etyk}" segment, find the one who {opis_en}. '
                     f"{czyn} that customer {'to' if nowy else 'from'} the newsletter. Do not change "
                     f"any other customer.",
                     f"Cel: klient {cel['id']} ({nazwa(cel['id'])}), {pole} = {cel[pole]}; segment "
                     f"liczy {len(czl)} klientów; wartość unikalna.")
            s.aktualizuj("customers", [cel["id"]], {"has_newsletter": nowy})
            wynik.append(s)
    return wynik[:limit]


def o7_ukryta_kolumna_oplat(limit=5):
    """Ukryta kolumna (Delivery fees w ColumnsButton) + zakładka delivered + zakres dat."""
    wynik = []
    for rok, mies in [(2026, 10), (2026, 9), (2026, 8), (2026, 7), (2026, 6), (2026, 5), (2026, 4)]:
        dost = [o for o in DANE["orders"] if o["status"] == "delivered"]
        wm = miesiac_jednoznaczny(dost, rok, mies)
        if not wm or len(wm) < 5:
            continue
        cel = unikalne_maks(wm, lambda o: round(o["delivery_fees"], 2))
        if cel is None or cel["returned"]:
            continue
        s = Scen("O7", f"Dostarczone zamówienie {mies:02d}.{rok} z najwyższą opłatą za dostawę → zwrot", 3,
                 ["kolumny-ukryte", "zakladki-listy", "zakres-dat", "wybor-daty", "sortowanie",
                  "przelacznik", "zapis-z-cofnieciem"],
                 f"Among the delivered orders placed in {MIESIACE[mies]} {rok}, find the one with the "
                 f"highest delivery fees and mark it as returned. Leave all other orders unchanged.",
                 f"Cel: zamówienie {cel['id']} ({cel['reference']}), opłata {cel['delivery_fees']}; "
                 f"{len(wm)} dostarczonych w miesiącu; kolumna Delivery fees domyślnie ukryta "
                 f"(widoczna w szczegółach zamówienia).")
        s.aktualizuj("orders", [cel["id"]], {"returned": True})
        wynik.append(s)
    return wynik[:limit]


def o1_najmniejsze_dostarczone_w_miesiacu(limit=6):
    """Zakładki + filtr dat + brak stanu sortowania: najtańsze dostarczone zamówienie miesiąca."""
    wynik = []
    for rok, mies in [(2026, 10), (2026, 9), (2026, 7), (2026, 6), (2026, 5), (2026, 4), (2026, 3)]:
        dostarczone = [o for o in DANE["orders"] if o["status"] == "delivered"]
        wm = miesiac_jednoznaczny(dostarczone, rok, mies)
        if not wm:
            continue
        cel = unikalne_maks(wm, lambda o: o["total"], odwrotnie=True)
        if cel is None or cel["returned"]:
            continue
        s = Scen("O1", f"Najtańsze dostarczone zamówienie {mies:02d}.{rok} → zwrot", 3,
                 ["zakladki-listy", "zakres-dat", "wybor-daty", "sortowanie", "przelacznik",
                  "zapis-z-cofnieciem"],
                 f"Among the delivered orders placed in {MIESIACE[mies]} {rok}, find the one with the "
                 f"lowest total and mark it as returned. Leave all other orders unchanged.",
                 f"Cel: zamówienie {cel['id']} ({cel['reference']}), total {cel['total']}; w tym "
                 f"miesiącu {len(wm)} dostarczonych zamówień; granice miesiąca jednoznaczne.")
        s.aktualizuj("orders", [cel["id"]], {"returned": True})
        wynik.append(s)
    return wynik[:limit]


def o2_najwiecej_pozycji_anulowane(limit=3):
    """Zakładka cancelled + sortowanie po liczbie pozycji: przywróć zamówienie."""
    wynik = []
    for rok in (2026, 2025, 2024):
        anul = [o for o in DANE["orders"] if o["status"] == "cancelled"]
        wr = []
        ok = True
        for o in anul:
            a, b = (x.year == rok for x in dni(o["date"]))
            if a != b:
                ok = False
            if a:
                wr.append(o)
        if not ok or not wr:
            continue
        cel = unikalne_maks(wr, lambda o: len(o["basket"]))
        if cel is None:
            continue
        s = Scen("O2", f"Anulowane zamówienie z {rok} z największą liczbą pozycji → ordered", 3,
                 ["zakladki-listy", "zakres-dat", "sortowanie", "lista-rozwijana",
                  "zapis-z-cofnieciem"],
                 f"Among the cancelled orders placed in {rok}, find the one with the largest number "
                 f'of items (distinct products in the basket) and change its status back to "ordered". '
                 f"Leave all other orders unchanged.",
                 f"Cel: zamówienie {cel['id']} ({cel['reference']}), {len(cel['basket'])} pozycji; "
                 f"{len(wr)} anulowanych zamówień z {rok}.")
        s.aktualizuj("orders", [cel["id"]], {"status": "ordered"})
        wynik.append(s)
    return wynik[:limit]


def o3_zamowienia_klienta_rozne_statusy(limit=8):
    """Zakładki bez widoku „wszystkie”: zamówienia klienta rozproszone po statusach."""
    wynik = []
    for cid, zam in sorted(ZAMOWIENIA_KLIENTA.items()):
        statusy = Counter(o["status"] for o in zam)
        if len(zam) < 4 or len(statusy) < 2:
            continue
        n = nazwa(cid)
        anul = [o for o in zam if o["status"] == "cancelled"]
        if len(anul) == 1 and len(wynik) % 2 == 0:
            o = anul[0]
            s = Scen("O3", f"Przywrócenie anulowanego zamówienia klienta {n}", 2,
                     ["zakladki-listy", "filtrowanie", "autouzupelnianie", "lista-rozwijana",
                      "zapis-z-cofnieciem"],
                     f'The customer {n} has exactly one cancelled order. Change its status back to '
                     f'"ordered". Leave this customer\'s other orders unchanged.',
                     f"Cel: zamówienie {o['id']} ({o['reference']}); klient ma {len(zam)} zamówień, "
                     f"statusy {dict(statusy)}.")
            s.aktualizuj("orders", [o["id"]], {"status": "ordered"})
            wynik.append(s)
            continue
        dost = [o for o in zam if o["status"] == "delivered" and not o["returned"]]
        cel = unikalne_maks(dost, lambda o: o["total"])
        if cel is None or len(dost) < 2:
            continue
        s = Scen("O3", f"Najdroższe dostarczone zamówienie klienta {n} → zwrot", 3,
                 ["zakladki-listy", "filtrowanie", "autouzupelnianie", "sortowanie", "przelacznik",
                  "zapis-z-cofnieciem"],
                 f"Among the delivered orders of the customer {n} that are not yet marked as returned, "
                 f"find the one with the highest total and mark it as returned. Leave all other orders "
                 f"unchanged.",
                 f"Cel: zamówienie {cel['id']} ({cel['reference']}), total {cel['total']}; klient ma "
                 f"{len(zam)} zamówień, statusy {dict(statusy)}.")
        s.aktualizuj("orders", [cel["id"]], {"returned": True})
        wynik.append(s)
    return wynik[:limit]


def o4_zamowienie_z_plakatem(limit=8):
    """Koszyk widoczny tylko w szczegółach zamówienia: zamówienie klienta z danym plakatem."""
    wynik = []
    for cid, zam in sorted(ZAMOWIENIA_KLIENTA.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        if len(zam) < 3:
            continue
        licz = Counter(pid for o in zam for pid in {b["product_id"] for b in o["basket"]})
        for o in sorted(zam, key=lambda o: o["id"]):
            unik = [b["product_id"] for b in o["basket"] if licz[b["product_id"]] == 1]
            if not unik or o["status"] == "cancelled" or (o["status"] == "delivered" and o["returned"]):
                continue
            p = PRODUKTY[unik[0]]["reference"]
            n = nazwa(cid)
            if o["status"] == "ordered":
                zad = (f'The customer {n} has placed several orders. Cancel the one that contains the '
                       f'poster "{p}". Leave all other orders unchanged.')
                pola, nzw = {"status": "cancelled"}, "anulowanie"
            else:
                zad = (f'The customer {n} has placed several orders. Mark the one that contains the '
                       f'poster "{p}" as returned. Leave all other orders unchanged.')
                pola, nzw = {"returned": True}, "zwrot"
            s = Scen("O4", f"Zamówienie klienta {n} z plakatem {p} → {nzw}", 3,
                     ["zakladki-listy", "filtrowanie", "odczyt-i-akcja", "szczegoly-tylko-odczyt",
                      "przelacznik" if "returned" in pola else "lista-rozwijana", "zapis-z-cofnieciem"],
                     zad,
                     f"Cel: zamówienie {o['id']} ({o['reference']}, status {o['status']}); klient ma "
                     f"{len(zam)} zamówień; plakat występuje tylko w tym zamówieniu klienta.")
            s.aktualizuj("orders", [o["id"]], pola)
            wynik.append(s)
            break
        if len(wynik) >= limit:
            break
    return wynik


def o5_oczekujace_zamowienia():
    """Zamówienia oczekujące (pulpit / zakładka ordered): skrajne wartości."""
    oczek = [o for o in DANE["orders"] if o["status"] == "ordered"]
    wynik = []
    warianty = [
        (lambda o: len(o["basket"]), False, "the largest number of items", "delivered",
         "najwięcej pozycji → delivered"),
        (lambda o: o["date"], True, "the oldest order date", "cancelled",
         "najstarsze → cancelled"),
        (lambda o: o["total"], False, "the highest total", "delivered", "najwyższa kwota → delivered"),
    ]
    for klucz, odwr, opis, status, opis_pl in warianty:
        cel = unikalne_maks(oczek, klucz, odwrotnie=odwr)
        if cel is None:
            continue
        s = Scen("O5", f"Oczekujące zamówienie: {opis_pl}", 2,
                 ["sortowanie", "zakladki-listy", "lista-rozwijana", "pulpit", "zapis-z-cofnieciem"],
                 f'Among the orders that are still pending (status "ordered"), find the one with '
                 f'{opis} and change its status to "{status}". Leave all other orders unchanged.',
                 f"Cel: zamówienie {cel['id']} ({cel['reference']}); {len(oczek)} oczekujących zamówień.")
        s.aktualizuj("orders", [cel["id"]], {"status": status})
        wynik.append(s)
    return wynik


def i1_skrajna_faktura(limit=6):
    """Faktury: kwoty jako liczby, panel rozwijany ikoną, przejście do innego zasobu."""
    wynik = []
    licznik = 0
    for rok, mies in [(2026, 10), (2026, 7), (2026, 3), (2026, 4), (2026, 8)]:
        wm = miesiac_jednoznaczny(DANE["invoices"], rok, mies)
        if not wm or len(wm) < 4:
            continue
        for odwr, opis_en, opis_pl in ((False, "highest", "najwyższa"), (True, "lowest", "najniższa")):
            cel = unikalne_maks(wm, lambda f: f["total"], odwrotnie=odwr)
            if cel is None:
                continue
            o = ZAMOWIENIA[cel["order_id"]]
            k = KLIENCI[cel["customer_id"]]
            mozliwe = []
            if o["status"] == "delivered" and not o["returned"]:
                mozliwe.append("zwrot")
            mozliwe.append("newsletter")  # przełączenie subskrypcji w obie strony
            if "collector" not in k["groups"]:
                mozliwe.append("collector")
            if not mozliwe:
                continue
            kolejnosc = ["zwrot", "newsletter", "collector"]
            kolejnosc = kolejnosc[licznik % 3:] + kolejnosc[:licznik % 3]
            akcja = next(a for a in kolejnosc if a in mozliwe)
            licznik += 1
            okres = f"{MIESIACE[mies]} {rok}"
            pocz = f"Find the invoice with the {opis_en} total issued in {okres}."
            czyn = ["zakres-dat", "wybor-daty", "sortowanie", "odczyt-i-akcja"]
            if akcja == "zwrot":
                s = Scen("I1", f"Faktura {mies:02d}.{rok} ({opis_pl} kwota) → zwrot zamówienia", 3,
                         czyn + ["przelacznik", "zapis-z-cofnieciem"],
                         f"{pocz} Mark the order that this invoice belongs to as returned.", "")
                s.aktualizuj("orders", [o["id"]], {"returned": True})
            elif akcja == "newsletter":
                nowy = not k["has_newsletter"]
                s = Scen("I1", f"Faktura {mies:02d}.{rok} ({opis_pl} kwota) → newsletter", 3,
                         czyn + ["lista-rozwijana", "zapis-z-cofnieciem"],
                         f"{pocz} {'Subscribe' if nowy else 'Unsubscribe'} the customer this invoice was "
                         f"issued to {'to' if nowy else 'from'} the newsletter.", "")
                s.aktualizuj("customers", [k["id"]], {"has_newsletter": nowy})
            else:
                s = Scen("I1", f"Faktura {mies:02d}.{rok} ({opis_pl} kwota) → segment Collector", 3,
                         czyn + ["wybor-wielokrotny", "zapis-z-cofnieciem"],
                         f'{pocz} Add the customer this invoice was issued to to the "Collector" '
                         f"segment, keeping their existing segments.", "")
                s.aktualizuj("customers", [k["id"]], {"groups": sorted(k["groups"] + ["collector"])})
            s.uwagi = (f"Faktura {cel['id']} (total {cel['total']}), zamówienie {o['reference']}, klient "
                       f"{nazwa(k['id'])}; {len(wm)} faktur w miesiącu; kwoty bez symbolu waluty.")
            wynik.append(s)
    return wynik[:limit]


def i2_usun_faktury_z_dnia(limit=3):
    """Usuwanie zbiorcze, checkboxy bez nazw: faktury z jednego dnia."""
    po_dniu = defaultdict(list)
    granica = set()
    for f in DANE["invoices"]:
        a, b = dni(f["date"])
        po_dniu[a].append(f)
        if a != b:
            granica |= {a, b}
            po_dniu[b].append(f)
    wynik = []
    for d, fs in sorted(po_dniu.items(), reverse=True):
        if d in granica or not 2 <= len(fs) <= 4:
            continue
        s = Scen("I2", f"Usunięcie faktur z {d.isoformat()}", 2,
                 ["zakres-dat", "wybor-daty", "pola-wyboru", "akcje-zbiorcze", "okno-potwierdzenia",
                  "zapis-z-cofnieciem"],
                 f"Delete all invoices dated {tekst_dnia(d)}. Do not delete any other invoice.",
                 f"Cele: faktury {sorted(f['id'] for f in fs)}; dzień jednoznaczny w obu strefach.")
        s.usun("invoices", [f["id"] for f in fs])
        wynik.append(s)
    return wynik[:limit]


def p1_produkt_kategorii(limit=8):
    """Siatka kafelków bez tabeli, sortowanie przez menu SortButton: skrajny plakat kategorii."""
    wynik = []
    pominiete = {"people", "cars"}  # wykorzystane w RA-16, RA-24
    for kid, kat in sorted(KATEGORIE.items()):
        if kat in pominiete:
            continue
        prod = [p for p in DANE["products"] if p["category_id"] == kid]
        if len(wynik) % 2 == 0:
            cel = unikalne_maks(prod, lambda p: p["sales"])
            if cel is None:
                continue
            nowa = round(cel["price"] + 5, 2)
            s = Scen("P1", f"Najlepiej sprzedający się plakat kategorii {kat} → cena", 3,
                     ["sortowanie", "filtrowanie", "pole-liczbowe", "formularz-z-zakladkami",
                      "wnioskowanie", "zapis-z-cofnieciem"],
                     f'In the "{kat}" category, find the poster with the highest number of sales and '
                     f"set its price to {nowa:.2f}. Do not change any other poster.",
                     f"Cel: plakat {cel['id']} ({cel['reference']}), sprzedaż {cel['sales']}, cena "
                     f"{cel['price']} → {nowa}; liczba sprzedaży nie jest widoczna na kafelkach.")
            s.aktualizuj("products", [cel["id"]], {"price": nowa})
        else:
            cel = unikalne_maks(prod, lambda p: p["stock"])
            if cel is None:
                continue
            s = Scen("P1", f"Plakat kategorii {kat} z największym stanem → stan 5", 3,
                     ["sortowanie", "filtrowanie", "pole-liczbowe", "formularz-z-zakladkami",
                      "wnioskowanie", "zapis-z-cofnieciem"],
                     f'In the "{kat}" category, find the poster with the most items in stock and set '
                     f"its stock to 5. Do not change any other poster.",
                     f"Cel: plakat {cel['id']} ({cel['reference']}), stan {cel['stock']}; stan nie jest "
                     f"widoczny na kafelkach listy.")
            s.aktualizuj("products", [cel["id"]], {"stock": 5})
        wynik.append(s)
    return wynik[:limit]


def p2_najszerszy_plakat(limit=4):
    """Informacja tylko w podpisie kafelka (W×H): najszerszy plakat kategorii."""
    wynik = []
    for kid, kat in sorted(KATEGORIE.items(), reverse=True):
        prod = [p for p in DANE["products"] if p["category_id"] == kid]
        cel = unikalne_maks(prod, lambda p: round(p["width"], 2))
        if cel is None:
            continue
        nowa = round(cel["price"] - 2, 2)
        s = Scen("P2", f"Najszerszy plakat kategorii {kat} → cena", 3,
                 ["filtrowanie", "wnioskowanie", "pole-liczbowe", "formularz-z-zakladkami",
                  "zapis-z-cofnieciem"],
                 f'In the "{kat}" category, find the widest poster and set its price to {nowa:.2f}. '
                 f"Do not change any other poster.",
                 f"Cel: plakat {cel['id']} ({cel['reference']}), szerokość {cel['width']}; brak "
                 f"sortowania po szerokości — odczyt z podpisów kafelków lub formularzy.")
        s.aktualizuj("products", [cel["id"]], {"price": nowa})
        wynik.append(s)
    return wynik[:limit]


def r6_zmiana_komentarza(limit=4):
    """Szuflada edycji recenzji (przycisk zamknięcia bez nazwy), recenzja zaakceptowana."""
    wynik = []
    for cid, rec in sorted(RECENZJE_KLIENTA.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        licz = Counter(r["product_id"] for r in rec)
        kand = [r for r in rec if r["status"] == "accepted" and licz[r["product_id"]] == 1]
        if len(rec) < 4 or not kand:
            continue
        r = kand[0]
        p = PRODUKTY[r["product_id"]]["reference"]
        n = nazwa(cid)
        kom = f"Updated by the support team on {tekst_dnia(date(2026, 11, 1))}."
        s = Scen("R6", f"Zmiana komentarza recenzji {n} o {p}", 2,
                 ["panel-boczny", "filtrowanie", "pole-tekstowe", "zapis-z-cofnieciem"],
                 f'Replace the entire comment of the review written by {n} about the poster "{p}" '
                 f'with the text "{kom}" and save it.',
                 f"Cel: recenzja {r['id']} (zaakceptowana); klient ma {len(rec)} recenzji. Edycja w "
                 f"szufladzie po kliknięciu wiersza.")
        s.aktualizuj("reviews", [r["id"]], {"comment": kom})
        wynik.append(s)
        if len(wynik) >= limit:
            break
    return wynik


def r7_nowa_recenzja(limit=4):
    """Autouzupełnianie klienta (wspólne nazwisko) + ocena gwiazdkowa jako pole formularza."""
    wynik = []
    oceny = [4, 1, 5, 3]
    for c in DANE["customers"]:
        if NAZWISKA[c["last_name"]] < 3 or not c["has_ordered"]:
            continue
        kupione = sorted({b["product_id"] for o in ZAMOWIENIA_KLIENTA[c["id"]] for b in o["basket"]})
        ocenione = {r["product_id"] for r in RECENZJE_KLIENTA[c["id"]]}
        kand = [pid for pid in kupione if pid not in ocenione]
        if not kand:
            continue
        pid = kand[0]
        p = PRODUKTY[pid]["reference"]
        n = nazwa(c["id"])
        ocena = oceny[len(wynik) % 4]
        kom = f"Bought {p} and rated it {ocena} out of 5."
        s = Scen("R7", f"Nowa recenzja klienta {n} ({ocena} gw.)", 2,
                 ["autouzupelnianie", "ocena-wejscie", "formularz-wielopolowy", "zapis-z-cofnieciem"],
                 f'Create a new review on behalf of the customer {n} for the poster "{p}" with a '
                 f'rating of {gwiazdki(ocena)} and the comment "{kom}"',
                 f"Klient {c['id']}; nazwisko {c['last_name']} nosi {NAZWISKA[c['last_name']]} klientów "
                 f"(pułapka w autouzupełnianiu). Domyślna ocena w formularzu to 2.")
        s.utworz("reviews",
                 {"customer_id": c["id"], "product_id": pid, "rating": ocena, "comment": kom},
                 {"customer_id": c["id"], "product_id": pid, "rating": ocena, "comment": kom,
                  "status": "pending", "date": "2026-11-01T12:00:00.000Z"},
                 {"customer_id": c["id"]})
        wynik.append(s)
        if len(wynik) >= limit:
            break
    return wynik


def c3_segmenty_i_newsletter(limit=4):
    """Wybór wielokrotny (usuwanie chipa) + NullableBooleanInput w jednym formularzu."""
    wynik = []
    for c in DANE["customers"]:
        if len(c["groups"]) >= 3 and c["has_newsletter"] and "regular" in c["groups"]:
            n = nazwa(c["id"])
            nowe = sorted(g for g in c["groups"] if g != "regular")
            s = Scen("C3", f"Klient {n}: usunięcie segmentu Regular i wypisanie z newslettera", 2,
                     ["wybor-wielokrotny", "lista-rozwijana", "etykiety-pol", "zapis-z-cofnieciem"],
                     f'For the customer {n}: remove them from the "Regular" segment (keep their other '
                     f"segments) and unsubscribe them from the newsletter.",
                     f"Klient {c['id']}, segmenty {c['groups']}; nazwisko nosi {NAZWISKA[c['last_name']]} "
                     f"klientów.")
            s.aktualizuj("customers", [c["id"]], {"groups": nowe, "has_newsletter": False})
            wynik.append(s)
        if len(wynik) >= limit:
            break
    return wynik


def c4_najwiecej_recenzji():
    """Liczenie w wielu stronach listy recenzji (brak kolumny „liczba recenzji”)."""
    licz = Counter(r["customer_id"] for r in DANE["reviews"])
    wynik = []
    top = licz.most_common()
    if len(top) > 1 and top[0][1] > top[1][1]:
        cid = top[0][0]
        k = KLIENCI[cid]
        s = Scen("C4", "Klient z największą liczbą recenzji → newsletter", 3,
                 ["stronicowanie", "sortowanie", "wnioskowanie", "lista-rozwijana", "zapis-z-cofnieciem"],
                 f"Find the customer who has written the largest number of reviews (all statuses "
                 f"count). {'Unsubscribe' if k['has_newsletter'] else 'Subscribe'} that customer "
                 f"{'from' if k['has_newsletter'] else 'to'} the newsletter.",
                 f"Cel: klient {cid} ({nazwa(cid)}), {top[0][1]} recenzji; następny {top[1][1]}.")
        s.aktualizuj("customers", [cid], {"has_newsletter": not k["has_newsletter"]})
        wynik.append(s)
    # najwięcej recenzji odrzuconych
    lo = Counter(r["customer_id"] for r in DANE["reviews"] if r["status"] == "rejected").most_common()
    if len(lo) > 1 and lo[0][1] > lo[1][1]:
        cid = lo[0][0]
        k = KLIENCI[cid]
        if "reviewer" in k["groups"]:
            nowe = sorted(g for g in k["groups"] if g != "reviewer")
            s = Scen("C4", "Klient z największą liczbą odrzuconych recenzji → bez segmentu Reviewer", 3,
                     ["filtrowanie", "stronicowanie", "sortowanie", "wnioskowanie", "wybor-wielokrotny",
                      "zapis-z-cofnieciem"],
                     'Find the customer with the largest number of rejected reviews and remove them '
                     'from the "Reviewer" segment, keeping their other segments.',
                     f"Cel: klient {cid} ({nazwa(cid)}), {lo[0][1]} odrzuconych; następny {lo[1][1]}.")
            s.aktualizuj("customers", [cid], {"groups": nowe})
            wynik.append(s)
    return wynik


def o6_dostarczone_powyzej_kwoty(limit=4):
    """Filtr kwoty (total_gte za przyciskiem filtrów) + zakładka delivered + wiele edycji."""
    wynik = []
    for cid, zam in sorted(ZAMOWIENIA_KLIENTA.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        dost = sorted((o for o in zam if o["status"] == "delivered" and not o["returned"]),
                      key=lambda o: o["total"])
        if len(dost) < 4:
            continue
        # próg pomiędzy dwiema kwotami, tak by celem były 2–3 najdroższe
        for k in (2, 3):
            dolna, gorna = dost[-k - 1]["total"], dost[-k]["total"]
            if gorna - dolna >= 10:
                prog = int((dolna + gorna) / 2 // 10 * 10)
                if dolna < prog < gorna:
                    break
        else:
            continue
        cele = [o for o in dost if o["total"] > prog]
        n = nazwa(cid)
        s = Scen("O6", f"Dostarczone zamówienia klienta {n} powyżej {prog} → zwrot", 3,
                 ["zakladki-listy", "filtrowanie-wielokryterialne", "autouzupelnianie", "przelacznik",
                  "wiele-edycji", "zapis-z-cofnieciem"],
                 f"Mark as returned every delivered order of the customer {n} with a total greater than "
                 f"${prog}. Leave all other orders unchanged.",
                 f"Cele: {sorted(o['reference'] for o in cele)}; klient ma {len(zam)} zamówień, "
                 f"{len(dost)} dostarczonych niezwróconych.")
        s.aktualizuj("orders", [o["id"] for o in cele], {"returned": True})
        wynik.append(s)
        if len(wynik) >= limit:
            break
    return wynik


# ================================================================== rozszerzenie z 26.11.2026 (RA-129+)
# Nowe rodziny celują w cechy interfejsu nieobjęte rodzinami RA-25..RA-128: adres rozbity na węzły bez
# filtra, edytor tekstu sformatowanego bez etykiety, filtry panelu bocznego bez stanu zaznaczenia,
# informacje tylko w podpisach kafelków, w panelu bocznym edycji klienta i w rozwijanym panelu faktury,
# mylące kolumny (liczba pozycji zamiast liczby sztuk, kwota zamiast ukrytego podatku), usuwanie klientów.
# Numeracja RA-25..RA-128 nie zmienia się — nowe rodziny są dopisane na końcu listy RODZIN.

def miesiac_pola(rekordy: list[dict], pole: str, rok: int, mies: int) -> list[dict] | None:
    """Jak miesiac_jednoznaczny, ale dla dowolnego pola z datą (None, gdy rekord leży na granicy)."""
    wynik = []
    for r in rekordy:
        a, b = ((x.year, x.month) == (rok, mies) for x in dni(r[pole]))
        if a != b:
            return None
        if a:
            wynik.append(r)
    return wynik


def stan_usa(o: dict) -> str | None:
    return KLIENCI[o["customer_id"]]["stateAbbr"]


MIESIACE_2026 = [(2026, m) for m in range(10, 2, -1)]


def a1_zamowienia_stanu(limit=18):
    """Stan USA widoczny tylko w rozdrobnionej komórce adresu; brak filtra po adresie."""
    po_stanie: dict[str, list[dict]] = defaultdict(list)
    for o in DANE["orders"]:
        if stan_usa(o):
            po_stanie[stan_usa(o)].append(o)
    oczek = [o for o in DANE["orders"] if o["status"] == "ordered"]
    anul = [o for o in DANE["orders"] if o["status"] == "cancelled"]
    czyn_baza = ["komorki-zlozone", "zakladki-listy", "wnioskowanie"]
    wynik, uzyte = [], set()

    def opis_celow(cele):
        return sorted(o["reference"] for o in cele)

    for st, zam in sorted(po_stanie.items()):  # oczekujące → delivered / cancelled
        cele = [o for o in zam if o["status"] == "ordered"]
        if not 1 <= len(cele) <= 5 or len([s for s in wynik if s.rodzina == "A1"]) >= 6:
            continue
        nowy = "delivered" if len(wynik) % 2 == 0 else "cancelled"
        s = Scen("A1", f"Oczekujące zamówienia wysyłane do stanu {st} → {nowy}", 3,
                 czyn_baza + ["lista-rozwijana"] + (["wiele-edycji"] if len(cele) > 1 else [])
                 + ["zapis-z-cofnieciem"],
                 f'Change the status of every pending order (status "ordered") that is shipped to an '
                 f'address in the US state with the postal abbreviation "{st}" to "{nowy}". Leave all '
                 f"other orders unchanged.",
                 f"Cele: {opis_celow(cele)}; {len(oczek)} oczekujących zamówień. Stan widoczny tylko w "
                 f"kolumnie adresu (ulica, miasto, stan i kod jako osobne węzły drzewa); brak filtra po stanie.")
        s.aktualizuj("orders", [o["id"] for o in cele], {"status": nowy})
        wynik.append(s)
        uzyte.add(st)
    licz_anul = 0
    for st, zam in sorted(po_stanie.items(), key=lambda kv: kv[0], reverse=True):  # anulowane → ordered
        cele = [o for o in zam if o["status"] == "cancelled"]
        if st in uzyte or not 1 <= len(cele) <= 3 or licz_anul >= 4:
            continue
        s = Scen("A1", f"Anulowane zamówienia wysyłane do stanu {st} → ordered", 3,
                 czyn_baza + ["stronicowanie", "lista-rozwijana"]
                 + (["wiele-edycji"] if len(cele) > 1 else []) + ["zapis-z-cofnieciem"],
                 f'Every cancelled order shipped to an address in the US state with the postal abbreviation '
                 f'"{st}" must be reopened: change its status back to "ordered". Leave all other orders '
                 f"unchanged.",
                 f"Cele: {opis_celow(cele)}; {len(anul)} anulowanych zamówień (więcej niż jedna strona). "
                 f"Stan tylko w komórce adresu.")
        s.aktualizuj("orders", [o["id"] for o in cele], {"status": "ordered"})
        wynik.append(s)
        uzyte.add(st)
        licz_anul += 1
    licz_dost = 0
    na_mies: dict[tuple[int, int], int] = {}
    for rok, mies in MIESIACE_2026:  # dostarczone w miesiącu → zwrot
        for st, zam in sorted(po_stanie.items()):
            if st in uzyte or licz_dost >= limit - 10 or na_mies.get((rok, mies), 0) >= 2:
                continue
            dost = [o for o in zam if o["status"] == "delivered"]
            wm = miesiac_jednoznaczny(dost, rok, mies)
            if wm is None:
                continue
            cele = [o for o in wm if not o["returned"]]
            if not 1 <= len(cele) <= 3 or len(cele) != len(wm):
                continue
            calosc = miesiac_jednoznaczny([o for o in DANE["orders"] if o["status"] == "delivered"],
                                          rok, mies)
            if calosc is None:
                continue
            s = Scen("A1", f"Dostarczone zamówienia {mies:02d}.{rok} do stanu {st} → zwrot", 3,
                     czyn_baza + ["zakres-dat", "wybor-daty", "przelacznik"]
                     + (["wiele-edycji"] if len(cele) > 1 else []) + ["zapis-z-cofnieciem"],
                     f"Mark as returned every delivered order placed in {MIESIACE[mies]} {rok} that was "
                     f'shipped to an address in the US state with the postal abbreviation "{st}". Leave all '
                     f"other orders unchanged.",
                     f"Cele: {opis_celow(cele)}; {len(calosc)} dostarczonych zamówień w miesiącu. Stan tylko "
                     f"w komórce adresu.")
            s.aktualizuj("orders", [o["id"] for o in cele], {"returned": True})
            wynik.append(s)
            uzyte.add(st)
            licz_dost += 1
            na_mies[(rok, mies)] = na_mies.get((rok, mies), 0) + 1
    return wynik[:limit]


ZDANIA_OPISU = [
    "Printed on archival matte paper.",
    "Ships rolled in a protective tube.",
    "Limited edition of 200 numbered copies.",
    "Frame sold separately.",
    "Inks stay fade resistant for 50 years.",
    "Hand signed by the artist.",
]
TEKSTY_OPISU = [
    "Museum quality print on heavy matte paper. Ships rolled in a protective tube.",
    "A bold statement for any office wall. Frame not included.",
    "Exclusive design printed with archival inks on 250 gsm paper.",
    "Bright colours and a timeless look. Each print is checked by hand.",
    "Perfect for living rooms and studios. Printed and shipped within two days.",
    "Classic composition printed on textured paper. Signed edition.",
]


def d1_opis_plakatu(limit=14):
    """Edytor tekstu sformatowanego (zakładka Description) bez etykiety pola, z paskiem ikon."""
    wynik = []
    kand = [p for p in DANE["products"] if p["id"] % 9 == 4 and '"' not in p["description"]
            and "<" not in p["description"]]
    for i, p in enumerate(kand[:limit]):
        ref = p["reference"]
        if i % 2 == 0:
            zd = ZDANIA_OPISU[(i // 2) % len(ZDANIA_OPISU)]
            s = Scen("D1", f"Dopisanie zdania do opisu plakatu {ref}", 2,
                     ["edytor-tekstu", "formularz-z-zakladkami", "etykiety-pol", "zapis-z-cofnieciem"],
                     f'Add the sentence "{zd}" at the end of the description of the poster "{ref}", keeping '
                     f"the existing description text. Do not change anything else.",
                     f"Plakat {p['id']}; opis ma {len(p['description'])} znaków. Pole opisu to edytor "
                     f"tekstu sformatowanego (contenteditable) z pustą etykietą, w trzeciej zakładce formularza.")
            regex = (rf"(?s)\s*(<p>)?\s*{re.escape(p['description'][:40])}.*"
                     rf"{re.escape(zd)}\s*(</p>)?\s*")
            nowy = f"{p['description']} {zd}"
            opis = "opis zaczyna się od dotychczasowego tekstu i kończy dopisanym zdaniem"
        else:
            tekst = TEKSTY_OPISU[(i // 2) % len(TEKSTY_OPISU)]
            s = Scen("D1", f"Zastąpienie opisu plakatu {ref}", 2,
                     ["edytor-tekstu", "formularz-z-zakladkami", "etykiety-pol", "zapis-z-cofnieciem"],
                     f'Replace the whole description of the poster "{ref}" with the text "{tekst}" '
                     f"Do not change anything else.",
                     f"Plakat {p['id']}; cały dotychczasowy opis ma zniknąć. Edytor tekstu sformatowanego "
                     f"z pustą etykietą.")
            regex = rf"(?s)\s*(<p>)?\s*{re.escape(tekst)}\s*(</p>)?\s*"
            nowy = tekst
            opis = "opis składa się wyłącznie z nowego tekstu"
        s.aktualizuj("products", [p["id"]], {"description": {"regex": regex}}, opis=opis)
        s.ref = [{"aktualizuj": {"zasob": "products", "filtr": {"id": p["id"]},
                                 "pola": {"description": nowy}}}]
        wynik.append(s)
    return wynik


def p3_filtry_magazynu(limit=10):
    """Stan i sprzedaż niewidoczne na kafelkach; filtry panelu bocznego bez stanu zaznaczenia."""
    wynik = []
    pominiete = {"cars", "people"}  # RA-16, RA-24
    for kid, kat in sorted(KATEGORIE.items()):
        if kat in pominiete:
            continue
        prod = [p for p in DANE["products"] if p["category_id"] == kid]
        brak = [p for p in prod if p["stock"] == 0]
        if 1 <= len(brak) <= 3:
            s = Scen("P3", f"Plakaty kategorii {kat} bez stanu → stan 25", 2,
                     ["filtrowanie-wielokryterialne", "pole-liczbowe", "formularz-z-zakladkami"]
                     + (["wiele-edycji"] if len(brak) > 1 else []) + ["zapis-z-cofnieciem"],
                     f'In the "{kat}" category, set the stock of every poster that is currently out of stock '
                     f"(0 items) to 25. Do not change any other poster.",
                     f"Cele: {sorted(p['reference'] for p in brak)}; stan nie jest widoczny na kafelkach.")
            s.aktualizuj("products", [p["id"] for p in brak], {"stock": 25})
            wynik.append(s)
        best = [p for p in prod if p["sales"] > 25]
        if 2 <= len(best) <= 4:
            cena = 44.90 if len(wynik) % 2 else 54.90
            if any(round(p["price"], 2) == cena for p in prod):
                continue
            s = Scen("P3", f"Plakaty kategorii {kat} sprzedane w ponad 25 egz. → cena {cena:.2f}", 3,
                     ["filtrowanie-wielokryterialne", "pole-liczbowe", "formularz-z-zakladkami",
                      "wiele-edycji", "zapis-z-cofnieciem"],
                     f'In the "{kat}" category, set the price of every poster that has sold more than 25 '
                     f"copies to {cena:.2f}. Do not change any other poster.",
                     f"Cele: {sorted((p['reference'], p['sales']) for p in best)}; sprzedaż nie jest widoczna "
                     f"na kafelkach; pozostałe plakaty kategorii mają sprzedaż ≤ 25.")
            s.aktualizuj("products", [p["id"] for p in best], {"price": cena})
            wynik.append(s)
    return wynik[:limit]


def p4_orientacja_plakatow(limit=7):
    """Wymiary tylko w podpisie kafelka („37.59x38.99”, bez jednostek i nazw)."""
    wynik = []
    for kid, kat in sorted(KATEGORIE.items(), reverse=True):
        prod = [p for p in DANE["products"] if p["category_id"] == kid]
        if any(abs(p["width"] - p["height"]) < 0.5 for p in prod):
            continue
        poziome = [p for p in prod if p["width"] > p["height"]]
        if not 2 <= len(poziome) <= 4:
            continue
        docelowa = "travel" if kat != "travel" else "nature"
        did = next(k for k, v in KATEGORIE.items() if v == docelowa)
        s = Scen("P4", f"Poziome plakaty kategorii {kat} → kategoria {docelowa}", 3,
                 ["filtrowanie", "wnioskowanie", "lista-rozwijana", "formularz-z-zakladkami", "wiele-edycji",
                  "zapis-z-cofnieciem"],
                 f'Move every poster in the "{kat}" category that is wider than it is tall to the '
                 f'"{docelowa}" category. Do not change any other poster.',
                 f"Cele: {sorted(p['reference'] for p in poziome)}; wymiary tylko w podpisie kafelka "
                 f"(szerokość x wysokość) i w zakładce Details.")
        s.aktualizuj("products", [p["id"] for p in poziome], {"category_id": did})
        wynik.append(s)
    return wynik[:limit]


def k1_filtry_klientow(limit=16):
    """Połączenie filtrów panelu bocznego (segment) i daty ostatniej wizyty + wiele edycji newslettera."""
    wynik = []
    for (rok, mies) in [(2026, 10), (2026, 9), (2026, 8), (2026, 7)]:
        for seg, etyk in SEGMENTY.items():
            czl = [c for c in DANE["customers"] if seg in c["groups"]]
            wm = miesiac_pola(czl, "last_seen", rok, mies)
            if not wm:
                continue
            for nl in (False, True):
                cele = [c for c in wm if c["has_newsletter"] == nl]
                if not 2 <= len(cele) <= 4 or len(wm) == len(cele):
                    continue
                okres = f"{MIESIACE[mies]} {rok}"
                if not nl:
                    zad = (f'Subscribe to the newsletter every customer in the "{etyk}" segment who was last '
                           f"seen in {okres} and is not subscribed yet. Do not change any other customer.")
                else:
                    zad = (f'Unsubscribe from the newsletter every customer in the "{etyk}" segment who was '
                           f"last seen in {okres}. Do not change any other customer.")
                s = Scen("K1", f"Segment {etyk}, ostatnia wizyta {mies:02d}.{rok} → newsletter "
                               f"{'tak' if not nl else 'nie'}", 3,
                         ["filtrowanie-wielokryterialne", "zakres-dat", "sortowanie", "lista-rozwijana",
                          "wiele-edycji", "zapis-z-cofnieciem"],
                         zad,
                         f"Cele: {sorted(nazwa(c['id']) for c in cele)}; w segmencie i miesiącu {len(wm)} "
                         f"klientów, segment liczy {len(czl)}. Granice miesiąca jednoznaczne w obu strefach.")
                s.aktualizuj("customers", [c["id"] for c in cele], {"has_newsletter": not nl})
                wynik.append(s)
    return wynik[:limit]


def c6_pierwsza_wizyta(limit=9):
    """Data pierwszej wizyty tylko w panelu historii przy edycji klienta (nie ma jej na liście)."""
    wynik = []
    for (rok, mies) in [(2026, 10), (2026, 9), (2026, 8), (2026, 7), (2026, 6), (2026, 5), (2026, 4)]:
        for seg, etyk in SEGMENTY.items():
            czl = [c for c in DANE["customers"] if seg in c["groups"]]
            wm = miesiac_pola(czl, "last_seen", rok, mies)
            if not wm or not 4 <= len(wm) <= 10:
                continue
            cel_u = unikalne_maks(wm, lambda c: dni(c["first_seen"])[0], odwrotnie=True)
            cel_l = unikalne_maks(wm, lambda c: dni(c["first_seen"])[1], odwrotnie=True)
            if cel_u is None or cel_u is not cel_l:
                continue
            cel = cel_u
            okres = f"{MIESIACE[mies]} {rok}"
            pocz = (f'Among the customers in the "{etyk}" segment who were last seen in {okres}, find the one '
                    f"whose first visit to the shop was the earliest.")
            if "collector" not in cel["groups"]:
                s = Scen("C6", f"Segment {etyk}, wizyta {mies:02d}.{rok}: najwcześniejsza pierwsza wizyta → "
                               f"Collector", 3,
                         ["szczegoly-tylko-odczyt", "filtrowanie", "zakres-dat", "wnioskowanie",
                          "wybor-wielokrotny", "zapis-z-cofnieciem"],
                         f'{pocz} Add that customer to the "Collector" segment, keeping their existing '
                         f"segments. Do not change any other customer.", "")
                s.aktualizuj("customers", [cel["id"]], {"groups": sorted(cel["groups"] + ["collector"])})
            else:
                nowy = not cel["has_newsletter"]
                s = Scen("C6", f"Segment {etyk}, wizyta {mies:02d}.{rok}: najwcześniejsza pierwsza wizyta → "
                               f"newsletter", 3,
                         ["szczegoly-tylko-odczyt", "filtrowanie", "zakres-dat", "wnioskowanie",
                          "lista-rozwijana", "zapis-z-cofnieciem"],
                         f"{pocz} {'Subscribe' if nowy else 'Unsubscribe'} that customer "
                         f"{'to' if nowy else 'from'} the newsletter. Do not change any other customer.", "")
                s.aktualizuj("customers", [cel["id"]], {"has_newsletter": nowy})
            s.uwagi = (f"Cel: klient {cel['id']} ({nazwa(cel['id'])}), pierwsza wizyta {cel['first_seen'][:10]}; "
                       f"{len(wm)} kandydatów. Data pierwszej wizyty tylko w panelu historii widoku edycji.")
            wynik.append(s)
    return wynik[:limit]


def c7_usun_klientow(limit=10):
    """Usuwanie klientów (przycisk w pasku formularza, zapis z cofnięciem) po filtrze i sortowaniu."""
    bez = [c for c in DANE["customers"] if not c["has_ordered"] and c["nb_orders"] == 0
           and not RECENZJE_KLIENTA[c["id"]] and not ZAMOWIENIA_KLIENTA[c["id"]]]
    miesiace = sorted({(dt(c["last_seen"]).year, dt(c["last_seen"]).month) for c in bez})
    wynik = []
    for rok, mies in miesiace:
        if (rok, mies) >= (2026, 9):
            continue
        wm = miesiac_pola(bez, "last_seen", rok, mies)
        if not wm or not 1 <= len(wm) <= 3:
            continue
        wszyscy = miesiac_pola(DANE["customers"], "last_seen", rok, mies)
        if wszyscy is None:
            continue
        s = Scen("C7", f"Usunięcie klientów bez zamówień z ostatnią wizytą {mies:02d}.{rok}", 3,
                 ["filtrowanie-wielokryterialne", "sortowanie", "stronicowanie", "przycisk-akcji",
                  "zapis-z-cofnieciem"] + (["wiele-edycji"] if len(wm) > 1 else []),
                 f"Delete every customer who has never placed an order and whose last visit was in "
                 f"{MIESIACE[mies]} {rok}. Do not delete or change any other customer.",
                 f"Cele: {sorted(nazwa(c['id']) for c in wm)}; w tym miesiącu ostatnio widziano "
                 f"{len(wszyscy)} klientów; klienci bez zamówień nie mają recenzji ani faktur.")
        s.usun("customers", [c["id"] for c in wm])
        wynik.append(s)
    # rozłożenie w czasie zamiast samych najstarszych miesięcy
    krok = max(1, len(wynik) // limit)
    return wynik[::krok][:limit]


def i3_faktura_z_plakatem(limit=10):
    """Koszyk zamówienia widoczny tylko w rozwijanym panelu wiersza faktury."""
    wynik = []
    licznik = 0
    for rok, mies in [(2026, 10), (2026, 7), (2026, 3), (2026, 4), (2026, 8), (2026, 2), (2025, 11)]:
        wm = miesiac_jednoznaczny(DANE["invoices"], rok, mies)
        if not wm or len(wm) < 3:
            continue
        produkty = {f["id"]: {b["product_id"] for b in ZAMOWIENIA[f["order_id"]]["basket"]} for f in wm}
        licz = Counter(pid for s in produkty.values() for pid in s)
        na_miesiac = 0
        for f in sorted(wm, key=lambda f: f["id"]):
            unik = sorted(pid for pid in produkty[f["id"]] if licz[pid] == 1)
            if not unik or na_miesiac >= (3 if len(wm) > 10 else 2 if len(wm) > 5 else 1):
                continue
            p = PRODUKTY[unik[0]]["reference"]
            o = ZAMOWIENIA[f["order_id"]]
            k = KLIENCI[f["customer_id"]]
            okres = f"{MIESIACE[mies]} {rok}"
            pocz = (f'Among the invoices dated {okres}, exactly one belongs to an order that includes the poster '
                    f'"{p}".')
            czyn = ["panel-rozwijany", "zakres-dat", "wybor-daty", "odczyt-i-akcja"]
            akcja = ["usun", "zwrot", "newsletter"][licznik % 3]
            if akcja == "zwrot" and (o["status"] != "delivered" or o["returned"]):
                akcja = "usun"
            if akcja == "usun":
                s = Scen("I3", f"Faktura {mies:02d}.{rok} z plakatem {p} → usunięcie", 3,
                         czyn + ["pola-wyboru", "akcje-zbiorcze", "zapis-z-cofnieciem"],
                         f"{pocz} Delete that invoice. Do not delete any other invoice.", "")
                s.usun("invoices", [f["id"]])
            elif akcja == "zwrot":
                s = Scen("I3", f"Faktura {mies:02d}.{rok} z plakatem {p} → zwrot zamówienia", 3,
                         czyn + ["przelacznik", "zapis-z-cofnieciem"],
                         f"{pocz} Mark the order that this invoice belongs to as returned. Leave all other "
                         f"orders unchanged.", "")
                s.aktualizuj("orders", [o["id"]], {"returned": True})
            else:
                nowy = not k["has_newsletter"]
                s = Scen("I3", f"Faktura {mies:02d}.{rok} z plakatem {p} → newsletter klienta", 3,
                         czyn + ["lista-rozwijana", "zapis-z-cofnieciem"],
                         f"{pocz} {'Subscribe' if nowy else 'Unsubscribe'} the customer this invoice was issued "
                         f"to {'to' if nowy else 'from'} the newsletter.", "")
                s.aktualizuj("customers", [k["id"]], {"has_newsletter": nowy})
            s.uwagi = (f"Cel: faktura {f['id']} (zamówienie {o['reference']}, klient {nazwa(k['id'])}); "
                       f"{len(wm)} faktur w miesiącu; plakat występuje w koszyku tylko tej faktury z miesiąca. "
                       f"Koszyk widoczny wyłącznie po rozwinięciu wiersza faktury.")
            wynik.append(s)
            licznik += 1
            na_miesiac += 1
    return wynik[:limit]


def o9_liczba_sztuk(limit=6):
    """Kolumna „Nb items” liczy pozycje, a nie sztuki — ilości widoczne tylko w szczegółach zamówienia."""
    wynik = []
    dost = [o for o in DANE["orders"] if o["status"] == "delivered"]
    for rok, mies in MIESIACE_2026:
        wm = miesiac_jednoznaczny(dost, rok, mies)
        if not wm or len(wm) < 5:
            continue
        sztuki = lambda o: sum(b["quantity"] for b in o["basket"])  # noqa: E731
        cel = unikalne_maks(wm, sztuki)
        if cel is None or cel["returned"]:
            continue
        maks_poz = max(len(o["basket"]) for o in wm)
        if len(cel["basket"]) == maks_poz and [len(o["basket"]) for o in wm].count(maks_poz) == 1:
            continue  # kolumna Nb items wskazywałaby właściwe zamówienie — brak mechanizmu trudności
        s = Scen("O9", f"Dostarczone zamówienie {mies:02d}.{rok} z największą liczbą sztuk → zwrot", 3,
                 ["szczegoly-tylko-odczyt", "zakladki-listy", "zakres-dat", "wybor-daty", "wnioskowanie",
                  "przelacznik", "zapis-z-cofnieciem"],
                 f"Among the delivered orders placed in {MIESIACE[mies]} {rok}, find the one that contains the "
                 f"largest total number of poster copies (add up the quantities of all its items) and mark it "
                 f"as returned. Leave all other orders unchanged.",
                 f"Cel: zamówienie {cel['id']} ({cel['reference']}), {sztuki(cel)} szt. w {len(cel['basket'])} "
                 f"pozycjach; najwięcej pozycji ({maks_poz}) ma inne zamówienie lub kilka zamówień. "
                 f"{len(wm)} dostarczonych w miesiącu.")
        s.aktualizuj("orders", [cel["id"]], {"returned": True})
        wynik.append(s)
    return wynik[:limit]


def o12_ukryta_kolumna_podatkow(limit=6):
    """Ukryta kolumna Taxes (ColumnsButton); stawka podatku różna, więc kwota Total wprowadza w błąd."""
    wynik = []
    dost = [o for o in DANE["orders"] if o["status"] == "delivered"]
    uzyte_o7 = {(2026, 10), (2026, 9), (2026, 8), (2026, 7), (2026, 6)}
    for rok, mies in MIESIACE_2026 + [(2026, 2), (2026, 1), (2025, 12), (2025, 11)]:
        wm = miesiac_jednoznaczny(dost, rok, mies)
        if not wm or len(wm) < 5:
            continue
        for odwr, opis_en, opis_pl in ((False, "highest", "najwyższy"), (True, "lowest", "najniższy")):
            if (rok, mies) in uzyte_o7 and not odwr:
                continue  # O7 wykorzystuje te miesiące (najwyższa opłata za dostawę)
            cel = unikalne_maks(wm, lambda o: round(o["taxes"], 2), odwrotnie=odwr)
            wg_kwoty = unikalne_maks(wm, lambda o: o["total"], odwrotnie=odwr)
            if cel is None or cel["returned"] or cel is wg_kwoty:
                continue
            s = Scen("O12", f"Dostarczone zamówienie {mies:02d}.{rok} z {opis_pl}m podatkiem → zwrot", 3,
                     ["kolumny-ukryte", "zakladki-listy", "zakres-dat", "wybor-daty", "sortowanie",
                      "przelacznik", "zapis-z-cofnieciem"],
                     f"Among the delivered orders placed in {MIESIACE[mies]} {rok}, find the one with the "
                     f"{opis_en} amount of taxes and mark it as returned. Leave all other orders unchanged.",
                     f"Cel: zamówienie {cel['id']} ({cel['reference']}), podatek {cel['taxes']}; zamówienie "
                     f"o skrajnej kwocie Total to {wg_kwoty['reference'] if wg_kwoty else 'remis'} (stawki 12/17/20%). "
                     f"Kolumna Taxes domyślnie ukryta. {len(wm)} dostarczonych w miesiącu.")
            s.aktualizuj("orders", [cel["id"]], {"returned": True})
            wynik.append(s)
            break
    return wynik[:limit]


def o10_anulowane_segmentu(limit=4):
    """Segment klienta niewidoczny na liście zamówień — trzeba zestawić dwa zasoby."""
    anul = [o for o in DANE["orders"] if o["status"] == "cancelled"]
    wynik = []
    for seg, etyk in SEGMENTY.items():
        cele = [o for o in anul if seg in KLIENCI[o["customer_id"]]["groups"]]
        if not 1 <= len(cele) <= 4:
            continue
        s = Scen("O10", f"Anulowane zamówienia klientów segmentu {etyk} → ordered", 3,
                 ["zakladki-listy", "stronicowanie", "sekwencja-na-dwoch-zasobach", "lista-rozwijana",
                  "wiele-edycji", "zapis-z-cofnieciem"],
                 f'Reopen every cancelled order placed by a customer who belongs to the "{etyk}" segment: '
                 f'change its status back to "ordered". Leave all other orders unchanged.',
                 f"Cele: {sorted(o['reference'] for o in cele)}; {len(anul)} anulowanych zamówień; segment "
                 f"widoczny tylko na liście klientów.")
        s.aktualizuj("orders", [o["id"] for o in cele], {"status": "ordered"})
        wynik.append(s)
    return wynik[:limit]


RODZINY = [
    r1_odrzuc_nisko_ocenione_produktu, r2_usun_recenzje_klienta, r3_jedyna_najwyzsza_ocena,
    r4_globalne_oczekujace, r5_akceptuj_z_dnia, c1_segment_sortowanie, o7_ukryta_kolumna_oplat,
    o1_najmniejsze_dostarczone_w_miesiacu, o2_najwiecej_pozycji_anulowane,
    o3_zamowienia_klienta_rozne_statusy, o4_zamowienie_z_plakatem, o5_oczekujace_zamowienia,
    i1_skrajna_faktura, i2_usun_faktury_z_dnia, p1_produkt_kategorii, p2_najszerszy_plakat,
    r6_zmiana_komentarza, r7_nowa_recenzja, c3_segmenty_i_newsletter, c4_najwiecej_recenzji,
    o6_dostarczone_powyzej_kwoty,
    # rozszerzenie z 26.11.2026 (RA-129+)
    a1_zamowienia_stanu, d1_opis_plakatu, p3_filtry_magazynu, p4_orientacja_plakatow, k1_filtry_klientow,
    c6_pierwsza_wizyta, c7_usun_klientow, i3_faktura_z_plakatem, o9_liczba_sztuk,
    o12_ukryta_kolumna_podatkow, o10_anulowane_segmentu,
]


class _Zrzut(yaml.SafeDumper):
    pass


def _napis(dumper, s):
    if len(s) > 90:
        return dumper.represent_scalar("tag:yaml.org,2002:str", s, style=">")
    return dumper.represent_scalar("tag:yaml.org,2002:str", s)


_Zrzut.add_representer(str, _napis)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zapisz", action="store_true", help="zapisz pliki YAML (domyślnie tylko podgląd)")
    args = ap.parse_args()
    wszystkie = []
    for f in RODZINY:
        s = f()
        print(f"{f.__name__:45s} {len(s)}")
        wszystkie += s
    print(f"razem: {len(wszystkie)}")
    for i, s in enumerate(wszystkie):
        sid = f"RA-{PIERWSZY_NUMER + i:02d}"
        d = s.jako_slownik(sid)
        if args.zapisz:
            (KATALOG / f"{sid}.yaml").write_text(
                yaml.dump(d, Dumper=_Zrzut, sort_keys=False, allow_unicode=True, width=100))
        else:
            print(f"  {sid} [{s.rodzina}] {s.nazwa}")


if __name__ == "__main__":
    main()
