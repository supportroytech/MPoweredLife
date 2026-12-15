import {
  clearCookie,
  clientKey,
  configuredSecret,
  issueToken,
  lockoutWait,
  noteFailure,
  passwordMatches,
  pruneLockouts,
  readCookie,
  sessionCookie,
  stricterBucket,
  verifyToken,
} from "./auth.mjs";
import {
  HttpError,
  addOffer,
  addPhotoMeta,
  catalogItem,
  deleteOffer,
  deleteRetreat,
  deleteUnpublishedPhoto,
  localOnly,
  moveOffer,
  moveRetreat,
  photoOf,
  publicView,
  rememberAsset,
  retreatOf,
  sniffImage,
  updateCopy,
  updateOffer,
  updatePhotoAlt,
  updateRetreat,
  addRetreat,
} from "./cms.mjs";

const SITE_KEY = "_admin/site.json";
const LOCK_KEY = "_admin/lockout.json";
const MAX_JSON = 1_000_000;
const MAX_UPLOAD = 22 * 1024 * 1024;

let siteCache = { at: 0, site: null, missing: true };
let lockMemory = {};

export function resetState() {
  siteCache = { at: 0, site: null, missing: true };
  lockMemory = {};
}

function json(status, body, extra) {
  const headers = new Headers(extra || {});
  headers.set("content-type", "application/json; charset=utf-8");
  headers.set("cache-control", "no-store");
  headers.set("x-content-type-options", "nosniff");
  headers.set("x-robots-tag", "noindex, nofollow");
  return new Response(JSON.stringify(body), { status, headers });
}

function secureRequest(request) {
  return new URL(request.url).protocol === "https:";
}

function sameSite(request) {
  const origin = request.headers.get("Origin");
  if (!origin) return true;
  try {
    return new URL(origin).host === new URL(request.url).host;
  } catch {
    return false;
  }
}

async function r2(env) {
  const binding = env && env.RETREAT_PHOTOS;
  if (!binding || typeof binding.get !== "function") throw new HttpError(500, "Content storage is not available.");
  return binding;
}

export async function savedSite(env) {
  const now = Date.now();
  if (now - siteCache.at < 1500) return siteCache.missing ? null : siteCache.site;
  try {
    const binding = await r2(env);
    const object = await binding.get(SITE_KEY);
    if (!object) {
      siteCache = { at: now, site: null, missing: true };
      return null;
    }
    const site = JSON.parse(await object.text());
    siteCache = { at: now, site, missing: false };
    return site;
  } catch {
    siteCache = { at: now, site: null, missing: true };
    return null;
  }
}

function hydrate(saved, baseline) {
  const base = structuredClone(baseline);
  if (!saved || typeof saved !== "object") return base;
  const site = structuredClone(saved);
  site.copy = { ...base.copy, ...(site.copy || {}) };
  if (!Array.isArray(site.offers)) site.offers = [];
  if (!Array.isArray(site.retreats)) site.retreats = base.retreats;
  if (!site.locales || typeof site.locales !== "object") site.locales = {};
  site.locales.sr = { ...(base.locales && base.locales.sr), ...(site.locales.sr || {}) };
  if (!site.assets || typeof site.assets !== "object") site.assets = {};
  return site;
}

async function persist(env, site) {
  const binding = await r2(env);
  await binding.put(SITE_KEY, JSON.stringify(site), {
    httpMetadata: { contentType: "application/json; charset=utf-8" },
  });
  siteCache = { at: Date.now(), site, missing: false };
}

async function editable(env, baseline) {
  return hydrate(await savedSite(env), baseline);
}

async function readLockMap(env) {
  try {
    const binding = await r2(env);
    const object = await binding.get(LOCK_KEY);
    if (!object) return {};
    const data = JSON.parse(await object.text());
    return data && typeof data === "object" ? data : {};
  } catch {
    return {};
  }
}

async function writeLockMap(env, map) {
  const binding = await r2(env);
  await binding.put(LOCK_KEY, JSON.stringify(map), {
    httpMetadata: { contentType: "application/json" },
  });
}

function usableBucket(bucket, now) {
  if (!bucket || !Number.isInteger(bucket.fails) || !Number.isInteger(bucket.until) || now >= bucket.until) return null;
  return bucket;
}

async function currentBucket(env, key, now) {
  const remote = await readLockMap(env);
  return usableBucket(stricterBucket(lockMemory[key], remote[key]), now);
}

