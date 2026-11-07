# Pochodzenie kodu

Kopia przykładu **Posters Galore** z repozytorium [marmelab/react-admin](https://github.com/marmelab/react-admin)
(licencja MIT, zob. `LICENSE.md`).

- źródło: `examples/demo`
- wersja: tag `v5.15.6`, commit `f8d956f98946ece5748ee48163b0c705f38fc96f`
- zależności `react-admin` / `ra-*` przypięte do `5.15.6`

## Zmiany względem oryginału (wariant bazowy, WN-06)

Wszystkie miejsca oznaczone są komentarzem `[bench]`. Żadna zmiana nie dotyczy wyglądu ani struktury interfejsu.

| Plik | Zmiana | Powód |
|---|---|---|
| `src/dataProvider/rest.ts` | adres API `https://demo.api.marmelab.com` → `/api` | dane obsługuje lokalny serwer (`env/data-server`) zamiast fałszywego serwera w przeglądarce |
| `src/index.tsx` | usunięte uruchamianie MSW (`./fakeServer`); import `./benchClock` | stan musi żyć po stronie serwera, żeby dało się go zweryfikować (WN-04) |
| `src/benchClock.ts` (nowy) | zegar aplikacji startuje od `VITE_BENCH_NOW` | widoki liczące „ostatnie 30 dni / ten tydzień” działają tak samo niezależnie od dnia eksperymentu (WN-01) |
| `.env` (nowy) | `VITE_BENCH_NOW`, `VITE_API_URL` | konfiguracja środowiska |
| `vite.config.ts` | proxy `/api`, brak automatycznego otwierania przeglądarki, port z `PORT` | uruchamianie lokalne |
| `package.json` | nazwa, przypięte wersje, jawne `@mui/system`/`@mui/utils` 7.3.11, `build` bez `tsc` | poza monorepo npm instalował mieszankę MUI v7/v9, a alias `@mui/*` w `vite.config.ts` wymaga jednej wersji; `tsc` zgłaszał błąd dyrektywy specyficznej dla monorepo (`src/layout/Layout.tsx`) |
| `Dockerfile`, `bench/nginx.conf` (nowe) | obraz wariantu: statyczne pliki + proxy `/api` | docker-compose |

Pliki `src/fakeServer/*` pozostały w repozytorium, ale nie są już importowane.

## Znane rozbieżności z rzeczywistością (do decyzji)

- Baner na dashboardzie mówi, że dane „są lokalne i resetują się po przeładowaniu strony” — w środowisku
  badawczym to nieprawda (stan żyje na serwerze, reset wykonuje runner). Na razie pozostawiony bez zmian (WN-06).
- Zdjęcia plakatów i awatary ładowane są z `marmelab.com`, a czcionki z Google Fonts — środowisko nie jest
  w pełni niezależne od Internetu (WN-01). Do rozważenia: lokalna kopia zasobów.
