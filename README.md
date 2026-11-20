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
| About | Alisha Perkins | `/artist-alisha-perkins` | Her story (Lyla section removed for now) |
| About | The Studio | `/the-asylum-tattoo-studio-lakeville-mn` | The room, the name, map, getting here |
| Booking | Before You Book | `/faqs` | Essentials, prep, health check, deposits (`#deposits`), all FAQs |
| Booking | How to Book & Contact | `/booking-contact` | Inquiry tips, contact, map |
| Booking | Aftercare | `/pre-post-care` | After the appointment only |
| Gift Cards | Gift Cards | `/gift-cards` | |
| footer | Blog + 5 posts | `/blog`, `/post/...` | Evergreen guides |

Retired (301 redirects in `vercel.json`): `/about-5` → `/artist-alisha-perkins`,
`/tattoo-cancellation-deposit-policy` → `/faqs#deposits`.
**Each rule lives in one place** — link to `/faqs#deposits`, `#health` or `#prepare` instead of repeating it.

## Design system

- **Colors:** hot pink `#F2037F` (signature — always with ink-black text), ink `#161215`,
  paper `#FAF7F4`, blush `#F6DBE5`. Pink text on light backgrounds uses `#C4006F` for contrast.
- **Type:** Bodoni Moda (display, echoes the Didone wordmark) + Nunito Sans (body).
- **Motif:** the spade ♠, arched photo frames, italic pink accent words.
- Accessible: 4.5:1 contrast, keyboard nav, focus rings, skip link, alt text on every image,
  `prefers-reduced-motion` respected, 44px+ touch targets, no horizontal scroll at 375px.

## Google reviews

The rating, review count and the reviews shown on the homepage live in `build.py`
(`GOOGLE_RATING`, `GOOGLE_REVIEW_COUNT`, `REVIEWS`). They were copied from the Google
Business Profile on 2026-11-17 (5.0 average, 233 reviews). Update the count every month or two,
and swap in new favorite reviews word for word. The "See all reviews" button links to the live
Google listing, so the full set is always one click away.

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

## Going live (Wix → Vercel, domain at GoDaddy)

Current setup: domain **theasylumink.com** and **email** at GoDaddy, website on **Wix**,
client tools and **gift cards** on **Square**. Only the website moves; email and Square stay put.

1. **Add the domain in Vercel**: Project `asylum-site` → Settings → Domains → add
   `theasylumink.com` and `www.theasylumink.com`. Vercel shows the exact DNS records to use.
2. **Update DNS at GoDaddy** (Domain → DNS): replace the Wix website records with the ones Vercel
   gives you (typically an `A` record for `@` and a `CNAME` for `www`).
   **Do not touch the MX, TXT/SPF or other email records**, or GoDaddy email will stop working.
3. **Remove the `X-Robots-Tag: noindex` header** in `vercel.json` and redeploy.
4. Check the live domain (pages, redirects, video, gift card button), then submit
   `https://www.theasylumink.com/sitemap.xml` in Google Search Console and Bing Webmaster Tools.
5. Only after the new site is confirmed live, cancel the Wix website plan. If the domain is
   *connected* to Wix through GoDaddy, disconnect it in Wix first so Wix doesn't fight the DNS change.

## Before launch — open items

1. **Contact form key.** The Booking & Contact form sends through [Web3Forms](https://web3forms.com)
   to asylum@theasylumink.com. Paste the free access key into `CONTACT_FORM_KEY` in `build.py`
   and redeploy. Until then the form falls back to opening the visitor's email app.
2. **Copy changed from the original — please approve:**
   - *Studio page:* "Stop by our studio" → "Visits are by appointment only" (no walk-ins).
   - *Home hero:* headline is now "Ready for some ink therapy?" (her signature phrase). The homepage closing band reads "You've been thinking about this for years. Let's start."
   - *Group page:* added "Perfect for" tags and a 3-step "how group sessions work".
   - Two dead blog links (`/about`, `/post/10-best-minnesota-tattoos-for-women`) now point to live pages.
3. **Content gaps the brief flags:** more studio photos and more of Alisha.

Done: gift cards go to Square (`GIFT_CARD_URL` in `build.py`); the age policy is consistent
everywhere (under 18 cannot be tattooed in Minnesota; children in the studio only if okayed ahead of time).
