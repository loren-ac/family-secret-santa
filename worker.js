// Family Secret Santa: a small website on Cloudflare Workers with a D1 database.
// page.html is the page, art/ holds its two drawings, and this file handles accounts and answers.
//
// IF THE ORGANIZER FORGETS THEIR PASSWORD
//   In the D1 database's Console, run:  UPDATE users SET hash = '' WHERE owner = 1;
//   Then sign in straight away with your email and the new password you want.

import page from "./page.html";
import outside from "./art/outside.html";
import inside from "./art/inside.html";
import grain from "./art/grain.txt";

const PAGE = page.replace("{{OUTSIDE}}", () => outside).replace("{{INSIDE}}", () => inside).replaceAll("{{GRAIN}}", () => grain.trim());

const TABLES = [
  "CREATE TABLE IF NOT EXISTS users (id TEXT PRIMARY KEY, email TEXT UNIQUE NOT NULL, name TEXT NOT NULL, salt TEXT NOT NULL, hash TEXT NOT NULL, owner INTEGER NOT NULL DEFAULT 0, created INTEGER NOT NULL, reset_at INTEGER)",
  "CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, user TEXT NOT NULL, expires INTEGER NOT NULL)",
  "CREATE TABLE IF NOT EXISTS picks (user TEXT NOT NULL, year INTEGER NOT NULL, person TEXT NOT NULL, notes TEXT NOT NULL DEFAULT '', updated INTEGER NOT NULL, PRIMARY KEY (user, year))",
  "CREATE TABLE IF NOT EXISTS resets (id TEXT PRIMARY KEY, user TEXT NOT NULL, expires INTEGER NOT NULL)",
  "CREATE TABLE IF NOT EXISTS tries (key TEXT PRIMARY KEY, n INTEGER NOT NULL, until INTEGER NOT NULL)",
  "CREATE TABLE IF NOT EXISTS config (key TEXT PRIMARY KEY, value TEXT NOT NULL)",
];
const DAY = 864e5, SESSION = 400 * DAY, COOKIE = "__Host-santa";
let ready = false;

class Stop extends Error {
  constructor(status, message) { super(message); this.status = status; }
}

// The season rolls over on December 26, so 2027 answers become a past year by themselves.
const season = (now = new Date()) => {
  const y = now.getUTCFullYear();
  return Math.max(2027, now.getUTCMonth() === 11 && now.getUTCDate() >= 26 ? y + 1 : y);
};
const random = (bytes = 24) => btoa(String.fromCharCode(...crypto.getRandomValues(new Uint8Array(bytes)))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=/g, "");
const sha = async (text) => [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text)))].map((b) => b.toString(16).padStart(2, "0")).join("");
const same = (a, b) => {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
};
const text = (value, max) => (typeof value === "string" ? value.trim().slice(0, max) : "");
const email = (value) => {
  const e = text(value, 200).toLowerCase();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(e)) throw new Stop(400, "That email address doesn’t look right.");
  return e;
};
const passkey = (value) => {
  if (typeof value !== "string" || !/^[0-9a-f]{64}$/.test(value)) throw new Stop(400, "Enter a password.");
  return value;
};

const HEADERS = {
  "cache-control": "no-store",
  "referrer-policy": "no-referrer",
  "strict-transport-security": "max-age=31536000",
  "x-content-type-options": "nosniff",
  "x-robots-tag": "noindex, nofollow",
};
const json = (data, status = 200, cookie) =>
  new Response(JSON.stringify(data), { status, headers: { ...HEADERS, "content-type": "application/json", ...(cookie ? { "set-cookie": cookie } : {}) } });

// Too many wrong guesses pause sign-in for 15 minutes.
async function guard(db, limits) {
  for (const [key, max] of limits) {
    const row = await db.prepare("SELECT n, until FROM tries WHERE key = ?").bind(key).first();
    if (row && row.until > Date.now() && row.n >= max) throw new Stop(429, "Too many tries. Wait 15 minutes, then try again.");
  }
}
const miss = (db, limits) =>
  db.batch(limits.map(([key]) => db.prepare("INSERT INTO tries (key, n, until) VALUES (?1, 1, ?2) ON CONFLICT (key) DO UPDATE SET n = CASE WHEN until > ?3 THEN n + 1 ELSE 1 END, until = ?2").bind(key, Date.now() + 9e5, Date.now())));

async function startSession(db, user) {
  const token = random(32);
  await db.batch([
    db.prepare("DELETE FROM sessions WHERE expires < ?").bind(Date.now()),
    db.prepare("INSERT INTO sessions (id, user, expires) VALUES (?, ?, ?)").bind(await sha(token), user, Date.now() + SESSION),
  ]);
  return `${COOKIE}=${token}; Path=/; Max-Age=${SESSION / 1000}; HttpOnly; Secure; SameSite=Lax`;
}
const cookieToken = (request) => (request.headers.get("cookie") || "").split(/;\s*/).find((c) => c.startsWith(COOKIE + "="))?.slice(COOKIE.length + 1);
async function whoIs(db, request) {
  const token = cookieToken(request);
  if (!token) return null;
  return db.prepare("SELECT u.* FROM sessions s JOIN users u ON u.id = s.user WHERE s.id = ? AND s.expires > ?").bind(await sha(token), Date.now()).first();
}
async function joinCode(db, replace = false) {
  const sql = "INSERT INTO config (key, value) VALUES ('code', ?) ON CONFLICT (key) DO " + (replace ? "UPDATE SET value = excluded.value" : "NOTHING");
  await db.prepare(sql).bind(random(9)).run();
  return db.prepare("SELECT value FROM config WHERE key = 'code'").first("value");
}

