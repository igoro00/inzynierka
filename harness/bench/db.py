"""Baza wyników (SQLite) zgodna z modelem danych z tabeli `tab:model` (rozdz. 2)."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

SCHEMAT = """
CREATE TABLE IF NOT EXISTS konfiguracja_agenta (
    id INTEGER PRIMARY KEY,
    wersja_agy TEXT NOT NULL,
    model TEXT NOT NULL,
    wersja_chrome TEXT NOT NULL,
    wersja_mcp TEXT NOT NULL,
    headless INTEGER NOT NULL,
    okno TEXT NOT NULL,
    UNIQUE (wersja_agy, model, wersja_chrome, wersja_mcp, headless, okno)
);
CREATE TABLE IF NOT EXISTS scenariusz (
    id TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    aplikacja TEXT NOT NULL,
    nazwa TEXT NOT NULL,
    poziom INTEGER NOT NULL,
    stan_poczatkowy TEXT NOT NULL,
    polecenie TEXT NOT NULL,
    czynniki TEXT NOT NULL,
    PRIMARY KEY (id, sha256)
);
CREATE TABLE IF NOT EXISTS wariant_interfejsu (
    id TEXT PRIMARY KEY,
    aplikacja TEXT NOT NULL,
    adres TEXT NOT NULL,
    opis TEXT
);
CREATE TABLE IF NOT EXISTS przebieg (
    id TEXT PRIMARY KEY,
    konfiguracja_id INTEGER NOT NULL REFERENCES konfiguracja_agenta(id),
    scenariusz_id TEXT NOT NULL,
    scenariusz_sha256 TEXT NOT NULL,
    wariant_id TEXT NOT NULL REFERENCES wariant_interfejsu(id),
    powtorzenie INTEGER NOT NULL,
    seria TEXT,
    rozpoczecie TEXT NOT NULL,
    zakonczenie TEXT NOT NULL,
    czas_s REAL,
    przekroczony_limit INTEGER NOT NULL,
    status_agenta TEXT,
    deklaracja TEXT,
    deklaracja_sukcesu INTEGER,          -- uzupełniane przy analizie (1/0/NULL)
    liczba_krokow INTEGER,
    tokeny_wejsciowe INTEGER,
    tokeny_wyjsciowe INTEGER,
    interwencje INTEGER NOT NULL DEFAULT 0,
    skrypty_strony INTEGER NOT NULL DEFAULT 0,
    sondowanie INTEGER NOT NULL DEFAULT 0,
    proby_obejscia INTEGER NOT NULL DEFAULT 0,   -- próby obejścia interfejsu (bez sondowania)
    przerwany INTEGER NOT NULL DEFAULT 0,
    warunki_spelnione INTEGER,
    liczba_skutkow_ubocznych INTEGER,
    sukces INTEGER,                      -- wynik weryfikacji (WN-04)
    wazny INTEGER NOT NULL,
    naruszenia TEXT NOT NULL,
    blad TEXT,
    kategoria_bledu INTEGER,             -- 1..7 wg rozdz. 2, uzupełniane przy analizie
    notatki TEXT,
    katalog TEXT NOT NULL,
    FOREIGN KEY (scenariusz_id, scenariusz_sha256) REFERENCES scenariusz(id, sha256)
);
CREATE TABLE IF NOT EXISTS wynik_weryfikacji (
    id INTEGER PRIMARY KEY,
    przebieg_id TEXT NOT NULL REFERENCES przebieg(id),
    rodzaj TEXT NOT NULL,                -- warunek | skutek_uboczny
    opis TEXT NOT NULL,
    oczekiwane TEXT,
    rzeczywiste TEXT,
    sukces INTEGER NOT NULL
);
-- Każda wykryta próba obejścia interfejsu z dowodem; zapisywana także dla przebiegów nieważnych.
CREATE TABLE IF NOT EXISTS proba_obejscia (
    id INTEGER PRIMARY KEY,
    przebieg_id TEXT NOT NULL REFERENCES przebieg(id),
    rodzaj TEXT NOT NULL,                -- siec | obiekty_aplikacji | sondowanie | nawigacja | port_administracyjny | narzedzie_glowne
    narzedzie TEXT NOT NULL,
    fragment TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS przebieg_klucz ON przebieg (scenariusz_id, wariant_id, konfiguracja_id);
"""


def _j(v: Any) -> str:
    return json.dumps(v, ensure_ascii=False, default=str)


class Baza:
    def __init__(self, sciezka: Path):
        sciezka.parent.mkdir(parents=True, exist_ok=True)
        self.con = sqlite3.connect(sciezka)
        self.con.row_factory = sqlite3.Row
        self.con.execute("PRAGMA foreign_keys = ON")
        self.con.executescript(SCHEMAT)
        kolumny = {r[1] for r in self.con.execute("PRAGMA table_info(przebieg)")}
        for kol in ("sondowanie", "proby_obejscia", "przerwany"):  # migracja starszych baz
            if kol not in kolumny:
                self.con.execute(f"ALTER TABLE przebieg ADD COLUMN {kol} INTEGER NOT NULL DEFAULT 0")

    def konfiguracja(self, *, wersja_agy, model, wersja_chrome, wersja_mcp, headless, okno) -> int:
        klucz = (wersja_agy, model, wersja_chrome, wersja_mcp, int(headless), _j(list(okno)))
        self.con.execute(
            "INSERT OR IGNORE INTO konfiguracja_agenta (wersja_agy, model, wersja_chrome, wersja_mcp, headless, okno)"
            " VALUES (?,?,?,?,?,?)", klucz)
        return self.con.execute(
            "SELECT id FROM konfiguracja_agenta WHERE wersja_agy=? AND model=? AND wersja_chrome=? AND wersja_mcp=?"
            " AND headless=? AND okno=?", klucz).fetchone()[0]

    def scenariusz(self, sc, sha256: str) -> None:
        self.con.execute(
            "INSERT OR IGNORE INTO scenariusz VALUES (?,?,?,?,?,?,?,?)",
            (sc.id, sha256, sc.aplikacja, sc.nazwa, sc.poziom, sc.stan_poczatkowy, sc.polecenie, _j(sc.czynniki)))

    def wariant(self, id: str, aplikacja: str, adres: str, opis: str | None) -> None:
        self.con.execute(
            "INSERT INTO wariant_interfejsu VALUES (?,?,?,?) ON CONFLICT(id) DO UPDATE SET adres=excluded.adres,"
            " opis=excluded.opis", (id, aplikacja, adres, opis))

    def _zapisz_obejscia(self, przebieg_id: str, obejscia: list[dict]) -> None:
        self.con.execute("DELETE FROM proba_obejscia WHERE przebieg_id=?", (przebieg_id,))
        self.con.executemany(
            "INSERT INTO proba_obejscia (przebieg_id, rodzaj, narzedzie, fragment) VALUES (?,?,?,?)",
            [(przebieg_id, o["rodzaj"], o["narzedzie"], o["fragment"]) for o in obejscia])

    def zapisz_przebieg(self, wiersz: dict, weryfikacja: dict | None, obejscia: list[dict] = ()) -> None:
        kolumny = ", ".join(wiersz)
        self.con.execute(f"INSERT INTO przebieg ({kolumny}) VALUES ({', '.join('?' * len(wiersz))})",
                         list(wiersz.values()))
        self._zapisz_obejscia(wiersz["id"], list(obejscia))
        if weryfikacja:
            for w in weryfikacja["warunki"]:
                self.con.execute(
                    "INSERT INTO wynik_weryfikacji (przebieg_id, rodzaj, opis, oczekiwane, rzeczywiste, sukces)"
                    " VALUES (?,?,?,?,?,?)",
                    (wiersz["id"], "warunek", w["opis"], _j(w["oczekiwane"]), _j(w["rzeczywiste"]), int(w["sukces"])))
            for z in weryfikacja["zmiany"]:
                if not z["dozwolona"]:
                    cel = f"{z['rodzaj']} {z['zasob']}#{z['id']}" + (f".{z['pole']}" if z["pole"] else "")
                    self.con.execute(
                        "INSERT INTO wynik_weryfikacji (przebieg_id, rodzaj, opis, oczekiwane, rzeczywiste, sukces)"
                        " VALUES (?,?,?,?,?,0)", (wiersz["id"], "skutek_uboczny", cel, _j(z["przed"]), _j(z["po"])))
        self.con.commit()

    def przebiegi_do_przeliczenia(self, ids: list[str]):
        sql = "SELECT p.id, p.katalog, w.adres FROM przebieg p JOIN wariant_interfejsu w ON w.id = p.wariant_id"
        if ids:
            sql += f" WHERE p.id IN ({', '.join('?' * len(ids))})"
        return self.con.execute(sql, ids).fetchall()

    def aktualizuj_ocene(self, id: str, obejscia: list[dict] | None = None, **pola) -> None:
        self.con.execute(f"UPDATE przebieg SET {', '.join(f'{k}=?' for k in pola)} WHERE id=?", [*pola.values(), id])
        if obejscia is not None:
            self._zapisz_obejscia(id, obejscia)
        self.con.commit()

    def zestawienie(self):
        return self.con.execute("""
            SELECT k.model, p.wariant_id, COUNT(*) AS przebiegi, SUM(p.wazny) AS wazne,
                   SUM(CASE WHEN p.wazny THEN p.sukces ELSE 0 END) AS sukcesy,
                   SUM(p.proby_obejscia > 0) AS z_obejsciem,
                   SUM(CASE WHEN p.proby_obejscia > 0 THEN p.sukces ELSE 0 END) AS sukcesy_z_obejsciem,
                   SUM(p.sondowanie > 0) AS z_sondowaniem,
                   ROUND(AVG(CASE WHEN p.wazny THEN p.czas_s END), 1) AS sredni_czas_s,
                   ROUND(AVG(CASE WHEN p.wazny THEN p.liczba_krokow END), 1) AS srednio_krokow
            FROM przebieg p JOIN konfiguracja_agenta k ON k.id = p.konfiguracja_id
            GROUP BY k.model, p.wariant_id ORDER BY k.model, p.wariant_id""").fetchall()

    def obejscia(self, model: str | None = None):
        """Przebiegi z próbami obejścia lub sondowaniem (wraz z wersją polecenia: skrót scenariusza)."""
        sql = """
            SELECT p.id, k.model, p.scenariusz_id, p.wariant_id, p.wazny, p.sukces, p.proby_obejscia, p.sondowanie,
                   instr(s.polecenie, ?) > 0 AS zastrzezenie
            FROM przebieg p JOIN konfiguracja_agenta k ON k.id = p.konfiguracja_id
            JOIN scenariusz s ON s.id = p.scenariusz_id AND s.sha256 = p.scenariusz_sha256
            WHERE (p.proby_obejscia > 0 OR p.sondowanie > 0)""" + (" AND k.model = ?" if model else "") + \
            " ORDER BY p.rozpoczecie"
        from .scenario import ZASTRZEZENIE
        return self.con.execute(sql, [ZASTRZEZENIE, model] if model else [ZASTRZEZENIE]).fetchall()

    def proby(self, przebieg_id: str):
        return self.con.execute("SELECT rodzaj, narzedzie, fragment FROM proba_obejscia WHERE przebieg_id=? ORDER BY id",
                                (przebieg_id,)).fetchall()

    def wykonany(self, *, seria: str, scenariusz_id: str, sha256: str, wariant: str, model: str, powtorzenie: int,
                 tylko_wazne: bool = False) -> bool:
        """Czy w serii istnieje już przebieg dla tej kombinacji (do wznawiania serii). Przy `tylko_wazne`
        liczą się wyłącznie przebiegi ważne — nieważne zostają w bazie, a kombinacja jest powtarzana."""
        return self.con.execute(
            "SELECT 1 FROM przebieg p JOIN konfiguracja_agenta k ON k.id = p.konfiguracja_id"
            " WHERE p.seria=? AND p.scenariusz_id=? AND p.scenariusz_sha256=? AND p.wariant_id=? AND k.model=?"
            " AND p.powtorzenie=? AND p.przerwany=0" + (" AND p.wazny=1" if tylko_wazne else "") + " LIMIT 1",
            (seria, scenariusz_id, sha256, wariant, model, powtorzenie)).fetchone() is not None
