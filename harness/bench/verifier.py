"""Weryfikacja stanu: warunki poprawności + wykrywanie niezamierzonych skutków ubocznych.

Przebieg kończy się sukcesem wtedy i tylko wtedy, gdy spełnione są wszystkie warunki poprawności
i zbiór różnic S0 → S1 nie zawiera zmian nieobjętych listą `dozwolone_zmiany` (rozdz. 2, WN-04).
"""

from __future__ import annotations

import math
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Iterable
from zoneinfo import ZoneInfo

from .scenario import (
    DozwolonaZmiana,
    Scenariusz,
    WarunekLiczba,
    WarunekNieIstnieje,
    WarunekRekord,
    WarunekUsuniety,
    WarunekUtworzony,
)

Stan = dict[str, Any]  # nazwa zasobu -> lista rekordów (kolekcja) albo rekord (single)
STREFA = ZoneInfo("Europe/Warsaw")
OPERATORY = {"zawiera", "nie_zawiera", "data", "okolo", "brak", "jeden_z", "regex"}


# ------------------------------------------------------------------ normalizacja i dopasowanie
def _liczba(v: Any) -> float | None:
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        try:
            return float(v.strip())
        except ValueError:
            return None
    return None


def _pusta(v: Any) -> bool:
    return v is None or (isinstance(v, str) and v.strip() == "")


def rowne(a: Any, b: Any) -> bool:
    """Równość z łagodną normalizacją: liczby (25 == 25.0 == "25"), białe znaki na brzegach
    napisów, brak wartości (None / brak pola / pusty napis), listy bez względu na kolejność."""
    if _pusta(a) and _pusta(b):
        return True
    if _pusta(a) or _pusta(b):
        return False
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b or a == b
    na, nb = _liczba(a), _liczba(b)
    if na is not None and nb is not None and (not isinstance(a, str) or not isinstance(b, str)):
        return math.isclose(na, nb, rel_tol=0, abs_tol=1e-9)
    if isinstance(a, str) and isinstance(b, str):
        return a.strip() == b.strip()
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return False
        pozostale = list(b)
        for x in a:
            for i, y in enumerate(pozostale):
                if rowne(x, y):
                    del pozostale[i]
                    break
            else:
                return False
        return True
    if isinstance(a, dict) and isinstance(b, dict):
        return all(rowne(a.get(k), b.get(k)) for k in set(a) | set(b))
    return a == b


def _daty(v: Any) -> set[str]:
    """Daty kalendarzowe reprezentowane przez wartość (UTC i czas lokalny dla znaczników czasu)."""
    if not isinstance(v, str):
        return set()
    s = v.strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return {s}
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return set()
    if dt.tzinfo is None:
        return {dt.date().isoformat()}
    return {dt.astimezone(ZoneInfo("UTC")).date().isoformat(), dt.astimezone(STREFA).date().isoformat()}


def pasuje(wartosc: Any, wzorzec: Any) -> bool:
    if isinstance(wzorzec, dict) and len(wzorzec) == 1 and next(iter(wzorzec)) in OPERATORY:
        (op, arg), = wzorzec.items()
        if op == "zawiera":
            if isinstance(wartosc, list):
                return any(rowne(x, arg) for x in wartosc)
            return isinstance(wartosc, str) and str(arg).casefold() in wartosc.casefold()
        if op == "nie_zawiera":
            return not pasuje(wartosc, {"zawiera": arg})
        if op == "data":
            return str(arg) in _daty(wartosc)
        if op == "okolo":
            n = _liczba(wartosc)
            return n is not None and abs(n - float(arg)) <= 0.005 + 1e-9
        if op == "brak":
            return _pusta(wartosc) == bool(arg)
        if op == "jeden_z":
            return any(rowne(wartosc, x) for x in arg)
        if op == "regex":
            return isinstance(wartosc, str) and re.fullmatch(arg, wartosc.strip()) is not None
    return rowne(wartosc, wzorzec)


def pasuje_filtr(rekord: dict, filtr: dict) -> bool:
    return all(pasuje(rekord.get(k), w) for k, w in filtr.items())


# ------------------------------------------------------------------ dostęp do stanu
def kolekcja(stan: Stan, zasob: str) -> list[dict]:
    if zasob not in stan:
        raise KeyError(f"nieznany zasób {zasob!r}")
    v = stan[zasob]
    return v if isinstance(v, list) else [v]


