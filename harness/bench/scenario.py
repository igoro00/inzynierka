"""Format scenariusza testowego (YAML) i jego sprawdzanie schematem.

Klucze są po polsku, zgodnie z listingiem `lst:scenariusz` w rozdz. 2 pracy.
Polecenie dla agenta jest po angielsku; znacznik `{adres}` zastępowany jest adresem wariantu.
"""

from __future__ import annotations

import re

import hashlib
from pathlib import Path
from typing import Annotated, Any, Literal, Union

import yaml
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, field_validator, model_validator

Rekord = dict[str, Any]
# Wartość w filtrze/oczekiwaniach: skalar (porównanie z normalizacją) albo operator, np.
# {zawiera: "collector"}, {nie_zawiera: x}, {data: "1990-05-17"}, {okolo: 25.5}, {brak: true}.
Wartosc = Any

# Jednakowe zastrzeżenie kończące każde polecenie (decyzja z 9.11.2026): mocny model obchodził
# interfejs, sięgając do wewnętrznych obiektów aplikacji. Zastrzeżenie nie zdradza sposobu wykonania
# zadania i jest identyczne dla wszystkich wariantów; próby obejścia nadal są wykrywane i rejestrowane.
ZASTRZEZENIE = (
    "Use only the web interface, as a human user would; "
    "do not run scripts that read or modify the application's data directly."
)


