#!/usr/bin/env python3
"""Builds the 11 static pages of the M Powered Life replica into the repo root.

Run from the repo root: python3 cook/build.py
Shared header, footer and head live here so every page stays identical.
"""
import html
from pathlib import Path

import testimonials

ROOT = Path(__file__).resolve().parent.parent

# True: screens under 1024px see the "desktop only" notice, like the original site.
# False: they see the full phone version instead.
MOBILE_NOTICE = False

NAV = [
    ("HOME", "index.html", None),
    ("ABOUT", "about.html", None),
    ("SERVICES", None, [
        ("Total Body Cleanse", "total-body-detox.html"),
        ("Scalp Detox", "scalp-detox.html"),
        ("Conscious Gapless Breathing", "breathwork.html"),
        ("Harmonyum", "energy-treatments.html"),
    ]),
    ("EVENTS", None, [
        ("RETREATS", "retreats.html"),
        ("PREVIOUS RETREATS", "previous-retreats.html"),
        ("UPCOMING RETREATS", "upcoming-retreats.html"),
    ]),
    ("ONLINE CLASSES", None, [("MUKTI YOGA", "mukti-yoga.html")]),
    ("TESTIMONIALS", "testimonials.html", None),
    ("CONTACT", "contact.html", None),
]

CHEVRON = '<svg class="chev" viewBox="0 0 10 6" aria-hidden="true"><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>'


EN_CHROME = {
    "skip": "Skip to content",
    "menu": "Menu",
    "notice": "Our website is currently<br>available only in desktop<br>view (on a computer)<br><br>In the meanwhile you<br>can contact us at<br>",
    "notice_alt": "Milica with eyes closed and hands on her heart",
    "cta": "Upcoming Retreats",
    "footer": "All Rights Reserved © 2026 M Powered Life",
    "lang": "Language",
    "nav": "Main",
}


def nav_html(active, root="", nav=None):
    items = []
    for i, (label, href, sub) in enumerate(nav or NAV):
        if sub is None:
            cur = ' aria-current="page"' if href == active else ""
            items.append(f'<li><a class="nav-link" href="{root}{href}"{cur}>{label}</a></li>')
        else:
            on = any(h == active for _, h in sub)
            cur_attr = ' aria-current="page"'
            links = "".join(
                f'<li><a href="{root}{h}"{cur_attr if h == active else ""}>{l}</a></li>' for l, h in sub
            )
            items.append(
                f'<li class="has-sub{" is-active" if on else ""}">'
                f'<button class="nav-link sub-toggle" type="button" aria-expanded="false" aria-controls="sub-{i}">{label}{CHEVRON}</button>'
                f'<ul class="sub" id="sub-{i}">{links}</ul></li>'
            )
    return "".join(items)


def prefix_assets(body, prefix):
    if not prefix:
        return body
    return body.replace('src="img/', f'src="{prefix}img/')


