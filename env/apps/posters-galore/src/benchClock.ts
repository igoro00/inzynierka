/**
 * [bench] Zegar środowiska badawczego.
 *
 * Część widoków dema liczy zakresy dat względem bieżącego dnia (dashboard: „ostatnie 30 dni”,
 * filtry klientów: „w tym tygodniu / miesiącu”), a zbiór danych ma zamrożoną datę „dziś”
 * (env/seeds/*.json → meta.frozenNow). Bez tej poprawki aplikacja zachowywałaby się inaczej
 * w zależności od dnia uruchomienia eksperymentu (WN-01).
 *
 * Jeżeli ustawiono VITE_BENCH_NOW, zegar aplikacji startuje od tej chwili i dalej płynie
 * normalnie (przesunięcie, nie zatrzymanie — biblioteki mierzące upływ czasu działają poprawnie).
 * Moduł musi być zaimportowany jako pierwszy w src/index.tsx.
 */
const benchNow = import.meta.env.VITE_BENCH_NOW as string | undefined;

if (benchNow) {
    const RealDate = Date;
    const offset = new RealDate(benchNow).getTime() - RealDate.now();
    if (Number.isNaN(offset)) {
        throw new Error(`Niepoprawne VITE_BENCH_NOW: ${benchNow}`);
    }
    class BenchDate extends RealDate {
        constructor(...args: any[]) {
            if (args.length === 0) super(RealDate.now() + offset);
            else super(...(args as [any]));
        }
        static now() {
            return RealDate.now() + offset;
        }
    }
    globalThis.Date = BenchDate as DateConstructor;
}

export {};
