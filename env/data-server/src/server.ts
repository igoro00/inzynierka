/**
 * Serwer danych środowiska badawczego (Posters Galore).
 *
 * Port publiczny  (API_PORT, domyślnie 8100) — protokół ra-data-simple-rest obsługiwany
 *   przez tę samą bibliotekę `fakerest`, której używa oryginalne demo w przeglądarce.
 *   Dzięki temu filtrowanie, sortowanie, wyszukiwanie pełnotekstowe (`q`) i paginacja
 *   działają identycznie jak w oryginale (WN-06); różnica polega tylko na tym, że stan
 *   żyje po stronie serwera i można go odczytać po zakończeniu zadania (WN-04).
 *
 * Port administracyjny (ADMIN_PORT, domyślnie 8199) — niewidoczny dla agenta:
 *   GET  /health
 *   POST /reset?seed=dane-01   przywraca stan początkowy S0 z env/seeds/<seed>.json
 *   GET  /snapshot             pełny zrzut wszystkich zasobów (S0 / S1)
 *   GET  /log                  dziennik żądań zmieniających stan od ostatniego resetu
 *   Port nie wysyła nagłówków CORS, więc skrypt uruchomiony na stronie aplikacji nie może
 *   z niego korzystać. Opcjonalnie wymaga nagłówka `X-Bench-Token` (ADMIN_TOKEN).
 */
