import fs from "node:fs";
import { FAIL_LIMIT, lockoutWait, noteFailure, passwordMatches, sha256Hex, timingSafeEqual } from "./auth.mjs";
import { applyPage } from "./cms.mjs";
import { handleApi, parseMultipart, resetState } from "./api.mjs";
import { isPrivate } from "./private.mjs";

let failed = 0;

function assert(cond, message) {
  if (!cond) {
    failed += 1;
    console.error("FAIL", message);
  }
}

const baseline = JSON.parse(fs.readFileSync(new URL("../data/site.json", import.meta.url), "utf8"));
const root = new URL("../", import.meta.url);
assert(fs.readFileSync(new URL("admin/admin.js", root), "utf8") === fs.readFileSync(new URL("admin/admin.js.txt", root), "utf8"), "admin.js.txt matches admin.js");
assert(fs.readFileSync(new URL("admin/admin.css", root), "utf8") === fs.readFileSync(new URL("admin/admin.css.txt", root), "utf8"), "admin.css.txt matches admin.css");

function memoryR2() {
  const store = new Map();
  return {
    store,
    async get(key) {
      const hit = store.get(key);
      if (!hit) return null;
      return {
        text: async () => new TextDecoder().decode(hit.bytes),
        body: hit.bytes,
        httpMetadata: { contentType: hit.type },
        writeHttpMetadata(headers) { if (hit.type) headers.set("content-type", hit.type); },
        httpEtag: '"x"',
      };
    },
    async put(key, value, opts) {
      const bytes = typeof value === "string" ? new TextEncoder().encode(value) : Uint8Array.from(value);
      store.set(key, { bytes, type: opts && opts.httpMetadata && opts.httpMetadata.contentType || "" });
    },
    async delete(key) { store.delete(key); },
  };
}

async function call(binding, secret, path, { method = "GET", body, cookie, ip = "203.0.113.8" } = {}) {
  const headers = { "cf-connecting-ip": ip };
  if (cookie) headers.cookie = cookie;
  let payload;
  if (body != null) {
    headers["content-type"] = "application/json";
    payload = JSON.stringify(body);
  }
  const request = new Request(`https://m-powered.life${path}`, { method, headers, body: payload });
  const parts = path.split("/").filter(Boolean);
  return handleApi(request, { ADMIN_PASSWORD: secret, RETREAT_PHOTOS: binding }, parts, baseline);
}

const digest = await sha256Hex("hunter2");
assert(await passwordMatches("hunter2", "hunter2"), "plain password matches");
assert(await passwordMatches("hunter2", "  hunter2\n"), "secret whitespace is ignored");
assert(await passwordMatches("hunter2", digest), "sha256 hex secret matches");
assert(await passwordMatches("hunter2", digest.toUpperCase()), "sha256 hex is case-insensitive");
assert(!(await passwordMatches("nope", "hunter2")), "wrong password does not match");
assert(!(await passwordMatches("hunter2", "")), "empty secret does not match");
assert(!(await passwordMatches("", "hunter2")), "empty password does not match");
assert(timingSafeEqual("abc", "abc") && !timingSafeEqual("abc", "abd") && !timingSafeEqual("abc", "abcd"), "constant-time compare");

let bucket = null;
const start = 1_700_000_000_000;
for (let i = 0; i < FAIL_LIMIT; i++) bucket = noteFailure(bucket, start);
assert(lockoutWait(bucket, start + 1000) > 0, "eight failures start the pause");
assert(lockoutWait(bucket, start + 16 * 60 * 1000) === 0, "pause ends after the window");

assert(isPrivate("/README.md") && isPrivate("/data/site.json") && isPrivate("/data/auth.json"), "private data");
assert(isPrivate("/cook/cms.py") && isPrivate("/worker.js") && isPrivate("/wrangler.jsonc"), "private source");
assert(isPrivate("/admin_server.py") && isPrivate("/requirements.txt") && isPrivate("/.git/config"), "private extras");
assert(!isPrivate("/admin") && !isPrivate("/index.html") && !isPrivate("/img/logo-color.jpg"), "public paths stay public");

