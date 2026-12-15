import adminHtml from "./admin/index.html";
// .txt so Wrangler bundles the source. These must match admin/admin.css and admin/admin.js.
import adminCss from "./admin/admin.css.txt";
import adminJs from "./admin/admin.js.txt";
import baseline from "./data/site.json";
import { handleApi, savedSite } from "./admin/api.mjs";
import { applyPage, bustAssets } from "./admin/cms.mjs";
import { isPrivate } from "./admin/private.mjs";

const ADMIN_FILES = {
  html: { body: adminHtml, type: "text/html; charset=utf-8" },
  css: { body: adminCss, type: "text/css; charset=utf-8" },
  js: { body: adminJs, type: "text/javascript; charset=utf-8" },
};

function text(status, message, extra) {
  const headers = new Headers(extra || {});
  headers.set("cache-control", "no-store");
  headers.set("x-content-type-options", "nosniff");
  if (!headers.has("content-type")) headers.set("content-type", "text/plain; charset=utf-8");
  return new Response(message, { status, headers });
}

function adminFile(kind, method) {
  if (method !== "GET" && method !== "HEAD") return text(405, "Method not allowed");
  const file = ADMIN_FILES[kind];
  const responseHeaders = new Headers();
  responseHeaders.set("content-type", file.type);
  responseHeaders.set("cache-control", "no-store");
  responseHeaders.set("x-content-type-options", "nosniff");
  responseHeaders.set("x-robots-tag", "noindex, nofollow");
  responseHeaders.set("x-frame-options", "DENY");
  responseHeaders.set("referrer-policy", "no-referrer");
  return new Response(method === "HEAD" ? null : file.body, { status: 200, headers: responseHeaders });
}

function langOf(pathname) {
  return pathname === "/sr" || pathname.startsWith("/sr/") ? "sr" : "en";
}

async function fromAssets(request, env) {
  const response = await env.ASSETS.fetch(request);
  if (request.method !== "GET" || !response.ok) return response;
  let site = null;
  try {
    site = await savedSite(env);
  } catch {
    return response;
  }
  if (!site) return response;
  const type = response.headers.get("content-type") || "";
  const path = new URL(request.url).pathname;
  if (type.includes("text/html")) {
    const html = await response.text();
    let rendered = html;
    try {
      rendered = applyPage(html, site, langOf(path));
    } catch {
      rendered = html;
    }
    const headers = new Headers(response.headers);
    headers.set("content-type", "text/html; charset=utf-8");
    headers.set("cache-control", "public, max-age=0, must-revalidate");
    headers.delete("content-length");
    headers.delete("etag");
    return new Response(rendered, { status: response.status, headers });
  }
  if ((path === "/styles.css" || path.endsWith("/styles.css")) && site.assets && Object.keys(site.assets).length) {
    const css = bustAssets(await response.text(), site.assets);
    const headers = new Headers(response.headers);
    headers.set("content-type", "text/css; charset=utf-8");
    headers.set("cache-control", "public, max-age=0, must-revalidate");
    headers.delete("content-length");
    headers.delete("etag");
    return new Response(css, { status: response.status, headers });
  }
  return response;
}

async function retreatPhoto(request, env, pathname) {
  if (request.method !== "GET" && request.method !== "HEAD") return text(405, "Method not allowed");
  let key = pathname.slice(1);
  try {
    key = decodeURIComponent(key);
  } catch {
    return text(404, "Not found");
  }
  if (!key.startsWith("img/previous/") || key.includes("..")) return text(404, "Not found");
  const object = await env.RETREAT_PHOTOS.get(key);
  if (!object) return text(404, "Not found");
  const headers = new Headers();
  object.writeHttpMetadata(headers);
  headers.set("content-type", "image/webp");
  headers.set("cache-control", "public, max-age=2592000");
  headers.set("etag", object.httpEtag);
  return new Response(request.method === "HEAD" ? null : object.body, { headers });
}

async function siteImage(request, env, pathname) {
  if (request.method !== "GET" && request.method !== "HEAD") return text(405, "Method not allowed");
  const key = pathname.slice(1);
  if (!key.startsWith("img/") || key.includes("..")) return text(404, "Not found");
  const site = await savedSite(env);
  const meta = site && site.assets && site.assets[key];
  if (meta) {
    const object = await env.RETREAT_PHOTOS.get(key);
    if (object) {
      const headers = new Headers();
      headers.set("content-type", meta.type || "application/octet-stream");
      headers.set("cache-control", "public, max-age=300");
      headers.set("x-content-type-options", "nosniff");
      return new Response(request.method === "HEAD" ? null : object.body, { headers });
    }
  }
  return env.ASSETS.fetch(request);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const pathname = url.pathname;
    if (isPrivate(pathname)) return text(404, "Not found");
    if (pathname.startsWith("/api/")) {
      const parts = pathname.split("/").filter(Boolean);
      return handleApi(request, env, parts, baseline);
    }
    if (pathname === "/admin" || pathname === "/admin/" || pathname === "/admin/index.html") {
      return adminFile("html", request.method);
    }
    if (pathname === "/admin/admin.css") return adminFile("css", request.method);
    if (pathname === "/admin/admin.js") return adminFile("js", request.method);
    if (pathname.startsWith("/admin/") || pathname === "/admin") return text(404, "Not found");
    if (pathname.startsWith("/img/previous/")) return retreatPhoto(request, env, pathname);
    if (pathname.startsWith("/img/")) return siteImage(request, env, pathname);
    return fromAssets(request, env);
  },
};
