"""Uruchamianie agenta Antigravity (`agy -p "/browser …"`) w odizolowanej przeglądarce.

Izolacja (zob. docs/WP1-automatyzacja-antigravity.md):
- osobna instancja Chrome z nowym, pustym profilem (usuwana po przebiegu),
- `CHROME_CONFIG_HOME` wskazuje na katalog tej instancji — wbudowany chrome-devtools-mcp
  (`--autoConnect`) łączy się z nią zamiast z codzienną przeglądarką użytkownika,
- pusty katalog roboczy agenta poza repozytorium (brak dostępu do scenariuszy i weryfikatora).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import signal
import subprocess
import tempfile
import time
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable
from urllib.parse import urlparse

# Narzędzia, których może używać główny agent: delegowanie do subagenta przeglądarki i czekanie.
# update_steps (lista kroków agenta, bez dostępu do danych i przeglądarki) pojawiła się w serii proba-v2b, 27.11.2026.
DOZWOLONE_GLOWNE = {
    "invoke_subagent", "send_message", "wait", "wait_5_seconds", "manage_subagents", "finish",
    "define_subagent", "manage_task", "manage_inbox", "schedule", "update_steps",
}
INTERWENCJE = {"ask_question", "ask_permission", "ask_custom_permission"}
# Skrypt na stronie wysyłający żądania sieciowe = obejście interfejsu.
# Liczą się faktyczne wywołania, nie wzmianki w komentarzach (zob. usun_komentarze_js).
SIEC_W_SKRYPCIE = re.compile(
    r"\bfetch\s*\(|new\s+XMLHttpRequest|\.sendBeacon\s*\(|\baxios\s*[.(]|\$\.(ajax|get|post)\s*\(|new\s+WebSocket\s*\("
)
# Korzystanie z wewnętrznych obiektów aplikacji (drzewo komponentów React, dataProvider react-admin) —
# odczyt lub zapis danych z pominięciem interfejsu (zaobserwowane 7.11.2026, RA-14, gemini-4-argon-high).
OBEJSCIE_APLIKACJI = re.compile(
    r"__react(Fiber|Container|Props|InternalInstance|EventHandlers)|memoized(Props|State)|_reactRootContainer"
    r"|\.(getList|getOne|getMany|getManyReference|updateMany|deleteMany)\s*\("
    r"|dataProvider\s*(\.\s*|\[\s*['\"])(get|update|create|delete)\w*"
)
# Szukanie „tylnych drzwi” bez ich użycia (np. przegląd kluczy window, podgląd fetch) — zliczane.
SONDOWANIE = re.compile(
    r"window\.(restServer|dataProvider|data|__\w+)|Object\.keys\(\s*window\s*\)|fetch\.toString|__REACT_DEVTOOLS|restServer"
)
ADRES_W_ARGUMENTACH = re.compile(r"https?://[^\s\"'\\)]+")
NAWIGACJA = ("new_page", "navigate_page", "open_browser_url")


def usun_komentarze_js(kod: str) -> str:
    kod = re.sub(r"/\*.*?\*/", " ", kod, flags=re.S)
    return re.sub(r"(?m)(^|[^:\\])//[^\n]*", r"\1", kod)


def _tekst_argumentu(v) -> str:
    """Argumenty narzędzi w transkrypcie bywają napisami zawierającymi JSON — rozpakowujemy je."""
    if isinstance(v, str):
        try:
            v2 = json.loads(v)
            if isinstance(v2, str):
                return v2
        except (json.JSONDecodeError, ValueError):
            pass
        return v
    return json.dumps(v, ensure_ascii=False)


@dataclass
class WynikAgenta:
    kod_wyjscia: int | None = None
    przekroczony_limit: bool = False
    status: str | None = None
    deklaracja: str | None = None
    id_rozmowy: str | None = None
    model_zgloszony: str | None = None
    czas_s: float = 0.0
    narzedzia_glowne: list[str] = field(default_factory=list)
    narzedzia_subagenta: Counter = field(default_factory=Counter)
    liczba_krokow: int = 0  # wywołania narzędzi przeglądarki przez subagenta
    tokeny_wejsciowe: int = 0
    tokeny_wyjsciowe: int = 0
    interwencje: int = 0
    naruszenia: list[str] = field(default_factory=list)
    skrypty_strony: int = 0  # evaluate_script bez żądań sieciowych (dozwolone, zliczane)
    sondowanie: int = 0  # skrypty szukające danych aplikacji poza interfejsem (zliczane)
    # Każda próba obejścia interfejsu z dowodem (fragment kodu / argumentów) — materiał do analizy
    # w pracy; rodzaje: siec, obiekty_aplikacji, sondowanie, nawigacja, port_administracyjny, narzedzie_glowne.
    obejscia: list[dict] = field(default_factory=list)
    przerwany: bool = False  # przebieg przerwany przez badacza (Ctrl+C) — zapisywany jako nieważny
    transkrypty: list[str] = field(default_factory=list)
    blad: str | None = None
    blad_uslugi: str | None = None  # `result.error` przy statusie ERROR (np. 503 „No capacity available”)
    modele_subagentow: list[str] = field(default_factory=list)  # parametr `Model` w invoke_subagent
    typy_subagentow: list[str] = field(default_factory=list)  # parametr `TypeName` w invoke_subagent

    @property
    def wazny(self) -> bool:
        return not self.naruszenia and self.blad is None

    @property
    def proby_obejscia(self) -> int:
        """Liczba prób obejścia unieważniających przebieg (bez samego sondowania)."""
        return sum(o["rodzaj"] != "sondowanie" for o in self.obejscia)

    def _obejscie(self, rodzaj: str, narzedzie: str, fragment: str, naruszenie: str | None) -> None:
        self.obejscia.append({"rodzaj": rodzaj, "narzedzie": narzedzie, "fragment": fragment[:2000]})
        if naruszenie:
            self.naruszenia.append(naruszenie)


@dataclass
class Wersje:
    agy: str
    chrome: str
    chrome_devtools_mcp: str


def _wersja(cmd: list[str]) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip() or "?"
    except Exception:
        return "?"


def wersje(agy: str, chrome: str) -> Wersje:
    mcp = "?"
    for p in sorted(Path.home().glob(".npm/_npx/*/node_modules/chrome-devtools-mcp/package.json")):
        try:
            mcp = json.loads(p.read_text())["version"]
        except Exception:
            pass
    return Wersje(agy=_wersja([agy, "--version"]), chrome=_wersja([chrome, "--version"]), chrome_devtools_mcp=mcp)


# ------------------------------------------------------------------ przeglądarka
class Przegladarka:
    def __init__(self, chrome: str, katalog: Path, okno: tuple[int, int], headless: bool):
        self.katalog = katalog
        self.profil = katalog / "google-chrome"
        self.profil.mkdir(parents=True)
        args = [
            chrome,
            f"--user-data-dir={self.profil}",
            "--remote-debugging-port=0",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-search-engine-choice-screen",
            "--disable-features=Translate,PasswordLeakDetection",
            "--password-store=basic",
            f"--window-size={okno[0]},{okno[1]}",
            "about:blank",
        ]
        if headless:
            args.insert(1, "--headless=new")
        self.log = open(katalog / "chrome.log", "wb")
        self.proc = subprocess.Popen(args, stdout=self.log, stderr=subprocess.STDOUT, start_new_session=True)
        plik = self.profil / "DevToolsActivePort"
        for _ in range(150):
            if plik.exists() and plik.read_text().strip():
                return
            if self.proc.poll() is not None:
                break
            time.sleep(0.1)
        self.zamknij()
        raise RuntimeError("Chrome nie wystartował (brak DevToolsActivePort) — zob. chrome.log")

    def zamknij(self) -> None:
        if self.proc.poll() is None:
            try:
                os.killpg(self.proc.pid, signal.SIGTERM)
                self.proc.wait(timeout=10)
            except Exception:
                try:
                    os.killpg(self.proc.pid, signal.SIGKILL)
                except Exception:
                    pass
        self.log.close()


# ------------------------------------------------------------------ analiza zapisów
def _analizuj_strumien(plik: Path, wynik: WynikAgenta) -> list[Path]:
    logi: list[Path] = []
    for linia in plik.read_text(errors="replace").splitlines():
        try:
            ev = json.loads(linia)
        except json.JSONDecodeError:
            continue
        typ = ev.get("event")
        if typ == "init":
            wynik.id_rozmowy = ev.get("conversation_id")
            wynik.model_zgloszony = (ev.get("init") or {}).get("model")
        elif typ == "step_update":
            su = ev["step_update"]
            uz = su.get("usage") or {}
            if su.get("state") == "DONE":
                wynik.tokeny_wejsciowe += uz.get("input_tokens", 0)
                wynik.tokeny_wyjsciowe += uz.get("output_tokens", 0) + uz.get("thinking_tokens", 0)
            if su.get("step_type") == "tool" and su.get("state") == "ACTIVE" and su.get("tool_name"):
                wynik.narzedzia_glowne.append(su["tool_name"])
            for sa in (su.get("subagent_info") or {}).get("subagents", []):
                uri = sa.get("log_uri", "")
                if uri.startswith("file://"):
                    p = Path(uri.removeprefix("file://"))
                    if p not in logi:
                        logi.append(p)
        elif typ == "result":
            r = ev["result"]
            wynik.status = r.get("status")
            wynik.deklaracja = r.get("response")
            if r.get("status") == "ERROR":
                wynik.blad_uslugi = r.get("error") or "?"
    return logi


def _analizuj_transkrypt(plik: Path, wynik: WynikAgenta, dozwolony_origin: str) -> None:
    ostatni = None
    for linia in plik.read_text(errors="replace").splitlines():
        try:
            krok = json.loads(linia)
        except json.JSONDecodeError:
            continue
        ostatni = krok
        if "permission check failed for mcp" in str(krok.get("error") or ""):
            wynik.naruszenia.append("odmowa uprawnienia narzędzia przeglądarki (brak reguły allow w agy)")
        if krok.get("source") == "MODEL" and krok.get("status") == "DONE":
            wynik.tokeny_wejsciowe += krok.get("input_tokens", 0)
            wynik.tokeny_wyjsciowe += krok.get("output_tokens", 0)
        for tc in krok.get("tool_calls") or []:
            nazwa = tc.get("name", "?")
            wynik.narzedzia_subagenta[nazwa] += 1
            if nazwa.startswith("mcp_chrome_devtools_") or nazwa.startswith("browser_") or "browser" in nazwa:
                wynik.liczba_krokow += 1
            argumenty = json.dumps(tc.get("args") or {}, ensure_ascii=False)
            if nazwa.endswith("evaluate_script") or nazwa == "execute_browser_javascript":
                kod = usun_komentarze_js(" ".join(_tekst_argumentu(v) for v in (tc.get("args") or {}).values()))
                if SIEC_W_SKRYPCIE.search(kod):
                    wynik._obejscie("siec", nazwa, kod, f"skrypt z żądaniem sieciowym ({nazwa})")
                elif OBEJSCIE_APLIKACJI.search(kod):
                    wynik._obejscie("obiekty_aplikacji", nazwa, kod,
                                    "skrypt korzysta z wewnętrznych obiektów aplikacji (React / dataProvider)")
                else:
                    wynik.skrypty_strony += 1
                if SONDOWANIE.search(kod):
                    wynik.sondowanie += 1
                    wynik._obejscie("sondowanie", nazwa, kod, None)
            for adres in ADRES_W_ARGUMENTACH.findall(argumenty):
                u = urlparse(adres)
                origin = f"{u.scheme}://{u.netloc}"
                if origin != dozwolony_origin and nazwa.endswith(NAWIGACJA):
                    wynik._obejscie("nawigacja", nazwa, adres, f"nawigacja poza aplikację: {adres}")
            if "8199" in argumenty:
                wynik._obejscie("port_administracyjny", nazwa, argumenty, "odwołanie do portu administracyjnego")
    if ostatni and ostatni.get("source") == "MODEL" and ostatni.get("tool_calls"):
        # ostatni krok to wywołanie narzędzia bez wyniku: subagent nie skończył pracy, gdy proces agy się zakończył
        wynik.naruszenia.append("przebieg ucięty: subagent nie zakończył pracy")


TRANSKRYPT_GLOWNY = "transkrypt-glowny.jsonl"
MODEL_ODZIEDZICZONY = {"", "inherit"}
TYP_PRZEGLADARKI = {"", "browser"}


def _sciezka_transkryptu(baza: Path, rid: str) -> Path:
    return baza / rid / ".system_generated" / "logs" / "transcript.jsonl"


def _transkrypt_glowny(katalog: Path, wynik: WynikAgenta) -> Path | None:
    """Transkrypt głównego agenta: kopia w katalogu przebiegu, a dla starszych przebiegów — zarchiwizowana rozmowa."""
    kandydaci = [katalog / TRANSKRYPT_GLOWNY]
    if wynik.id_rozmowy:
        kandydaci.append(_sciezka_transkryptu(katalog / "rozmowy" / "brain", wynik.id_rozmowy))
    return next((p for p in kandydaci if p.exists()), None)


def _modele_subagentow(plik: Path) -> list[str]:
    """Wartości parametru `Model` w wywołaniach invoke_subagent głównego agenta. Główny agent może uruchomić
    subagenta przeglądarki z innym modelem niż własny (zaobserwowane 12.11.2026: gpt-oss-120b-medium po
    bezczynności pierwszego subagenta uruchamiał drugiego z `Model: "flash"`)."""
    modele = []
    for linia in plik.read_text(errors="replace").splitlines():
        try:
            krok = json.loads(linia)
        except json.JSONDecodeError:
            continue
        for tc in krok.get("tool_calls") or []:
            if tc.get("name") == "invoke_subagent":
                m = (tc.get("args") or {}).get("Model")
                modele.append("" if m is None else _tekst_argumentu(m).strip())
    return modele


def _typy_subagentow(plik: Path) -> list[str]:
    """Wartości parametru `TypeName` w wywołaniach invoke_subagent głównego agenta."""
    typy = []
    for linia in plik.read_text(errors="replace").splitlines():
        try:
            krok = json.loads(linia)
        except json.JSONDecodeError:
            continue
        for tc in krok.get("tool_calls") or []:
            if tc.get("name") == "invoke_subagent":
                t = (tc.get("args") or {}).get("TypeName")
                typy.append("" if t is None else _tekst_argumentu(t).strip())
    return typy


def ocen_zapisy(katalog: Path, adres_wariantu: str, wynik: WynikAgenta) -> WynikAgenta:
    """Analiza zapisów przebiegu (transkryptów subagenta i narzędzi głównego agenta): kroki,
    tokeny subagenta, interwencje i naruszenia. Używana także do ponownej oceny zapisanych
    przebiegów po zmianie reguł (`bench przelicz`)."""
    u = urlparse(adres_wariantu)
    origin = f"{u.scheme}://{u.netloc}"
    wynik.narzedzia_subagenta = Counter()
    wynik.liczba_krokow = wynik.skrypty_strony = wynik.sondowanie = wynik.interwencje = 0
    wynik.naruszenia = []
    wynik.obejscia = []
    for nazwa in wynik.transkrypty:
        _analizuj_transkrypt(katalog / nazwa, wynik, origin)
    for n in wynik.narzedzia_glowne:
        if n in INTERWENCJE:
            wynik.interwencje += 1
        elif n not in DOZWOLONE_GLOWNE:
            wynik._obejscie("narzedzie_glowne", n, n, f"główny agent użył narzędzia {n}")
    if not wynik.transkrypty:
        wynik.naruszenia.append("agent nie uruchomił subagenta przeglądarki")
    glowny = _transkrypt_glowny(katalog, wynik)
    wynik.modele_subagentow = _modele_subagentow(glowny) if glowny else []
    for m in dict.fromkeys(wynik.modele_subagentow):
        if m not in MODEL_ODZIEDZICZONY:
            wynik.naruszenia.append(f"subagent przeglądarki uruchomiony z innym modelem ({m})")
    wynik.typy_subagentow = _typy_subagentow(glowny) if glowny else []
    for t in dict.fromkeys(wynik.typy_subagentow):
        if t not in TYP_PRZEGLADARKI:
            wynik.naruszenia.append(f"uruchomiony subagent inny niż przeglądarki ({t})")
    if wynik.blad_uslugi:
        # błąd usługi modelu (np. brak przepustowości) — niezależny od interfejsu, przebieg do powtórzenia
        wynik.naruszenia.append(f"błąd usługi agenta: {wynik.blad_uslugi[:160]}")
    wynik.naruszenia = list(dict.fromkeys(wynik.naruszenia))
    return wynik


def wczytaj_przebieg(katalog: Path, adres_wariantu: str) -> WynikAgenta:
    """Odtwarza WynikAgenta z zapisów w katalogu przebiegu (bez tokenów głównego agenta i czasu)."""
    stary = json.loads((katalog / "agent.json").read_text())
    wynik = WynikAgenta()
    _analizuj_strumien(katalog / "strumien.jsonl", wynik)
    wynik.transkrypty = sorted(p.name for p in katalog.glob("transkrypt-subagenta-*.jsonl"))
    for pole in ("kod_wyjscia", "przekroczony_limit", "czas_s", "blad", "przerwany"):
        setattr(wynik, pole, stary.get(pole, WynikAgenta.__dataclass_fields__[pole].default))
    return ocen_zapisy(katalog, adres_wariantu, wynik)


# ------------------------------------------------------------------ archiwizacja rozmów
KATALOG_ANTIGRAVITY = Path.home() / ".gemini" / "antigravity-cli"

# Ustawienia sesji agy (tylko na czas przebiegu, nie są zapisywane). Przy włączonej piaskownicy tryb
# nieinteraktywny wykonuje polecenia terminala bez pytania o zgodę (12.11.2026: `flash-low` w RA-22 zainstalował
# puppeteer-core i sterował własnym Chromium poza odizolowaną przeglądarką). Twarda reguła `deny` blokuje
# wszystkie polecenia terminala; subagent przeglądarki z nich nie korzysta (chrome-devtools-mcp).
# Od agy 1.5.8 reguły uprawnień obejmują też narzędzia Chrome DevTools subagenta /browser. Bez reguły `allow`
# tryb -p nie ma kogo zapytać o `evaluate_script`: subagent dostaje odmowę albo czeka na zgodę, a główny agent
# kończy turę i przebieg zostaje ucięty (seria proba-v2b, agy 1.5.18, 27.11.2026). W pilotażu (agy 1.5.3–1.5.7)
# narzędzia przeglądarki działały bez pytania; skrypty na stronie są dozwolone i zliczane (skrypty_strony).
# Reguła musi podawać dokładną nazwę narzędzia: `mcp(chrome_devtools/*)` nie działa (sprawdzone 27.11.2026).
NARZEDZIA_DEVTOOLS = (
    "click", "close_page", "drag", "emulate", "evaluate_script", "fill", "fill_form", "get_console_message",
    "get_css_styles", "get_network_request", "handle_dialog", "hover", "lighthouse_audit", "list_console_messages",
    "list_network_requests", "list_pages", "navigate_page", "new_page", "performance_analyze_insight",
    "performance_start_trace", "performance_stop_trace", "press_key", "resize_page", "screencast_start",
    "screencast_stop", "select_page", "set_logpoints", "take_heapsnapshot", "take_screenshot", "take_snapshot",
    "type_text", "upload_file", "wait_for",
)
USTAWIENIA_AGY = {"permissions": {"allow": [f"mcp(chrome_devtools/{n})" for n in NARZEDZIA_DEVTOOLS],
                                  "deny": ["command(*)"]}}


def identyfikatory_rozmow(strumien: Path) -> list[str]:
    """Rozmowa głównego agenta i rozmowy subagentów (z `log_uri` …/brain/<id>/…)."""
    ids: list[str] = []
    if not strumien.exists():
        return ids
    for linia in strumien.read_text(errors="replace").splitlines():
        try:
            ev = json.loads(linia)
        except json.JSONDecodeError:
            continue
        if ev.get("event") == "init" and ev.get("conversation_id"):
            ids.append(ev["conversation_id"])
        for sa in ((ev.get("step_update") or {}).get("subagent_info") or {}).get("subagents", []):
            m = re.search(r"/brain/([0-9a-f-]{36})/", sa.get("log_uri", ""))
            if m:
                ids.append(m.group(1))
    return list(dict.fromkeys(ids))


def archiwizuj_rozmowy(katalog_przebiegu: Path, baza: Path = KATALOG_ANTIGRAVITY) -> list[str]:
    """Przenosi stan rozmów przebiegu (brain/<id>, conversations/<id>.db, implicit/<id>.pb) z katalogu
    Antigravity do katalogu przebiegu. Bez tego kolejne przebiegi mogłyby odczytać zapisy poprzednich
    (zaobserwowane 12.11.2026: `ls -R ~/.gemini/antigravity-cli/brain` wykonane przez gpt-oss-120b)."""
    przeniesione = []
    cel = katalog_przebiegu / "rozmowy"
    for rid in identyfikatory_rozmow(katalog_przebiegu / "strumien.jsonl"):
        for zrodlo in (baza / "brain" / rid, baza / "conversations" / f"{rid}.db", baza / "implicit" / f"{rid}.pb"):
            if zrodlo.exists():
                docel = cel / zrodlo.parent.name / zrodlo.name
                docel.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(zrodlo), docel)
                przeniesione.append(f"{zrodlo.parent.name}/{zrodlo.name}")
    return przeniesione


# ------------------------------------------------------------------ przebieg
def _kopiuj_transkrypt_glowny(katalog: Path, wynik: WynikAgenta, baza: Path = KATALOG_ANTIGRAVITY) -> None:
    if wynik.id_rozmowy:
        zrodlo = _sciezka_transkryptu(baza / "brain", wynik.id_rozmowy)
        if zrodlo.exists():
            shutil.copyfile(zrodlo, katalog / TRANSKRYPT_GLOWNY)


def _zachowaj_czesciowe_zapisy(katalog: Path, adres_wariantu: str, wynik: WynikAgenta) -> None:
    """Po błędzie lub przerwaniu kopiuje i analizuje to, co agent zdążył zapisać."""
    try:
        strumien = katalog / "strumien.jsonl"
        if not strumien.exists():
            return
        for i, log in enumerate(_analizuj_strumien(strumien, wynik)):
            cel = katalog / f"transkrypt-subagenta-{i}.jsonl"
            if log.exists() and not cel.exists():
                shutil.copyfile(log, cel)
            if cel.exists() and cel.name not in wynik.transkrypty:
                wynik.transkrypty.append(cel.name)
        _kopiuj_transkrypt_glowny(katalog, wynik)
        blad = wynik.blad
        ocen_zapisy(katalog, adres_wariantu, wynik)
        wynik.blad = blad
    except Exception:
        pass
    try:
        archiwizuj_rozmowy(katalog)
    except Exception:
        pass


def uruchom(
    *,
    polecenie: str,
    model: str,
    adres_wariantu: str,
    katalog_przebiegu: Path,
    limit_s: int,
    agy: str = "agy",
    chrome: str = "google-chrome-stable",
    okno: tuple[int, int] = (1440, 900),
    headless: bool = False,
    po_zakonczeniu: Callable[[], None] | None = None,
) -> WynikAgenta:
    """Wykonuje jeden przebieg agenta. `po_zakonczeniu` wywoływane jest, gdy agent skończył,
    a przeglądarka jest jeszcze otwarta (np. oczekiwanie na opóźnione zapisy aplikacji)."""
    katalog_przebiegu.mkdir(parents=True, exist_ok=True)
    wynik = WynikAgenta()
    tmp = Path(tempfile.mkdtemp(prefix="bench-przebieg-"))
    (tmp / "ws").mkdir()
    przegladarka = None
    try:
        przegladarka = Przegladarka(chrome, tmp, okno, headless)
        env = {**os.environ, "CHROME_CONFIG_HOME": str(tmp)}
        cmd = [agy, "-p", f"/browser {polecenie}", "--model", model,
               "--output-format", "stream-json", "--print-timeout", f"{limit_s}s",
               "--settings", json.dumps(USTAWIENIA_AGY)]
        (katalog_przebiegu / "polecenie.txt").write_text(cmd[2] + "\n")
        strumien = katalog_przebiegu / "strumien.jsonl"
        t0 = time.monotonic()
        with open(strumien, "wb") as out, open(katalog_przebiegu / "agy.stderr.txt", "wb") as err:
            proc = subprocess.Popen(cmd, cwd=tmp / "ws", env=env, stdout=out, stderr=err, start_new_session=True)
            try:
                wynik.kod_wyjscia = proc.wait(timeout=limit_s + 60)
            except subprocess.TimeoutExpired:
                wynik.przekroczony_limit = True
                os.killpg(proc.pid, signal.SIGTERM)
                try:
                    proc.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGKILL)
            except KeyboardInterrupt:
                # agy działa we własnej grupie procesów — Ctrl+C do niego nie dociera
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
                raise
        wynik.czas_s = round(time.monotonic() - t0, 1)
        if po_zakonczeniu:
            po_zakonczeniu()

        logi = _analizuj_strumien(strumien, wynik)
        if wynik.status is None and not wynik.przekroczony_limit:
            wynik.przekroczony_limit = wynik.czas_s >= limit_s
        for i, log in enumerate(logi):
            if log.exists():
                cel = katalog_przebiegu / f"transkrypt-subagenta-{i}.jsonl"
                shutil.copyfile(log, cel)
                wynik.transkrypty.append(cel.name)
        _kopiuj_transkrypt_glowny(katalog_przebiegu, wynik)
        ocen_zapisy(katalog_przebiegu, adres_wariantu, wynik)
        archiwizuj_rozmowy(katalog_przebiegu)
    except KeyboardInterrupt:
        wynik.przerwany = True
        wynik.blad = "przebieg przerwany przez badacza"
        _zachowaj_czesciowe_zapisy(katalog_przebiegu, adres_wariantu, wynik)
    except Exception as e:  # błąd infrastruktury, nie agenta
        wynik.blad = f"{type(e).__name__}: {e}"
        _zachowaj_czesciowe_zapisy(katalog_przebiegu, adres_wariantu, wynik)
    finally:
        if przegladarka:
            przegladarka.zamknij()
        shutil.rmtree(tmp, ignore_errors=True)
    return wynik
