# Logo and website guide

The logo and website should make the business look real enough for a stranger to trust it with a small first payment. They do not need to look like a venture-backed startup. They need to be clear, consistent, fast to load and easy to edit.

## Part 1 — Logo

### What "good enough to launch" means

- One strong idea, not five. A monogram in a shape with one small motif is enough.
- Readable at 32 px (favicon size) and on a phone screen.
- Works in one color for a stamp, invoice or T-shirt.
- Has a vector SVG as the master file. PNG previews are for sharing, not the source.
- Uses the same name spelling, palette and font style as the website.
- No clip art, stock icons, or AI-generated text that might be misspelled.

### Logo brief

Before running the builder, write one line in `brand.md`:

> Mark: [shape] with [initials or symbol] and [motif], in [primary] and [accent], with a [font preset] wordmark. Why: [one sentence tied to the buyer and promise].

Examples:

- "Rounded square with 'HH', a small leaf motif and a friendly wordmark. Why: approachable pet care with a neighborhood feel."
- "Circle with 'CD' and a spark motif, editorial serif wordmark. Why: calm, tidy home organizing with a premium but warm tone."
- "Arch shape with 'BR' and a bolt motif, modern sans wordmark. Why: fast, practical bike repair for commuters."

### Using the kit builder

Run from the user's working folder. Replace the values with the real brand choices.

```bash
python3 "$SKILL_DIR/scripts/build_kit.py" \
  --out "side-business-kit/harbor-hound" \
  --name "Harbor Hound" \
  --tagline "Walks that fit your shift." \
  --slug "harbor-hound" \
  --email "hello@harborhound.com" \
  --initials "HH" \
  --motif "leaf" \
  --shape "rounded" \
  --font "friendly" \
  --primary "#1F4D3F" \
  --accent "#D9773F" \
  --paper "#FAF6EE" \
  --ink "#17211D"
```

Builder options:

| Option | Values | Notes |
|---|---|---|
| `--shape` | `rounded`, `circle`, `arch`, `hex`, `square` | Shape of the mark behind the initials |
| `--motif` | `dot`, `spark`, `leaf`, `sun`, `bolt`, `peak`, `ring`, `none` | Small accent detail in the top-right of the mark (lower-right for the arch shape); pick one that fits the business |
| `--font` | `editorial`, `modern`, `friendly`, `classic`, `tech` | Controls the wordmark style and the website heading/body font stacks |
| `--initials` | 1–2 letters | Defaults to the first letters of the name if omitted |
| `--primary` | hex | Dark brand color; used for the mark and main buttons |
| `--accent` | hex | Used for the motif and small highlights; keep it distinct from primary |
| `--paper` | hex | Page background and light text on dark colors |
| `--ink` | hex | Body text color on paper |
| `--force-logo` | flag | Required to overwrite an existing logo in the kit |
| `--force-website` | flag | Overwrites edited `index.html`, `styles.css` and `script.js` with the starter. Use only before writing copy |

The builder writes:

- `logo/logo-primary.svg` — horizontal lockup for the website header and email signature.
- `logo/logo-stacked.svg` — stacked lockup for social profiles, labels and flyers.
- `logo/logo-wordmark.svg` — name only, for tight spaces.
- `logo/logo-mark.svg` — square mark for avatars and favicons.
- `logo/favicon.svg` — same as the mark, ready for the site.
- `logo/*.png` — previews when `cairosvg`, `rsvg-convert`, `inkscape`, ImageMagick or macOS `sips` is available.
- `logo/logo-preview.html` — a sheet with all lockups and the color palette.
- `website/assets/` — copies of the mark, primary logo and favicon for the site.

If the builder skips existing logos, pass `--force-logo` to regenerate them. If the builder skips the existing website, that is expected after copy is written.

### When to change the generated logo

Change the parameters and re-run with `--force-logo` if:

- The monogram is clipped or looks too heavy/light.
- The motif overlaps the initials.
- The name feels too small on the horizontal lockup.
- The font style does not match the brand feel.
- The colors fail a contrast check or feel wrong for the audience.

Use a custom mark instead of the built-in monogram only when a simple symbol is clearly better and the user has the skill or asset to support it. Keep the same canvas, palette and layout so the website stays consistent. If you hand-edit `logo/logo-primary.svg`, copy it to `website/assets/logo-primary.svg` and update `logo-mark.svg` and `favicon.svg` too if the mark changed.

### Image generation

If an image tool is available, it can help explore a mood or a pictorial mark. Do not treat its output as the final logo unless you also produce a clean vector and fix every letter. Image models often misspell business names and produce blurry or inconsistent marks. Use it for inspiration or for a simple symbol, then rebuild the shipped version as SVG.

