// Content edits for the owner panel. Pages stay as static HTML; when a saved
// site document exists, the worker fills each data-cms region from it.

export class HttpError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

const ID_RE = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const PHOTO_RE = /^[a-f0-9]{3,16}$/;
const OFFER_RE = /^o[a-f0-9]{8}$/;

export const FIELDS = [
  { id: "settings.email", group: "Site", label: "Contact email", type: "line", max: 80, hint: "Used on the contact form and the phone notice." },
  { id: "settings.headerCta", group: "Site", label: "Header button", type: "line", max: 28, hint: "Short label in the top-right button." },
  { id: "settings.footer", group: "Site", label: "Footer line", type: "line", max: 120 },
  { id: "home.tagline", group: "Home", label: "Gold tagline", type: "line", max: 140 },
  { id: "home.introLead", group: "Home", label: "Intro, first paragraph", type: "prose", max: 800, apply: false, rows: 5, hint: "Each line break is a new line on desktop and flows together on a phone." },
  { id: "home.introWide", group: "Home", label: "Intro, second paragraph", type: "prose", max: 1200, apply: false, rows: 6, hint: "Same line-break behaviour as the first paragraph." },
  { id: "about.title", group: "About", label: "Heading", type: "line", max: 80 },
  { id: "about.p1", group: "About", label: "Opening paragraph", type: "prose", max: 600, rows: 4 },
  { id: "about.p2", group: "About", label: "Second paragraph", type: "prose", max: 600, rows: 4 },
  { id: "about.p3", group: "About", label: "Third paragraph", type: "prose", max: 600, rows: 4 },
  { id: "about.milica", group: "About", label: "Milica’s introduction", type: "paras", max: 4000, rows: 12, hint: "Leave a blank line between paragraphs." },
  { id: "about.tools", group: "About", label: "Milica’s tools", type: "lines", max: 2000, rows: 8, hint: "One tool per line." },
  { id: "about.milicaClose", group: "About", label: "Milica’s closing paragraphs", type: "paras", max: 1600, rows: 6, hint: "Leave a blank line between paragraphs." },
  { id: "about.mukund", group: "About", label: "Mukund", type: "paras", max: 4000, rows: 14, hint: "Leave a blank line between paragraphs." },
  { id: "retreats.intro", group: "Retreats", label: "Opening paragraph", type: "prose", max: 800, rows: 4 },
  { id: "retreats.detoxTitle", group: "Retreats", label: "Detox heading", type: "line", max: 80 },
  { id: "retreats.detox", group: "Retreats", label: "Detox paragraphs", type: "paras", max: 1200, rows: 5, hint: "Leave a blank line between paragraphs." },
  { id: "retreats.familyTitle", group: "Retreats", label: "Family heading", type: "line", max: 80 },
  { id: "retreats.family", group: "Retreats", label: "Family paragraphs", type: "paras", max: 1200, rows: 5, hint: "Leave a blank line between paragraphs." },
  { id: "retreats.fitnessTitle", group: "Retreats", label: "Fitness heading", type: "line", max: 80 },
  { id: "retreats.fitnessNote", group: "Retreats", label: "Fitness availability note", type: "line", max: 80 },
  { id: "retreats.fitness", group: "Retreats", label: "Fitness paragraphs", type: "paras", max: 1600, rows: 8, hint: "Leave a blank line between paragraphs." },
  { id: "upcoming.title", group: "Upcoming", label: "Heading", type: "line", max: 80 },
  { id: "upcoming.lead", group: "Upcoming", label: "Line under the heading", type: "line", max: 160 },
  { id: "contact.title", group: "Contact", label: "Heading", type: "line", max: 80 },
  { id: "contact.sub", group: "Contact", label: "Line under the heading", type: "line", max: 180 },
];

