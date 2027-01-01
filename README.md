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
| About | Apprentice Lyla Perkins | `/apprentice-lyla-perkins` | Her own prices, and her Inquire buttons open `/tattoo-finder-lyla` |
| About | The Studio | `/the-asylum-tattoo-studio-lakeville-mn` | The room, the name, map, getting here |
| Booking | Before You Book | `/faqs` | Essentials, prep, health check, deposits (`#deposits`), all FAQs |
| Booking | How to Book & Contact | `/booking-contact` | Inquiry tips, contact, map |
| Booking | Aftercare | `/pre-post-care` | After the appointment only |
| The Heard | The Asylum Heard | `/the-heard` | Signup for pin-up events, monthly giving (`HEARD_GIVING` in `build.py`) |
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

## Going live

What the domain's public DNS showed on 2026-11-20:
- Registered at **GoDaddy**, but nameservers are **Wix** (`ns14/ns15.wixdns.net`), so DNS records are edited in Wix.
- Website: Wix (`@` A records 185.230.63.x, `www` CNAME to `*.wixdns.net`).
- **Email: Google** (MX `aspmx.l.google.com` + alt1–alt4, SPF `include:_spf.google.com`),
  plus a `google-site-verification` TXT and `_dmarc` CNAME to `wixemails.com`.

**Phase 1, launch (only the 2 website records change):**
1. Vercel → project `asylum-site` → Settings → Domains: add `www.theasylumink.com` (primary)
   and `theasylumink.com` (set to redirect to www). Note the records Vercel shows.
2. Wix → Domains → theasylumink.com → Manage DNS Records:
   - `A` record for the root (`@` / theasylumink.com): replace the Wix IPs with Vercel's value.
   - `CNAME` for `www`: replace the `wixdns.net` target with Vercel's value.
   - **Leave MX, TXT, `_dmarc` and `email` records exactly as they are.**
3. Wait for Vercel's Domains page to show both as Valid (minutes, occasionally hours).
   Vercel issues the HTTPS certificate automatically.
4. The `noindex` header only applies on `*.vercel.app`, so the real domain is indexable at once.
   Submit `https://www.theasylumink.com/sitemap.xml` in Google Search Console.

**Phase 2, before cancelling anything at Wix:**
- Find out where the Google email is billed. If it's Google Workspace bought through Wix,
  move the billing to Google directly first.
- Move DNS off Wix: in GoDaddy, switch nameservers back to GoDaddy's defaults and recreate the
  records there (Vercel A + www CNAME, the 5 Google MX records, SPF TXT, google-site-verification TXT).
- Then cancel the Wix Premium plan and site.

## Before launch — open items

1. **Copy changed from the original — please approve:**
   - *Studio page:* "Stop by our studio" → "Visits are by appointment only" (no walk-ins).
   - *Home hero:* headline is now "Ready for some ink therapy?" (her signature phrase). The homepage closing band reads "You've been thinking about this for years. Let's start."
   - *Group page:* added "Perfect for" tags and a 3-step "how group sessions work".
   - Two dead blog links (`/about`, `/post/10-best-minnesota-tattoos-for-women`) now point to live pages.
2. **Content gaps the brief flags:** more studio photos and more of Alisha.

Done: the contact form sends through Web3Forms to asylum@theasylumink.com (key in `CONTACT_FORM_KEY`,
managed in the Web3Forms dashboard; tested 2026-11-20); gift cards go to Square (`GIFT_CARD_URL` in `build.py`); the age policy is consistent
everywhere (under 18 cannot be tattooed in Minnesota; children in the studio only if okayed ahead of time).