// How many people have saved an answer this year: one lit window each. Only the number is ever shown.
const litWindows = (db) => db.prepare("SELECT COUNT(*) AS n FROM picks WHERE year = ?").bind(season()).first("n");

// Everything one signed-in person may see. Only the organizer gets the family list, and it never includes answers.
async function view(db, user) {
  const year = season();
  const { results } = await db.prepare("SELECT year, person, notes FROM picks WHERE user = ? ORDER BY year DESC").bind(user.id).all();
  const now = results.find((p) => p.year === year);
  const me = {
    id: user.id, name: user.name, email: user.email, owner: !!user.owner, resetAt: user.reset_at,
    pick: now ? { person: now.person, notes: now.notes } : null,
    past: results.filter((p) => p.year < year).map((p) => ({ year: p.year, person: p.person })),
  };
  const lit = await litWindows(db);
  if (!user.owner) return { year, lit, me };
  const family = await db.prepare("SELECT u.id, u.name, u.email, EXISTS (SELECT 1 FROM picks p WHERE p.user = u.id AND p.year = ?) AS saved FROM users u ORDER BY u.name COLLATE NOCASE").bind(year).all();
  return { year, lit, me, code: await joinCode(db), family: family.results.map((p) => ({ ...p, saved: !!p.saved })) };
}
const byId = (db, id) => db.prepare("SELECT * FROM users WHERE id = ?").bind(id).first();
const openReset = async (db, token) => {
  const row = await db.prepare("SELECT u.* FROM resets r JOIN users u ON u.id = r.user WHERE r.id = ? AND r.expires > ?").bind(await sha(text(token, 100)), Date.now()).first();
  if (!row) throw new Stop(400, "That reset link has expired or was already used. Ask your organizer for a new one.");
  return row;
};

const PUBLIC = {
  async signup({ db, body, ip }) {
    const name = text(body.name, 60), mail = email(body.email), key = passkey(body.key), given = text(body.code, 60);
    if (!name) throw new Stop(400, "Enter your name.");
    const limits = [["join:" + ip, 20]];
    await guard(db, limits);
    const first = !(await db.prepare("SELECT 1 AS x FROM users LIMIT 1").first());
    if (!first && !(given && same(given, await joinCode(db)))) {
      await miss(db, limits);
      throw new Stop(403, "This sign-up link isn’t valid any more. Ask your organizer for the latest one.");
    }
    if (await db.prepare("SELECT 1 AS x FROM users WHERE email = ?").bind(mail).first()) throw new Stop(409, "That email already has an account. Sign in instead.");
    const id = random(12), salt = random(16);
    const row = [id, mail, name, salt, await sha(salt + key), Date.now()];
    // The organizer's row is only written while the table is empty, so two people can't both claim it.
    const made = first
      ? await db.prepare("INSERT INTO users (id, email, name, salt, hash, created, owner) SELECT ?, ?, ?, ?, ?, ?, 1 WHERE NOT EXISTS (SELECT 1 FROM users)").bind(...row).run()
      : await db.prepare("INSERT INTO users (id, email, name, salt, hash, created, owner) VALUES (?, ?, ?, ?, ?, ?, 0) ON CONFLICT (email) DO NOTHING").bind(...row).run();
    if (!made.meta.changes) throw new Stop(409, "Someone else just signed up. Try again.");
    return json(await view(db, await byId(db, id)), 200, await startSession(db, id));
  },
  async login({ db, body, ip }) {
    const mail = email(body.email), key = passkey(body.key);
    const limits = [["in:" + mail + "|" + ip, 10], ["in:" + mail, 40]];
    await guard(db, limits);
    const user = await db.prepare("SELECT * FROM users WHERE email = ?").bind(mail).first();
    if (user && user.hash === "") {
      // Blanked by the organizer in the database (see the top of this file): the next sign-in sets the password.
      user.hash = await sha(user.salt + key);
      await db.prepare("UPDATE users SET hash = ?, reset_at = ? WHERE id = ?").bind(user.hash, Date.now(), user.id).run();
    }
    if (!same(await sha((user?.salt || "none") + key), user?.hash || "0".repeat(64))) {
      await miss(db, limits);
      throw new Stop(401, "That email and password don’t match.");
    }
    await db.prepare("DELETE FROM tries WHERE key = ?").bind(limits[0][0]).run();
    return json(await view(db, await byId(db, user.id)), 200, await startSession(db, user.id));
  },
  async "reset-info"({ db, body }) {
    const user = await openReset(db, body.token);
    return json({ name: user.name, email: user.email });
  },
  async reset({ db, body }) {
    const user = await openReset(db, body.token), key = passkey(body.key), salt = random(16);
    await db.batch([
      db.prepare("UPDATE users SET salt = ?, hash = ?, reset_at = ? WHERE id = ?").bind(salt, await sha(salt + key), Date.now(), user.id),
      db.prepare("DELETE FROM resets WHERE user = ?").bind(user.id),
      db.prepare("DELETE FROM sessions WHERE user = ?").bind(user.id),
    ]);
    return json(await view(db, await byId(db, user.id)), 200, await startSession(db, user.id));
  },
};
const MEMBER = {
  async pick({ db, body, user }) {
    const person = text(body.person, 80), notes = text(body.notes, 2000);
    if (!person) throw new Stop(400, "Enter the name of the person you have.");
    await db.prepare("INSERT INTO picks (user, year, person, notes, updated) VALUES (?, ?, ?, ?, ?) ON CONFLICT (user, year) DO UPDATE SET person = excluded.person, notes = excluded.notes, updated = excluded.updated").bind(user.id, season(), person, notes, Date.now()).run();
    return json({ pick: { person, notes }, lit: await litWindows(db) });
  },
  async logout({ db, request }) {
    await db.prepare("DELETE FROM sessions WHERE id = ?").bind(await sha(cookieToken(request))).run();
    return json({}, 200, `${COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax`);
  },
};
const ORGANIZER = {
  async "reset-link"({ db, body }) {
    const user = await byId(db, text(body.id, 40));
    if (!user) throw new Stop(404, "That person isn’t on the list any more.");
    const token = random(24);
    await db.batch([
      db.prepare("DELETE FROM resets WHERE user = ?").bind(user.id),
      db.prepare("INSERT INTO resets (id, user, expires) VALUES (?, ?, ?)").bind(await sha(token), user.id, Date.now() + 3 * DAY),
    ]);
    return json({ token });
  },
  async remove({ db, body, user }) {
    const id = text(body.id, 40);
    if (id === user.id) throw new Stop(400, "You can’t remove yourself.");
    await db.batch(["picks", "sessions", "resets"].map((t) => db.prepare(`DELETE FROM ${t} WHERE user = ?`).bind(id)).concat(db.prepare("DELETE FROM users WHERE id = ?").bind(id)));
    return json(await view(db, user));
  },
  async "new-code"({ db }) {
    return json({ code: await joinCode(db, true) });
  },
};

