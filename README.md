# The Asylum — website refresh

A modern rebuild of [theasylumink.com](https://www.theasylumink.com/). All content and images from the Wix site are kept; the look is new. The 15 Wix pages
were consolidated to 13 (+ 5 blog posts) — see *Site structure* below.
Design direction follows **The Asylum — Brand Context Brief** (Claude Docs).

## Build & preview

```bash
python build.py
```

```bash
python -m http.server 4321 --directory dist
```

Then open http://localhost:4321. No dependencies beyond Python 3.

## Structure

| Path | What it is |
|---|---|
| `build.py` | Layout (header, nav, footer), image catalog + alt text, helpers, page builder |
| `src/pages/*.html` | One file per page — the body content only. `post/` holds blog posts |
| `src/assets/css/site.css` | All styles. Design tokens at the top (`:root`) |
| `src/assets/js/site.js` | Nav, mobile menu, lightbox, portfolio filter, scroll reveal, contact form |
| `src/assets/img/` | All site photos as WebP (1600px) + `sm/` (720px) |
| `dist/` | Generated site — deploy this folder |

URLs match the old site exactly (`/servicesandpricing`, `/group-tattoos-mn`, `/post/...`),
so existing links and Google rankings carry over. `dist/` also gets `sitemap.xml` and `robots.txt`.

## Site structure

| Nav | Page | URL | Job |
|---|---|---|---|
| — | Home | `/` | Feeling, proof, three ways in, quick answers, "We offer" (only place it appears) |
| Tattoos | Fine Line Tattoos | `/fine-line-tattoos-mn` | Solo tattoos + solo pricing |
| Tattoos | Group & Matching | `/group-tattoos-mn` | Pairs and groups |
| Tattoos | Sticker Sleeves | `/sticker-sleeve-tattoos-mn` | Bevy + sticker sleeve |
| Tattoos | Pricing | `/servicesandpricing` | Every price side by side |
| Portfolio | Portfolio | `/portfolio` | The only full gallery (`?filter=work|matching|studio`) |
| About | Alisha Perkins | `/artist-alisha-perkins` | Her story + apprentice Lyla (`#lyla`) |
| About | The Studio | `/the-asylum-tattoo-studio-lakeville-mn` | The room, the name, map, getting here |
| Booking | Before You Book | `/faqs` | Essentials, prep, health check, deposits (`#deposits`), all FAQs |
| Booking | How to Book & Contact | `/booking-contact` | Inquiry tips, contact, map |
| Booking | Aftercare | `/pre-post-care` | After the appointment only |
| Gift Cards | Gift Cards | `/gift-cards` | |
| footer | Blog + 5 posts | `/blog`, `/post/...` | Evergreen guides |

Retired (301 redirects in `vercel.json`): `/about-5` → `/artist-alisha-perkins#lyla`,
`/tattoo-cancellation-deposit-policy` → `/faqs#deposits`.
**Each rule lives in one place** — link to `/faqs#deposits`, `#health` or `#prepare` instead of repeating it.

## Design system — "the fine line"

- **Colors:** Asylum pink `#F2037F` as full-bleed blocks (always with black text) · ink `#000` ·
  skin `#FFF5F7` (the ground) · blush `#F9D7E3` · white mats `#FFF`. Pink text on light grounds
  uses `#C4006F`.
- **Type:** Bodoni Moda (display; the Didone of the wordmark) + Atkinson Hyperlegible Next (body;
  built for low-vision readers, for an 18–70+ audience) + Mrs Saint Delafield (Alisha's signature only).
- **Rhythm:** pink top (every page hero + header), skin body, black close (CTA + footer).
- **Photos are framed prints** — white mat, thin black frame — like the studio's gallery wall.
  The portfolio *is* the wall: framed prints on black. Package cards are museum wall labels.
- **One motion moment:** on the homepage, a single-weight fine-line stem inks itself on load
  (`stem()` in `build.py`, CSS `@keyframes ink`). No scroll animations anywhere else.
  Reduced-motion users see the finished drawing.
- **Deliberately avoided:** all-caps labels above headings, single-word italic accents, arrows on
  buttons, decorative 01/02 numbering (numbers only on real sequences), shadowed card grids.

## Local SEO & AEO (answer engines)

Built in automatically by `build.py`:

- **Structured data on every page** (`@graph` JSON-LD): `TattooParlor` business (address, geo, map,
  areas served, price range, every package with its price, inquiry `ReserveAction`, socials), `Person`
  (Alisha), `WebSite`, `WebPage` + `BreadcrumbList`.
- **FAQPage** — any `<div class="accordion" data-faq>` becomes FAQ markup. Use `{{faq("Title", [(q, a), ...])}}`
  in a page. Live on FAQs (16 Qs) and the three service pages.
- **Service** markup on service pages (`service: Name|low|high` in the page header).
- **BlogPosting** on posts (`date:` and `section:` in the page header), author linked to Alisha's page.
- Lakeville in every title/H1 that matters; descriptions ≤160 chars; geo meta tags.
- `/llms.txt` — plain-language facts + prices for AI assistants. Keep it in sync with prices (it reads `PACKAGES`).
- `/sitemap.xml` with images, `/blog-feed.xml` (same URL as the old Wix RSS), `robots.txt` that welcomes
  Google, Bing and AI search crawlers (ChatGPT, Claude, Perplexity, Gemini).
- Redirects for old Wix URLs (`/blog/categories/*`, `/about`, …) in `vercel.json`.

**If prices change**, edit them in the page *and* in `PACKAGES` in `build.py`.

### Off-site work that matters most for local rankings (not code)

1. **Google Business Profile** — the listing is named "The Asylum Ink". Pick one name and use it everywhere
   (site, GBP, Facebook, Instagram, directories). Primary category "Tattoo shop"; add services with prices,
   studio photos, "By appointment only", and the website URL. Post monthly.
2. **Reviews** — ask every client for a Google review (a QR code at checkout). Reply to each one.
3. **Citations** — same name/address on Apple Maps, Bing Places, Yelp, Lakeville Chamber, Nextdoor.
4. **Search Console & Bing Webmaster Tools** — submit `sitemap.xml` after launch.
5. **Remove the `X-Robots-Tag: noindex` header** in `vercel.json` when this becomes the live site.

## Before launch — open items

1. **Gift card checkout.** The Wix gift-card widget doesn't come with us. Set `GIFT_CARD_URL`
   in `build.py` to the new checkout (e.g. Square gift cards). It currently opens an email.
2. **Contact form.** Opens the visitor's email app pre-filled (no server needed). Swap for
   Formspree/Netlify Forms if you want submissions collected.
3. **Copy changed from the original — please approve:**
   - *Apprentice page:* merged into Alisha's page (Lyla isn't taking bookings); placeholder
     phone "123-456-7890" and Wix template text removed.
   - *Studio page:* "Stop by our studio" → "Visits are by appointment only" (no walk-ins).
   - *Home hero:* new headline "A room of your own, and a tattoo to show for it." (from the brief).
   - *Group page:* added "Perfect for" tags and a 3-step "how group sessions work".
   - Two dead blog links (`/about`, `/post/10-best-minnesota-tattoos-for-women`) now point to live pages.
4. **Content gaps the brief flags:** more studio photos, more of Alisha, and ~200 reviews
   vs. the 3 shown.
5. Blog post "Minnesota Tattoo Laws" says no parental-consent exception under 18, while the
   FAQ allows under-18s with prior consent — worth reconciling.