async function rememberFailure(env, key, now) {
  const existing = await currentBucket(env, key, now);
  const next = noteFailure(existing, now);
  lockMemory[key] = next;
  try {
    const map = pruneLockouts(await readLockMap(env), now);
    map[key] = stricterBucket(map[key], next) || next;
    lockMemory = { ...pruneLockouts(lockMemory, now), ...map };
    await writeLockMap(env, pruneLockouts(map, now));
  } catch {
    lockMemory = pruneLockouts(lockMemory, now);
  }
  return next;
}

async function clearFailure(env, key) {
  delete lockMemory[key];
  try {
    const map = await readLockMap(env);
    delete map[key];
    await writeLockMap(env, pruneLockouts(map, Date.now()));
  } catch {
    /* this isolate already forgot the failures */
  }
}

async function readJson(request) {
  const declared = Number(request.headers.get("content-length") || 0);
  if (Number.isFinite(declared) && declared > MAX_JSON) throw new HttpError(400, "That upload is too large.");
  const text = await request.text();
  if (text.length > MAX_JSON) throw new HttpError(400, "That upload is too large.");
  if (!text) return {};
  try {
    const data = JSON.parse(text);
    if (!data || typeof data !== "object" || Array.isArray(data)) throw new HttpError(400, "The form could not be read.");
    return data;
  } catch (error) {
    if (error instanceof HttpError) throw error;
    throw new HttpError(400, "The form could not be read.");
  }
}

function indexOfBytes(hay, needle, from = 0) {
  outer: for (let i = from; i <= hay.length - needle.length; i++) {
    for (let j = 0; j < needle.length; j++) {
      if (hay[i + j] !== needle[j]) continue outer;
    }
    return i;
  }
  return -1;
}

export function parseMultipart(bytes, contentType) {
  const header = String(contentType || "");
  const match = /boundary=("?)([^";]+)\1/.exec(header);
  if (!match) throw new HttpError(400, "Choose a photo and try again.");
  const marker = new TextEncoder().encode(`--${match[2]}`);
  const data = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes);
  const files = [];
  let cursor = indexOfBytes(data, marker);
  if (cursor < 0) throw new HttpError(400, "Choose a photo and try again.");
  while (files.length < 8) {
    let start = cursor + marker.length;
    if (data[start] === 45 && data[start + 1] === 45) break;
    if (data[start] === 13 && data[start + 1] === 10) start += 2;
    else if (data[start] === 10) start += 1;
    const next = indexOfBytes(data, marker, start);
    if (next < 0) break;
    let chunk = data.subarray(start, next);
    if (chunk.length >= 2 && chunk[chunk.length - 2] === 13 && chunk[chunk.length - 1] === 10) chunk = chunk.subarray(0, chunk.length - 2);
    else if (chunk.length && chunk[chunk.length - 1] === 10) chunk = chunk.subarray(0, chunk.length - 1);
    const sep = indexOfBytes(chunk, new Uint8Array([13, 10, 13, 10]));
    const sepLen = sep >= 0 ? 4 : 0;
    const alt = sep >= 0 ? sep : indexOfBytes(chunk, new Uint8Array([10, 10]));
    if (alt < 0) {
      cursor = next;
      continue;
    }
    const head = new TextDecoder().decode(chunk.subarray(0, alt));
    const body = chunk.subarray(alt + (sep >= 0 ? sepLen : 2));
    const name = /name="([^"]*)"/.exec(head);
    const filename = /filename="([^"]*)"/.exec(head);
    if (name && filename && filename[1]) {
      files.push({ name: name[1], filename: filename[1], data: body });
    }
    cursor = next;
  }
  return files;
}

async function readUpload(request) {
  const declared = Number(request.headers.get("content-length") || 0);
  if (Number.isFinite(declared) && declared > MAX_UPLOAD) throw new HttpError(400, "That upload is too large.");
  const bytes = new Uint8Array(await request.arrayBuffer());
  if (bytes.byteLength > MAX_UPLOAD) throw new HttpError(400, "That upload is too large.");
  const files = parseMultipart(bytes, request.headers.get("content-type"));
  if (!files.length) throw new HttpError(400, "Choose a photo first.");
  return files;
}