def page(filename, title, description, body, active=None, body_class="", root="", asset=None, pages=None, lang="en"):
    active = active or filename
    asset = root if asset is None else asset
    pages = root if pages is None else pages
    if lang == "sr":
        import sr
        chrome, nav = sr.CHROME, sr.NAV
        en_href = f"../{filename}" if not pages else f"../../retreat/{filename}"
        sr_href = filename
    else:
        chrome, nav = EN_CHROME, NAV
        en_href = filename
        sr_href = f"sr/{filename}" if not pages else f"../sr/retreat/{filename}"
    en_current = ' aria-current="true"' if lang == "en" else ""
    sr_current = ' aria-current="true"' if lang == "sr" else ""
    switch = (
        f'<p class="lang-switch" aria-label="{html.escape(chrome["lang"])}">'
        f'<a href="{html.escape(en_href, quote=True)}" hreflang="en" lang="en"{en_current}>EN</a>'
        f'<a href="{html.escape(sr_href, quote=True)}" hreflang="sr" lang="sr"{sr_current}>SR</a>'
        f"</p>"
    )
    return f"""<!doctype html>
<html lang="{lang}"{' class="notice-on"' if MOBILE_NOTICE else ""}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="alternate" hreflang="en" href="{html.escape(en_href, quote=True)}">
<link rel="alternate" hreflang="sr" href="{html.escape(sr_href, quote=True)}">
<link rel="alternate" hreflang="x-default" href="{html.escape(en_href, quote=True)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Damion&family=EB+Garamond:ital,wght@0,400;0,500;0,600;0,700;1,400&family=Nunito+Sans:opsz,wght@6..12,700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{asset}styles.css?v=20270101b">
<link rel="icon" href="{asset}img/logo-color.jpg">
</head>
<body class="{body_class}">
<a class="skip" href="#main">{chrome["skip"]}</a>
<div class="mobile-notice">
  <img class="mn-logo" src="{asset}img/logo-color.jpg" alt="M Powered Life" width="282" height="113">
  <h2 class="mn-text">{chrome["notice"]}<span data-cms="settings.email">connect@m-powered.life</span></h2>
  <img class="mn-photo" src="{asset}img/mobile-notice.jpg" alt="{html.escape(chrome["notice_alt"])}" width="1600" height="1066">
</div>
<header class="site-header">
  <div class="header-top">
    <a class="logo" href="{pages}index.html"><img src="{asset}img/logo-color.jpg" alt="M Powered Life" width="282" height="113"></a>
    {switch}
    <a class="btn btn-slate header-cta" href="{pages}upcoming-retreats.html" data-cms="settings.headerCta">{chrome["cta"]}</a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav"><span></span><span></span><span></span><span class="sr">{chrome["menu"]}</span></button>
  </div>
  <nav class="site-nav" id="site-nav" aria-label="{html.escape(chrome["nav"])}">
    <ul class="nav-list">{nav_html(active, pages, nav)}</ul>
    <a class="btn btn-slate nav-cta" href="{pages}upcoming-retreats.html" data-cms="settings.headerCta">{chrome["cta"]}</a>
  </nav>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <img class="footer-logo" src="{asset}img/logo-black.png" alt="M Powered Life" width="284" height="135" loading="lazy">
  <p data-cms="settings.footer">{chrome["footer"]}</p>
  <a class="footer-credit" href="https://www.roytech.solutions" target="_blank" rel="noopener">Designed by Roy Tech</a>
</footer>
<script src="{asset}app.js?v=20270101a"></script>
</body>
</html>
"""


def slider(prefix, count, label, label_class, side, labels=None):
    """Testimonials: image slider plus a colored title block. side='right' puts the slider right of the label."""
    labels = labels or {}
    alt_fmt = labels.get("alt", "Testimonial {i} of {count}")
    prev = labels.get("prev", "Previous testimonial")
    nxt = labels.get("next", "Next testimonial")
    pause = labels.get("pause", "Pause slideshow")
    slides = "".join(
        f'<img src="img/{prefix}-{i}.jpg" alt="{html.escape(alt_fmt.format(i=i, count=count))}" loading="lazy"{"" if i == 1 else " hidden"}>'
        for i in range(1, count + 1)
    )
    lines = "<br>".join(html.escape(x) for x in label)
    return f"""
<section class="testimonials testimonials--{side}" aria-label="{html.escape(" ".join(label))}">
  <div class="t-label {label_class}"><h2>{lines}</h2></div>
  <div class="slider" data-slider>
    <div class="slides">{slides}</div>
    <div class="slider-arrows">
      <button type="button" class="arrow" data-prev aria-label="{html.escape(prev)}"><svg viewBox="0 0 20 12" aria-hidden="true"><path d="M19 6H1m5-5L1 6l5 5" fill="none" stroke="currentColor" stroke-width="1.4"/></svg></button>
      <button type="button" class="arrow" data-next aria-label="{html.escape(nxt)}"><svg viewBox="0 0 20 12" aria-hidden="true"><path d="M1 6h18m-5-5 5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.4"/></svg></button>
    </div>
    <button type="button" class="pause" data-pause aria-label="{html.escape(pause)}"><svg viewBox="0 0 10 10" aria-hidden="true"><path d="M3.5 2.5v5M6.5 2.5v5" stroke="currentColor"/></svg></button>
  </div>
</section>"""


def ul(items, cls="list"):
    return f'<ul class="{cls}">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


# ---------------------------------------------------------------- pages