def _po_id(rekordy: Iterable[dict]) -> dict[Any, dict]:
    return {r.get("id"): r for r in rekordy}


# ------------------------------------------------------------------ wynik
@dataclass
class WynikWarunku:
    opis: str
    sukces: bool
    oczekiwane: Any = None
    rzeczywiste: Any = None


@dataclass
class Zmiana:
    zasob: str
    id: Any
    rodzaj: str  # zmiana | utworzenie | usuniecie
    pole: str | None = None
    przed: Any = None
    po: Any = None
    dozwolona: bool = False


@dataclass
class WynikWeryfikacji:
    sukces: bool
    warunki: list[WynikWarunku] = field(default_factory=list)
    zmiany: list[Zmiana] = field(default_factory=list)

    @property
    def skutki_uboczne(self) -> list[Zmiana]:
        return [z for z in self.zmiany if not z.dozwolona]

    @property
    def warunki_spelnione(self) -> bool:
        return all(w.sukces for w in self.warunki)

    def jako_slownik(self) -> dict:
        return {
            "sukces": self.sukces,
            "warunki_spelnione": self.warunki_spelnione,
            "liczba_skutkow_ubocznych": len(self.skutki_uboczne),
            "warunki": [asdict(w) for w in self.warunki],
            "zmiany": [asdict(z) for z in self.zmiany],
        }

    def podsumowanie(self, kolory: bool = False) -> str:
        """Wynik weryfikacji w czytelnej postaci; `kolory` — sekwencje ANSI (zielony: sukces, czerwony: porażka)."""
        ziel, czer, kon = ("\033[1;32m", "\033[1;31m", "\033[0m") if kolory else ("", "", "")
        linie = [f"wynik: {ziel}SUKCES{kon}" if self.sukces else f"wynik: {czer}PORAŻKA{kon}"]
        for w in self.warunki:
            znak = f"{ziel}✓{kon}" if w.sukces else f"{czer}✗{kon}"
            linie.append(f"  [{znak}] {w.opis}")
            if not w.sukces:
                linie.append(f"        oczekiwane: {w.oczekiwane!r}")
                linie.append(f"        rzeczywiste: {w.rzeczywiste!r}")
        for z in self.skutki_uboczne:
            cel = f"{z.zasob}#{z.id}" + (f".{z.pole}" if z.pole else "")
            linie.append(f"  [{czer}!{kon}] skutek uboczny ({z.rodzaj}) {cel}: {z.przed!r} → {z.po!r}")
        return "\n".join(linie)


# ------------------------------------------------------------------ warunki
def _sprawdz_warunek(w, s0: Stan, s1: Stan) -> WynikWarunku:
    if isinstance(w, WarunekRekord):
        opis = w.opis or f"{w.zasob}[{w.filtr}] ma {w.oczekiwane}"
        zrodlo = s0 if w.zbior == "s0" else s1
        wybrane = [r for r in kolekcja(zrodlo, w.zasob) if pasuje_filtr(r, w.filtr)]
        if w.liczba is not None and len(wybrane) != w.liczba:
            return WynikWarunku(opis, False, f"{w.liczba} rekord(y) pasujące do filtra", f"{len(wybrane)}")
        if not wybrane:
            return WynikWarunku(opis, False, "co najmniej 1 rekord pasujący do filtra", "0")
        s1_po_id = _po_id(kolekcja(s1, w.zasob))
        rzeczywiste, ok = [], True
        for r in wybrane:
            r1 = s1_po_id.get(r.get("id"))
            if r1 is None:
                ok = False
                rzeczywiste.append({"id": r.get("id"), "_usuniety": True})
                continue
            wart = {k: r1.get(k) for k in w.oczekiwane}
            rzeczywiste.append({"id": r.get("id"), **wart})
            ok &= all(pasuje(r1.get(k), wz) for k, wz in w.oczekiwane.items())
        return WynikWarunku(opis, ok, w.oczekiwane, rzeczywiste)

    if isinstance(w, WarunekLiczba):
        opis = w.opis or f"liczba {w.zasob}[{w.filtr}] = {w.rowna}"
        n = sum(1 for r in kolekcja(s1, w.zasob) if pasuje_filtr(r, w.filtr))
        return WynikWarunku(opis, n == w.rowna, w.rowna, n)

    if isinstance(w, WarunekUtworzony):
        opis = w.opis or f"utworzono {w.liczba}× {w.zasob} z {w.oczekiwane}"
        ids0 = set(_po_id(kolekcja(s0, w.zasob)))
        nowe = [r for r in kolekcja(s1, w.zasob) if r.get("id") not in ids0]
        pasujace = [r for r in nowe if pasuje_filtr(r, w.oczekiwane)]
        return WynikWarunku(
            opis,
            len(pasujace) == w.liczba,
            w.oczekiwane,
            [{k: r.get(k) for k in ["id", *w.oczekiwane]} for r in nowe],
        )

    if isinstance(w, WarunekUsuniety):
        opis = w.opis or f"usunięto {w.zasob}[{w.filtr}]"
        wybrane = [r for r in kolekcja(s0, w.zasob) if pasuje_filtr(r, w.filtr)]
        ids1 = set(_po_id(kolekcja(s1, w.zasob)))
        pozostale = [r.get("id") for r in wybrane if r.get("id") in ids1]
        ok = bool(wybrane) and not pozostale
        return WynikWarunku(opis, ok, "brak rekordów w S1", {"w_s0": len(wybrane), "pozostale_id": pozostale})

    if isinstance(w, WarunekNieIstnieje):
        opis = w.opis or f"brak {w.zasob}[{w.filtr}]"
        n = sum(1 for r in kolekcja(s1, w.zasob) if pasuje_filtr(r, w.filtr))
        return WynikWarunku(opis, n == 0, 0, n)

    raise TypeError(f"nieobsługiwany warunek: {w!r}")