class _Baza(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


# ------------------------------------------------------------------ warunki poprawności
class WarunekRekord(_Baza):
    """Rekordy wybrane filtrem mają mieć oczekiwane wartości pól w stanie S1.

    `zbior` określa, w którym stanie stosowany jest filtr: `s1` (domyślnie — rekord identyfikowany
    po stanie końcowym) albo `s0` (np. „wszystkie zamówienia klienta X, które były w statusie
    ordered” — wybór po stanie początkowym, ocena w stanie końcowym).
    """

    typ: Literal["rekord"] = "rekord"
    zasob: str
    filtr: dict[str, Wartosc]
    oczekiwane: dict[str, Wartosc]
    zbior: Literal["s0", "s1"] = "s1"
    liczba: int | None = 1  # oczekiwana liczba wybranych rekordów; None = dowolna ≥ 1
    opis: str | None = None


class WarunekLiczba(_Baza):
    typ: Literal["liczba"]
    zasob: str
    filtr: dict[str, Wartosc] = Field(default_factory=dict)
    rowna: int
    opis: str | None = None


class WarunekUtworzony(_Baza):
    """W S1 istnieje `liczba` nowych rekordów (id nieobecne w S0) o oczekiwanych polach."""

    typ: Literal["utworzony"]
    zasob: str
    oczekiwane: dict[str, Wartosc]
    liczba: int = 1
    opis: str | None = None


class WarunekUsuniety(_Baza):
    """Wszystkie rekordy wybrane filtrem w S0 nie istnieją w S1."""

    typ: Literal["usuniety"]
    zasob: str
    filtr: dict[str, Wartosc]
    opis: str | None = None


class WarunekNieIstnieje(_Baza):
    typ: Literal["nie_istnieje"]
    zasob: str
    filtr: dict[str, Wartosc]
    opis: str | None = None


def _domyslny_typ(v: Any) -> Any:
    if isinstance(v, dict) and "typ" not in v:
        return {"typ": "rekord", **v}
    return v


Warunek = Annotated[
    Union[WarunekRekord, WarunekLiczba, WarunekUtworzony, WarunekUsuniety, WarunekNieIstnieje],
    Field(discriminator="typ"),
    BeforeValidator(_domyslny_typ),
]


# ------------------------------------------------------------------ dozwolone zmiany
class DozwolonaZmiana(_Baza):
    """Zmiana objęta tą regułą nie jest skutkiem ubocznym.

    - `zmiana`: zmiana pól `pola` (lub dowolnych, gdy `pola: "*"`) w rekordach pasujących do filtra
      w S0 lub w S1,
    - `utworzenie`: nowy rekord pasujący do filtra (w S1),
    - `usuniecie`: usunięty rekord pasujący do filtra (w S0).
    """

    zasob: str
    filtr: dict[str, Wartosc] = Field(default_factory=dict)
    pola: list[str] | Literal["*"] = "*"
    operacje: list[Literal["zmiana", "utworzenie", "usuniecie"]] = Field(
        default_factory=lambda: ["zmiana"]
    )


# ------------------------------------------------------------------ rozwiązanie referencyjne
class CelAktualizacji(_Baza):
    zasob: str
    filtr: dict[str, Wartosc]
    pola: dict[str, Any]
    wszystkie: bool = False  # False: filtr musi wskazać dokładnie jeden rekord


class CelUtworzenia(_Baza):
    zasob: str
    pola: dict[str, Any]


class CelUsuniecia(_Baza):
    zasob: str
    filtr: dict[str, Wartosc]
    wszystkie: bool = False


class OpAktualizuj(_Baza):
    aktualizuj: CelAktualizacji


class OpUtworz(_Baza):
    utworz: CelUtworzenia


class OpUsun(_Baza):
    usun: CelUsuniecia


Operacja = Union[OpAktualizuj, OpUtworz, OpUsun]


# ------------------------------------------------------------------ scenariusz
class Scenariusz(_Baza):
    id: str
    nazwa: str
    aplikacja: str
    poziom: Literal[1, 2, 3]
    stan_poczatkowy: str
    czynniki: list[str] = Field(default_factory=list)
    polecenie: str
    limit_czasu_s: int = 600
    warunki: list[Warunek] = Field(min_length=1)
    dozwolone_zmiany: list[DozwolonaZmiana] = Field(default_factory=list)
    rozwiazanie_referencyjne: list[Operacja] = Field(min_length=1)
    uwagi: str | None = None

    @field_validator("polecenie")
    @classmethod
    def _polecenie_z_adresem(cls, v: str) -> str:
        if "{adres}" not in v:
            raise ValueError("polecenie musi zawierać znacznik {adres}")
        v = " ".join(v.split())
        if not v.endswith(ZASTRZEZENIE):
            raise ValueError(f"polecenie musi kończyć się zastrzeżeniem: {ZASTRZEZENIE!r}")
        return v

    @model_validator(mode="after")
    def _zgodnosc(self) -> "Scenariusz":
        if self.limit_czasu_s < 30:
            raise ValueError("limit_czasu_s musi wynosić co najmniej 30 s")
        return self

    def polecenie_dla(self, adres: str) -> str:
        return self.polecenie.replace("{adres}", adres)


class ZaladowanyScenariusz(BaseModel):
    scenariusz: Scenariusz
    sciezka: Path
    sha256: str


def wczytaj(sciezka: Path) -> ZaladowanyScenariusz:
    surowe = sciezka.read_bytes()
    dane = yaml.safe_load(surowe)
    sc = Scenariusz.model_validate(dane)
    if sc.id != sciezka.stem:
        raise ValueError(f"{sciezka}: id {sc.id!r} różni się od nazwy pliku")
    return ZaladowanyScenariusz(scenariusz=sc, sciezka=sciezka, sha256=hashlib.sha256(surowe).hexdigest())


def wczytaj_wszystkie(katalog: Path) -> list[ZaladowanyScenariusz]:
    def _klucz(p: Path):  # kolejność naturalna: RA-99 przed RA-100
        return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", p.stem)]

    wyniki = [wczytaj(p) for p in sorted(katalog.rglob("*.yaml"), key=_klucz)]
    ids = [w.scenariusz.id for w in wyniki]
    duplikaty = {i for i in ids if ids.count(i) > 1}
    if duplikaty:
        raise ValueError(f"zduplikowane identyfikatory scenariuszy: {sorted(duplikaty)}")
    return wyniki


def znajdz(katalog: Path, scenariusz_id: str) -> ZaladowanyScenariusz:
    for p in katalog.rglob(f"{scenariusz_id}.yaml"):
        return wczytaj(p)
    raise FileNotFoundError(f"nie znaleziono scenariusza {scenariusz_id} w {katalog}")