async function requireUser(request, env) {
  if (!sameSite(request)) throw new HttpError(403, "Open the owner panel on this site and try again.");
  const secret = configuredSecret(env);
  if (!secret || !(await verifyToken(readCookie(request.headers.get("Cookie")), secret))) {
    throw new HttpError(401, "Please sign in.");
  }
  return secret;
}

async function login(request, env) {
  if (!sameSite(request)) throw new HttpError(403, "Open the owner panel on this site and try again.");
  const secret = configuredSecret(env);
  if (!secret) throw new HttpError(503, "Admin password not configured");
  const now = Date.now();
  const key = await clientKey(request);
  const wait = lockoutWait(await currentBucket(env, key, now), now);
  if (wait) {
    return json(429, { error: "Too many tries. Wait a few minutes and try again." }, { "retry-after": String(wait) });
  }
  const body = await readJson(request);
  const password = typeof body.password === "string" ? body.password : "";
  if (!(await passwordMatches(password, secret))) {
    await rememberFailure(env, key, now);
    return json(401, { error: "That password is not right." });
  }
  await clearFailure(env, key);
  const token = await issueToken(secret);
  return json(200, { ok: true }, { "set-cookie": sessionCookie(token, { secure: secureRequest(request) }) });
}

async function finish(env, site) {
  await persist(env, site);
  return json(200, publicView(site));
}

function imageResponse(bytes, type) {
  const headers = new Headers({
    "content-type": type,
    "cache-control": "private, no-store",
    "x-content-type-options": "nosniff",
  });
  return new Response(bytes, { status: 200, headers });
}

async function preview(env, site, retreatId, photoId) {
  const photo = photoOf(retreatOf(site, retreatId), photoId);
  const binding = await r2(env);
  const original = String(photo.original || "");
  if (original.startsWith("_admin/originals/") && !original.includes("..")) {
    const object = await binding.get(original);
    if (object) {
      const type = object.httpMetadata && object.httpMetadata.contentType ? object.httpMetadata.contentType : "application/octet-stream";
      return imageResponse(object.body, type);
    }
  }
  const webp = String(photo.webp || "");
  if (webp.startsWith("img/previous/") && webp.endsWith(".webp") && !webp.includes("..")) {
    const object = await binding.get(webp);
    if (object) return imageResponse(object.body, "image/webp");
  }
  throw new HttpError(404, "That photo is missing.");
}

async function storeOriginal(env, key, bytes, type) {
  const binding = await r2(env);
  await binding.put(key, bytes, { httpMetadata: { contentType: type || "application/octet-stream" } });
}

async function replaceSitePhoto(env, site, photoId, file) {
  if (!file || !file.data || !file.data.byteLength) throw new HttpError(400, "Choose a photo first.");
  if (file.data.byteLength > 20 * 1024 * 1024) throw new HttpError(400, "Photos need to be under 20 MB.");
  const item = catalogItem(photoId);
  const sniffed = sniffImage(file.data);
  if (!sniffed) throw new HttpError(400, "That file is not a JPG, PNG, GIF or WebP photo.");
  const destExt = item.file.split(".").pop().toLowerCase();
  const wanted = destExt === "jpeg" ? "jpg" : destExt;
  const got = sniffed.ext === "jpeg" ? "jpg" : sniffed.ext;
  if (wanted !== got) throw new HttpError(400, `Use a ${wanted.toUpperCase()} photo for this picture.`);
  const binding = await r2(env);
  await binding.put(item.file, file.data, {
    httpMetadata: { contentType: sniffed.type, cacheControl: "public, max-age=300" },
  });
  rememberAsset(site, item.file, sniffed.type);
  return site;
}

function directionOf(body) {
  const direction = Number(body && body.direction);
  if (direction !== -1 && direction !== 1) throw new HttpError(400, "Move up or down.");
  return direction;
}

