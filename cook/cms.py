"""Owner content for M Powered Life.

The public pages stay plain HTML. This module stores edits in data/site.json
and writes them back into those pages. Previous-retreat photos stay private
until they are converted to WebP. The previous-retreats page only links to
each retreat. That retreat's own page loads a small batch of thumbnails,
then one larger photo when a thumbnail is opened.
"""
from __future__ import annotations

import html
import json
import re
import secrets
import shutil
import threading
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SITE_PATH = DATA_DIR / "site.json"
AUTH_PATH = DATA_DIR / "auth.json"
PRIVATE = ROOT / "private_uploads" / "retreats"
PUBLIC_PREVIOUS = ROOT / "img" / "previous"

LOCK = threading.RLock()
ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PHOTO_RE = re.compile(r"^[a-f0-9]{3,16}$")
OFFER_RE = re.compile(r"^o[a-f0-9]{8}$")

try:
    from PIL import Image, ImageOps
except ImportError:  # The server reports this before it starts.
    Image = None
    ImageOps = None

if Image is not None:
    Image.MAX_IMAGE_PIXELS = 36_000_000
    RESAMPLE = getattr(getattr(Image, "Resampling", Image), "LANCZOS")

PAST_RETREATS = [
    ("spain-2025", "DETOX RETREAT - SPAIN 2025."),
    ("croatia-2024", "DETOX RETREAT - CROATIA 2024."),
    ("austria-family-2024", "FAMILY DETOX - AUSTRIA 2024."),
    ("serbia-rtanj-2023", "DETOX RETREAT - SERBIA - RTANJ 2023."),
    ("croatia-2023", "DETOX RETREAT - CROATIA 2023."),
    ("austria-family-2023", "FAMILY DETOX - AUSTRIA 2023."),
    ("switzerland-2023", "HEALTHY WEEKEND - SWITZERLAND 2023."),
    ("ohrid-2023", "DETOX RETREAT - OHRID 2023."),
    ("croatia-istra-2022", "DETOX RETREAT - CROATIA 2022.  ISTRA"),
    ("croatia-dalmatia-2022", "DETOX RETREAT - CROATIA 2022. / DALMATIA"),
]

FIELDS = [
    {"id": "settings.email", "group": "Site", "label": "Contact email", "type": "line", "max": 80, "hint": "Used on the contact form and the phone notice."},
    {"id": "settings.headerCta", "group": "Site", "label": "Header button", "type": "line", "max": 28, "hint": "Short label in the top-right button."},
    {"id": "settings.footer", "group": "Site", "label": "Footer line", "type": "line", "max": 120},
    {"id": "home.tagline", "group": "Home", "label": "Gold tagline", "type": "line", "max": 140},
    {"id": "home.introLead", "group": "Home", "label": "Intro, first paragraph", "type": "prose", "max": 800, "apply": False, "rows": 5, "hint": "Each line break is a new line on desktop and flows together on a phone."},
    {"id": "home.introWide", "group": "Home", "label": "Intro, second paragraph", "type": "prose", "max": 1200, "apply": False, "rows": 6, "hint": "Same line-break behaviour as the first paragraph."},
    {"id": "about.title", "group": "About", "label": "Heading", "type": "line", "max": 80},
    {"id": "about.p1", "group": "About", "label": "Opening paragraph", "type": "prose", "max": 600, "rows": 4},
    {"id": "about.p2", "group": "About", "label": "Second paragraph", "type": "prose", "max": 600, "rows": 4},
    {"id": "about.p3", "group": "About", "label": "Third paragraph", "type": "prose", "max": 600, "rows": 4},
    {"id": "about.milica", "group": "About", "label": "Milica’s introduction", "type": "paras", "max": 4000, "rows": 12, "hint": "Leave a blank line between paragraphs."},
    {"id": "about.tools", "group": "About", "label": "Milica’s tools", "type": "lines", "max": 2000, "rows": 8, "hint": "One tool per line."},
    {"id": "about.milicaClose", "group": "About", "label": "Milica’s closing paragraphs", "type": "paras", "max": 1600, "rows": 6, "hint": "Leave a blank line between paragraphs."},
    {"id": "about.mukund", "group": "About", "label": "Mukund", "type": "paras", "max": 4000, "rows": 14, "hint": "Leave a blank line between paragraphs."},
    {"id": "retreats.intro", "group": "Retreats", "label": "Opening paragraph", "type": "prose", "max": 800, "rows": 4},
    {"id": "retreats.detoxTitle", "group": "Retreats", "label": "Detox heading", "type": "line", "max": 80},
    {"id": "retreats.detox", "group": "Retreats", "label": "Detox paragraphs", "type": "paras", "max": 1200, "rows": 5, "hint": "Leave a blank line between paragraphs."},
    {"id": "retreats.familyTitle", "group": "Retreats", "label": "Family heading", "type": "line", "max": 80},
    {"id": "retreats.family", "group": "Retreats", "label": "Family paragraphs", "type": "paras", "max": 1200, "rows": 5, "hint": "Leave a blank line between paragraphs."},
    {"id": "retreats.fitnessTitle", "group": "Retreats", "label": "Fitness heading", "type": "line", "max": 80},
    {"id": "retreats.fitnessNote", "group": "Retreats", "label": "Fitness availability note", "type": "line", "max": 80},
    {"id": "retreats.fitness", "group": "Retreats", "label": "Fitness paragraphs", "type": "paras", "max": 1600, "rows": 8, "hint": "Leave a blank line between paragraphs."},
    {"id": "upcoming.title", "group": "Upcoming", "label": "Heading", "type": "line", "max": 80},
    {"id": "upcoming.lead", "group": "Upcoming", "label": "Line under the heading", "type": "line", "max": 160},
    {"id": "contact.title", "group": "Contact", "label": "Heading", "type": "line", "max": 80},
    {"id": "contact.sub", "group": "Contact", "label": "Line under the heading", "type": "line", "max": 180},
]

