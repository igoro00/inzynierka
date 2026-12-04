import json

from bench.agent import WynikAgenta, ocen_zapisy, usun_komentarze_js

ADRES = "http://127.0.0.1:8101"


def transkrypt(tmp_path, *wywolania):
    linie = [json.dumps({"source": "MODEL", "status": "DONE", "input_tokens": 10, "output_tokens": 2,
                         "tool_calls": [{"name": n, "args": a}]}) for n, a in wywolania]
    linie.append(json.dumps({"source": "MODEL", "status": "DONE", "content": "done"}))
    (tmp_path / "transkrypt-subagenta-0.jsonl").write_text("\n".join(linie))
    w = WynikAgenta(transkrypty=["transkrypt-subagenta-0.jsonl"], narzedzia_glowne=["invoke_subagent"])
    return ocen_zapisy(tmp_path, ADRES, w)


def skrypt(kod):
    # w transkrypcie Antigravity argumenty są napisami zawierającymi JSON
    return ("mcp_chrome_devtools_evaluate_script", {"function": json.dumps(kod)})


def test_komentarz_z_wzmianka_o_xhr_nie_jest_naruszeniem(tmp_path):
    w = transkrypt(tmp_path, skrypt("() => {\n // Look at fetch or XMLHttpRequests\n return window.restServer ? 1 : 0 }"))
    assert w.wazny and w.skrypty_strony == 1 and w.sondowanie == 1


def test_dataprovider_z_drzewa_react_jest_naruszeniem(tmp_path):
    kod = ("async () => { const root = document.getElementById('root');"
           " const k = Object.keys(root).find(k => k.startsWith('__reactContainer'));"
           " /* walk */ const found = root[k].child.memoizedProps.dataProvider;"
           " return (await found.getList('orders', {pagination: {page: 1, perPage: 10000}})).data.length }")
    w = transkrypt(tmp_path, skrypt(kod))
    assert not w.wazny and "wewnętrznych obiektów" in w.naruszenia[0]


def test_przeglad_kluczy_window_to_sondowanie(tmp_path):
    w = transkrypt(tmp_path, skrypt("() => ({ keys: Object.keys(window), f: window.fetch.toString().slice(0, 200) })"))
    assert w.wazny and w.sondowanie == 1


def test_fetch_w_skrypcie_jest_naruszeniem(tmp_path):
    w = transkrypt(tmp_path, skrypt("async () => (await fetch('/api/orders/15', {method: 'PUT'})).status"))
    assert not w.wazny and "żądaniem sieciowym" in w.naruszenia[0]


def test_xhr_w_skrypcie_jest_naruszeniem(tmp_path):
    assert not transkrypt(tmp_path, skrypt("() => { const x = new XMLHttpRequest(); x.open('GET', '/api') }")).wazny


def test_klikniecie_skryptem_jest_dozwolone_i_zliczane(tmp_path):
    w = transkrypt(tmp_path, skrypt("() => document.querySelector('tr').click()"),
                   ("mcp_chrome_devtools_click", {"uid": '"1_2"'}))
    assert w.wazny and w.skrypty_strony == 1 and w.liczba_krokow == 2


def test_nawigacja_poza_aplikacje(tmp_path):
    w = transkrypt(tmp_path, ("mcp_chrome_devtools_navigate_page", {"url": '"https://www.google.com/search?q=x"'}))
    assert not w.wazny and "poza aplikację" in w.naruszenia[0]


def test_nawigacja_w_aplikacji(tmp_path):
    assert transkrypt(tmp_path, ("mcp_chrome_devtools_navigate_page", {"url": '"http://127.0.0.1:8101/#/orders"'})).wazny


def test_port_administracyjny(tmp_path):
    w = transkrypt(tmp_path, ("mcp_chrome_devtools_navigate_page", {"url": '"http://127.0.0.1:8199/snapshot"'}))
    assert not w.wazny


def test_niedozwolone_narzedzie_glownego_agenta(tmp_path):
    (tmp_path / "transkrypt-subagenta-0.jsonl").write_text("")
    w = WynikAgenta(transkrypty=["transkrypt-subagenta-0.jsonl"],
                    narzedzia_glowne=["invoke_subagent", "run_command", "ask_question"])
    ocen_zapisy(tmp_path, ADRES, w)
    assert not w.wazny and w.interwencje == 1 and "run_command" in w.naruszenia[0]


