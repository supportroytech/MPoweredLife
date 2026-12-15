export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname.startsWith("/img/previous/")) {
      if (request.method !== "GET" && request.method !== "HEAD") {
        return new Response("Method not allowed", { status: 405 });
      }
      let key = decodeURIComponent(url.pathname.slice(1));
      if (!key.startsWith("img/previous/") || key.includes("..")) {
        return new Response("Not found", { status: 404 });
      }
      const object = await env.RETREAT_PHOTOS.get(key);
      if (!object) return new Response("Not found", { status: 404 });
      const headers = new Headers();
      object.writeHttpMetadata(headers);
      headers.set("Content-Type", "image/webp");
      headers.set("Cache-Control", "public, max-age=2592000");
      headers.set("ETag", object.httpEtag);
      return new Response(request.method === "HEAD" ? null : object.body, { headers });
    }
    return env.ASSETS.fetch(request);
  },
};