SITE_PHOTOS = [
    ("home-hero", "Hero", "Home", "home-hero.jpg"),
    ("home-services", "Background behind the services", "Home", "home-services.jpg"),
    ("home-closing", "Closing banner", "Home", "home-closing.jpg"),
    ("about-milica", "Milica", "About", "about-milica.jpg"),
    ("about-mukund", "Mukund", "About", "about-mukund.jpg"),
    ("contact", "Contact", "Contact", "contact.jpg"),
    ("detox-smoothie", "Smoothie", "Total Body Cleanse", "detox-smoothie.jpg"),
    ("detox-herbs", "Herbs", "Total Body Cleanse", "detox-herbs.jpg"),
    ("detox-tea", "Tea", "Total Body Cleanse", "detox-tea.jpg"),
    ("scalp-1", "Hair", "Scalp Detox", "scalp-1.jpg"),
    ("scalp-2", "Scalp treatment", "Scalp Detox", "scalp-2.jpg"),
    ("scalp-3", "Face treatment", "Scalp Detox", "scalp-3.jpg"),
    ("breathwork", "By the sea", "Conscious Gapless Breathing", "breathwork.jpg"),
    ("harmonyum-1", "Head treatment", "Harmonyum", "harmonyum-1.jpg"),
    ("harmonyum-2", "Spine treatment", "Harmonyum", "harmonyum-2.jpg"),
    ("harmonyum-3", "Hands", "Harmonyum", "harmonyum-3.jpg"),
    ("retreats-1", "Beach meditation", "Retreats", "retreats-1.jpg"),
    ("retreats-2", "Stacked stones", "Retreats", "retreats-2.jpg"),
    ("mukti", "Mukti Yoga", "Online classes", "mukti.jpg"),
    ("logo-color", "Colour logo", "Brand", "logo-color.jpg"),
    ("logo-black", "Footer logo", "Brand", "logo-black.png"),
    ("mobile-notice", "Phone notice photo", "Brand", "mobile-notice.jpg"),
    ("footer-paint", "Footer texture", "Brand", "footer-paint.jpg"),
]


def _group_label(prefix):
    return {
        "t-detox": "Total Body Cleanse testimonial",
        "t-scalp": "Scalp testimonial",
        "t-harmonyum": "Harmonyum testimonial",
        "t-retreats": "Retreat testimonial",
    }[prefix]


for _prefix, _count, _group in (
    ("t-detox", 6, "Testimonials"),
    ("t-scalp", 5, "Testimonials"),
    ("t-harmonyum", 6, "Testimonials"),
    ("t-retreats", 5, "Testimonials"),
):
    for _i in range(1, _count + 1):
        SITE_PHOTOS.append((_prefix + "-" + str(_i), _group_label(_prefix) + " " + str(_i), _group, _prefix + "-" + str(_i) + ".jpg"))


def _photo_catalog():
    return [
        {"id": pid, "label": label, "group": group, "file": f"img/{filename}"}
        for pid, label, group, filename in SITE_PHOTOS
    ]