### Logo QA

- Open `logo/logo-preview.html` (or the SVG files) and look at the mark at a small size.
- Check the business name is spelled correctly everywhere.
- Check the tagline is readable and does not run off the canvas.
- Check the monogram sits in the center of the shape and is not clipped.
- Check the mark reads on both paper and dark backgrounds. The site places the mark on a paper tile when it sits on the primary color; keep that behavior if you edit the CSS.
- Keep the SVG files as the master files. Do not flatten the only copy to PNG.

## Part 2 — Website

The starter in `assets/website-starter/` is a responsive one-page site with a header, hero and offer card, "who it's for" cards, offer section, process, about, FAQ, contact form, and footer. It uses the logo and palette from the builder. It has no backend and no tracking. The contact form opens the visitor's email app with the message prefilled, so it works without a form service.

### Copy formulas

Write real copy for the chosen business. Do not leave generic agency language.

| Section | What to write | Formula |
|---|---|---|
| Page title | Clear name plus outcome plus area | `Business Name — Outcome for Audience` |
| Meta description | One sentence with outcome and next step | `Help for [audience] who need [outcome]. [Offer] from $X. Get a quote.` |
| Eyebrow | Small status or category line | `Now booking [month]` or `Local pet care in [area]` or `For [audience]` |
| Hero headline | Specific outcome, 5–12 words | `[Outcome] without [main worry]` or `[Outcome] that fits [constraint]` |
| Hero subhead | Who it is for, what you do, why it is easy | `I help [audience] get [outcome] with [offer]. [One proof or risk reducer.]` |
| Hero card | Snapshot of the offer | Tag, price, offer name, one sentence, 3 included items |
| Fit cards | Three real buyer situations or problems | Each: short title plus what changes for the buyer |
| Offer headline | Name the first offer clearly | `[Offer name], built for [buyer]` |
| Offer price | Real launch price or range | `$X` or `From $X` with a short note on what changes the price |
| Offer bullets | 4 concrete inclusions | Start with a verb or a clear deliverable |
| Offer note card | Who it is best for, and what happens next | `Best for...` and `After you reach out...` |
| Process steps | 3 steps from inquiry to result | `1. Tell me what you need` / `2. Get a clear plan and price` / `3. [Outcome]` |
| About | Why the user can help and how they work | Short, human, no inflated claims. Use real experience only. |
| FAQ | The 4 questions that block a sale | Price, timeline, area/remote, what happens next |
| Contact | Clear next step and what the visitor gets | `Tell me what you need. I'll reply within one business day with next steps and a quote.` |

### No fake proof

Do not invent testimonials, ratings, "trusted by 100+ clients", awards, certifications, years in business or scarcity. If the user has no proof yet:

- Use the about section to explain relevant real experience.
- Describe exactly what the first job looks like.
- Use a real launch offer or a real number of open slots.
- Add testimonials later after delivery, with permission.

### Contact form and email

- Set the email in the form's `data-email`, the `mailto:` link and the footer if present. If the user chose "placeholder for now", keep the builder's `hello@example.com` and list "replace the contact email" first in the README checklist.
- The form validates name, email and message, then opens a prefilled email in the visitor's mail app. Tell the visitor that in the small note under the button, or keep the direct email visible as a fallback.
- If the user has a booking link, add it as a button in the contact section or replace the form's primary button. Only link to a real, working page.
- If the user prefers a form service (Formspree, Tally, Google Forms), replace the form action or button with that service's embed or link. Do not sign the user up for a service without permission.
- Never promise a response time the user cannot keep.

### Design rules

- Use the kit's palette and font preset. Do not add a second accent or unrelated font.
- One primary call to action, repeated. Keep button labels action-oriented: "Get a quote", "Book a walk", "Reserve a spot".
- White space is good. Do not fill every section with cards.
- Make the hero headline the largest text on the page. Keep body text at 16–18 px on mobile.
- Check color contrast. The builder computes `--on-primary` and `--on-accent`, but review them. If a color is too light, darken the primary or let the builder pick dark text on it.
- Do not use stock photos as if they are the user's own work. Use the logo, real photos, or no photos. If an image tool is used, label it as illustrative or keep it abstract.
- No autoplay video, pop-ups, chat widgets or tracking pixels in the launch site. They slow the page and add nothing before the first sale.

### Preview and QA

Run from the project folder:

```bash
python3 -m http.server 8000 --directory "side-business-kit/<slug>/website"
```

Open `http://127.0.0.1:8000` and check:

- The page title and meta description are specific.
- The logo loads and the header looks right on desktop and mobile width.
- Every nav link jumps to the right section.
- The primary call to action works and is visible without hunting.
- The offer, price, email and booking link are correct.
- The form opens an email draft with the right address after a test submit.
- No `{{PLACEHOLDER}}` text, lorem ipsum, fake reviews or unfinished sections remain. If the user chose a placeholder contact email, `hello@example.com` is the one allowed placeholder, and the README and final reply must call it out.
- The page looks fine at 375 px wide and on a laptop.
- The footer has the correct business name and contact route.

`scripts/check_kit.py` checks the structural items (required files, leftover tokens, local asset links, Day 1–30 rows), weekly time totals against the plan's time budget, weekday availability and U.S. federal holidays against the plan's start date, budget totals and cross-file budget amounts, and key facts shared across files (business name, launch price, first-sale target, contact email and limited-offer wording). The schedule checks read the plan header lines 'Start date', 'Available days and times', 'Cash budget' and 'Holiday check'; keep them in the template format. The holiday check uses U.S. federal holidays, so tell the user to adjust the dates for other countries. It cannot judge whether the copy sounds good or the colors look right. Look at those yourself.

### Launch and deploy

Do not publish, buy a domain or create a paid account without the user's permission. When the user is ready, pick one simple path:

- **Netlify Drop**: open app.netlify.com/drop, drag the `website` folder, get a free `*.netlify.app` URL. Connect the user's domain later if they have one.
- **Cloudflare Pages**: create a project, upload the `website` folder as direct upload, or connect a Git repo. Free plan is enough for a static page.
- **GitHub Pages**: push the `website` folder to a repo, enable Pages for the branch. Good if the user already uses GitHub.
- **Existing site builder** (Carrd, Squarespace, Wix): use the copy and palette from `brand.md`; upload the logo files. Do not rebuild what the user already pays for.

If you have a deployment tool and the user asked you to publish, deploy, then open the live URL and test it before saying it is live. If you did not test the live URL, say so.

Before sharing the URL:

- Replace the placeholder email with a real inbox the user checks.
- Add a real booking link or remove the booking mention.
- Check the site on a phone.
- Set a reminder to update proof and pricing after the first few sales.

### Placeholder list

`check_kit.py` fails on leftover `{{TOKEN}}` placeholders. The starter tokens include:

`{{META_DESCRIPTION}}`, `{{EYEBROW}}`, `{{HERO_HEADLINE}}`, `{{HERO_SUBHEAD}}`, `{{PRIMARY_CTA}}`, `{{SECONDARY_CTA}}`, `{{HERO_NOTE}}`, `{{CARD_TAG}}`, `{{CARD_KICKER}}`, `{{OFFER_PRICE}}`, `{{OFFER_NAME}}`, `{{CARD_TEXT}}`, `{{CARD_BULLET_1}}`–`{{CARD_BULLET_3}}`, `{{FIT_EYEBROW}}`, `{{FIT_TITLE}}`, `{{FIT_1_TITLE}}`–`{{FIT_3_BODY}}`, `{{OFFER_EYEBROW}}`, `{{OFFER_HEADLINE}}`, `{{OFFER_BODY}}`, `{{OFFER_PRICE_NOTE}}`, `{{OFFER_BULLET_1}}`–`{{OFFER_BULLET_4}}`, `{{OFFER_NOTE_LABEL}}`, `{{OFFER_NOTE_BODY}}`, `{{OFFER_BEST_FOR_LABEL}}`, `{{OFFER_BEST_FOR_BODY}}`, `{{PROCESS_EYEBROW}}`, `{{PROCESS_TITLE}}`, `{{STEP_1_TITLE}}`–`{{STEP_3_BODY}}`, `{{ABOUT_EYEBROW}}`, `{{ABOUT_HEADLINE}}`, `{{ABOUT_BODY_1}}`, `{{ABOUT_BODY_2}}`, `{{FOUNDER_NAME}}`, `{{FAQ_EYEBROW}}`, `{{FAQ_TITLE}}`, `{{FAQ_1_Q}}`–`{{FAQ_4_A}}`, `{{CONTACT_EYEBROW}}`, `{{CONTACT_HEADLINE}}`, `{{CONTACT_BODY}}`, `{{CONTACT_NOTE}}`, `{{FORM_BUTTON}}`, `{{FOOTER_LINE}}`.

The builder replaces `{{BUSINESS_NAME}}`, `{{TAGLINE}}`, `{{EMAIL}}` and the color/font tokens. Everything else is copy that you write.