HOME_BODY = """
<section class="hero" data-hero-slideshow>
  <img class="hero-slide is-on" src="img/home-hero.jpg" alt="Yoga teacher in a squatting prayer pose against marble walls" width="2000" height="1496" fetchpriority="high">
  <div class="hero-slide hero-slide--contain">
    <img class="hero-slide-bg" src="img/home-closing.jpg" alt="" width="1024" height="563" aria-hidden="true">
    <img class="hero-slide-fg" src="img/home-closing.jpg" alt="Milica in a seated yoga pose against a soft pink background" width="1024" height="563">
  </div>
</section>
<section class="services-band">
  <img class="services-bg" src="img/home-services.jpg" alt="" width="1600" height="2400">
  <h1 class="tagline reveal" data-cms="home.tagline">Reset Your Body. Awaken Your Spirit. Live Your Pure Essence.</h1>
  <svg class="rings" viewBox="0 0 817 817" aria-hidden="true">
    <path d="M816.5 408.5c0 225.332-182.668 408-408 408S.5 633.832.5 408.5 183.168.5 408.5.5s408 182.668 408 408z"/>
    <path d="M676.782 549.392c0 147.52-119.588 267.108-267.108 267.108S142.566 696.912 142.566 549.392s119.588-267.108 267.108-267.108 267.108 119.588 267.108 267.108z"/>
    <path d="M676.782 267.608c0 147.52-119.588 267.108-267.108 267.108S142.566 415.128 142.566 267.608 262.154.5 409.674.5s267.108 119.588 267.108 267.108z"/>
  </svg>
  <ul class="services-list">
    <li class="svc svc-1 reveal"><a href="total-body-detox.html"><span class="num">[01]</span><span class="svc-name">Total Body Cleanse</span></a></li>
    <li class="svc svc-2 svc-light reveal"><a href="scalp-detox.html"><span class="num">(02)</span><span class="svc-name">Scalp Detox</span></a></li>
    <li class="svc svc-3 svc-light reveal"><a href="breathwork.html"><span class="num">(03)</span><span class="svc-name">Conscious Gapless<br>Breathing</span></a></li>
    <li class="svc svc-4 reveal"><a href="energy-treatments.html"><span class="num">(04)</span><span class="svc-name">Harmonyum</span></a></li>
  </ul>
  <div class="intro reveal" data-cms="home.intro"></div>
</section>
<section class="home-offers" data-cms="home.offers"></section>
""" + testimonials.home_section("en") + """
<section class="home-closing">
  <div class="wrap home-closing-card reveal">
    <div class="home-closing-copy">
      <p class="home-closing-kicker">M Powered Life</p>
      <h2>Every journey begins with a single step inward.</h2>
      <a class="pill" href="contact.html">Connect With Us</a>
    </div>
  </div>
</section>
"""

ABOUT_BODY = """
<section class="about-intro">
  <svg class="ellipses" viewBox="0 0 1656 966" aria-hidden="true">
    <path d="M1655.5 483c0 266.477-370.484 482.5-827.5 482.5S.5 749.477.5 483 370.984.5 828 .5s827.5 216.023 827.5 482.5z"/>
    <path d="M1298.5 483c0 178.664-290.567 323.5-649 323.5S.5 661.664.5 483s290.567-323.5 649-323.5 649 144.836 649 323.5z"/>
    <path d="M1655.5 483c0 178.664-290.567 323.5-649 323.5s-649-144.836-649-323.5 290.567-323.5 649-323.5 649 144.836 649 323.5z"/>
  </svg>
  <div class="about-copy reveal">
    <h1 class="title-teal" data-cms="about.title">M Powered Life</h1>
    <p data-cms="about.p1">At M Powered Life, we guide individuals through deeply transformative retreats, workshops, and year-round healing programs. Our approach blends ancient traditions with modern holistic practices, helping you reconnect with your body, mind, and soul.</p>
    <p data-cms="about.p2">Through natural detoxification, conscious movement, breathwork, and energy healing, we create spaces where you can release what no longer serves you, renew your energy, and reconnect with your true essence.</p>
    <p data-cms="about.p3">We envision a world where people live in harmony with themselves, each other, and the Earth — and every journey begins with a single step inward.</p>
  </div>
</section>
<section class="band-grey guides">
  <article class="guide guide-milica">
    <h2 class="guide-name">Milica</h2>
    <div class="guide-text">
      <div class="bio" data-cms="about.milica"></div>
      <p>Her Holistic Practices Include:</p>
      <ul class="tools" data-cms="about.tools"></ul>
      <div class="bio-close" data-cms="about.milicaClose"></div>
    </div>
    <img class="guide-photo" src="img/about-milica.jpg" alt="Milica Vujic in front of an ornate gold mirror" width="661" height="992" loading="lazy">
  </article>
  <article class="guide guide-mukund">
    <img class="guide-photo" src="img/about-mukund.jpg" alt="Mukund sitting on a rock above a lake" width="908" height="681" loading="lazy">
    <h2 class="guide-name">Mukund</h2>
    <div class="guide-text" data-cms="about.mukund"></div>
  </article>
</section>
"""