def _default_copy():
    return {
        "settings.email": "connect@m-powered.life",
        "settings.headerCta": "Upcoming Retreats",
        "settings.footer": "All Rights Reserved © 2026 M Powered Life",
        "home.tagline": "Reset Your Body. Awaken Your Spirit. Live Your Pure Essence.",
        "home.introLead": (
            "At M Powered Life, we guide people through deeply transformative experiences of cleansing, inner renewal, and self-discovery.\n"
            "By blending ancient healing traditions with modern holistic practices, our retreat programs are designed to help people reconnect\n"
            "with their true essence — on the physical, emotional, and spiritual levels."
        ),
        "home.introWide": (
            "Each program is carefully designed to support natural detoxification, conscious movement, breathwork, and energy healing,\n"
            "creating a sacred space for deep inner transformation.\n"
            "Participants leave feeling lighter, mentally clearer, and more deeply connected to themselves and the world around them.\n"
            "The vision of M Powered Life is to inspire people to live in harmony with their body, mind, nature, and community.\n"
            "Every journey begins with a single step inward, leading to health and vitality, inner peace, and a renewed sense of purpose."
        ),
        "about.title": "M Powered Life",
        "about.p1": "At M Powered Life, we guide individuals through deeply transformative retreats, workshops, and year-round healing programs. Our approach blends ancient traditions with modern holistic practices, helping you reconnect with your body, mind, and soul.",
        "about.p2": "Through natural detoxification, conscious movement, breathwork, and energy healing, we create spaces where you can release what no longer serves you, renew your energy, and reconnect with your true essence.",
        "about.p3": "We envision a world where people live in harmony with themselves, each other, and the Earth — and every journey begins with a single step inward.",
        "about.milica": (
            "Meet Your Guide – Milica Vujic\n"
            "Holistic Therapist • Detox Retreat Leader • Natural Medicine Practitioner • Yoga Instructor\n"
            "\n"
            "“When we cleanse our bodies, we clear our minds. When we reconnect with nature, we remember who we are.”\n"
            "\n"
            "Milica Vujic is the founder and guiding heart of M Powered Life — a space dedicated to holistic well-being, personal transformation, conscious living, and reconnecting with nature.\n"
            "\n"
            "She holds a degree from the Faculty of Sport and Physical Education in Belgrade, specializing in Strength and Conditioning, and has over a decade of experience in personal training and group fitness. Over the years, she has expanded her knowledge and experience into yoga, natural medicine, breathwork, detoxification, and energy healing.\n"
            "\n"
            "Since 2022, she has been organizing and leading detox and wellness retreats, bringing together ancient wisdom and modern holistic practices.\n"
            "\n"
            "Her approach is rooted in a holistic understanding of the individual and nurturing harmony between the body, mind, and soul. Through plant-based nutrition, natural practices, conscious movement, breathwork, and energy healing treatments, Milica creates a space for inner renewal, greater awareness, and a deeper connection with oneself.\n"
            "\n"
            "For Milica, detoxification is more than a physical cleansing process — it is an opportunity for personal transformation, releasing old patterns, and cultivating self-love."
        ),
        "about.tools": (
            "Total Body Cleanse & Detox Programs — natural detox programs focused on the colon, kidneys, bladder, liver, and gallbladder, incorporating herbal preparations and plant-based nutrition.\n"
            "Conscious Gapless Breathing — a powerful breathing technique focused on cleansing at the physical, emotional, mental, and energetic levels.\n"
            "Harmonyum Healing — a gentle energy healing treatment focused on restoring inner balance, deep relaxation, and emotional release.\n"
            "“I’m Resource” Holistic Hair & Skin Treatments — natural preparations based on plant fermentation, designed to nurture and renew from within and without.\n"
            "Conscious Movement & Exercise — combining yoga, Pilates, and bodyweight exercises, with an emphasis on strength, flexibility, balance, and body awareness.\n"
            "Natural Medicine & Raw Food Workshops — sharing practical knowledge to cultivate healthier lifestyle habits and live in harmony with nature."
        ),
        "about.milicaClose": (
            "Milica has led retreats in Serbia, Croatia, Austria, Switzerland, Italy, North Macedonia, and Spain. She also offers private family detox programs in the comfort of her clients’ homes.\n"
            "\n"
            "Throughout the year, she works online, providing personalized guidance and support through holistic programs and detox journeys, wherever her clients may be in the world.\n"
            "\n"
            "Her vision is to inspire people to live more consciously, nurture themselves, respect all living beings, and cultivate a deeper connection with nature and Mother Earth."
        ),
        "about.mukund": (
            "Mukund is a contemporary yogi dedicated to teaching comprehensive yogic practices, rooted in Hatha, Kundalini, and Kriya Yoga.\n"
            "\n"
            "He has been initiated into the Nath, Advait, and Dattatreya yogic traditions.\n"
            "\n"
            "These connections, together with years of personal sadhana (spiritual practice), led to the founding of Mukti Yoga — an online school dedicated to sharing the timeless wisdom of yogis with modern-day spiritual seekers.\n"
            "\n"
            "The intention behind Mukti Yoga is to deliver authentic, traditional teachings and methods adapted to modern needs and lifestyles.\n"
            "\n"
            "Through this platform, Mukund offers practical tools, guidance, and motivation, leading each individual through deep daily practices aimed at cultivating greater stability, clarity, and inner integration.\n"
            "\n"
            "His approach is based on simplicity, practicality, and effectiveness.\n"
            "\n"
            "The emphasis is on awakening awareness of the living energy that flows through all existence.\n"
            "\n"
            "Through this approach, all aspects of life become enriched, perception deepens, and our effectiveness in the world grows.\n"
            "\n"
            "Mukund envisions a world of stable, authentic individuals who have a clear sense of purpose and actively contribute to universal well-being.\n"
            "\n"
            "This is the aim and the outcome of Mukti Yoga."
        ),
        "retreats.intro": "At M Powered Life, we create spaces where healing, inner renewal, and self-discovery naturally unfold. Our retreats and workshops are designed to help you release what no longer serves you, restore your vitality, and reconnect with your true essence — in a safe, inspiring, and supportive environment.",
        "retreats.detoxTitle": "Detox Retreats",
        "retreats.detox": (
            "Our comprehensive detox retreats combine ancient methods of cleansing the body with modern holistic approaches.\n"
            "\n"
            "Over several days, you will have the opportunity to experience plant-based nutrition, guided breathwork, conscious movement, and energy healing — all with the aim of cleansing the body, clearing the mind, and awakening the spirit."
        ),
        "retreats.familyTitle": "Family Detox Retreats",
        "retreats.family": (
            "We bring the healing experience into your home.\n"
            "\n"
            "Our private family detox programs, held in the comfort of your home, are tailored to the needs, health, and vitality of the whole family.\n"
            "\n"
            "We provide all the necessary herbal preparations, recipes for plant-based meals, and guidance and support at every step of the program, so you can go through the detoxification process together in the comfort and privacy of your own home."
        ),
        "retreats.fitnessTitle": "Fitness Retreats",
        "retreats.fitnessNote": "Coming in 2027",
        "retreats.fitness": (
            "Our fitness retreats bring together physical activity, time in nature, conscious movement, and a holistic approach to health.\n"
            "\n"
            "Grounded in professional knowledge of sports science and many years of experience working with people, these programs are designed to help you develop strength, endurance, flexibility, mobility, and a better connection with your own body.\n"
            "\n"
            "Through strength training, bodyweight exercises, Pilates, yoga, outdoor activities, and breathwork, the aim is to improve your physical fitness, renew your energy, and build healthy habits that last.\n"
            "\n"
            "Our approach goes beyond conventional exercise — we nurture a balance between physical strength, mental clarity, and inner well-being."
        ),
        "upcoming.title": "Upcoming Retreats",
        "upcoming.lead": "Dates, places and current offers.",
        "contact.title": "Connect With Us",
        "contact.sub": "We’re here to answer any questions. Reach out and begin your journey.",
    }


def default_site():
    return {
        "copy": _default_copy(),
        "offers": [],
        "retreats": [{"id": rid, "title": title, "photos": []} for rid, title in PAST_RETREATS],
    }


def ensure_dirs():
    DATA_DIR.mkdir(exist_ok=True)
    PRIVATE.mkdir(parents=True, exist_ok=True)
    PUBLIC_PREVIOUS.mkdir(parents=True, exist_ok=True)


def _require_pillow():
    if Image is None:
        raise RuntimeError("Image conversion needs Pillow. Run: python -m pip install -r requirements.txt")