export async function handleApi(request, env, parts, baseline) {
  try {
    const method = request.method;
    if (method === "POST" && parts.length === 2 && parts[1] === "login") return await login(request, env);
    await requireUser(request, env);
    if (method === "GET" && parts.length === 2 && parts[1] === "me") return json(200, { ok: true });
    if (method === "POST" && parts.length === 2 && parts[1] === "logout") {
      return json(200, { ok: true }, { "set-cookie": clearCookie(secureRequest(request)) });
    }
    if (method === "GET" && parts.length === 2 && parts[1] === "site") {
      return json(200, publicView(await editable(env, baseline)));
    }
    if (method === "POST" && parts.length === 2 && parts[1] === "password") {
      throw new HttpError(400, "The live site password is the Cloudflare secret ADMIN_PASSWORD. Change it in Workers & Pages > mpoweredlife > Settings > Variables and Secrets. This form only changes the password on the local owner panel.");
    }
    if (method === "PUT" && parts.length === 2 && parts[1] === "copy") {
      return await finish(env, updateCopy(await editable(env, baseline), await readJson(request)));
    }
    if (parts[1] === "offers") return await offers(request, env, method, parts, baseline);
    if (parts[1] === "retreats") return await retreats(request, env, method, parts, baseline);
    if (parts[1] === "photos") return await sitePhotos(request, env, method, parts, baseline);
    return json(404, { error: "That action is not available." });
  } catch (error) {
    if (error instanceof HttpError) return json(error.status, { error: error.message });
    return json(500, { error: "Something went wrong on the server." });
  }
}

async function offers(request, env, method, parts, baseline) {
  if (method === "POST" && parts.length === 2) {
    return finish(env, addOffer(await editable(env, baseline), await readJson(request)));
  }
  if (parts.length === 3 && method === "PUT") {
    return finish(env, updateOffer(await editable(env, baseline), parts[2], await readJson(request)));
  }
  if (parts.length === 3 && method === "DELETE") {
    return finish(env, deleteOffer(await editable(env, baseline), parts[2]));
  }
  if (parts.length === 4 && parts[3] === "move" && method === "POST") {
    const body = await readJson(request);
    return finish(env, moveOffer(await editable(env, baseline), parts[2], directionOf(body)));
  }
  return json(404, { error: "That action is not available." });
}

async function retreats(request, env, method, parts, baseline) {
  if (method === "POST" && parts.length === 2) {
    const body = await readJson(request);
    return finish(env, addRetreat(await editable(env, baseline), body.title));
  }
  if (parts.length === 3 && method === "PUT") {
    const body = await readJson(request);
    return finish(env, updateRetreat(await editable(env, baseline), parts[2], body.title));
  }
  if (parts.length === 3 && method === "DELETE") {
    return finish(env, deleteRetreat(await editable(env, baseline), parts[2]));
  }
  if (parts.length === 4 && parts[3] === "move" && method === "POST") {
    const body = await readJson(request);
    return finish(env, moveRetreat(await editable(env, baseline), parts[2], directionOf(body)));
  }
  if (parts.length === 4 && parts[3] === "photos" && method === "POST") {
    const files = await readUpload(request);
    let site = await editable(env, baseline);
    for (const file of files) {
      const sniffed = sniffImage(file.data);
      if (!sniffed) throw new HttpError(400, "That file is not a JPG, PNG, GIF or WebP photo.");
      const added = addPhotoMeta(site, parts[2], file.filename, file.data.byteLength);
      site = added.site;
      await storeOriginal(env, added.key, file.data, sniffed.type);
    }
    return finish(env, site);
  }
  if (parts.length === 4 && parts[3] === "publish-all" && method === "POST") localOnly();
  if (parts.length >= 5 && parts[3] === "photos") {
    const retreatId = parts[2];
    const photoId = parts[4];
    if (method === "GET" && parts.length === 6 && parts[5] === "preview") {
      return preview(env, await editable(env, baseline), retreatId, photoId);
    }
    if (method === "PUT" && parts.length === 5) {
      const body = await readJson(request);
      return finish(env, updatePhotoAlt(await editable(env, baseline), retreatId, photoId, body.alt));
    }
    if (method === "DELETE" && parts.length === 5) {
      const removed = deleteUnpublishedPhoto(await editable(env, baseline), retreatId, photoId);
      if (removed.original.startsWith("_admin/originals/") && !removed.original.includes("..")) {
        try { await (await r2(env)).delete(removed.original); } catch { /* the panel entry is still removed */ }
      }
      return finish(env, removed.site);
    }
    if (method === "POST" && parts.length === 6 && (parts[5] === "publish" || parts[5] === "unpublish")) localOnly();
  }
  return json(404, { error: "That action is not available." });
}

async function sitePhotos(request, env, method, parts, baseline) {
  if (method !== "POST" || parts.length !== 3) return json(404, { error: "That action is not available." });
  const files = await readUpload(request);
  const site = await replaceSitePhoto(env, await editable(env, baseline), parts[2], files[0]);
  return finish(env, site);
}
