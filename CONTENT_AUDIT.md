# Content & Localization Audit — M Powered Life

Date: 29 December 2026
Source: `docs/client-content-2026-12-29.md` (client messages from Mellissa Cerbia)
Status: applied locally. Nothing has been committed, pushed, or deployed.

## Summary

Every line of the client's copy is now on the site. Serbian pages use the client's Serbian wording. The English About page uses the client's English wording. For the other pages the client supplied only Serbian, so the English was revised wherever the meaning changed. The English Mukti Yoga page already matched and was left as is.

## Modified files

| File | Change |
| --- | --- |
| `cook/build.py` | English pages, navigation, titles, meta descriptions, footer, CSS cache version |
| `cook/sr.py` | Serbian pages, navigation, titles, meta descriptions, CMS defaults |
| `cook/cms.py` | English CMS defaults, multi-paragraph fields, new Fitness Retreats fields, brand highlight |
| `admin/cms.mjs` | Same CMS changes for the live admin panel, plus a fix for page rewriting |
| `data/site.json` | English and Serbian CMS copy |
| `cook/testimonials.py` | Testimonial group labels and intro line (quotes untouched) |
| `styles.css` | Paragraph spacing and room for the longer text |
| `README.md` | Service names |
| `.assetsignore`, `admin/private.mjs` | Keep `docs/` and Markdown files off the public site |
| `*.html`, `sr/*.html`, `retreat/*.html`, `sr/retreat/*.html` | Rebuilt pages |
| `docs/client-content-2026-12-29.md` | New: saved client reference |

## Terminology

| English | Serbian | Previously |
| --- | --- | --- |
| M Powered Life | M Powered Life | MPowered Life, Pure Essence Journey |
| Total Body Cleanse | Čišćenje celog tela | Total Body Detox, Detoks celog tela |
| Scalp Detox | Detoks kože glave | Detoks skalpa |
| Conscious Gapless Breathing | Svesno detoks disanje | Breathwork, Conscious Gapples Breathing, Rad sa dahom, Svesno Gapples disanje |
| Harmonyum | Harmonyum | Energy Treatments, Energetski tretmani |
| Retreats | Retreat programi | Ritriti |
| Mukti Yoga | Mukti Yoga | MUKTI JOGA in the Serbian menu |

Page URLs were kept so existing links still work.

## Corrected translations

- **Home:** the intro now follows the client's text in both languages, and the service names were updated.
- **About:** Milica's biography was replaced in full, including her education, fitness background, retreat work since 2022, practices, and vision. Mukund's biography was updated in both languages.
- **Total Body Cleanse:** all sections were updated to the client's Serbian, and the English was aligned (for example "YOUR BODY. YOUR RENEWAL. YOUR JOURNEY.").
- **Scalp Detox:** all sections were updated to the client's Serbian, and the English was aligned.
- **Conscious Gapless Breathing:** fixed the "Gapples" misspelling, restored the missing subject at the start of the intro, removed the stray asterisks in the warning, and aligned the English.
- **Harmonyum:** the whole page was rewritten to match the client's softer wording. The old claims about slowing aging, rewiring brain patterns, and inherited genetic blocks are gone. "Seansa" was replaced with "tretman", and the stray leading dashes were removed.
- **Retreats:** the intro, Detox Retreats, and Family Detox Retreats were updated. The Serbian "Naši uronjeni detoks ritriti" was replaced.
- **Mukti Yoga:** the Serbian text now follows the client copy.
- **Other:** "All Right Reserved" is now "All Rights Reserved", and "In a meanwhile" is now "In the meanwhile".

## Added sections

- **Fitness Retreats / Fitness retreat programi** on the Retreats page, marked "Coming in 2027" / "U pripremi za 2027. godinu". It can be edited in the admin panel.
- **Contraindications / Kontraindikacije** heading above the breathing safety warning.
- Milica's new closing paragraph about her vision.

## Layout adjustments

- The homepage services area grows when the intro needs more lines.
- The Harmonyum benefits circle is larger so the longer benefits stay inside it.
- The Serbian header button is wider to fit "Predstojeći retreat programi".
- New paragraphs have spacing, and long mobile menu labels can wrap.

## Claims to review before publishing

These remain on the site as supplied. Please confirm them with the client.

1. **Breathing safety:** the page says dizziness "is simply a sign that detoxification is taking place" and tells people to stay persistent. Dizziness during intensive breathing can be a reason to stop, so this is the most important item to review.
2. **Breathing:** cleansing and detoxification down to the cellular level, improved digestion and metabolism, activation of the right hemisphere of the brain, and release of trauma.
3. **Harmonyum:** works on the spine, brain, and internal organs; releases energetic imprints of illness; helps with pain, anxiety, and depressive feelings; supports hormones, immunity, heart health, blood sugar, reproductive health, digestion, and release from addictions.
4. **Scalp Detox:** "Our body is composed of 93% microorganisms" (existing quote, not in the client copy); removal of heavy metals; neutralizing electromagnetic radiation; clearing acne; lifting eyelids; reducing wrinkles; "100% Organic"; "Not tested on animals or plants".
5. **Total Body Cleanse:** cleansing of the colon, kidneys, bladder, liver, and gallbladder; weight loss and reduction of body fat. No contraindications were supplied for this program.

## Existing content not in the client copy

These were kept and should be confirmed:

- Homepage tagline: "Reset Your Body. Awaken Your Spirit. Live Your Pure Essence."
- Harmonyum subtitle "Divine Spiritual Medicine" and the "WHAT IS HARMONYUM?" heading.
- The 93% microorganisms quote on Scalp Detox.
- The Mukti Yoga "Join the Next Training" button.
- Booking and order buttons, the Contact page, and the Upcoming and Previous Retreats pages.

## Missing information and decisions for the client

- English copy for every page except About. The revised English is a translation and should be approved.
- Whether Serbian navigation should say "retreat programi" everywhere. Testimonial quotes still use "ritrit" because the quotes were left unchanged.
- Whether the Serbian Scalp Detox menu label should be "Detoks kože glave" or use the "I’m Resource" name.
- Whether "Harmonyum Healing" should stay in English inside the Serbian About page, as supplied.
- Whether the Serbian spelling of yoga terms should be consistent. The client uses "hatha, kundalini i krija jogi" on About and "Hatha, Dhyana i Kundalini-Kriya Yoga" on Mukti Yoga.
- Fitness Retreats has no dates, locations, prices, or photo.

## Technical notes

- The live admin panel's page rewriting (`replaceInner` in `admin/cms.mjs`) was broken: once an owner saved changes, it would duplicate content and drop closing tags. This is fixed.
- If an older saved admin document exists on the live site, it will override the CMS-managed text on Home, About, and Retreats. No saved document was detected when this was checked.

## Verification

- `python3 cook/build.py` completed with no missing CMS markers.
- `admin/check.mjs` passed, and the worker's CMS rendering matches every built page.
- All client copy was found on the built pages.
- English and Serbian pages have the same structure.
- Layout was measured at 1440, 1024, and 390 px. The About page has a pre-existing horizontal overflow around 1024 px from its decorative ellipses.
- The project has no separate lint or type-check step.