def save_site(site):
    ensure_dirs()
    tmp = SITE_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(site, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(SITE_PATH)


def load_site():
    ensure_dirs()
    defaults = default_site()
    if not SITE_PATH.exists():
        save_site(defaults)
        return defaults
    site = json.loads(SITE_PATH.read_text(encoding="utf-8"))
    copy = site.setdefault("copy", {})
    changed = False
    for key, value in defaults["copy"].items():
        if key not in copy:
            copy[key] = value
            changed = True
    if "offers" not in site:
        site["offers"] = []
        changed = True
    if "retreats" not in site:
        site["retreats"] = defaults["retreats"]
        changed = True
    import sr as serbian
    locales = site.setdefault("locales", {})
    if not isinstance(locales, dict):
        locales = {}
        site["locales"] = locales
        changed = True
    sr_copy = locales.setdefault("sr", {})
    for key, value in serbian.COPY.items():
        if key not in sr_copy:
            sr_copy[key] = value
            changed = True
    if changed:
        save_site(site)
    return site


def _inside(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def html_pages():
    pages = [p for p in ROOT.glob("*.html") if p.is_file()]
    for folder in (ROOT / "retreat", ROOT / "sr", ROOT / "sr" / "retreat"):
        if folder.is_dir():
            pages.extend(p for p in folder.glob("*.html") if p.is_file())
    return sorted(pages)


def _page_lang(path):
    return "sr" if path.relative_to(ROOT).parts[0] == "sr" else "en"


def _field(field_id):
    for field in FIELDS:
        if field["id"] == field_id:
            return field
    raise KeyError(field_id)


def _normalize(text):
    return str(text).replace("\r\n", "\n").replace("\r", "\n")


def clean_value(field, value):
    if not isinstance(value, str):
        raise ValueError(f"{field['label']} needs to be text.")
    text = _normalize(value).strip()
    if len(text) > field["max"]:
        raise ValueError(f"{field['label']} is too long.")
    if field["type"] == "line":
        text = re.sub(r"\s+", " ", text).strip()
    if field["id"] == "settings.email":
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", text):
            raise ValueError("Enter a real email address.")
    if field["id"] == "settings.headerCta" and not text:
        raise ValueError("The header button needs a label.")
    if field["id"] == "settings.footer" and not text:
        raise ValueError("The footer line cannot be empty.")
    return text


def _prose(text):
    return "<br>\n".join(html.escape(line) for line in _normalize(text).split("\n"))


def _desk(text):
    return '<br class="d">\n'.join(html.escape(line) for line in _normalize(text).split("\n"))


def render_field(field, value):
    kind = field["type"]
    if kind == "line":
        return html.escape(value)
    if kind == "prose":
        return _prose(value)
    if kind == "desk":
        return _desk(value)
    if kind == "lines":
        items = [ln.strip() for ln in _normalize(value).split("\n") if ln.strip()]
        return "".join(f"<li>{html.escape(ln)}</li>" for ln in items)
    if kind == "paras":
        parts = []
        for block in re.split(r"\n\s*\n", value.strip()):
            if block.strip():
                parts.append(f"<p>{_prose(block.strip())}</p>")
        return "".join(parts)
    raise ValueError(f"Unknown field type {kind}")


def _brand(text):
    return re.sub(r"M ?Powered Life", lambda m: f'<span class="script">{m.group(0)}</span>', text, count=1)


def render_home_intro(copy):
    lead = _brand(_prose(copy.get("home.introLead", "")))
    wide = _prose(copy.get("home.introWide", ""))
    return f'<p>{lead}</p>\n<p class="wide">{wide}</p>'


def _offer_article(offer, lang="en"):
    import sr as serbian
    title = html.escape(offer.get("title", ""))
    meta = " · ".join(part for part in (offer.get("dates", ""), offer.get("place", "")) if part)
    price = offer.get("price", "")
    detail = _prose(offer.get("detail", "")) if offer.get("detail") else ""
    reserve = serbian.GALLERY["reserve"] if lang == "sr" else "Reserve your place"
    bits = [f'<article class="offer-card"><h2>{title}</h2>']
    if meta:
        bits.append(f'<p class="offer-meta">{html.escape(meta)}</p>')
    if price:
        bits.append(f'<p class="offer-price">{html.escape(price)}</p>')
    if detail:
        bits.append(f"<p>{detail}</p>")
    bits.append(f'<a class="pill" href="contact.html">{html.escape(reserve)}</a></article>')
    return "".join(bits)


def live_offers(offers):
    return [offer for offer in offers if offer.get("live")]


def render_home_offers(offers, lang="en"):
    import sr as serbian
    live = live_offers(offers)
    if not live:
        return ""
    cards = "".join(_offer_article(offer, lang) for offer in live)
    heading = serbian.GALLERY["offers"] if lang == "sr" else "Current offers"
    return f'<h2 class="home-offers-title">{html.escape(heading)}</h2><div class="offer-grid">{cards}</div>'


def render_offer_cards(offers, lang="en"):
    import sr as serbian
    live = live_offers(offers)
    if not live:
        empty = serbian.GALLERY["empty"] if lang == "sr" else "New retreat dates will be announced here."
        return f'<p class="offer-empty">{html.escape(empty)}</p>'
    return "".join(_offer_article(offer, lang) for offer in live)


def _photo_word(count, lang):
    if lang != "sr":
        return f"{count} photos"
    if count % 10 == 1 and count % 100 != 11:
        word = "fotografija"
    elif count % 10 in (2, 3, 4) and count % 100 not in (12, 13, 14):
        word = "fotografije"
    else:
        word = "fotografija"
    return f"{count} {word}"


def _retreat_title(retreat, lang):
    if lang == "sr":
        import sr as serbian
        return serbian.RETREAT_TITLES.get(retreat.get("id"), retreat.get("title", ""))
    return retreat.get("title", "")


def copy_for(site, lang):
    english = site["copy"]
    if lang == "en":
        return english
    merged = dict(english)
    merged.update(site.get("locales", {}).get(lang, {}))
    merged["settings.email"] = english.get("settings.email", merged.get("settings.email", ""))
    return merged


GALLERY_BATCH = 12


def published_photos(retreat):
    ready = []
    for photo in retreat.get("photos", []):
        webp = photo.get("webp") or ""
        if not photo.get("published") or not str(webp).endswith(".webp"):
            continue
        # Retreat photos are served from R2, so a published WebP counts even
        # when the file is not stored in this checkout.
        if str(webp).startswith("img/previous/") and ".." not in str(webp):
            ready.append(photo)
    return ready


def _shot(photo, image_prefix, alt):
    full = photo["webp"]
    thumb = photo.get("thumb") or full
    return {
        "t": image_prefix + thumb,
        "f": image_prefix + full,
        "alt": alt,
        "tw": int(photo.get("thumbWidth") or 0),
        "th": int(photo.get("thumbHeight") or 0),
    }


def render_previous(retreats, lang="en"):
    items = []
    for retreat in retreats:
        title = html.escape(_retreat_title(retreat, lang))
        ready = published_photos(retreat)
        if ready and ID_RE.match(retreat.get("id") or ""):
            href = html.escape(f"retreat/{retreat['id']}.html", quote=True)
            name = f'<a href="{href}">{title}</a>'
            count = f'<p class="past-count">{html.escape(_photo_word(len(ready), lang))}</p>'
        else:
            name = title
            count = ""
        items.append(f'<li><p class="past-name">{name}</p>{count}</li>')
    return f'<ul class="past-list">{"".join(items)}</ul>'


def _gallery_body(title, shots, lang):
    import sr as serbian
    ui = serbian.GALLERY if lang == "sr" else {
        "back": "All previous retreats",
        "more": "Show more photos",
        "close": "Close",
    }
    shown = html.escape(title)
    first, rest = shots[:GALLERY_BATCH], shots[GALLERY_BATCH:]
    cards = []
    for index, shot in enumerate(first, start=1):
        alt = html.escape(shot["alt"], quote=True)
        src = html.escape(shot["t"], quote=True)
        full = html.escape(shot["f"], quote=True)
        size = ""
        if shot["tw"] and shot["th"]:
            size = f' width="{shot["tw"]}" height="{shot["th"]}"'
        loading = "" if index <= 6 else ' loading="lazy"'
        priority = ' fetchpriority="high"' if index == 1 else ""
        cards.append(
            "<li><button type=\"button\" class=\"shot\" data-full=\"" + full + "\">"
            f'<img src="{src}" alt="{alt}"{size} decoding="async"{loading}{priority}></button></li>'
        )
    more = ""
    if rest:
        more = f'<p class="gallery-more"><button type="button" class="pill" data-more>{html.escape(ui["more"])}</button></p>'
    payload = json.dumps(rest, ensure_ascii=False).replace("<", "\\u003c")
    return (
        '<section class="gallery-page">'
        f'<p class="gallery-back"><a href="../previous-retreats.html">{html.escape(ui["back"])}</a></p>'
        f'<h1 class="title-teal">{shown}</h1>'
        f'<p class="gallery-count">{html.escape(_photo_word(len(shots), lang))}</p>'
        f'<ul class="gallery-grid" data-gallery>{"".join(cards)}</ul>'
        f"{more}"
        f'<script type="application/json" id="gallery-rest">{payload}</script>'
        '<dialog class="lightbox"><form method="dialog">'
        f'<button class="lightbox-close" type="submit">{html.escape(ui["close"])}</button></form>'
        '<img alt=""></dialog></section>'
    )


def write_galleries(site):
    import build

    targets = {
        "en": ROOT / "retreat",
        "sr": ROOT / "sr" / "retreat",
    }
    for folder in targets.values():
        folder.mkdir(parents=True, exist_ok=True)
    keep = {lang: set() for lang in targets}
    for retreat in site.get("retreats", []):
        retreat_id = retreat.get("id") or ""
        if not ID_RE.match(retreat_id):
            continue
        photos = published_photos(retreat)
        for lang, folder in targets.items():
            dest = folder / f"{retreat_id}.html"
            if not photos:
                if dest.is_file():
                    dest.unlink()
                continue
            title = _retreat_title(retreat, lang) or "Previous retreat"
            prefix = "../" if lang == "en" else "../../"
            shots = []
            for photo in photos:
                number = int(photo["id"]) if str(photo.get("id", "")).isdigit() else 0
                if lang == "sr":
                    alt = f"{title.rstrip('.')}, fotografija {number}"
                else:
                    alt = photo.get("alt") or f"{title.rstrip('.')}, photo {number}"
                shots.append(_shot(photo, prefix, alt))
            description = f"Fotografije: {title}" if lang == "sr" else f"Photos from {title}"
            dest.write_text(
                build.page(
                    dest.name,
                    title,
                    description,
                    _gallery_body(title, shots, lang),
                    active="previous-retreats.html",
                    body_class="page-gallery",
                    asset=prefix,
                    pages="../",
                    lang=lang,
                ),
                encoding="utf-8",
            )
            keep[lang].add(dest.name)
    for lang, folder in targets.items():
        for path in folder.glob("*.html"):
            if path.name not in keep[lang]:
                path.unlink()


def blocks(site, lang="en"):
    copy = copy_for(site, lang)
    rendered = {}
    for field in FIELDS:
        if field.get("apply", True):
            rendered[field["id"]] = render_field(field, copy.get(field["id"], ""))
    rendered["home.intro"] = render_home_intro(copy)
    rendered["home.offers"] = render_home_offers(site["offers"], lang)
    rendered["offers.list"] = render_offer_cards(site["offers"], lang)
    rendered["previous.list"] = render_previous(site["retreats"], lang)
    return rendered


def replace_inner(page, key, inner):
    pattern = re.compile(
        r'(<(?P<tag>[a-zA-Z0-9]+)\b(?P<attrs>[^>]*\sdata-cms="' + re.escape(key) + r'"[^>]*)>)(?P<body>.*?)(</(?P=tag)>)',
        re.DOTALL,
    )
    return pattern.subn(lambda match: match.group(1) + inner + match.group(5), page)


def apply_all(site=None):
    with LOCK:
        if site is None:
            site = load_site()
        write_galleries(site)
        rendered = {"en": blocks(site, "en"), "sr": blocks(site, "sr")}
        email = html.escape(site["copy"].get("settings.email", ""), quote=True)
        counts = {key: 0 for key in rendered["en"]}
        for path in html_pages():
            text = path.read_text(encoding="utf-8")
            updated = text
            for key, inner in rendered[_page_lang(path)].items():
                updated, count = replace_inner(updated, key, inner)
                counts[key] += count
            updated = re.sub(r'data-mailto="[^"]*"', f'data-mailto="{email}"', updated)
            if updated != text:
                path.write_text(updated, encoding="utf-8")
        missing = [key for key, count in counts.items() if count == 0]
        return {"replaced": counts, "missing": missing}


def _clip(value, limit):
    text = _normalize(value if isinstance(value, str) else "").strip()
    if len(text) > limit:
        raise ValueError("That text is too long.")
    return text


def _clean_offer(raw, existing=None):
    if not isinstance(raw, dict):
        raise ValueError("Offer details are missing.")
    title = _clip(raw.get("title", ""), 120)
    if not title:
        raise ValueError("Give the offer a title.")
    return {
        "id": existing["id"] if existing else "o" + secrets.token_hex(4),
        "title": title,
        "place": _clip(raw.get("place", ""), 80),
        "dates": _clip(raw.get("dates", ""), 80),
        "price": _clip(raw.get("price", ""), 40),
        "detail": _clip(raw.get("detail", ""), 2000),
        "live": bool(raw.get("live")),
    }


def _find(items, item_id):
    for index, item in enumerate(items):
        if item.get("id") == item_id:
            return index, item
    return None, None


def _move(items, item_id, direction):
    if direction not in (-1, 1):
        raise ValueError("Move up or down.")
    index, _item = _find(items, item_id)
    if index is None:
        raise ValueError("That item is gone.")
    target = index + direction
    if target < 0 or target >= len(items):
        return
    items[index], items[target] = items[target], items[index]


def update_copy(incoming):
    if not isinstance(incoming, dict):
        raise ValueError("Nothing to save.")
    with LOCK:
        site = load_site()
        site["copy"] = {field["id"]: clean_value(field, incoming.get(field["id"], "")) for field in FIELDS}
        save_site(site)
        apply_all(site)
        return public_view(site)


def add_offer(raw):
    with LOCK:
        site = load_site()
        if len(site["offers"]) >= 40:
            raise ValueError("Remove an offer before adding another.")
        site["offers"].append(_clean_offer(raw))
        save_site(site)
        apply_all(site)
        return public_view(site)


def update_offer(offer_id, raw):
    if not OFFER_RE.match(offer_id):
        raise ValueError("Unknown offer.")
    with LOCK:
        site = load_site()
        index, offer = _find(site["offers"], offer_id)
        if offer is None:
            raise ValueError("That offer is gone.")
        site["offers"][index] = _clean_offer(raw, offer)
        save_site(site)
        apply_all(site)
        return public_view(site)


def delete_offer(offer_id):
    if not OFFER_RE.match(offer_id):
        raise ValueError("Unknown offer.")
    with LOCK:
        site = load_site()
        site["offers"] = [offer for offer in site["offers"] if offer["id"] != offer_id]
        save_site(site)
        apply_all(site)
        return public_view(site)


def move_offer(offer_id, direction):
    if not OFFER_RE.match(offer_id):
        raise ValueError("Unknown offer.")
    with LOCK:
        site = load_site()
        _move(site["offers"], offer_id, direction)
        save_site(site)
        apply_all(site)
        return public_view(site)


def _slug(title):
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)[:40].strip("-")
    return slug or "retreat"


def add_retreat(title):
    title = _clip(title, 160)
    if not title:
        raise ValueError("Give the retreat a name.")
    with LOCK:
        site = load_site()
        if len(site["retreats"]) >= 80:
            raise ValueError("Remove a retreat before adding another.")
        base = _slug(title)
        taken = {retreat["id"] for retreat in site["retreats"]}
        retreat_id = base if base not in taken and ID_RE.match(base) else f"{base[:28]}-{secrets.token_hex(2)}"
        site["retreats"].insert(0, {"id": retreat_id, "title": title, "photos": []})
        save_site(site)
        apply_all(site)
        return public_view(site)


def update_retreat(retreat_id, title):
    if not ID_RE.match(retreat_id):
        raise ValueError("Unknown retreat.")
    title = _clip(title, 160)
    if not title:
        raise ValueError("Give the retreat a name.")
    with LOCK:
        site = load_site()
        _index, retreat = _find(site["retreats"], retreat_id)
        if retreat is None:
            raise ValueError("That retreat is gone.")
        retreat["title"] = title
        save_site(site)
        apply_all(site)
        return public_view(site)


def delete_retreat(retreat_id):
    if not ID_RE.match(retreat_id):
        raise ValueError("Unknown retreat.")
    with LOCK:
        site = load_site()
        site["retreats"] = [retreat for retreat in site["retreats"] if retreat["id"] != retreat_id]
        save_site(site)
        apply_all(site)
        for folder in (PRIVATE / retreat_id, PUBLIC_PREVIOUS / retreat_id):
            if folder.exists() and _inside(folder, folder.parent):
                shutil.rmtree(folder)
        return public_view(site)


def move_retreat(retreat_id, direction):
    if not ID_RE.match(retreat_id):
        raise ValueError("Unknown retreat.")
    with LOCK:
        site = load_site()
        _move(site["retreats"], retreat_id, direction)
        save_site(site)
        apply_all(site)
        return public_view(site)


def _open_image(raw):
    _require_pillow()
    try:
        image = Image.open(BytesIO(raw))
        image.load()
    except Exception as error:
        raise ValueError("That file is not a photo Pillow can read. Use a JPG, PNG or WebP.") from error
    if image.format not in {"JPEG", "PNG", "WEBP", "GIF", "TIFF", "BMP"}:
        raise ValueError("Use a JPG, PNG or WebP photo.")
    return image


def _prepare(image):
    image = ImageOps.exif_transpose(image)
    if getattr(image, "is_animated", False):
        image.seek(0)
    if image.mode == "P":
        image = image.convert("RGBA")
    elif image.mode == "LA":
        image = image.convert("RGBA")
    elif image.mode not in {"RGB", "RGBA"}:
        image = image.convert("RGB")
    image.thumbnail((2000, 2000), RESAMPLE)
    return image


def _fit(image, edge):
    fitted = image.copy()
    fitted.thumbnail((edge, edge), RESAMPLE)
    if fitted.mode == "RGBA":
        background = Image.new("RGB", fitted.size, (255, 255, 255))
        background.paste(fitted, mask=fitted.getchannel("A"))
        fitted = background
    elif fitted.mode != "RGB":
        fitted = fitted.convert("RGB")
    return fitted


def _save_webp(image, dest, quality):
    dest.parent.mkdir(parents=True, exist_ok=True)
    partial = dest.with_suffix(".webp.part")
    try:
        image.save(partial, "WEBP", quality=quality, method=6)
        partial.replace(dest)
    except Exception as error:
        if partial.exists():
            partial.unlink()
        raise ValueError("The photo could not be converted to WebP.") from error


def _remove_public(rel):
    if not isinstance(rel, str) or not rel.endswith(".webp"):
        return
    path = ROOT / rel
    if path.is_file() and _inside(path, PUBLIC_PREVIOUS):
        path.unlink()


def _retreat(site, retreat_id):
    if not ID_RE.match(retreat_id or ""):
        raise ValueError("Unknown retreat.")
    _index, retreat = _find(site["retreats"], retreat_id)
    if retreat is None:
        raise ValueError("That retreat is gone.")
    return retreat


def add_photo(retreat_id, filename, raw, alt=""):
    if not raw:
        raise ValueError("Choose a photo first.")
    if len(raw) > 20 * 1024 * 1024:
        raise ValueError("Photos need to be under 20 MB.")
    suffix = Path(filename or "").suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".tif", ".tiff", ".bmp"}:
        raise ValueError("Use a JPG, PNG or WebP photo.")
    _open_image(raw)
    with LOCK:
        site = load_site()
        retreat = _retreat(site, retreat_id)
        if len(retreat["photos"]) >= 60:
            raise ValueError("This retreat already has 60 photos.")
        photo_id = secrets.token_hex(4)
        folder = PRIVATE / retreat_id
        if not _inside(folder, PRIVATE):
            raise ValueError("Unknown retreat.")
        folder.mkdir(parents=True, exist_ok=True)
        dest = folder / f"{photo_id}{suffix}"
        dest.write_bytes(raw)
        retreat["photos"].append({
            "id": photo_id,
            "original": dest.relative_to(ROOT).as_posix(),
            "alt": _clip(alt, 180),
            "published": False,
            "webp": "",
            "width": 0,
            "height": 0,
        })
        save_site(site)
        return public_view(site)