const SITE_PHOTO_SEED = [
  ["home-hero", "Hero", "Home", "home-hero.jpg"],
  ["home-services", "Background behind the services", "Home", "home-services.jpg"],
  ["home-closing", "Closing banner", "Home", "home-closing.jpg"],
  ["about-milica", "Milica", "About", "about-milica.jpg"],
  ["about-mukund", "Mukund", "About", "about-mukund.jpg"],
  ["contact", "Contact", "Contact", "contact.jpg"],
  ["detox-smoothie", "Smoothie", "Total Body Cleanse", "detox-smoothie.jpg"],
  ["detox-herbs", "Herbs", "Total Body Cleanse", "detox-herbs.jpg"],
  ["detox-tea", "Tea", "Total Body Cleanse", "detox-tea.jpg"],
  ["scalp-1", "Hair", "Scalp Detox", "scalp-1.jpg"],
  ["scalp-2", "Scalp treatment", "Scalp Detox", "scalp-2.jpg"],
  ["scalp-3", "Face treatment", "Scalp Detox", "scalp-3.jpg"],
  ["breathwork", "By the sea", "Conscious Gapless Breathing", "breathwork.jpg"],
  ["harmonyum-1", "Head treatment", "Harmonyum", "harmonyum-1.jpg"],
  ["harmonyum-2", "Spine treatment", "Harmonyum", "harmonyum-2.jpg"],
  ["harmonyum-3", "Hands", "Harmonyum", "harmonyum-3.jpg"],
  ["retreats-1", "Beach meditation", "Retreats", "retreats-1.jpg"],
  ["retreats-2", "Stacked stones", "Retreats", "retreats-2.jpg"],
  ["mukti", "Mukti Yoga", "Online classes", "mukti.jpg"],
  ["logo-color", "Colour logo", "Brand", "logo-color.jpg"],
  ["logo-black", "Footer logo", "Brand", "logo-black.png"],
  ["mobile-notice", "Phone notice photo", "Brand", "mobile-notice.jpg"],
  ["footer-paint", "Footer texture", "Brand", "footer-paint.jpg"],
];

const TESTIMONIALS = [
  ["t-detox", 6, "Total Body Cleanse testimonial"],
  ["t-scalp", 5, "Scalp testimonial"],
  ["t-harmonyum", 6, "Harmonyum testimonial"],
  ["t-retreats", 5, "Retreat testimonial"],
];

const RETREAT_TITLES = {
  "spain-2025": "DETOKS RETREAT – ŠPANIJA 2025.",
  "croatia-2024": "DETOKS RETREAT – HRVATSKA 2024.",
  "austria-family-2024": "PORODIČNI DETOKS – AUSTRIJA 2024.",
  "serbia-rtanj-2023": "DETOKS RETREAT – SRBIJA – RTANJ 2023.",
  "croatia-2023": "DETOKS RETREAT – HRVATSKA 2023.",
  "austria-family-2023": "PORODIČNI DETOKS – AUSTRIJA 2023.",
  "switzerland-2023": "VIKEND ZDRAVLJA – ŠVAJCARSKA 2023.",
  "ohrid-2023": "DETOKS RETREAT – OHRID 2023.",
  "croatia-istra-2022": "DETOKS RETREAT – HRVATSKA 2022. ISTRA",
  "croatia-dalmatia-2022": "DETOKS RETREAT – HRVATSKA 2022. / DALMACIJA",
};

const LOCAL_ONLY = "Publishing retreat photos as WebP runs on the local owner panel only. The live site cannot convert images.";

function catalog() {
  const items = SITE_PHOTO_SEED.map(([id, label, group, filename]) => ({
    id, label, group, file: `img/${filename}`,
  }));
  for (const [prefix, count, label] of TESTIMONIALS) {
    for (let i = 1; i <= count; i++) {
      items.push({
        id: `${prefix}-${i}`,
        label: `${label} ${i}`,
        group: "Testimonials",
        file: `img/${prefix}-${i}.jpg`,
      });
    }
  }
  return items;
}

const PHOTO_CATALOG = catalog();

export function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (ch) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#x27;",
  }[ch]));
}

function normalize(text) {
  return String(text ?? "").replace(/\r\n/g, "\n").replace(/\r/g, "\n");
}