async function handleApi(request, env, url) {
  const db = env.DB, action = url.pathname.slice(5), has = (set) => Object.hasOwn(set, action);
  if (request.method === "GET" && action === "me") {
    const user = await whoIs(db, request);
    if (user) return json(await view(db, user));
    return json({ year: season(), lit: await litWindows(db), me: null, fresh: !(await db.prepare("SELECT 1 AS x FROM users LIMIT 1").first()) });
  }
  if (request.method !== "POST") throw new Stop(404, "Not found.");
  if (request.headers.get("origin") !== url.origin) throw new Stop(403, "That request came from another site.");
  const raw = await request.text();
  if (raw.length > 20000) throw new Stop(413, "That’s too long to save.");
  let body;
  try { body = JSON.parse(raw); } catch { body = null; }
  if (!body || typeof body !== "object") throw new Stop(400, "That didn’t come through. Try again.");
  const ctx = { db, body, request, ip: request.headers.get("cf-connecting-ip") || "local" };
  if (has(PUBLIC)) return PUBLIC[action](ctx);
  if (!has(MEMBER) && !has(ORGANIZER)) throw new Stop(404, "Not found.");
  const user = await whoIs(db, request);
  if (!user) throw new Stop(401, "You’ve been signed out. Reload the page and sign in again.");
  if (has(MEMBER)) return MEMBER[action]({ ...ctx, user });
  if (!user.owner) throw new Stop(403, "Only the organizer can do that.");
  return ORGANIZER[action]({ ...ctx, user });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    try {
      if (!env.DB) return new Response("Almost there. In Cloudflare, open this Worker, go to Bindings, and add a D1 database with the variable name DB.", { status: 503, headers: HEADERS });
      if (url.pathname.startsWith("/api/")) {
        if (!ready) { await env.DB.batch(TABLES.map((sql) => env.DB.prepare(sql))); ready = true; }
        return await handleApi(request, env, url);
      }
      if (url.pathname !== "/") return Response.redirect(url.origin + "/", 302);
      const nonce = random(16);
      return new Response(PAGE.replaceAll("NONCE", nonce), {
        headers: {
          ...HEADERS,
          "content-type": "text/html; charset=utf-8",
          "content-security-policy": `default-src 'none'; script-src 'nonce-${nonce}'; style-src 'nonce-${nonce}' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src data:; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'`,
        },
      });
    } catch (e) {
      if (e instanceof Stop) return json({ error: e.message }, e.status);
      console.error(e);
      return json({ error: "Something went wrong. Try again in a minute." }, 500);
    }
  },
};