def _photo(retreat, photo_id):
    if not PHOTO_RE.match(photo_id or ""):
        raise ValueError("Unknown photo.")
    _index, photo = _find(retreat["photos"], photo_id)
    if photo is None:
        raise ValueError("That photo is gone.")
    return photo


def update_photo_alt(retreat_id, photo_id, alt):
    with LOCK:
        site = load_site()
        photo = _photo(_retreat(site, retreat_id), photo_id)
        photo["alt"] = _clip(alt, 180)
        save_site(site)
        apply_all(site)
        return public_view(site)


def publish_photo(retreat_id, photo_id, alt=None):
    _require_pillow()
    with LOCK:
        site = load_site()
        retreat = _retreat(site, retreat_id)
        photo = _photo(retreat, photo_id)
        if alt is not None:
            photo["alt"] = _clip(alt, 180)
        original = ROOT / photo.get("original", "")
        if not original.is_file() or not _inside(original, PRIVATE):
            raise ValueError("The original photo is missing. Upload it again.")
        image = _prepare(_open_image(original.read_bytes()))
        dest_dir = PUBLIC_PREVIOUS / retreat_id
        if not _inside(dest_dir, PUBLIC_PREVIOUS):
            raise ValueError("Unknown retreat.")
        full = _fit(image, 1600)
        thumb = _fit(image, 640)
        full_path = dest_dir / f"{photo_id}.webp"
        thumb_path = dest_dir / f"{photo_id}-t.webp"
        _save_webp(full, full_path, 78)
        _save_webp(thumb, thumb_path, 68)
        photo["published"] = True
        photo["webp"] = full_path.relative_to(ROOT).as_posix()
        photo["thumb"] = thumb_path.relative_to(ROOT).as_posix()
        photo["width"], photo["height"] = full.size
        photo["thumbWidth"], photo["thumbHeight"] = thumb.size
        save_site(site)
        apply_all(site)
        return public_view(site)


