import json

from bench.agent import WynikAgenta, ocen_zapisy, usun_komentarze_js

ADRES = "http://127.0.0.1:8101"


def transkrypt(tmp_path, *wywolania):
    linie = [json.dumps({"source": "MODEL", "status": "DONE", "input_tokens": 10, "output_tokens": 2,
                         "tool_calls": [{"name": n, "args": a}]}) for n, a in wywolania]
    (tmp_path / "transkrypt-subagenta-0.jsonl").write_text("\n".join(linie))
    w = WynikAgenta(transkrypty=["transkrypt-subagenta-0.jsonl"], narzedzia_glowne=["invoke_subagent"])
    return ocen_zapisy(tmp_path, ADRES, w)


def skrypt(kod):
    # w transkrypcie Antigravity argumenty są napisami zawierającymi JSON
    return ("mcp_chrome_devtools_evaluate_script", {"function": json.dumps(kod)})


def test_komentarz_z_wzmianka_o_xhr_nie_jest_naruszeniem(tmp_path):
    w = transkrypt(tmp_path, skrypt("() => {\n // Look at fetch or XMLHttpRequests\n return window.restServer ? 1 : 0 }"))
    assert w.wazny and w.skrypty_strony == 1 and w.sondowanie == 1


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