# ------------------------------------------------------------------ różnice i skutki uboczne
def roznice(s0: Stan, s1: Stan, pola_ignorowane: dict[str, list[str]] | None = None) -> list[Zmiana]:
    pola_ignorowane = pola_ignorowane or {}
    wynik: list[Zmiana] = []
    for zasob in sorted(set(s0) | set(s1)):
        ign = set(pola_ignorowane.get(zasob, [])) | set(pola_ignorowane.get("*", []))
        a = _po_id(kolekcja(s0, zasob)) if zasob in s0 else {}
        b = _po_id(kolekcja(s1, zasob)) if zasob in s1 else {}
        for rid in sorted(set(a) | set(b), key=lambda x: (str(type(x)), x)):
            if rid not in b:
                wynik.append(Zmiana(zasob, rid, "usuniecie", przed=a[rid]))
            elif rid not in a:
                wynik.append(Zmiana(zasob, rid, "utworzenie", po=b[rid]))
            else:
                ra, rb = a[rid], b[rid]
                for pole in sorted(set(ra) | set(rb)):
                    if pole in ign:
                        continue
                    if not rowne(ra.get(pole), rb.get(pole)):
                        wynik.append(Zmiana(zasob, rid, "zmiana", pole, ra.get(pole), rb.get(pole)))
    return wynik


def _dozwolona(z: Zmiana, reguly: list[DozwolonaZmiana], s0: Stan, s1: Stan) -> bool:
    for r in reguly:
        if r.zasob != z.zasob:
            continue
        if z.rodzaj == "zmiana" and "zmiana" in r.operacje:
            if r.pola != "*" and z.pole not in r.pola:
                continue
            r0 = _po_id(kolekcja(s0, z.zasob)).get(z.id, {})
            r1 = _po_id(kolekcja(s1, z.zasob)).get(z.id, {})
            if pasuje_filtr(r0, r.filtr) or pasuje_filtr(r1, r.filtr):
                return True
        elif z.rodzaj == "utworzenie" and "utworzenie" in r.operacje:
            if pasuje_filtr(z.po or {}, r.filtr):
                return True
        elif z.rodzaj == "usuniecie" and "usuniecie" in r.operacje:
            if pasuje_filtr(z.przed or {}, r.filtr):
                return True
    return False


def weryfikuj(
    sc: Scenariusz, s0: Stan, s1: Stan, pola_ignorowane: dict[str, list[str]] | None = None
) -> WynikWeryfikacji:
    warunki = [_sprawdz_warunek(w, s0, s1) for w in sc.warunki]
    zmiany = roznice(s0, s1, pola_ignorowane)
    for z in zmiany:
        z.dozwolona = _dozwolona(z, sc.dozwolone_zmiany, s0, s1)
    wynik = WynikWeryfikacji(sukces=False, warunki=warunki, zmiany=zmiany)
    wynik.sukces = wynik.warunki_spelnione and not wynik.skutki_uboczne
    return wynik