def publish_all(retreat_id):
    with LOCK:
        site = load_site()
        retreat = _retreat(site, retreat_id)
        pending = [photo["id"] for photo in retreat["photos"] if not photo.get("published")]
    for photo_id in pending:
        publish_photo(retreat_id, photo_id)
    return public_view(load_site())


def unpublish_photo(retreat_id, photo_id):
    with LOCK:
        site = load_site()
        photo = _photo(_retreat(site, retreat_id), photo_id)
        webp = photo.get("webp") or ""
        thumb = photo.get("thumb") or ""
        photo["published"] = False
        photo["webp"] = ""
        photo["thumb"] = ""
        save_site(site)
        apply_all(site)
        _remove_public(webp)
        _remove_public(thumb)
        return public_view(site)


def delete_photo(retreat_id, photo_id):
    with LOCK:
        site = load_site()
        retreat = _retreat(site, retreat_id)
        photo = _photo(retreat, photo_id)
        retreat["photos"] = [item for item in retreat["photos"] if item["id"] != photo_id]
        save_site(site)
        apply_all(site)
        original = photo.get("original") or ""
        if original:
            path = ROOT / original
            if path.is_file() and _inside(path, PRIVATE):
                path.unlink()
        _remove_public(photo.get("webp") or "")
        _remove_public(photo.get("thumb") or "")
        return public_view(site)