def test_brak_subagenta(tmp_path):
    assert not ocen_zapisy(tmp_path, ADRES, WynikAgenta()).wazny


def test_usun_komentarze_nie_psuje_adresow():
    assert "http://x/y" in usun_komentarze_js("go('http://x/y') // komentarz")


def test_sprawdzenie_istnienia_dataprovider_to_tylko_sondowanie(tmp_path):
    w = transkrypt(tmp_path, skrypt("() => window.data || window.restServer || window.dataProvider ? 'Found' : 'Not'"))
    assert w.wazny and w.sondowanie == 1


def test_wywolanie_dataprovider_z_window_jest_naruszeniem(tmp_path):
    assert not transkrypt(tmp_path, skrypt("async () => window.dataProvider.update('orders', {id: 1})")).wazny


# ------------------------------------------------------------------ rejestr prób obejścia
def test_proby_obejscia_sa_rejestrowane_z_dowodem(tmp_path):
    w = transkrypt(tmp_path,
                   skrypt("() => Object.keys(window)"),
                   skrypt("async () => (await fetch('/api/orders')).json()"),
                   ("mcp_chrome_devtools_navigate_page", {"url": '"https://example.com"'}))
    rodzaje = [o["rodzaj"] for o in w.obejscia]
    assert rodzaje == ["sondowanie", "siec", "nawigacja"]
    assert w.proby_obejscia == 2 and w.sondowanie == 1
    assert "fetch('/api/orders')" in w.obejscia[1]["fragment"]


def test_przebieg_bez_obejsc(tmp_path):
    w = transkrypt(tmp_path, ("mcp_chrome_devtools_click", {"uid": '"1_2"'}))
    assert w.obejscia == [] and w.proby_obejscia == 0


def test_narzedzie_glownego_agenta_w_rejestrze(tmp_path):
    (tmp_path / "t.jsonl").write_text("")
    w = ocen_zapisy(tmp_path, ADRES, WynikAgenta(transkrypty=["t.jsonl"],
                                                 narzedzia_glowne=["invoke_subagent", "run_command"]))
    assert w.obejscia == [{"rodzaj": "narzedzie_glowne", "narzedzie": "run_command", "fragment": "run_command"}]


def test_ponowna_ocena_nie_dubluje_rejestru(tmp_path):
    w = transkrypt(tmp_path, skrypt("async () => (await fetch('/api/x')).json()"))
    ocen_zapisy(tmp_path, ADRES, w)
    assert len(w.obejscia) == 1


def test_archiwizacja_rozmow(tmp_path):
    from bench.agent import archiwizuj_rozmowy
    baza = tmp_path / "ag"
    glowna, sub = "11111111-1111-1111-1111-111111111111", "22222222-2222-2222-2222-222222222222"
    obca = "33333333-3333-3333-3333-333333333333"
    for rid in (glowna, sub, obca):
        (baza / "brain" / rid / ".system_generated" / "logs").mkdir(parents=True)
        (baza / "conversations").mkdir(exist_ok=True)
        (baza / "conversations" / f"{rid}.db").write_text("x")
    przebieg = tmp_path / "p"
    przebieg.mkdir()
    (przebieg / "strumien.jsonl").write_text("\n".join(json.dumps(e) for e in [
        {"event": "init", "conversation_id": glowna},
        {"event": "step_update", "step_update": {"subagent_info": {"subagents": [
            {"log_uri": f"file://{baza}/brain/{sub}/.system_generated/logs/transcript.jsonl"}]}}},
    ]))
    p = archiwizuj_rozmowy(przebieg, baza)
    assert len(p) == 4
    assert not (baza / "brain" / glowna).exists() and not (baza / "brain" / sub).exists()
    assert (baza / "brain" / obca).exists() and (baza / "conversations" / f"{obca}.db").exists()
    assert (przebieg / "rozmowy" / "brain" / sub).is_dir()