function cleanValue(field, value) {
  if (typeof value !== "string") throw new HttpError(400, `${field.label} needs to be text.`);
  let text = normalize(value).trim();
  if (text.length > field.max) throw new HttpError(400, `${field.label} is too long.`);
  if (field.type === "line") text = text.replace(/\s+/g, " ").trim();
  if (field.id === "settings.email" && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(text)) {
    throw new HttpError(400, "Enter a real email address.");
  }
  if (field.id === "settings.headerCta" && !text) throw new HttpError(400, "The header button needs a label.");
  if (field.id === "settings.footer" && !text) throw new HttpError(400, "The footer line cannot be empty.");
  return text;
}

function clip(value, limit) {
  const text = normalize(typeof value === "string" ? value : "").trim();
  if (text.length > limit) throw new HttpError(400, "That text is too long.");
  return text;
}

function prose(text) {
  return normalize(text).split("\n").map((line) => esc(line)).join("<br>\n");
}

function desk(text) {
  return normalize(text).split("\n").map((line) => esc(line)).join('<br class="d">\n');
}

function renderField(field, value) {
  const text = value == null ? "" : String(value);
  if (field.type === "line") return esc(text);
  if (field.type === "prose") return prose(text);
  if (field.type === "desk") return desk(text);
  if (field.type === "lines") {
    return normalize(text).split("\n").map((line) => line.trim()).filter(Boolean).map((line) => `<li>${esc(line)}</li>`).join("");
  }
  if (field.type === "paras") {
    return text.trim().split(/\n\s*\n/).filter((block) => block.trim()).map((block) => `<p>${prose(block.trim())}</p>`).join("");
  }
  throw new HttpError(400, `Unknown field type ${field.type}`);
}

function brand(text) {
  return text.replace(/M ?Powered Life/, (name) => `<span class="script">${name}</span>`);
}

function copyFor(site, lang) {
  const english = site.copy || {};
  if (lang !== "sr") return english;
  const merged = { ...english, ...((site.locales || {}).sr || {}) };
  merged["settings.email"] = english["settings.email"] ?? merged["settings.email"] ?? "";
  return merged;
}

function liveOffers(offers) {
  return (offers || []).filter((offer) => offer && offer.live);
}

function offerArticle(offer, lang) {
  const title = esc(offer.title || "");
  const meta = [offer.dates, offer.place].filter(Boolean).join(" · ");
  const reserve = lang === "sr" ? "Rezervišite mesto" : "Reserve your place";
  const bits = [`<article class="offer-card"><h2>${title}</h2>`];
  if (meta) bits.push(`<p class="offer-meta">${esc(meta)}</p>`);
  if (offer.price) bits.push(`<p class="offer-price">${esc(offer.price)}</p>`);
  if (offer.detail) bits.push(`<p>${prose(offer.detail)}</p>`);
  bits.push(`<a class="pill" href="contact.html">${esc(reserve)}</a></article>`);
  return bits.join("");
}

function renderHomeOffers(offers, lang) {
  const live = liveOffers(offers);
  if (!live.length) return "";
  const heading = lang === "sr" ? "Trenutne ponude" : "Current offers";
  return `<h2 class="home-offers-title">${esc(heading)}</h2><div class="offer-grid">${live.map((offer) => offerArticle(offer, lang)).join("")}</div>`;
}

function renderOfferCards(offers, lang) {
  const live = liveOffers(offers);
  if (!live.length) {
    const empty = lang === "sr" ? "Novi datumi retreat programa biće objavljeni ovde." : "New retreat dates will be announced here.";
    return `<p class="offer-empty">${esc(empty)}</p>`;
  }
  return live.map((offer) => offerArticle(offer, lang)).join("");
}

function photoWord(count, lang) {
  if (lang !== "sr") return `${count} photos`;
  let word = "fotografija";
  if (count % 10 === 1 && count % 100 !== 11) word = "fotografija";
  else if ([2, 3, 4].includes(count % 10) && ![12, 13, 14].includes(count % 100)) word = "fotografije";
  return `${count} ${word}`;
}