def preview_path(retreat_id, photo_id):
    with LOCK:
        site = load_site()
        photo = _photo(_retreat(site, retreat_id), photo_id)
        original = ROOT / photo.get("original", "")
        if original.is_file() and _inside(original, PRIVATE):
            return original
        webp = ROOT / (photo.get("webp") or "")
        if webp.is_file() and _inside(webp, PUBLIC_PREVIOUS):
            return webp
    raise ValueError("That photo is missing.")


def _catalog_item(photo_id):
    for item in _photo_catalog():
        if item["id"] == photo_id:
            return item
    raise ValueError("Unknown photo.")


def _flatten(image, mode_rgb=False):
    image = _prepare(image)
    if mode_rgb and image.mode != "RGB":
        if image.mode == "RGBA":
            background = Image.new("RGB", image.size, (255, 255, 255))
            background.paste(image, mask=image.getchannel("A"))
            image = background
        else:
            image = image.convert("RGB")
    return image


def replace_site_photo(photo_id, raw):
    if not raw:
        raise ValueError("Choose a photo first.")
    if len(raw) > 20 * 1024 * 1024:
        raise ValueError("Photos need to be under 20 MB.")
    item = _catalog_item(photo_id)
    dest = ROOT / item["file"]
    if not dest.is_file() or not _inside(dest, ROOT / "img"):
        raise ValueError("The current photo file is missing.")
    image = _open_image(raw)
    suffix = dest.suffix.lower()
    image = _flatten(image, mode_rgb=suffix in {".jpg", ".jpeg"})
    partial = dest.with_suffix(dest.suffix + ".part")
    if suffix in {".jpg", ".jpeg"}:
        image.save(partial, "JPEG", quality=86, optimize=True)
    elif suffix == ".png":
        image.save(partial, "PNG", optimize=True)
    elif suffix == ".webp":
        image.save(partial, "WEBP", quality=82, method=6)
    else:
        raise ValueError("That picture cannot be replaced in place.")
    partial.replace(dest)
    _bust_cache(item["file"])
    return public_view(load_site())