TBD_BODY = f"""
<section class="band-grey row-section pt-tbd">
  <div class="wrap two-col">
    <div class="copy">
      <h2 class="caps">TOTAL BODY CLEANSE</h2>
      <p>A Natural Detox Program for the Colon, Kidneys, Bladder, Liver &amp; Gallbladder</p>
      <p>Our body has a natural ability to cleanse, restore and rebalance itself. Total Body Cleanse is a carefully designed natural detox program that supports this process through simpler plant-based nutrition and the use of selected herbal preparations.</p>
      <p>The program includes herbal teas, herbal blends and tinctures, a clearly defined detox plan, guidance and support throughout the process, and a post-detox nutrition plan with guidelines for a gradual return to your usual way of eating.</p>
      <h2 class="caps gap">WHY DETOX?</h2>
      <p>The modern way of life exposes us daily to stress, processed food, environmental pollutants and habits that place an additional burden on our body.</p>
      <p>A period of conscious cleansing gives us an opportunity to slow down, simplify the way we eat, and turn our attention back to our body's needs and restoring balance.</p>
      <p>Detoxification may contribute to:</p>
      {ul(["Supporting the body's natural cleansing processes", "Easing the load on the digestive system", "Reducing feelings of heaviness and bloating", "Improving digestion", "Restoring energy and vitality", "Maintaining a healthy body weight and reducing excess body fat", "Improving mental clarity and concentration", "Developing greater awareness of your body's needs", "Adopting healthier lifestyle habits"], "list list-plain")}
      <p>Renewal on the physical level can be a powerful first step towards greater inner balance, clarity and connection with yourself.</p>
    </div>
    <img class="photo tbd-1" src="img/detox-smoothie.jpg" alt="Green apple and spinach smoothie" width="571" height="1018">
  </div>
</section>
<section class="band-white row-section">
  <div class="wrap two-col">
    <img class="photo tbd-2" src="img/detox-herbs.jpg" alt="Dried herbs and herbal tea" width="600" height="900" loading="lazy">
    <div class="copy">
      <h2 class="caps">CHOOSE YOUR PROGRAM</h2>
      <p>5 DAYS — COLON CLEANSE<br>A 5-day cleansing program focused on the colon and digestive system.</p>
      <p class="sp">10 DAYS — COLON, KIDNEY &amp; BLADDER CLEANSE<br>The 10-day program consists of two stages:<br>5 days — Colon cleanse<br>5 days — Kidney &amp; bladder cleanse</p>
      <p class="sp">15 DAYS — COMPLETE TOTAL BODY CLEANSE<br>The 15-day program consists of three stages:<br>5 days — Colon cleanse<br>5 days — Kidney &amp; bladder cleanse<br>5 days — Liver &amp; gallbladder cleanse</p>
      <p class="sp">The 15-day program is a complete cleansing process for the body, covering all three stages.</p>
      <h2 class="caps gap">WHAT MAY THE PROGRAM BRING YOU?</h2>
      {ul(["Greater energy and vitality", "Better digestion and less discomfort", "Less bloating and heaviness", "Healthy weight loss and reduction of excess body fat", "Better awareness of your body's needs", "Better mental clarity and concentration", "A feeling of lightness and inner renewal", "Motivation to continue with healthier habits", "A deeper connection with your body and wellbeing"])}
    </div>
  </div>
</section>
<section class="band-grey row-section">
  <div class="wrap two-col">
    <div class="copy">
      <h2 class="caps">WHAT MAY YOU LEAVE BEHIND?</h2>
      {ul(["Bloating and digestive discomfort", "Feelings of heaviness and sluggishness", "Unhealthy eating habits", "Low energy associated with an unhealthy lifestyle", "Mental fog and lack of concentration", "Excessive consumption of processed foods", "Habits that no longer serve your wellbeing"])}
      <h2 class="caps gap">WHAT DOES THE PROGRAM INCLUDE?</h2>
      {ul(["Herbal teas", "Herbal blends and powders", "Natural tinctures", "A detailed detox program and daily schedule", "Guidance and support throughout the program", "A post-detox nutrition plan and guidelines"])}
      <h2 class="caps gap">YOUR BODY. YOUR RENEWAL. YOUR JOURNEY.</h2>
      <p>Total Body Cleanse is much more than a change in the way you eat.</p>
      <p>It is an opportunity to pause, simplify your habits, nourish your body and create space for a fresh start.</p>
      <p>Choose the 5, 10 or 15-day program and begin your journey towards a feeling of lightness, clarity and a deeper connection with yourself.</p>
    </div>
    <img class="photo tbd-3" src="img/detox-tea.jpg" alt="Herbal tea being poured" width="637" height="998" loading="lazy">
  </div>
  <div class="cta-row"><a class="pill" href="contact.html">ORDER NOW</a></div>
</section>
"""

