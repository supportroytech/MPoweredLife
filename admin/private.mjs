// Paths that must never be served as site files. The owner panel is not in
// this list: the worker serves it itself and gates the data behind a session.

const EXACT = new Set([
  "/worker.js",
  "/wrangler.jsonc",
  "/readme.md",
  "/requirements.txt",
  "/admin_server.py",
  "/start-admin.bat",
  "/.gitignore",
  "/.assetsignore",
  "/.env",
  "/.dev.vars",
]);

export function isPrivate(pathname) {
  const path = String(pathname || "").toLowerCase();
  if (path.includes("..") || path.includes("\\") || path.includes("\0")) return true;
  if (EXACT.has(path)) return true;
  if (path.startsWith("/data/") || path === "/data") return true;
  if (path.startsWith("/cook/") || path === "/cook") return true;
  if (path.startsWith("/docs/") || path === "/docs") return true;
  if (path.endsWith(".md")) return true;
  if (path.startsWith("/private_uploads/") || path === "/private_uploads") return true;
  if (path.startsWith("/.git/") || path === "/.git") return true;
  if (path.startsWith("/.github/") || path === "/.github") return true;
  if (path.startsWith("/.wrangler/") || path === "/.wrangler") return true;
  if (path.startsWith("/_admin/") || path === "/_admin") return true;
  if (path.endsWith(".py") || path.endsWith(".pyc") || path.endsWith(".bat")) return true;
  if (path.endsWith(".env") || path.includes("/.env")) return true;
  return false;
}