function retreatTitle(retreat, lang) {
  if (lang === "sr") return RETREAT_TITLES[retreat.id] || retreat.title || "";
  return retreat.title || "";
}

function publishedPhotos(retreat) {
  return (retreat.photos || []).filter((photo) => photo && photo.published && String(photo.webp || "").endsWith(".webp"));
}

function renderPrevious(retreats, lang) {
  const items = (retreats || []).map((retreat) => {
    const title = esc(retreatTitle(retreat, lang));
    const ready = publishedPhotos(retreat);
    let name = title;
    let count = "";
    if (ready.length && ID_RE.test(retreat.id || "")) {
      name = `<a href="${esc(`retreat/${retreat.id}.html`)}">${title}</a>`;
      count = `<p class="past-count">${esc(photoWord(ready.length, lang))}</p>`;
    }
    return `<li><p class="past-name">${name}</p>${count}</li>`;
  });
  return `<ul class="past-list">${items.join("")}</ul>`;
}

function blocks(site, lang) {
  const copy = copyFor(site, lang);
  const rendered = {};
  for (const field of FIELDS) {
    // A site saved before a field existed keeps that section's static text.
    if (field.apply !== false && field.id in copy) rendered[field.id] = renderField(field, copy[field.id] ?? "");
  }
  const lead = brand(prose(copy["home.introLead"] || ""));
  const wide = prose(copy["home.introWide"] || "");
  rendered["home.intro"] = `<p>${lead}</p>\n<p class="wide">${wide}</p>`;
  rendered["home.offers"] = renderHomeOffers(site.offers, lang);
  rendered["offers.list"] = renderOfferCards(site.offers, lang);
  rendered["previous.list"] = renderPrevious(site.retreats, lang);
  return rendered;
}

export function replaceInner(page, key, inner) {
  const escaped = key.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const pattern = new RegExp(
    `(<(?<tag>[a-zA-Z0-9]+)\\b[^>]*\\sdata-cms="${escaped}"[^>]*>)([\\s\\S]*?)(</\\k<tag>>)`,
    "g",
  );
  return page.replace(pattern, (_match, open, _tag, _body, close) => open + inner + close);
}

export function bustAssets(text, assets) {
  if (!assets) return text;
  let out = text;
  for (const [file, meta] of Object.entries(assets)) {
    if (!file.startsWith("img/") || file.includes("..") || file.includes("?") || file.includes("\\")) continue;
    const version = Number(meta && meta.updated) || 0;
    if (!version) continue;
    const escaped = file.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    out = out.replace(new RegExp(`${escaped}(?:\\?v=\\d+)?`, "g"), `${file}?v=${version}`);
  }
  return out;
}

export function applyPage(html, site, lang) {
  let updated = html;
  for (const [key, inner] of Object.entries(blocks(site, lang === "sr" ? "sr" : "en"))) {
    updated = replaceInner(updated, key, inner);
  }
  const email = esc((site.copy || {})["settings.email"] || "");
  updated = updated.replace(/data-mailto="[^"]*"/g, `data-mailto="${email}"`);
  return bustAssets(updated, site.assets);
}

export function publicView(site) {
  return {
    fields: FIELDS.map((field) => {
      const view = {};
      for (const key of ["id", "group", "label", "type", "max", "hint", "rows"]) {
        if (key in field) view[key] = field[key];
      }
      return view;
    }),
    copy: site.copy,
    offers: site.offers || [],
    retreats: (site.retreats || []).map((retreat) => ({
      id: retreat.id,
      title: retreat.title || "",
      photos: (retreat.photos || []).map((photo) => ({
        id: photo.id,
        alt: photo.alt || "",
        published: Boolean(photo.published && String(photo.webp || "").endsWith(".webp")),
        preview: `/api/retreats/${retreat.id}/photos/${photo.id}/preview`,
      })),
    })),
    photos: PHOTO_CATALOG.map((photo) => ({ ...photo })),
  };
}