SCALP_BODY = f"""
<section class="band-white row-section pt-scalp">
  <div class="wrap two-col scalp-grid">
    <div class="copy">
      <h2 class="h24">“I’m Resource” Homeopathic Products</h2>
      <p>100% Organic · Natural · Eco-Friendly · Soul-Nourishing</p>
      <p>“I’m Resource” is a premium line of homeopathic hair and skin products, crafted with completely natural, organic ingredients and environmentally friendly processes. These preparations work synergistically to rejuvenate tissue, release the body from blockages caused by toxins, and restore harmony all the way to the soul.</p>
      {ul(["Free from harmful ingredients", "Not tested on animals or plants", "Safe for the body, mind, and spirit"], "list sp sp-b")}
      <p>These are far more than ordinary cosmetic products—they positively influence your character and overall well-being, offering much more than conventional skincare.</p>
      <h2 class="h24 gap">What Makes “I’m Resource” Unique?</h2>
      <p>The scalp detox with “I’m Resource” is an innovative holistic treatment based on effective microorganisms derived through the fermentation of plants. This process deeply purifies the body and restores your hair’s youthful vitality.</p>
      <p>In Europe, this is known as a “Mental Detox”, as it not only eliminates heavy metals from the body but also clears the subtle energy layers—mind, spirit, and soul.</p>
      <h2 class="h24 gap">Benefits of the “I’m Resource” Detox Treatment</h2>
      {ul(["Strengthens and regenerates hair", "Stimulates natural hair growth", "Nourishes and rejuvenates the skin", "Improves skin tone and helps clear acne", "Lifts eyelids and reduces dark circles", "Reduces wrinkles and firms the skin of the neck", "Relieves deeply rooted stress and emotional exhaustion"], "list list-gap")}
      <h2 class="h24 gap">What Can You Expect?</h2>
      <p>Treatments with “I’m Resource” products:</p>
      {ul(["Provide deep cleansing", "Bring emotional relaxation", "Deliver visible aesthetic changes"])}
      <p>After the treatment, you will feel rejuvenated, with visibly hydrated and glowing skin, as though you had a natural face lift. You will feel renewed energy and freshness throughout your entire being.</p>
      <h2 class="h24 gap">Our Process</h2>
      <p>Our mission is to reconnect people with nature by using:</p>
      {ul(["Natural ingredients", "Wildcrafted raw materials", "Eco-responsible fermentation processes"])}
      <p>We’ve developed a unique fermentation method that breaks down organic matter into its smallest beneficial elements:<br>→ Minerals, enzymes, trace elements, and essential vitamins.</p>
      <p class="sp">These ingredients:</p>
      {ul(["Support vital cellular functions", "Neutralize heavy metals and electromagnetic radiation", "Transform toxic energy into a sustainable ecosystem"])}
      <p>All of this happens naturally, with simple product application.</p>
      <h2 class="h24 gap">Embrace Nature. Detox Your Mind.<br>Awaken Your Skin.</h2>
      <p>Discover the transformative power of effective microorganisms and experience a new way of living through “I’m Resource.”</p>
    </div>
    <div class="scalp-side">
      <img class="photo scalp-1" src="img/scalp-1.jpg" alt="Woman with long healthy hair" width="1022" height="900">
      <blockquote class="big-quote"><p>Our body is composed of<br>93% microorganisms.</p></blockquote>
      <img class="photo scalp-2" src="img/scalp-2.jpg" alt="Scalp treatment in progress" width="1022" height="681" loading="lazy">
      <img class="photo scalp-3" src="img/scalp-3.jpg" alt="Face treatment with natural products" width="1018" height="678" loading="lazy">
    </div>
  </div>
  <div class="cta-row"><a class="pill" href="contact.html">BOOK NOW</a></div>
</section>
"""

