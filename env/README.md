# Środowisko badawcze

```text
env/
├── apps/posters-galore/   # react-admin v5.15.6 „Posters Galore” (zob. UPSTREAM.md)
├── data-server/           # API ra-data-simple-rest (fakerest) + port administracyjny
├── seeds/dane-01.json     # zamrożony stan początkowy S0 (ziarno 251601, „dziś” = 2026-11-01T12:00Z)
└── docker-compose.yml
```

## Uruchomienie (Docker)

```bash
docker compose -f env/docker-compose.yml up -d --build
```

| Adres | Co |
|---|---|
| http://127.0.0.1:8101 | wariant A (bazowy) |
| http://127.0.0.1:8102 | wariant B (przyjazny agentom — na razie identyczny z A) |
| http://127.0.0.1:8199 | port administracyjny (tylko dla runnera) |

Logowanie: dowolny login i hasło (fałszywy `authProvider` z dema, podpowiedź na ekranie: demo/demo).

## Port administracyjny

```bash
curl -X POST 'http://127.0.0.1:8199/reset?seed=dane-01'   # przywrócenie S0
curl http://127.0.0.1:8199/snapshot                       # pełny zrzut stanu
curl http://127.0.0.1:8199/log                            # żądania zmieniające stan od resetu
curl http://127.0.0.1:8199/health
```

Port nie wysyła nagłówków CORS, więc skrypt uruchomiony przez agenta na stronie aplikacji nie odczyta
z niego danych. Opcjonalnie można wymagać nagłówka `X-Bench-Token` (zmienna `ADMIN_TOKEN`).

## Uruchomienie bez Dockera (tryb deweloperski)

```bash
npm --prefix env/data-server start                         # :8100 (API) + :8199 (admin)
PORT=8101 npm --prefix env/apps/posters-galore run dev     # proxy /api -> :8100
```

## Ponowne wygenerowanie stanu początkowego

```bash
npm --prefix env/data-server run seed    # deterministyczne: ten sam plik przy każdym uruchomieniu
```