const index = fs.readFileSync(new URL("../index.html", import.meta.url), "utf8");
const serbian = fs.readFileSync(new URL("../sr/index.html", import.meta.url), "utf8");
const edited = structuredClone(baseline);
edited.copy["home.tagline"] = "CHANGED TAGLINE";
const rendered = applyPage(index, edited, "en");
const renderedSr = applyPage(serbian, edited, "sr");
assert(rendered.includes("CHANGED TAGLINE"), "english tagline is applied");
assert(!rendered.includes(">Reset Your Body. Awaken Your Spirit. Live Your Pure Essence.<"), "old english tagline is replaced");
assert(rendered.includes('class="footer-credit"') && rendered.includes("Designed by Roy Tech"), "english credit stays");
assert(rendered.includes('href="https://www.roytech.solutions"') && rendered.includes('rel="noopener"'), "credit link stays");
assert(renderedSr.includes("Resetuj svoje telo"), "serbian tagline is left in Serbian");
assert(!renderedSr.includes("CHANGED TAGLINE"), "english tagline does not replace Serbian");
assert(renderedSr.includes("Designed by Roy Tech"), "serbian credit stays in English");
assert((rendered.match(/footer-credit/g) || []).length === 1, "one credit");

resetState();
const binding = memoryR2();
let res = await call(binding, undefined, "/api/login", { method: "POST", body: { password: "hunter2" } });
let data = await res.json();
assert(res.status === 503 && data.error === "Admin password not configured", "missing secret fails closed");

res = await call(binding, "hunter2", "/api/site");
data = await res.json();
assert(res.status === 401 && data.error === "Please sign in.", "site api requires auth");

res = await call(binding, "hunter2", "/api/copy", { method: "PUT", body: { "home.tagline": "x" } });
assert(res.status === 401, "copy write requires auth");

res = await call(binding, "hunter2", "/api/offers", { method: "POST", body: { title: "x" } });
assert(res.status === 401, "offer write requires auth");

res = await call(binding, "hunter2", "/api/login", { method: "POST", body: { password: "wrong" }, ip: "203.0.113.9" });
data = await res.json();
assert(res.status === 401 && data.error === "That password is not right.", "wrong password is not the missing-secret message");
assert(data.error !== "Admin password not configured", "configured secret does not say missing");

for (let i = 0; i < FAIL_LIMIT - 1; i++) {
  res = await call(binding, "hunter2", "/api/login", { method: "POST", body: { password: "wrong" }, ip: "203.0.113.9" });
}
res = await call(binding, "hunter2", "/api/login", { method: "POST", body: { password: "hunter2" }, ip: "203.0.113.9" });
data = await res.json();
assert(res.status === 429 && /Too many tries/.test(data.error), "lockout blocks the next attempt");

resetState();
const binding2 = memoryR2();
res = await call(binding2, `  ${digest}\n`, "/api/login", { method: "POST", body: { password: "hunter2" }, ip: "203.0.113.10" });
data = await res.json();
const cookie = (res.headers.get("set-cookie") || "").split(";")[0];
assert(res.status === 200 && data.ok === true && cookie.startsWith("admin_session="), "digest secret signs in");

res = await call(binding2, digest, "/api/me", { cookie });
assert(res.status === 200, "session cookie opens /api/me");

res = await call(binding2, digest, "/api/site", { cookie });
data = await res.json();
assert(res.status === 200 && data.copy["home.tagline"].includes("Reset Your Body"), "authed site read");

const copy = { ...data.copy, "home.tagline": "SAVED FROM PANEL" };
res = await call(binding2, digest, "/api/copy", { method: "PUT", cookie, body: copy });
data = await res.json();
assert(res.status === 200 && data.copy["home.tagline"] === "SAVED FROM PANEL", "copy write persists");
assert(binding2.store.has("_admin/site.json"), "site document is stored in R2");

const jpeg = new Uint8Array([0xff, 0xd8, 0xff, 0xd9]);
const boundary = "----bound";
const head = `--${boundary}\r\nContent-Disposition: form-data; name="file"; filename="a.jpg"\r\nContent-Type: image/jpeg\r\n\r\n`;
const tail = `\r\n--${boundary}--\r\n`;
const body = new Uint8Array(head.length + jpeg.length + tail.length);
body.set(new TextEncoder().encode(head), 0);
body.set(jpeg, head.length);
body.set(new TextEncoder().encode(tail), head.length + jpeg.length);
const files = parseMultipart(body, `multipart/form-data; boundary=${boundary}`);
assert(files.length === 1 && files[0].filename === "a.jpg" && files[0].data.length === jpeg.length, "multipart photo parse");

if (failed) {
  console.error(`${failed} failed`);
  process.exit(1);
}
console.log("ok");