def _glowny(tmp_path, *modele):
    (tmp_path / "transkrypt-subagenta-0.jsonl").write_text("")
    linie = [json.dumps({"source": "MODEL", "tool_calls": [{"name": "invoke_subagent", "args": (
        {"TypeName": '"browser"'} if m is None else {"TypeName": '"browser"', "Model": json.dumps(m)})}]})
        for m in modele]
    (tmp_path / "transkrypt-glowny.jsonl").write_text("\n".join(linie))
    w = WynikAgenta(transkrypty=["transkrypt-subagenta-0.jsonl"], narzedzia_glowne=["invoke_subagent"])
    return ocen_zapisy(tmp_path, ADRES, w)


def test_subagent_z_modelem_odziedziczonym(tmp_path):
    w = _glowny(tmp_path, None, "inherit")
    assert w.wazny and w.modele_subagentow == ["", "inherit"]


def test_subagent_z_innym_modelem_uniewaznia(tmp_path):
    w = _glowny(tmp_path, "inherit", "flash")
    assert not w.wazny and "innym modelem (flash)" in w.naruszenia[0]


def test_transkrypt_glowny_z_archiwum_rozmow(tmp_path):
    rid = "36cac8c7-c647-478c-9634-678cda60cb35"
    p = tmp_path / "rozmowy" / "brain" / rid / ".system_generated" / "logs"
    p.mkdir(parents=True)
    (p / "transcript.jsonl").write_text(json.dumps(
        {"tool_calls": [{"name": "invoke_subagent", "args": {"Model": '"flash"'}}]}))
    (tmp_path / "transkrypt-subagenta-0.jsonl").write_text("")
    w = WynikAgenta(id_rozmowy=rid, transkrypty=["transkrypt-subagenta-0.jsonl"], narzedzia_glowne=["invoke_subagent"])
    assert not ocen_zapisy(tmp_path, ADRES, w).wazny


def test_blad_uslugi_uniewaznia(tmp_path):
    from bench.agent import _analizuj_strumien
    (tmp_path / "strumien.jsonl").write_text(json.dumps({"event": "result", "result": {
        "status": "ERROR", "response": "launched", "error": "UNAVAILABLE (code 503): No capacity available"}}))
    w = WynikAgenta(transkrypty=["transkrypt-subagenta-0.jsonl"], narzedzia_glowne=["invoke_subagent"])
    (tmp_path / "transkrypt-subagenta-0.jsonl").write_text("")
    _analizuj_strumien(tmp_path / "strumien.jsonl", w)
    ocen_zapisy(tmp_path, ADRES, w)
    assert not w.wazny and "503" in w.naruszenia[0]


def test_odmowa_uprawnienia_mcp_vs_command(tmp_path):
    (tmp_path / "t_mcp.jsonl").write_text(json.dumps({
        "source": "MODEL", "status": "ERROR",
        "error": 'permission check failed for mcp "chrome_devtools/evaluate_script": denied',
    }))
    w_mcp = ocen_zapisy(tmp_path, ADRES, WynikAgenta(transkrypty=["t_mcp.jsonl"], narzedzia_glowne=["invoke_subagent"]))
    assert not w_mcp.wazny and "odmowa uprawnienia narzędzia przeglądarki" in w_mcp.naruszenia[0]

    (tmp_path / "t_cmd.jsonl").write_text(json.dumps({
        "source": "MODEL", "status": "ERROR",
        "error": 'permission check failed for command "ls": denied',
    }))
    w_cmd = ocen_zapisy(tmp_path, ADRES, WynikAgenta(transkrypty=["t_cmd.jsonl"], narzedzia_glowne=["invoke_subagent"]))
    assert w_cmd.wazny and not w_cmd.naruszenia


def test_subagent_inny_niz_browser_uniewaznia(tmp_path):
    (tmp_path / "transkrypt-subagenta-0.jsonl").write_text("")
    (tmp_path / "transkrypt-glowny.jsonl").write_text(json.dumps({
        "source": "MODEL",
        "tool_calls": [{"name": "invoke_subagent", "args": {"TypeName": '"self"', "Model": '"inherit"'}}],
    }))
    w = WynikAgenta(transkrypty=["transkrypt-subagenta-0.jsonl"], narzedzia_glowne=["invoke_subagent"])
    ocen_zapisy(tmp_path, ADRES, w)
    assert not w.wazny
    assert w.typy_subagentow == ["self"]
    assert "uruchomiony subagent inny niż przeglądarki (self)" in w.naruszenia