import { createServer, type IncomingMessage, type ServerResponse } from 'node:http';
import { readFileSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { MswAdapter, SimpleRestServer, withDelay } from 'fakerest';

const here = dirname(fileURLToPath(import.meta.url));
const SEEDS_DIR = process.env.SEEDS_DIR ?? resolve(here, '../../seeds');
const API_PORT = Number(process.env.API_PORT ?? 8100);
const ADMIN_PORT = Number(process.env.ADMIN_PORT ?? 8199);
const HOST = process.env.HOST ?? '127.0.0.1';
const ADMIN_HOST = process.env.ADMIN_HOST ?? '127.0.0.1';
const API_PREFIX = process.env.API_PREFIX ?? '/api';
// Oryginalne demo dodaje 300 ms opóźnienia (withDelay(300)) — zachowujemy je dla wierności.
const DELAY_MS = Number(process.env.DELAY_MS ?? 300);
const ADMIN_TOKEN = process.env.ADMIN_TOKEN ?? '';
const DEFAULT_SEED = process.env.SEED ?? 'dane-01';
const CORS_ORIGIN = process.env.CORS_ORIGIN ?? ''; // np. '*' w trybie deweloperskim bez proxy

const VIRTUAL_ORIGIN = 'http://bench.local';

type Db = Record<string, any>;
type LogEntry = {
    seq: number;
    t: string;
    method: string;
    path: string;
    collection?: string;
    status: number;
    body?: unknown;
};

let state: {
    seed: string;
    seedMeta: unknown;
    server: SimpleRestServer;
    handler: ReturnType<MswAdapter['getHandler']>;
    log: LogEntry[];
    resetAt: string;
};

const SEED_NAME_RE = /^[a-z0-9][a-z0-9_-]*$/i;

function loadSeed(seed: string): { meta: unknown; data: Db } {
    if (!SEED_NAME_RE.test(seed)) throw new Error(`Niepoprawna nazwa stanu: ${seed}`);
    const file = resolve(SEEDS_DIR, `${seed}.json`);
    const parsed = JSON.parse(readFileSync(file, 'utf8'));
    return { meta: parsed.meta ?? null, data: parsed.data ?? parsed };
}

function reset(seed: string) {
    const { meta, data } = loadSeed(seed);
    const log: LogEntry[] = [];
    let seq = 0;
    const logMutations = async (context: any, next: any) => {
        const response = await next(context);
        if (context.method && context.method !== 'GET') {
            log.push({
                seq: ++seq,
                t: new Date().toISOString(),
                method: context.method,
                path: new URL(context.url).pathname.slice(API_PREFIX.length),
                collection: context.collection ?? context.single,
                status: response.status,
                body: context.requestBody,
            });
        }
        return response;
    };
    const server = new SimpleRestServer({
        baseUrl: `${VIRTUAL_ORIGIN}${API_PREFIX}`,
        data: structuredClone(data),
        loggingEnabled: false,
        middlewares: DELAY_MS > 0 ? [logMutations, withDelay(DELAY_MS)] : [logMutations],
    });
    const handler = new MswAdapter({ server }).getHandler();
    state = { seed, seedMeta: meta, server, handler, log, resetAt: new Date().toISOString() };
}

function snapshot() {
    const db = state.server.database;
    const data: Db = {};
    for (const name of db.getCollectionNames()) {
        data[name] = structuredClone(db.getCollection(name).items);
    }
    for (const name of db.getSingleNames()) {
        data[name] = structuredClone(db.getSingle(name).obj);
    }
    return { seed: state.seed, resetAt: state.resetAt, takenAt: new Date().toISOString(), data };
}

async function readBody(req: IncomingMessage): Promise<Buffer> {
    const chunks: Buffer[] = [];
    for await (const chunk of req) chunks.push(chunk as Buffer);
    return Buffer.concat(chunks);
}

function sendJson(res: ServerResponse, status: number, body: unknown, headers: Record<string, string> = {}) {
    res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8', ...headers });
    res.end(JSON.stringify(body));
}

// ---------------------------------------------------------------- port publiczny
const corsHeaders: Record<string, string> = CORS_ORIGIN
    ? {
          'Access-Control-Allow-Origin': CORS_ORIGIN,
          'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS',
          'Access-Control-Allow-Headers': 'Content-Type,Authorization,Range',
          'Access-Control-Expose-Headers': 'Content-Range,X-Total-Count',
      }
    : {};

const apiServer = createServer(async (req, res) => {
    try {
        if (req.method === 'OPTIONS') {
            res.writeHead(204, corsHeaders);
            return res.end();
        }
        const url = req.url ?? '/';
        if (!url.startsWith(API_PREFIX + '/')) {
            return sendJson(res, 404, { error: 'not found' }, corsHeaders);
        }
        const body = req.method === 'GET' || req.method === 'HEAD' ? undefined : await readBody(req);
        const request = new Request(`${VIRTUAL_ORIGIN}${url}`, {
            method: req.method,
            headers: req.headers as Record<string, string>,
            body: body && body.length ? body : undefined,
        });
        const response = await state.handler({ request } as any);
        const headers: Record<string, string> = { ...corsHeaders };
        response.headers.forEach((v: string, k: string) => (headers[k] = v));
        if (!headers['content-type']) headers['content-type'] = 'application/json; charset=utf-8';
        res.writeHead(response.status, headers);
        res.end(await response.text());
    } catch (err) {
        console.error('[api]', err);
        sendJson(res, 500, { error: String(err) }, corsHeaders);
    }
});

// ---------------------------------------------------------- port administracyjny
const adminServer = createServer(async (req, res) => {
    try {
        if (ADMIN_TOKEN && req.headers['x-bench-token'] !== ADMIN_TOKEN) {
            return sendJson(res, 401, { error: 'unauthorized' });
        }
        const url = new URL(req.url ?? '/', 'http://admin');
        const route = `${req.method} ${url.pathname}`;
        switch (route) {
            case 'GET /health':
                return sendJson(res, 200, { ok: true, seed: state.seed, resetAt: state.resetAt, mutations: state.log.length });
            case 'POST /reset': {
                const raw = (await readBody(req)).toString('utf8');
                const seed = url.searchParams.get('seed') ?? (raw ? JSON.parse(raw).seed : undefined) ?? DEFAULT_SEED;
                reset(seed);
                return sendJson(res, 200, { ok: true, seed, resetAt: state.resetAt, meta: state.seedMeta });
            }
            case 'GET /snapshot':
                return sendJson(res, 200, snapshot());
            case 'GET /log':
                return sendJson(res, 200, { seed: state.seed, resetAt: state.resetAt, entries: state.log });
            default:
                return sendJson(res, 404, { error: `unknown route ${route}` });
        }
    } catch (err) {
        console.error('[admin]', err);
        sendJson(res, 500, { error: String(err) });
    }
});

reset(DEFAULT_SEED);
apiServer.listen(API_PORT, HOST, () =>
    console.log(`[api]   http://${HOST}:${API_PORT}${API_PREFIX}  (seed=${DEFAULT_SEED}, delay=${DELAY_MS}ms)`)
);
adminServer.listen(ADMIN_PORT, ADMIN_HOST, () => console.log(`[admin] http://${ADMIN_HOST}:${ADMIN_PORT}`));