function find(items, id) {
  const index = (items || []).findIndex((item) => item && item.id === id);
  return index === -1 ? [-1, null] : [index, items[index]];
}

function move(items, id, direction) {
  if (direction !== -1 && direction !== 1) throw new HttpError(400, "Move up or down.");
  const [index] = find(items, id);
  if (index < 0) throw new HttpError(400, "That item is gone.");
  const target = index + direction;
  if (target < 0 || target >= items.length) return;
  const [item] = items.splice(index, 1);
  items.splice(target, 0, item);
}

function cleanOffer(raw, existing) {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) throw new HttpError(400, "Offer details are missing.");
  const title = clip(raw.title, 120);
  if (!title) throw new HttpError(400, "Give the offer a title.");
  return {
    id: existing ? existing.id : `o${randomHex(4)}`,
    title,
    place: clip(raw.place, 80),
    dates: clip(raw.dates, 80),
    price: clip(raw.price, 40),
    detail: clip(raw.detail, 2000),
    live: Boolean(raw.live),
  };
}

export function randomHex(bytes) {
  const buf = new Uint8Array(bytes);
  crypto.getRandomValues(buf);
  return [...buf].map((byte) => byte.toString(16).padStart(2, "0")).join("");
}

export function updateCopy(site, incoming) {
  if (!incoming || typeof incoming !== "object" || Array.isArray(incoming)) throw new HttpError(400, "Nothing to save.");
  const copy = {};
  for (const field of FIELDS) copy[field.id] = cleanValue(field, incoming[field.id] ?? "");
  site.copy = copy;
  return site;
}

export function addOffer(site, raw) {
  site.offers = site.offers || [];
  if (site.offers.length >= 40) throw new HttpError(400, "Remove an offer before adding another.");
  site.offers.push(cleanOffer(raw));
  return site;
}

export function updateOffer(site, offerId, raw) {
  if (!OFFER_RE.test(offerId)) throw new HttpError(400, "Unknown offer.");
  const [index, offer] = find(site.offers, offerId);
  if (!offer) throw new HttpError(400, "That offer is gone.");
  site.offers[index] = cleanOffer(raw, offer);
  return site;
}

export function deleteOffer(site, offerId) {
  if (!OFFER_RE.test(offerId)) throw new HttpError(400, "Unknown offer.");
  site.offers = (site.offers || []).filter((offer) => offer.id !== offerId);
  return site;
}

export function moveOffer(site, offerId, direction) {
  if (!OFFER_RE.test(offerId)) throw new HttpError(400, "Unknown offer.");
  move(site.offers || [], offerId, direction);
  return site;
}

function slug(title) {
  const text = title.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/-{2,}/g, "-").replace(/^-|-$/g, "").slice(0, 40).replace(/-$/g, "");
  return text || "retreat";
}

export function addRetreat(site, title) {
  const name = clip(title, 160);
  if (!name) throw new HttpError(400, "Give the retreat a name.");
  site.retreats = site.retreats || [];
  if (site.retreats.length >= 80) throw new HttpError(400, "Remove a retreat before adding another.");
  const base = slug(name);
  const taken = new Set(site.retreats.map((retreat) => retreat.id));
  let retreatId = base;
  if (taken.has(base) || !ID_RE.test(base)) retreatId = `${base.slice(0, 28).replace(/-$/g, "")}-${randomHex(2)}`;
  site.retreats.unshift({ id: retreatId, title: name, photos: [] });
  return site;
}

export function updateRetreat(site, retreatId, title) {
  if (!ID_RE.test(retreatId || "")) throw new HttpError(400, "Unknown retreat.");
  const name = clip(title, 160);
  if (!name) throw new HttpError(400, "Give the retreat a name.");
  const [, retreat] = find(site.retreats, retreatId);
  if (!retreat) throw new HttpError(400, "That retreat is gone.");
  retreat.title = name;
  return site;
}

export function deleteRetreat(site, retreatId) {
  if (!ID_RE.test(retreatId || "")) throw new HttpError(400, "Unknown retreat.");
  site.retreats = (site.retreats || []).filter((retreat) => retreat.id !== retreatId);
  return site;
}