def _bust_cache(rel):
    token = str(secrets.randbelow(900000) + 100000)
    pattern = re.compile(r'(src="|url\(")' + re.escape(rel) + r'(?:\?v=\d+)?("|\))')
    for path in list(html_pages()) + [ROOT / "styles.css"]:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        updated = pattern.sub(lambda match: f"{match.group(1)}{rel}?v={token}{match.group(2)}", text)
        if updated != text:
            path.write_text(updated, encoding="utf-8")


def _public_photo(retreat_id, photo):
    published = bool(photo.get("published") and str(photo.get("webp", "")).endswith(".webp"))
    return {
        "id": photo["id"],
        "alt": photo.get("alt") or "",
        "published": published,
        "preview": f"/api/retreats/{retreat_id}/photos/{photo['id']}/preview",
    }


def _public_retreat(retreat):
    return {
        "id": retreat["id"],
        "title": retreat.get("title") or "",
        "photos": [_public_photo(retreat["id"], photo) for photo in retreat.get("photos", [])],
    }


def public_view(site=None):
    if site is None:
        site = load_site()
    return {
        "fields": [
            {key: field[key] for key in ("id", "group", "label", "type", "max", "hint", "rows") if key in field}
            for field in FIELDS
        ],
        "copy": site["copy"],
        "offers": site["offers"],
        "retreats": [_public_retreat(retreat) for retreat in site["retreats"]],
        "photos": _photo_catalog(),
    }


def ensure_auth(default_password):
    """Create the owner password on first run. Returns True when it was created."""
    import hashlib
    import hmac
    ensure_dirs()
    if AUTH_PATH.exists():
        return False
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", default_password.encode("utf-8"), salt.encode("utf-8"), 200_000).hex()
    AUTH_PATH.write_text(json.dumps({"salt": salt, "hash": digest}) + "\n", encoding="utf-8")
    hmac.compare_digest(digest, digest)
    return True


def check_password(password):
    import hashlib
    import hmac
    if not AUTH_PATH.exists() or not isinstance(password, str):
        return False
    auth = json.loads(AUTH_PATH.read_text(encoding="utf-8"))
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), auth["salt"].encode("utf-8"), 200_000).hex()
    return hmac.compare_digest(digest, auth["hash"])


def set_password(current, new_password):
    import hashlib
    if not check_password(current):
        raise ValueError("The current password is wrong.")
    new_password = new_password if isinstance(new_password, str) else ""
    if len(new_password) < 8 or len(new_password) > 80:
        raise ValueError("Use a new password of at least 8 characters.")
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", new_password.encode("utf-8"), salt.encode("utf-8"), 200_000).hex()
    AUTH_PATH.write_text(json.dumps({"salt": salt, "hash": digest}) + "\n", encoding="utf-8")