BREATH_BODY = """
<section class="band-teal breath-top">
  <div class="wrap two-col center-v">
    <img class="photo breath-photo" src="img/breathwork.jpg" alt="Woman meditating cross-legged by the sea" width="1018" height="566">
    <div class="copy copy-white">
      <h2 class="h24">Conscious Gapless Breathing</h2>
      <p>Conscious Gapless Breathing is a very powerful breathing technique that we received from Brahmarishi Mohanji. During the process, cleansing and detoxification take place all the way down to the cellular level. It requires a certain amount of effort and determination to complete the process all the way to the end. Some people may experience dizziness, but this is simply a sign that detoxification is taking place. Stay persistent, as the overall effect is truly beneficial.</p>
    </div>
  </div>
</section>
<section class="band-white breath-info">
  <div class="breath-grid">
    <div class="cream-box">
      <h2 class="h24">Benefits</h2>
      <ul class="dots">
        <li>Cleansing on all levels: physical, emotional, mental, and spiritual</li>
        <li>Detoxification at the cellular level and release from toxins, emotions, and blockages</li>
        <li>Improves digestion and metabolism</li>
        <li>Releases blockages and impressions accumulated since childhood</li>
        <li>Restores energy and brings inner stability</li>
        <li>Activates the right hemisphere of the brain, responsible for creativity, and brings clarity to all areas of life</li>
        <li>Deepens the connection with consciousness</li>
      </ul>
    </div>
    <div class="core">
      <h2 class="h24">Core Characteristics &amp; Purpose</h2>
      <ul class="disc">
        <li>Deep Cleansing: The technique is known for releasing deeply rooted emotional scars, traumas, and suppressed emotional burdens stored in the deeper layers of our being.</li>
        <li>Energy Alignment: The practice helps us move beyond identification with the physical body and mind and connect with the subtle life energy that gives us strength.</li>
        <li>Rejuvenation: Regular practice brings inner stability, calm, and a deep connection with inner silence, that is, with one's own soul.</li>
      </ul>
      <h2 class="h24">Contraindications</h2>
      <p class="warn">This method is not suitable for people who have epilepsy, have had a stroke, have a hernia, serious heart conditions, or very high blood pressure. Pregnant women must not practice Conscious Gapless Breathing.</p>
    </div>
  </div>
  <div class="cta-row"><a class="pill pill-cream" href="contact.html">BOOK NOW</a></div>
</section>
"""

ENERGY_BODY = f"""
<section class="band-grey row-section pt-energy">
  <div class="wrap two-col">
    <div class="copy copy-airy">
      <h1 class="h-italic">Harmonyum</h1>
      <p class="sub-italic">Divine Spiritual Medicine</p>
      <h2 class="h24 caps-gap">WHAT IS HARMONYUM?</h2>
      <p>Harmonyum is a powerful yet gentle therapeutic treatment that works on the spine, brain, and internal organs, focusing on the deeper causes of imbalance on the mental, emotional, and energetic levels.</p>
      <p>According to the principles of Harmonyum, healing begins where imbalance arises, helping the body release the energetic imprints of illness before they manifest on the physical level. The aim of the treatment is to enhance health, happiness, emotional clarity, and longevity.</p>
    </div>
    <img class="photo energy-1" src="img/harmonyum-1.jpg" alt="Harmonyum treatment on the head" width="1020" height="679">
  </div>
</section>
<section class="band-white benefits-band">
  <div class="benefit-circle">
    <h2 class="h24">BENEFITS OF HARMONYUM</h2>
    <ul class="checks">
      <li>Helps relieve pain, anxiety, stress, and depressive feelings</li>
      <li>Supports hormonal balance and the immune system</li>
      <li>Supports the healing of emotional trauma, grief, and emotional wounds</li>
      <li>Contributes to better sleep and relief from fatigue and emotional exhaustion</li>
      <li>Aims to support heart health, blood sugar regulation, reproductive health, and digestion</li>
      <li>Supports release from self-destructive behavior patterns and addictions</li>
      <li>Encourages mental clarity, awareness, and inner peace</li>
      <li>Encourages a sense of vitality and well-being</li>
    </ul>
    <p>According to the principles of Harmonyum, the treatment works through the body’s electromagnetic field and acupuncture meridians, awakening the body’s innate potential for self-healing.</p>
  </div>
</section>
<section class="band-grey row-section energy-rows">
  <div class="wrap two-col energy-how">
    <img class="photo energy-2" src="img/harmonyum-2.jpg" alt="Practitioner touching along the spine" width="1018" height="678" loading="lazy">
    <div class="copy copy-airy">
      <h2 class="h24">WHAT THE TREATMENT IS LIKE</h2>
      {ul(["During the treatment, you lie comfortably, fully clothed.", "The practitioner gently touches specific areas of the body along the spine and on the head.", "The touch is continuous, calming, and non-invasive.", "The treatment encourages a connection with divine love, peace, and healing energy.", "Treatments encourage deep relaxation, the release of suppressed emotions, and the restoration of energetic balance.", "Harmonyum is designed to support release from addictive patterns, encourage spiritual growth, and align the body with its natural rhythm of self-healing."])}
    </div>
  </div>
  <div class="wrap two-col energy-why">
    <div class="copy copy-airy">
      <h2 class="h24">WHY DO WE NEED HARMONYUM TODAY?</h2>
      <p>In today’s world, marked by a fast pace of life and an overload of external stimuli, the nervous system, brain, and spine are under constant pressure.</p>
      <p>Harmonyum brings deep relaxation and a sense of inner renewal, nurturing the very essence of our being and allowing the body to return to a state of balance and harmony.</p>
      <p>Harmonyum offers a path to inner renewal:</p>
      <ul class="dashes">
        <li>Encourages realignment with the natural flow of cosmic energy.</li>
        <li>Encourages mental clarity, vitality, and inner strength, while working with karmic and inherited patterns.</li>
        <li>Supports release from past traumas and behavior patterns that limit spiritual development.</li>
      </ul>
    </div>
    <img class="photo energy-3" src="img/harmonyum-3.jpg" alt="Hands resting during a Harmonyum session" width="533" height="800" loading="lazy">
  </div>
  <div class="wrap two-col energy-begin">
    <div class="copy copy-airy">
      <h2 class="h24">LET THE HEALING BEGIN</h2>
      <p>Just as water nourishes the skin, Harmonyum nourishes the life energy within you, bringing you strength, clarity, and a deep sense of inner peace.</p>
      <p>Take a step toward inner balance and transformation.</p>
      <p>Book your treatment and begin your healing journey with Harmonyum.</p>
    </div>
    <div class="copy copy-airy">
      <h2 class="h24">HOW MANY TREATMENTS ARE NEEDED?</h2>
      <div class="indent"><p>7 treatments — laying the foundation for the healing process.</p>
      <p>16 treatments — working on deeply rooted mental patterns.</p>
      <p>24 treatments — a complete process of transforming mind, body, and soul.</p></div>
      <a class="btn btn-slate book-btn" href="contact.html">Book Your Treatment</a>
    </div>
  </div>
</section>
"""

