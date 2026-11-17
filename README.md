# The Asylum — website refresh

A modern rebuild of [theasylumink.com](https://www.theasylumink.com/). Every page,
URL and image from the Wix site is kept (15 pages + blog + 5 posts); the look is new.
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

## Design system

- **Colors:** hot pink `#F2037F` (signature — always with ink-black text), ink `#161215`,
  paper `#FAF7F4`, blush `#F6DBE5`. Pink text on light backgrounds uses `#C4006F` for contrast.
- **Type:** Bodoni Moda (display, echoes the Didone wordmark) + Nunito Sans (body).
- **Motif:** the spade ♠, arched photo frames, italic pink accent words.
- Accessible: 4.5:1 contrast, keyboard nav, focus rings, skip link, alt text on every image,
  `prefers-reduced-motion` respected, 44px+ touch targets, no horizontal scroll at 375px.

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
   - *Apprentice page:* removed the placeholder phone "123-456-7890" and the Wix template
     text under "What is an apprentice?"; replaced with a short real answer.
   - *Studio page:* "Stop by our studio" → "Visits are by appointment only" (no walk-ins).
   - *Home hero:* new headline "A room of your own, and a tattoo to show for it." (from the brief).
   - *Group page:* added "Perfect for" tags and a 3-step "how group sessions work".
   - Two dead blog links (`/about`, `/post/10-best-minnesota-tattoos-for-women`) now point to live pages.
4. **Content gaps the brief flags:** more studio photos, more of Alisha, and ~200 reviews
   vs. the 3 shown.
5. Blog post "Minnesota Tattoo Laws" says no parental-consent exception under 18, while the
   FAQ allows under-18s with prior consent — worth reconciling.
