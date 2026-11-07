import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { spawn, type ChildProcess } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const API = 'http://127.0.0.1:18100/api';
const ADMIN = 'http://127.0.0.1:18199';
let proc: ChildProcess;

before(async () => {
    proc = spawn(process.execPath, ['src/server.ts'], {
        cwd: root,
        env: { ...process.env, API_PORT: '18100', ADMIN_PORT: '18199', DELAY_MS: '0' },
        stdio: 'ignore',
    });
    for (let i = 0; i < 50; i++) {
        try {
            if ((await fetch(`${ADMIN}/health`)).ok) return;
        } catch {}
        await new Promise(r => setTimeout(r, 100));
    }
    throw new Error('serwer nie wystartował');
});
after(() => proc.kill());

const q = (o: unknown) => encodeURIComponent(JSON.stringify(o));
const snapshot = async () => (await (await fetch(`${ADMIN}/snapshot`)).json()).data;

test('lista z filtrem q, sortowaniem i zakresem jak w ra-data-simple-rest', async () => {
    const res = await fetch(`${API}/customers?filter=${q({ q: 'schuster' })}&sort=${q(['id', 'ASC'])}&range=${q([0, 0])}`);
    assert.equal(res.status, 206);
    assert.match(res.headers.get('content-range') ?? '', /^items 0-0\/\d+$/);
    const body = await res.json();
    assert.equal(body.length, 1);
    assert.equal(body[0].last_name, 'Schuster');
});

test('zmiana przez API trafia do snapshotu i dziennika, reset przywraca S0', async () => {
    await fetch(`${ADMIN}/reset`, { method: 'POST' });
    const s0 = await snapshot();
    const put = await fetch(`${API}/customers/0`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...s0.customers[0], email: 'x@example.com' }),
    });
    assert.equal(put.status, 200);
    const s1 = await snapshot();
    assert.equal(s1.customers[0].email, 'x@example.com');
    const log = await (await fetch(`${ADMIN}/log`)).json();
    assert.equal(log.entries.length, 1);
    assert.equal(log.entries[0].method, 'PUT');
    assert.equal(log.entries[0].collection, 'customers');

    await fetch(`${ADMIN}/reset?seed=dane-01`, { method: 'POST' });
    assert.deepEqual(await snapshot(), s0);
    assert.equal((await (await fetch(`${ADMIN}/log`)).json()).entries.length, 0);
});

test('tworzenie i usuwanie rekordu', async () => {
    await fetch(`${ADMIN}/reset`, { method: 'POST' });
    const before = (await snapshot()).categories.length;
    const created = await (
        await fetch(`${API}/categories`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name: 'testowa' }),
        })
    ).json();
    assert.equal((await snapshot()).categories.length, before + 1);
    await fetch(`${API}/categories/${created.id}`, { method: 'DELETE' });
    assert.equal((await snapshot()).categories.length, before);
});

test('niepoprawna nazwa stanu jest odrzucana i nie niszczy bieżącego stanu', async () => {
    const res = await fetch(`${ADMIN}/reset?seed=../../etc/passwd`, { method: 'POST' });
    assert.equal(res.status, 500);
    assert.equal((await (await fetch(`${ADMIN}/health`)).json()).seed, 'dane-01');
});

test('port administracyjny nie wysyła nagłówków CORS', async () => {
    const res = await fetch(`${ADMIN}/snapshot`, { headers: { Origin: 'http://127.0.0.1:8101' } });
    assert.equal(res.headers.get('access-control-allow-origin'), null);
});