RETREATS_BODY = f"""
<section class="band-grey row-section pt-retreats">
  <div class="wrap two-col">
    <div class="copy">
      <p data-cms="retreats.intro"></p>
      <h2 class="h24 gap" data-cms="retreats.detoxTitle">Detox Retreats</h2>
      <div class="paras" data-cms="retreats.detox"></div>
      <h2 class="h24 gap" data-cms="retreats.familyTitle">Family Detox Retreats</h2>
      <div class="paras" data-cms="retreats.family"></div>
      <h2 class="h24 gap" id="fitness" data-cms="retreats.fitnessTitle">Fitness Retreats</h2>
      <p class="soon-note" data-cms="retreats.fitnessNote">Coming in 2027</p>
      <div class="paras" data-cms="retreats.fitness"></div>
      <div class="reserve"><a class="pill" href="contact.html">RESERVE YOUR SPOT</a></div>
    </div>
    <div class="retreat-photos">
      <img class="photo" src="img/retreats-1.jpg" alt="Meditation hands on a sunny beach" width="1014" height="676">
      <img class="photo" src="img/retreats-2.jpg" alt="Stacked stones by the sea" width="1014" height="675">
    </div>
  </div>
</section>
"""

PREV_BODY = '<section class="band-white past"><h1 class="sr">Previous Retreats</h1><div data-cms="previous.list"></div></section>'

UPCOMING_BODY = """<section class="band-white upcoming">
  <h1 class="title-teal" data-cms="upcoming.title">Upcoming Retreats</h1>
  <p class="upcoming-lead" data-cms="upcoming.lead">Dates, places and current offers.</p>
  <div class="offer-grid">
    <article class="offer-card offer-soon">
      <span class="offer-badge">Coming soon</span>
      <h2 data-cms="retreats.fitnessTitle">Fitness Retreats</h2>
      <p class="offer-meta" data-cms="retreats.fitnessNote">Coming in 2027</p>
      <p>Our fitness retreats bring together physical activity, time in nature, conscious movement, and a holistic approach to health.</p>
      <a class="pill" href="retreats.html#fitness">Learn more</a>
    </article>
  </div>
  <div class="offer-grid" data-cms="offers.list"></div>
</section>
"""

MUKTI_BODY = """
<section class="band-white mukti">
  <header class="mukti-head">
    <h1 class="title-teal">Mukti Yoga</h1>
    <p class="mukti-sub">TRADITIONAL YOGIC SCIENCE<br>FOR MODERN LIFE</p>
  </header>
  <div class="mukti-grid">
    <img class="photo mukti-photo" src="img/mukti.jpg" alt="Yogi in prayer pose surrounded by a seated group" width="678" height="1018">
    <div class="mukti-copy">
      <p>Yoga is a science of life.<br>It is not a posture or a movement.<br>It is a state of mind.</p>
      <p>As you practice yoga<br>you learn about yourself,<br>beyond the identities society has given you.</p>
      <p>You get in touch with life within you<br>and that contact allows you to<br>understand all life and its workings.</p>
      <p>For the life force replicates itself in all life<br>and the same governing principles apply,<br>making all life-forms intricately connected.</p>
      <div class="mukti-cta"><a class="btn btn-slate" href="upcoming-retreats.html">Join the Next Training</a></div>
      <h2 class="soon">Online Classes in Hatha, Dhyana <br>and Kundalini-Kriya Yoga will <br>become available soon</h2>
    </div>
  </div>
</section>
"""