export function moveRetreat(site, retreatId, direction) {
  if (!ID_RE.test(retreatId || "")) throw new HttpError(400, "Unknown retreat.");
  move(site.retreats || [], retreatId, direction);
  return site;
}

export function retreatOf(site, retreatId) {
  if (!ID_RE.test(retreatId || "")) throw new HttpError(400, "Unknown retreat.");
  const [, retreat] = find(site.retreats, retreatId);
  if (!retreat) throw new HttpError(400, "That retreat is gone.");
  retreat.photos = retreat.photos || [];
  return retreat;
}

export function photoOf(retreat, photoId) {
  if (!PHOTO_RE.test(photoId || "")) throw new HttpError(400, "Unknown photo.");
  const [, photo] = find(retreat.photos, photoId);
  if (!photo) throw new HttpError(400, "That photo is gone.");
  return photo;
}

export function addPhotoMeta(site, retreatId, filename, size) {
  if (!size) throw new HttpError(400, "Choose a photo first.");
  if (size > 20 * 1024 * 1024) throw new HttpError(400, "Photos need to be under 20 MB.");
  const suffix = String(filename || "").split(/[/\\]/).pop().match(/\.[a-z0-9]+$/i);
  const ext = suffix ? suffix[0].toLowerCase() : "";
  if (![".jpg", ".jpeg", ".png", ".webp", ".gif", ".tif", ".tiff", ".bmp"].includes(ext)) {
    throw new HttpError(400, "Use a JPG, PNG or WebP photo.");
  }
  const retreat = retreatOf(site, retreatId);
  if (retreat.photos.length >= 60) throw new HttpError(400, "This retreat already has 60 photos.");
  const photoId = randomHex(4);
  const key = `_admin/originals/${retreatId}/${photoId}${ext}`;
  retreat.photos.push({
    id: photoId,
    original: key,
    alt: "",
    published: false,
    webp: "",
    width: 0,
    height: 0,
  });
  return { site, photoId, key, ext };
}

export function updatePhotoAlt(site, retreatId, photoId, alt) {
  const photo = photoOf(retreatOf(site, retreatId), photoId);
  photo.alt = clip(alt, 180);
  return site;
}

export function deleteUnpublishedPhoto(site, retreatId, photoId) {
  const retreat = retreatOf(site, retreatId);
  const photo = photoOf(retreat, photoId);
  if (photo.published) throw new HttpError(400, LOCAL_ONLY);
  retreat.photos = retreat.photos.filter((item) => item.id !== photoId);
  return { site, original: String(photo.original || "") };
}

export function localOnly() {
  throw new HttpError(400, LOCAL_ONLY);
}

export function catalogItem(photoId) {
  const item = PHOTO_CATALOG.find((photo) => photo.id === photoId);
  if (!item) throw new HttpError(400, "Unknown photo.");
  return item;
}

export function rememberAsset(site, file, type) {
  if (!site.assets || typeof site.assets !== "object") site.assets = {};
  site.assets[file] = { type, updated: Date.now() };
  return site;
}

export function sniffImage(bytes) {
  const data = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes);
  if (data.length >= 3 && data[0] === 0xff && data[1] === 0xd8 && data[2] === 0xff) return { ext: "jpg", type: "image/jpeg" };
  if (data.length >= 8 && data[0] === 0x89 && data[1] === 0x50 && data[2] === 0x4e && data[3] === 0x47) return { ext: "png", type: "image/png" };
  if (data.length >= 6 && data[0] === 0x47 && data[1] === 0x49 && data[2] === 0x46) return { ext: "gif", type: "image/gif" };
  if (data.length >= 12 && data[0] === 0x52 && data[1] === 0x49 && data[2] === 0x46 && data[3] === 0x46) {
    const mark = String.fromCharCode(data[8], data[9], data[10], data[11]);
    if (mark === "WEBP") return { ext: "webp", type: "image/webp" };
  }
  return null;
}
