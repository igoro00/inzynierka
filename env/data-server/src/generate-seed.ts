/**
 * Generuje zamrożony stan początkowy (S0) dla Posters Galore.
 *
 * Oryginalne demo generuje dane w przeglądarce przy każdym uruchomieniu, losowo
 * i względem bieżącej daty. Tutaj: stałe ziarno fakera + zamrożona data „dziś”
 * → identyczny zbiór na każdym komputerze (WN-01).
 *
 * Użycie: node src/generate-seed.ts <plik-wyjściowy> [ziarno] [data-dziś ISO]
 */
import { writeFileSync } from 'node:fs';

const [, , outFile, seedArg = '251601', nowArg = '2026-11-01T12:00:00.000Z'] =
    process.argv;
if (!outFile) {
    console.error('Użycie: node src/generate-seed.ts <out.json> [seed] [now]');
    process.exit(1);
}

// Zamrożenie zegara: `new Date()` bez argumentów i `Date.now()` zwracają FROZEN_NOW.
const FROZEN_NOW = new Date(nowArg).getTime();
const RealDate = Date;
class FrozenDate extends RealDate {
    constructor(...args: any[]) {
        if (args.length === 0) super(FROZEN_NOW);
        else super(...(args as [any]));
    }
    static now() {
        return FROZEN_NOW;
    }
}
globalThis.Date = FrozenDate as DateConstructor;

const { faker } = await import('@faker-js/faker');
faker.seed(Number(seedArg));
faker.setDefaultRefDate(new RealDate(FROZEN_NOW));
const { default: generateData } = await import('data-generator-retail');

const data = generateData();
const meta = {
    generator: 'data-generator-retail@5.15.6',
    seed: Number(seedArg),
    frozenNow: new RealDate(FROZEN_NOW).toISOString(),
    counts: Object.fromEntries(
        Object.entries(data).map(([k, v]) => [k, (v as unknown[]).length])
    ),
};
writeFileSync(outFile, JSON.stringify({ meta, data }, null, 1) + '\n');
console.log(JSON.stringify(meta));
