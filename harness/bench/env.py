"""Klienci środowiska: port administracyjny serwera danych i publiczne API aplikacji
(to drugie wyłącznie do rozwiązań referencyjnych przy sprawdzaniu poprawności scenariuszy)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from .scenario import OpAktualizuj, OpUsun, OpUtworz, Operacja
from .verifier import Stan, kolekcja, pasuje_filtr


class BladSrodowiska(RuntimeError):
    pass


def _http(metoda: str, url: str, dane: Any = None, timeout: float = 30) -> Any:
    tresc = None if dane is None else json.dumps(dane).encode()
    req = urllib.request.Request(url, data=tresc, method=metoda)
    if tresc is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as odp:
            surowe = odp.read()
            return json.loads(surowe) if surowe else None
    except urllib.error.HTTPError as e:
        raise BladSrodowiska(f"{metoda} {url}: HTTP {e.code} {e.read()[:300]!r}") from e
    except urllib.error.URLError as e:
        raise BladSrodowiska(f"{metoda} {url}: {e.reason} — czy środowisko jest uruchomione?") from e


class Admin:
    def __init__(self, url: str):
        self.url = url.rstrip("/")

    def zdrowie(self) -> dict:
        return _http("GET", f"{self.url}/health")

    def reset(self, stan: str) -> dict:
        return _http("POST", f"{self.url}/reset?seed={stan}")

    def migawka(self) -> Stan:
        return _http("GET", f"{self.url}/snapshot")["data"]

    def dziennik(self) -> list[dict]:
        return _http("GET", f"{self.url}/log")["entries"]


class Api:
    """Publiczne API ra-data-simple-rest (za proxy wariantu: <adres>/api)."""

    def __init__(self, url: str):
        self.url = url.rstrip("/")

    def aktualizuj(self, zasob: str, rid: Any, pola: dict) -> dict:
        return _http("PUT", f"{self.url}/{zasob}/{rid}", {"id": rid, **pola})

    def utworz(self, zasob: str, pola: dict) -> dict:
        return _http("POST", f"{self.url}/{zasob}", pola)

    def usun(self, zasob: str, rid: Any) -> dict:
        return _http("DELETE", f"{self.url}/{zasob}/{rid}")


def _wybierz(stan: Stan, zasob: str, filtr: dict, wszystkie: bool) -> list[dict]:
    wybrane = [r for r in kolekcja(stan, zasob) if pasuje_filtr(r, filtr)]
    if not wybrane:
        raise BladSrodowiska(f"rozwiązanie referencyjne: brak rekordów {zasob}{filtr}")
    if not wszystkie and len(wybrane) != 1:
        raise BladSrodowiska(
            f"rozwiązanie referencyjne: filtr {zasob}{filtr} wskazuje {len(wybrane)} rekordów (oczekiwano 1)"
        )
    return wybrane


def zastosuj_rozwiazanie(ops: list[Operacja], admin: Admin, api: Api) -> None:
    """Wykonuje rozwiązanie referencyjne bezpośrednio przez API (kolejno, na bieżącym stanie)."""
    for op in ops:
        stan = admin.migawka()
        if isinstance(op, OpAktualizuj):
            c = op.aktualizuj
            for r in _wybierz(stan, c.zasob, c.filtr, c.wszystkie):
                api.aktualizuj(c.zasob, r["id"], c.pola)
        elif isinstance(op, OpUtworz):
            api.utworz(op.utworz.zasob, op.utworz.pola)
        elif isinstance(op, OpUsun):
            c = op.usun
            for r in _wybierz(stan, c.zasob, c.filtr, c.wszystkie):
                api.usun(c.zasob, r["id"])
        else:  # pragma: no cover
            raise TypeError(op)
