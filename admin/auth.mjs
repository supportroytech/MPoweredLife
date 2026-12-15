// Owner-panel password check. The expected value is the Worker secret
// ADMIN_PASSWORD: either the plain password or its SHA-256 hex digest.

export const FAIL_LIMIT = 8;
export const FAIL_WINDOW_MS = 15 * 60 * 1000;
export const SESSION_MAX_AGE = 14 * 24 * 60 * 60;
const COOKIE = "admin_session";

export function normalizeSecret(value) {
  if (typeof value !== "string") return "";
  return value.replace(/^\uFEFF/, "").replace(/\r/g, "").trim();
}

export function configuredSecret(env) {
  return normalizeSecret(env && env.ADMIN_PASSWORD);
}

export function timingSafeEqual(a, b) {
  const enc = new TextEncoder();
  const left = enc.encode(String(a));
  const right = enc.encode(String(b));
  const len = Math.max(left.length, right.length);
  let diff = left.length ^ right.length;
  for (let i = 0; i < len; i++) diff |= (left[i] || 0) ^ (right[i] || 0);
  return diff === 0;
}

export async function sha256Hex(value) {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(value));
  return [...new Uint8Array(digest)].map((byte) => byte.toString(16).padStart(2, "0")).join("");
}

async function hmacHex(secret, message) {
  const key = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(secret),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"],
  );
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(message));
  return [...new Uint8Array(sig)].map((byte) => byte.toString(16).padStart(2, "0")).join("");
}

// True when `provided` is the password. `expected` may be that password or
// the hex SHA-256 of it. Both checks run so a match is not decided by which
// form was shorter.
export async function passwordMatches(provided, expected) {
  const stored = normalizeSecret(expected);
  const given = typeof provided === "string" ? provided : "";
  if (!stored || !given || given.length > 200) return false;
  const givenHash = await sha256Hex(given);
  const storedHash = await sha256Hex(stored);
  const plain = timingSafeEqual(givenHash, storedHash);
  const storedIsDigest = /^[a-f0-9]{64}$/i.test(stored);
  const digest = timingSafeEqual(givenHash, storedIsDigest ? stored.toLowerCase() : givenHash);
  return plain || (storedIsDigest && digest);
}

export async function issueToken(secret, nowMs = Date.now()) {
  const exp = Math.floor(nowMs / 1000) + SESSION_MAX_AGE;
  const msg = `v1.${exp}`;
  const mac = await hmacHex(secret, msg);
  return `${msg}.${mac}`;
}

export async function verifyToken(token, secret, nowMs = Date.now()) {
  if (!secret || typeof token !== "string") return false;
  const parts = token.split(".");
  if (parts.length !== 3 || parts[0] !== "v1") return false;
  if (!/^\d+$/.test(parts[1]) || !/^[0-9a-f]{64}$/.test(parts[2])) return false;
  const exp = Number(parts[1]);
  const now = Math.floor(nowMs / 1000);
  if (exp < now || exp > now + SESSION_MAX_AGE + 60) return false;
  const mac = await hmacHex(secret, `v1.${exp}`);
  return timingSafeEqual(mac, parts[2]);
}

export function readCookie(header, name = COOKIE) {
  if (!header) return "";
  for (const part of header.split(";")) {
    const i = part.indexOf("=");
    if (i === -1) continue;
    if (part.slice(0, i).trim() === name) return part.slice(i + 1).trim();
  }
  return "";
}

export function sessionCookie(token, { secure = false, maxAge = SESSION_MAX_AGE } = {}) {
  const bits = [`${COOKIE}=${token}`, "HttpOnly", "Path=/", "SameSite=Lax", `Max-Age=${maxAge}`];
  if (secure) bits.push("Secure");
  return bits.join("; ");
}

export function clearCookie(secure) {
  return sessionCookie("", { secure, maxAge: 0 });
}

export async function clientKey(request) {
  const ip = (request.headers.get("CF-Connecting-IP") || "unknown").trim() || "unknown";
  return sha256Hex(`mpowered-admin:${ip}`);
}

export function lockoutWait(bucket, now) {
  if (!bucket || !Number.isInteger(bucket.fails) || !Number.isInteger(bucket.until)) return 0;
  if (bucket.fails >= FAIL_LIMIT && now < bucket.until) {
    return Math.max(1, Math.ceil((bucket.until - now) / 1000));
  }
  return 0;
}

export function noteFailure(bucket, now) {
  if (!bucket || now >= bucket.until) return { fails: 1, until: now + FAIL_WINDOW_MS };
  return { fails: bucket.fails + 1, until: bucket.until };
}

export function pruneLockouts(map, now) {
  const out = {};
  for (const [key, bucket] of Object.entries(map || {})) {
    if (bucket && Number.isInteger(bucket.until) && now < bucket.until) out[key] = bucket;
  }
  const keys = Object.keys(out);
  if (keys.length > 500) {
    keys.sort((a, b) => out[a].until - out[b].until);
    for (const key of keys.slice(0, keys.length - 500)) delete out[key];
  }
  return out;
}

export function stricterBucket(a, b) {
  if (!a) return b || null;
  if (!b) return a;
  return a.fails >= b.fails ? a : b;
}