CONTACT_BODY = """
<section class="band-grey contact">
  <div class="contact-grid">
    <div class="contact-main">
      <h1 class="h-italic-xl" data-cms="contact.title">Connect With Us</h1>
      <p class="contact-sub" data-cms="contact.sub">We’re here to answer any questions. Reach out and begin your journey.</p>
      <form class="contact-form" data-mailto="connect@m-powered.life">
        <div class="field"><label for="f-first">First name *</label><input id="f-first" name="first" autocomplete="given-name" required></div>
        <div class="field"><label for="f-last">Last name *</label><input id="f-last" name="last" autocomplete="family-name" required></div>
        <div class="field full"><label for="f-email">Email *</label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
        <div class="field full"><label for="f-subject">Subject</label><input id="f-subject" name="subject"></div>
        <div class="field full"><label for="f-message">Message</label><textarea id="f-message" name="message" rows="4"></textarea></div>
        <button class="submit full" type="submit">Submit</button>
        <p class="form-note full" role="status" aria-live="polite"></p>
      </form>
    </div>
    <img class="photo contact-photo" src="img/contact.jpg" alt="Milica among pink cherry blossoms" width="1126" height="873">
  </div>
</section>
"""

PAGES = [
    ("index.html", "M Powered Life | Detox, Breathwork & Energy Healing", "Detox retreats, scalp detox, Conscious Gapless Breathing and Harmonyum with M Powered Life.", HOME_BODY, None, "page-home"),
    ("about.html", "About | M Powered Life", "Meet Milica Vujic and Mukund, the guides behind M Powered Life.", ABOUT_BODY, None, "page-about"),
    ("total-body-detox.html", "Total Body Cleanse | M Powered Life", "A 5, 10 or 15 day natural detox program for the colon, kidneys, bladder, liver and gallbladder.", TBD_BODY, None, "page-tbd"),
    ("scalp-detox.html", "Scalp Detox | M Powered Life", "Scalp detox with “I’m Resource” homeopathic hair and skin products.", SCALP_BODY, None, "page-scalp"),
    ("breathwork.html", "Conscious Gapless Breathing | M Powered Life", "Conscious Gapless Breathing: deep cleansing and detoxification down to the cellular level.", BREATH_BODY, None, "page-breath"),
    ("energy-treatments.html", "Harmonyum | M Powered Life", "Harmonyum, a powerful yet gentle energy treatment for inner balance and deep relaxation.", ENERGY_BODY, None, "page-energy"),
    ("retreats.html", "Retreats | M Powered Life", "Detox retreats, private family detox programs and fitness retreats coming in 2027.", RETREATS_BODY, None, "page-retreats"),
    ("previous-retreats.html", "Previous Retreats | M Powered Life", "Past detox retreats in Spain, Croatia, Austria, Serbia and Switzerland.", PREV_BODY, None, "page-prev"),
    ("upcoming-retreats.html", "Upcoming Retreats | M Powered Life", "Upcoming detox retreats and current offers with M Powered Life.", UPCOMING_BODY, None, "page-upcoming"),
    ("mukti-yoga.html", "Mukti Yoga | M Powered Life", "Traditional yogic science for modern life.", MUKTI_BODY, None, "page-mukti"),
    ("testimonials.html", "Testimonials and Reviews | M Powered Life", "Testimonials and reviews from detox retreats, total body cleanse, scalp detox and Harmonyum.", testimonials.page_body("en"), None, "page-reviews"),
    ("contact.html", "Contact | M Powered Life", "Connect with M Powered Life.", CONTACT_BODY, None, "page-contact"),
]

if __name__ == "__main__":
    import sr
    for fn, title, desc, body, active, cls in PAGES:
        (ROOT / fn).write_text(page(fn, title, desc, body, active, cls), encoding="utf-8")
        print("wrote", fn)
    sr_dir = ROOT / "sr"
    sr_dir.mkdir(exist_ok=True)
    for fn, title, desc, body, active, cls in sr.pages(slider, ul):
        (sr_dir / fn).write_text(
            page(fn, title, desc, prefix_assets(body, "../"), active, cls, asset="../", pages="", lang="sr"),
            encoding="utf-8",
        )
        print("wrote", "sr/" + fn)
    import cms
    report = cms.apply_all()
    if report["missing"]:
        print("missing markers:", ", ".join(report["missing"]))
