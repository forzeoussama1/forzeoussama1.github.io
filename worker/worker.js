// Setup Motafar counter — Cloudflare Worker + D1 (free plan).
// Routes: POST /vote, GET /results, POST /click, POST /visit, GET /stats?key=...
// Binding: DB (D1 database). The worker makes its own random salt and stats key on first use
// (table config); read the stats key in the D1 console: SELECT v FROM config WHERE k = 'stats_key';
//
// D1 schema (run once in the D1 console):
// CREATE TABLE IF NOT EXISTS votes (device TEXT PRIMARY KEY, choice TEXT NOT NULL, iph TEXT NOT NULL, ts INTEGER NOT NULL);
// CREATE INDEX IF NOT EXISTS votes_ip ON votes (iph, ts);
// CREATE TABLE IF NOT EXISTS clicks (day TEXT, p TEXT, s TEXT, r TEXT, n INTEGER, PRIMARY KEY (day, p, s, r));
// CREATE TABLE IF NOT EXISTS visits (day TEXT, r TEXT, n INTEGER, PRIMARY KEY (day, r));
// CREATE TABLE IF NOT EXISTS config (k TEXT PRIMARY KEY, v TEXT);

const ORIGINS = ["https://forzeoussama1.github.io"];
const CHOICES = ["setup", "clavier", "casque", "ecran", "tapis"];
const MAX_VOTES_PER_IP_PER_DAY = 20;

function cors(req) {
  const o = req.headers.get("Origin") || "";
  return {
    "Access-Control-Allow-Origin": ORIGINS.includes(o) ? o : ORIGINS[0],
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "content-type",
    "Vary": "Origin",
  };
}
const json = (req, body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json", ...cors(req) } });

const clean = (v, n) => String(v ?? "").replace(/[^\w .@+\-éèàç]/gi, "").slice(0, n);

async function hashIp(ip, salt) {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(salt + "|" + ip));
  return [...new Uint8Array(buf)].slice(0, 12).map((b) => b.toString(16).padStart(2, "0")).join("");
}

async function conf(env, k) {
  let row = await env.DB.prepare("SELECT v FROM config WHERE k = ?").bind(k).first();
  if (!row) {
    await env.DB.prepare("INSERT OR IGNORE INTO config (k, v) VALUES (?, ?)").bind(k, crypto.randomUUID().replace(/-/g, "")).run();
    row = await env.DB.prepare("SELECT v FROM config WHERE k = ?").bind(k).first();
  }
  return row.v;
}

async function counts(env) {
  const { results } = await env.DB.prepare("SELECT choice, COUNT(*) AS n FROM votes GROUP BY choice").all();
  const c = {};
  for (const r of results) c[r.choice] = r.n;
  return c;
}

async function body(req) {
  try { return JSON.parse(await req.text()); } catch { return {}; }
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (req.method === "OPTIONS") return new Response(null, { headers: cors(req) });
    const day = new Date().toISOString().slice(0, 10);

    try {
      if (url.pathname === "/results" && req.method === "GET") {
        return json(req, { counts: await counts(env) });
      }

      if (url.pathname === "/vote" && req.method === "POST") {
        const b = await body(req);
        const choice = clean(b.c, 20), device = clean(b.d, 64);
        if (!CHOICES.includes(choice) || device.length < 8) return json(req, { error: "bad request" }, 400);
        const prev = await env.DB.prepare("SELECT choice FROM votes WHERE device = ?").bind(device).first();
        if (prev) return json(req, { counts: await counts(env), mine: prev.choice, already: true });
        const iph = await hashIp(req.headers.get("CF-Connecting-IP") || "", await conf(env, "salt"));
        const since = Date.now() - 864e5;
        const ipv = await env.DB.prepare("SELECT COUNT(*) AS n FROM votes WHERE iph = ? AND ts > ?").bind(iph, since).first();
        if (ipv && ipv.n >= MAX_VOTES_PER_IP_PER_DAY) return json(req, { counts: await counts(env), error: "limit" }, 429);
        await env.DB.prepare("INSERT INTO votes (device, choice, iph, ts) VALUES (?, ?, ?, ?)").bind(device, choice, iph, Date.now()).run();
        return json(req, { counts: await counts(env), mine: choice });
      }

      if (url.pathname === "/click" && req.method === "POST") {
        const b = await body(req);
        const p = clean(b.p, 20), s = clean(b.s, 40), r = clean(b.r, 40);
        if (!p || !s) return json(req, { ok: false }, 400);
        await env.DB.prepare("INSERT INTO clicks (day, p, s, r, n) VALUES (?, ?, ?, ?, 1) ON CONFLICT (day, p, s, r) DO UPDATE SET n = n + 1")
          .bind(day, p, s, r).run();
        return json(req, { ok: true });
      }

      if (url.pathname === "/visit" && req.method === "POST") {
        const b = await body(req);
        const r = clean(b.r, 40);
        if (!r) return json(req, { ok: false }, 400);
        await env.DB.prepare("INSERT INTO visits (day, r, n) VALUES (?, ?, 1) ON CONFLICT (day, r) DO UPDATE SET n = n + 1").bind(day, r).run();
        return json(req, { ok: true });
      }

      if (url.pathname === "/stats" && req.method === "GET") {
        const key = await conf(env, "stats_key");
        if (url.searchParams.get("key") !== key) return json(req, { error: "no" }, 403);
        const q = (sql) => env.DB.prepare(sql).all().then((x) => x.results);
        return json(req, {
          votes: await counts(env),
          clicksByProduct: await q("SELECT p, SUM(n) AS n FROM clicks GROUP BY p ORDER BY n DESC"),
          clicksByShop: await q("SELECT s, SUM(n) AS n FROM clicks GROUP BY s ORDER BY n DESC"),
          clicksByDay: await q("SELECT day, SUM(n) AS n FROM clicks GROUP BY day ORDER BY day DESC LIMIT 30"),
          visitsByTag: await q("SELECT r, SUM(n) AS n FROM visits GROUP BY r ORDER BY n DESC"),
          clicksByTag: await q("SELECT r, SUM(n) AS n FROM clicks WHERE r <> '' GROUP BY r ORDER BY n DESC"),
        });
      }
    } catch (err) {
      return json(req, { error: "server" }, 500);
    }
    return json(req, { error: "not found" }, 404);
  },
};
