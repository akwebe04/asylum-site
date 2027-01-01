"""
The Asylum — static site builder.

    python build.py            -> writes the site to ./dist

Each page body lives in src/pages/<slug>.html with a small header block:

    <!--
    title: Page title | The Asylum
    description: Meta description
    nav: services            (which top-level nav item to highlight)
    -->

Inside a page, {{ ... }} runs one of the helpers below (img, gallery, cta, icon …).
Everything else is plain HTML. Shared header/footer/lightbox are added here.
"""
import os, re, shutil, html, json, datetime, hashlib

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
DIST = os.path.join(ROOT, "dist")
SITE_URL = "https://www.theasylumink.com"



def asset_version(rel):
    """Short fingerprint of a file's contents. Added to CSS/JS URLs so browsers fetch the
    new file after every change (assets are cached for a year, see vercel.json)."""
    with open(os.path.join(SRC, "assets", rel), "rb") as fh:
        return hashlib.md5(fh.read()).hexdigest()[:10]


# Where every Inquire button goes. A page can point its header, menu and sticky buttons
# somewhere else with an "inquiry:" line at the top (Lyla's page does).
INQUIRY = "/tattoo-finder"
EMAIL = "asylum@theasylumink.com"
EMAIL_ALISHA = "alisha@theasylumink.com"
MAPS = "https://maps.app.goo.gl/6CHLncUdtVCETg2j7"
INSTAGRAM = "https://www.instagram.com/theasylumink/"
TIKTOK = "https://www.tiktok.com/@theasylumink"
FACEBOOK = "https://www.facebook.com/theasyluminkmn"
# Gift cards were sold through a Wix widget. Point this at the new checkout
# (Square gift cards, etc.) before launch.
# Contact form (Booking & Contact page) sends through Web3Forms to EMAIL.
# Paste the free access key from https://web3forms.com here. Until it's set, the form
# falls back to opening the visitor's email app. The key is safe to publish.
CONTACT_FORM_KEY = "99a60d9d-b12d-4fb4-9698-efd55ea87664"
# Apprentice Lyla's Tattoo Finder (/tattoo-finder-lyla) emails her own inbox. Web3Forms sends
# each key's messages to the address the key was made for, so this key must be made with
# Lyla's email at https://web3forms.com. The key is safe to publish.
LYLA_FORM_KEY = "e87daf12-3afa-4fd6-8062-f9c4574edb42"
GIFT_CARD_URL = "https://app.squareup.com/gift/MLNTE7CNZNKCY/order"

# ---------------------------------------------------------------- images
DIMS = {}
for line in open(os.path.join(SRC, "assets/img/dims.txt"), encoding="utf-8"):
    parts = line.split()
    if len(parts) == 3:
        name = parts[0][:-5]
        w, h = map(int, parts[1].split("x"))
        sw, sh = map(int, parts[2].split("x"))
        DIMS[name] = (w, h, sw, sh)

# id -> (alt text, tags).  tags: work | matching | studio
CATALOG = {
    "0174d0-01452c3772": ("Alisha Perkins tattooing a client in pink gloves", "studio"),
    "0174d0-02473462f3": ("Two women showing matching fine line shoulder tattoos", "matching"),
    "0174d0-02cacb073f": ("Matching small fine line tattoos on two forearms", "matching"),
    "0174d0-0a43aad8d2": ("Fine line willow branch tattoo across the shoulder", "work"),
    "0174d0-0db3a56fd3": ("Delicate script tattoo running down the spine", "work"),
    "0174d0-13c0b79434": ("Tiny matching fine line tattoos on two forearms", "matching"),
    "0174d0-18e5294bea": ("Matching handwritten script tattoos on two forearms", "matching"),
    "0174d0-1cc6f3ab51": ("Fine line florals and butterfly on the forearm", "work"),
    "0174d0-1df56a4d0d": ("Two friends in the studio after matching tattoos", "matching"),
    "0174d0-220f154cdb": ("Fine line floral tattoo on the upper arm", "work"),
    "0174d0-22cda00094": ("Single-stem fine line flower on the forearm", "work"),
    "0174d0-24e53f7d9a": ("Fine line illustrated bottle tattoo on the forearm", "work"),
    "0174d0-26ae577f12": ("Fine line mountain range tattoo on the wrist", "work"),
    "0174d0-29be7ead4f": ("Lightbulb filled with flowers, with script, on the forearm", "work"),
    "0174d0-2cb340a77e": ("Mother and daughter showing matching tattoos", "matching"),
    "0174d0-2dda52ba50": ("Three women showing matching wrist tattoos in the studio", "matching"),
    "0174d0-2e6453c314": ("Two friends showing matching forearm tattoos", "matching"),
    "0174d0-31226696e9": ("Fine line bottle of flowers with a small sun", "work"),
    "0174d0-35ea7baaa2": ("Sticker sleeve of small fine line tattoos down the arm", "work"),
    "0174d0-37bc05fb3b": ("Two forearms with tiny matching heart tattoos", "matching"),
    "0174d0-395e5182a9": ("Single flower stem fine line tattoo on the forearm", "work"),
    "0174d0-3df1421de1": ("Fine line panda and paw print tattoos on the forearm", "work"),
    "0174d0-45e5ee5ae3": ("Two friends showing matching inner-wrist tattoos", "matching"),
    "0174d0-46d0b0c3bc": ("Matching birth-month flower bouquets on two forearms", "matching"),
    "0174d0-4d52644eed": ("Birdcage and flying-birds script tattoos on two forearms", "work"),
    "0174d0-4e916babab": ("Matching circular forest tattoos on three forearms", "matching"),
    "0174d0-504d38d995": ("Apprentice Lyla Perkins in a sunlit field", ""),
    "0174d0-529b96329d": ("Fine line wildflower piece on the upper arm", "work"),
    "0174d0-57e7967aec": ("A group of ten women celebrating group tattoos at The Asylum", "matching"),
    "0174d0-5bfe45ba51": ("Four women on the studio sofa showing matching tattoos", "matching"),
    "0174d0-62a5196bcf": ("Wildflower bouquet tied with a bow on the forearm", "work"),
    "0174d0-6e9c0bcf12": ("Fine line florals on the back of the upper arm", "work"),
    "0174d0-740d628d05": ("The Asylum logo", ""),
    "0174d0-7fad389bbf": ("Fine line bee tattoo on the upper arm", "work"),
    "0174d0-7fc469613c": ("Fine line floral stem tattoo on the thigh", "work"),
    "0174d0-84c6cdf64a": ("Three women showing matching forearm tattoos", "matching"),
    "0174d0-85a80f4ad8": ("Two friends smiling in the studio after their tattoos", "matching"),
    "0174d0-85e8cfe96f": ("Two friends laughing back to back with matching tattoos", "matching"),
    "0174d0-88382c689d": ("Three women holding out matching forearm tattoos", "matching"),
    "0174d0-8cb8dd18ce": ("The Asylum logo", ""),
    "0174d0-903991abd3": ("Matching fine line rose tattoos on two inner forearms", "matching"),
    "0174d0-952a50d0db": ("Fine line floral half-sleeve on the forearm", "work"),
    "0174d0-97f12513db": ("Fine line illustration on the upper arm", "work"),
    "0174d0-a31313ff96": ("Alisha Perkins at work in the studio", "studio"),
    "0174d0-a378fcc8d0": ("Fine line poppies and wildflowers on the forearm", "work"),
    "0174d0-a5748df640": ("Fine line luna moth on the forearm", "work"),
    "0174d0-affb153d9a": ("Alisha tattooing a reclining client in the studio, gallery wall behind", "studio"),
    "0174d0-b47676dede": ("Two women showing matching shoulder tattoos", "matching"),
    "0174d0-b6993b4195": ("Fine line moth tattoo on the forearm", "work"),
    "0174d0-ba54ab1429": ("Lightbulb of wildflowers, fine line, on the forearm", "work"),
    "0174d0-bb873705fb": ("A group of eight women in the studio after group tattoos", "matching"),
    "0174d0-bfb65b09c1": ("Fine line floral sleeve along the forearm", "work"),
    "0174d0-c77b0fef0b": ("Cassette tape and flowers fine line tattoo", "work"),
    "0174d0-cdd5cadc6d": ("Fine line dragonfly on the forearm", "work"),
    "snail-forearm": ("Fine line snail on the inner forearm", "work"),
    "0174d0-ce7eb52230": ("Matching molecule tattoos on two forearms", "matching"),
    "0174d0-d915027f61": ("Lightbulb with wildflowers, fine line, on the forearm", "work"),
    "0174d0-dd3769a9b8": ("Tiny paper crane tattoo on the shoulder blade", "work"),
    "0174d0-dde57a121b": ("Small sticker-style fine line tattoos on the forearm", "work"),
    "0174d0-df787628bf": ("Circular floral fine line tattoo on the upper arm", "work"),
    "0174d0-e02d48fada": ("Black and white portrait of a woman with a small arm tattoo", ""),
    "0174d0-e1c9363f58": ("Small fine line sun on the wrist", "work"),
    "0174d0-e99fc8e409": ("Matching molecule tattoos, another angle", "matching"),
    "0174d0-eb1b94eff0": ("Fine line sleeping cat on the upper arm", "work"),
    "0174d0-f15b6409fa": ("Small fine line tattoo on the back of the ankle", "work"),
    "0174d0-f3113b6465": ("Fine line lily across the shoulder blade", "work"),
    "0174d0-f32bc5a3b3": ("Two women with matching dragonfly tattoos", "matching"),
    "0174d0-f7d232e89c": ("Fine line floral bouquet on the forearm", "work"),
    "0174d0-feb4026202": ("Birth-month flower bouquet inside a circle", "work"),
    "a67e75-04222c11e6": ("Fine line illustration on the forearm", "work"),
    "a67e75-0e1fed86c9": ("Clean, ready tattoo supplies on a gold tray", "studio"),
    "a67e75-125a69a0c6": ("Matching name tattoos in black and white", "matching"),
    "a67e75-1ab05cf7e8": ("Studio shelf with books, flowers and decor", "studio"),
    "a67e75-20ad70f28e": ("Single continuous fine line running the length of the arm", "work"),
    "a67e75-2df18b8481": ("Matching fine line mountain tattoos above floral skulls", "matching"),
    "a67e75-3323d56d88": ("A child's name tattooed in the child's own handwriting", "work"),
    "a67e75-38760e2905": ("Matching tiny bow tattoos on two arms", "matching"),
    "a67e75-3bb7ffd66e": ("A smiling client getting an ankle tattoo", "studio"),
    "a67e75-43b94d50e7": ("Matching molecule tattoos in black and white", "matching"),
    "a67e75-4560d18f72": ("Pink vase, gold accents and pampas grass in the studio", "studio"),
    "a67e75-5e136f8e2f": ("Sticker sleeve of small fine line pieces on the arm", "work"),
    "a67e75-76f3144f2a": ("The tattoo chair in front of the studio gallery wall", "studio"),
    "a67e75-7a09168865": ("Fine line peony and floral forearm piece", "work"),
    "a67e75-7dc77bc1f5": ("Script tattoo reading 'let them' on the forearm", "work"),
    "a67e75-8065a54690": ("Sticker sleeve with a spade, a door and florals", "work"),
    "a67e75-831b2f451a": ("The tattoo chair in front of the studio gallery wall", "studio"),
    "a67e75-92c9c74f2e": ("Fine line dagger wrapped in flowers on the upper arm", "work"),
    "a67e75-98662d75b9": ("Fine line poppy bouquet on the shoulder", "work"),
    "a67e75-a3d1b9de86": ("Children's names in script on the forearm", "work"),
    "a67e75-aa694ae0b1": ("Tattooing a fine line piece on a client's hand", "studio"),
    "a67e75-b1bd41db4e": ("Styled shelves in the studio lounge", "studio"),
    "a67e75-b347c9e17a": ("Two friends holding hands, showing matching tattoos", "matching"),
    "a67e75-d2bdb3664b": ("Studio window: Fine line tattoos for women only, by appointment", "studio"),
    "a67e75-d2c2a95806": ("Three women in their sixties and seventies showing new tattoos", "matching"),
    "a67e75-db57c60cdd": ("Cozy lounge chair in the studio's waiting area", "studio"),
    "a67e75-f25752f4cb": ("Matching name tattoos on mother and daughter", "matching"),
    "a67e75-fa3ed75168": ("Mirrored fine line olive branches across the collarbones", "work"),
}

# Portfolio order (curated: strongest first, groups and studio mixed in)
PORTFOLIO = [
    "0174d0-a378fcc8d0", "0174d0-62a5196bcf", "a67e75-fa3ed75168", "0174d0-57e7967aec", "0174d0-0a43aad8d2",
    "0174d0-c77b0fef0b", "0174d0-46d0b0c3bc", "0174d0-a5748df640", "a67e75-d2bdb3664b", "0174d0-952a50d0db",
    "0174d0-f3113b6465", "a67e75-d2c2a95806", "0174d0-ba54ab1429", "0174d0-0db3a56fd3", "a67e75-92c9c74f2e",
    "0174d0-4e916babab", "0174d0-cdd5cadc6d", "0174d0-bfb65b09c1", "0174d0-affb153d9a", "0174d0-24e53f7d9a",
    "0174d0-f32bc5a3b3", "a67e75-98662d75b9", "0174d0-7fad389bbf", "0174d0-df787628bf", "a67e75-8065a54690",
    "0174d0-bb873705fb", "0174d0-f7d232e89c", "0174d0-31226696e9", "0174d0-903991abd3", "0174d0-b6993b4195",
    "a67e75-7a09168865", "0174d0-529b96329d", "a67e75-831b2f451a", "0174d0-ce7eb52230", "0174d0-1cc6f3ab51",
    "0174d0-29be7ead4f", "0174d0-d915027f61", "0174d0-2dda52ba50", "a67e75-20ad70f28e", "0174d0-eb1b94eff0",
    "0174d0-220f154cdb", "a67e75-2df18b8481", "0174d0-dd3769a9b8", "0174d0-feb4026202", "0174d0-7fc469613c",
    "a67e75-db57c60cdd", "0174d0-5bfe45ba51", "0174d0-4d52644eed", "0174d0-22cda00094", "0174d0-395e5182a9",
    "a67e75-7dc77bc1f5", "0174d0-02473462f3", "0174d0-6e9c0bcf12", "0174d0-97f12513db", "a67e75-04222c11e6",
    "0174d0-3df1421de1", "0174d0-84c6cdf64a", "0174d0-26ae577f12", "0174d0-e1c9363f58", "a67e75-5e136f8e2f",
    "0174d0-dde57a121b", "0174d0-35ea7baaa2", "a67e75-4560d18f72", "0174d0-2cb340a77e", "0174d0-18e5294bea",
    "0174d0-13c0b79434", "0174d0-02cacb073f", "a67e75-38760e2905", "0174d0-f15b6409fa", "a67e75-b347c9e17a",
    "0174d0-2e6453c314", "0174d0-45e5ee5ae3", "0174d0-1df56a4d0d", "0174d0-85e8cfe96f", "0174d0-85a80f4ad8",
    "0174d0-88382c689d", "0174d0-b47676dede", "a67e75-3323d56d88", "a67e75-a3d1b9de86", "a67e75-125a69a0c6",
    "a67e75-43b94d50e7", "a67e75-aa694ae0b1", "0174d0-a31313ff96", "a67e75-b1bd41db4e", "a67e75-1ab05cf7e8",
    "a67e75-0e1fed86c9", "a67e75-3bb7ffd66e",
]

STUDIO = ["0174d0-affb153d9a", "a67e75-d2bdb3664b", "a67e75-db57c60cdd", "a67e75-831b2f451a",
          "a67e75-4560d18f72", "a67e75-b1bd41db4e", "a67e75-1ab05cf7e8", "a67e75-0e1fed86c9"]


def esc(s):
    return html.escape(s, quote=True)


def img(id, alt=None, size="sm", cls="", eager=False, sizes=None, attrs=""):
    """Responsive <img>: 720px + 1600px WebP with intrinsic size to prevent layout shift."""
    w, h, sw, sh = DIMS[id]
    if alt is None:
        alt = CATALOG.get(id, ("", ""))[0]
    if sizes is None:
        sizes = "(max-width: 860px) 100vw, 50vw" if size == "lg" else "(max-width: 600px) 50vw, 360px"
    src = f"/assets/img/{id}.webp" if size == "lg" else f"/assets/img/sm/{id}.webp"
    ww, hh = (w, h) if size == "lg" else (sw, sh)
    load = 'loading="eager" fetchpriority="high"' if eager else ('loading="eager"' if os.environ.get("EAGER") else 'loading="lazy"')
    c = f' class="{cls}"' if cls else ""
    return (f'<img src="{src}" srcset="/assets/img/sm/{id}.webp {sw}w, /assets/img/{id}.webp {w}w" '
            f'sizes="{sizes}" width="{ww}" height="{hh}" alt="{esc(alt)}" {load} decoding="async"{c} {attrs}>')


def g_item(id, tags=False, sizes=None):
    t = f' data-tags="{CATALOG[id][1]}"' if tags else ""
    return (f'<a class="g-item" href="/assets/img/{id}.webp" data-lightbox{t}>'
            f'{img(id, sizes=sizes or "(max-width: 600px) 50vw, (max-width: 1100px) 33vw, 300px")}</a>')


def gallery(ids, cls="gallery", tags=False):
    items = "".join(g_item(i, tags) for i in ids)
    return f'<div class="{cls}" data-gallery>{items}</div>'


def strip(ids):
    return gallery(ids, "gallery-strip reveal-stagger")


def mosaic(ids=None):
    ids = ids or STUDIO[:7]
    items = "".join(g_item(i, sizes="(max-width: 760px) 50vw, 600px") for i in ids)
    return f'<div class="mosaic reveal-stagger" data-gallery>{items}</div>'


def portfolio():
    counts = {k: sum(1 for i in PORTFOLIO if CATALOG[i][1] == k) for k in ("work", "matching", "studio")}
    chips = [("all", "All", len(PORTFOLIO)), ("work", "Fine line", counts["work"]),
             ("matching", "Matching &amp; groups", counts["matching"]), ("studio", "The studio", counts["studio"])]
    ch = "".join(f'<button type="button" class="chip" data-filter="{k}" aria-pressed="{str(k == "all").lower()}">{l}'
                 f'<span class="count">{n}</span></button>' for k, l, n in chips)
    return (f'<div class="filters" data-filters role="group" aria-label="Filter the portfolio">{ch}</div>'
            + gallery(PORTFOLIO, "gallery", tags=True))


def icon(name, cls=""):
    stroke = name in STROKE_ICONS
    c = "i" + (" i--stroke" if stroke else "") + (" " + cls if cls else "")
    return f'<svg class="{c}" aria-hidden="true" focusable="false"><use href="#i-{name}"/></svg>'


def stars():
    return '<div class="stars" aria-label="5 out of 5 stars">' + icon("star") * 5 + "</div>"


def cta(title="Ready for some <em>ink therapy?</em>", text="Fill out an inquiry form to get started.",
        label="Start your inquiry", href=None, eyebrow="By appointment only"):
    href = href or INQUIRY
    return f'''<section class="cta-band on-pink" aria-labelledby="cta-title">
  <svg class="spade-bg" viewBox="0 0 24 24" aria-hidden="true"><use href="#i-spade"/></svg>
  <svg class="spade-bg left" viewBox="0 0 24 24" aria-hidden="true"><use href="#i-spade"/></svg>
  <div class="wrap reveal">
    <p class="eyebrow">{icon("spade")} {eyebrow}</p>
    <h2 id="cta-title">{title}</h2>
    <p class="lede">{text}</p>
    <div class="btn-row"><a class="btn" href="{href}">{label} {icon("arrow", "i--arrow")}</a></div>
  </div>
</section>'''


HEARD_LEDE = "Early access to every pin-up event, starting in 2027. Each one gives to a Minnesota charity for women and girls."


def heard_form(p):
    """The Heard signup form + thank-you note. `p` keeps ids unique (band vs pop-up).
    Posts to /api/subscribe (adds the person to Square Customers). If Square isn't
    connected yet, site.js sends the signup to the studio inbox through Web3Forms."""
    return f'''<div class="heard__form-wrap" data-heard>
      <form class="form heard__form" data-heard-form data-endpoint="/api/subscribe" data-fallback="https://api.web3forms.com/submit" data-key="{CONTACT_FORM_KEY}" novalidate>
        <input type="checkbox" name="botcheck" class="visually-hidden" tabindex="-1" autocomplete="off" aria-hidden="true">
        <div class="row">
          <div class="field"><label for="{p}-first">First name</label><input id="{p}-first" name="first" autocomplete="given-name"></div>
          <div class="field"><label for="{p}-email">Email</label><input id="{p}-email" name="email" type="email" autocomplete="email" required></div>
        </div>
        <div><button class="btn btn--pink" type="submit">Join The Heard {icon("arrow", "i--arrow")}</button></div>
        <p class="heard__fine">No spam. Unsubscribe anytime.</p>
        <p class="form-status" role="status" aria-live="polite"></p>
      </form>
      <div class="form-success" data-heard-success hidden tabindex="-1">
        <p class="form-success__title">{icon("check")} Welcome to The Heard</p>
        <p>You're on the list. Watch your inbox for the next drop.</p>
      </div>
    </div>'''


def heard_signup():
    """The Heard band above the footer, plus the pop-up (opened by site.js after a few
    seconds, once per visitor; never again after they close it or sign up)."""
    return f'''<section class="heard section--blush" aria-labelledby="heard-title">
  <div class="wrap heard__grid">
    <div class="heard__copy">
      <p class="eyebrow">{icon("spade")} The Heard</p>
      <h2 id="heard-title">Join <em>The Asylum Heard.</em></h2>
      <p class="lede">{HEARD_LEDE}</p>
    </div>
    {heard_form("h")}
  </div>
</section>
<dialog class="heard-pop" id="heard-pop" aria-labelledby="heard-pop-title">
 <div class="heard-pop__inner">
  <button class="heard-pop__close" type="button" aria-label="Close" data-heard-close>{icon("close")}</button>
  <p class="eyebrow">{icon("spade")} The Heard</p>
  <h2 id="heard-pop-title">Join <em>The Asylum Heard.</em></h2>
  <p class="heard-pop__lede">{HEARD_LEDE}</p>
  {heard_form("hp")}
  <button class="heard-pop__later" type="button" data-heard-close>No thanks</button>
 </div>
</dialog>'''


def offer():
    """The 'We Offer' block shared by the service pages."""
    items = [
        ("Just for women", "We only tattoo those who identify as women. It's nothing against men. So many women have never felt comfortable walking into a tattoo shop, and we wanted to change that."),
        ("Your design, your way", "We draw your design before you come in. We go over it together and tweak the size and placement until you love it. Nothing touches your skin until you do."),
        ("Clean, calm and safe", "Single use needles, sterile equipment and a space we keep spotless. A calm, private room, not a busy shop."),
        ("Room for your people", "Bring your mom, your sister or your whole book club. Women travel in packs, and there's room for all of you."),
    ]
    f = "".join(f'<div class="feature"><span class="num">0{n}</span><h3>{t}</h3><p>{d}</p></div>'
                for n, (t, d) in enumerate(items, 1))
    return f'''<section class="section on-ink" aria-labelledby="offer-title">
  <div class="wrap">
    <div class="section-head reveal"><div><p class="eyebrow">{icon("spade")} Why The Asylum</p><h2 id="offer-title">Not your typical <em>tattoo shop</em></h2></div>
    <p class="lede">One artist. One client at a time. No walk-ins, ever.</p></div>
    <div class="features reveal-stagger">{f}</div>
  </div>
</section>'''


# Google reviews, copied word for word from the Google Business Profile (dashes swapped for
# commas, dates left off so nothing goes stale). Re-check the rating and count now and then.
GOOGLE_RATING = "5.0"
GOOGLE_REVIEW_COUNT = 233          # checked 2026-11-17
GOOGLE_REVIEWS_URL = "https://www.google.com/maps?cid=11633183753718156405"
GOOGLE_THEMES = ["Comfortable atmosphere", "Comfortable space", "Fine line tattoos"]
REVIEWS = [  # (name, review text)
    ("Leah Buss", "After a frightening experience at my previous studio, I was nervous going in but Alisha immediately made me feel safe, comfortable, and respected. Her women-only studio is calm, clean, and truly empowering. I love my tattoos and couldn’t recommend Alisha more. I can’t wait to schedule, again!"),
    ("Polly Wiebke", "I got my first tattoo ever here, to celebrate my sixties. The owner is super friendly and helpful. The studio is very clean, comfortable and cozy. Alisha answered my questions and made me feel at ease. I highly recommend this tattoo studio!"),
    ("Corlie Weber", "Highly, highly recommend! From start to finish, this was by far the best tattoo experience I have ever had. Alisha is incredible, her aesthetic, vision, and talent are amazing, and the studio space is comfortable, pristine, and welcoming. So happy with this decision!!"),
    ("Melissa Rousu", "Can I leave a 10 star review?? Asylum Ink is my go to shop as a female. It is an environment where I feel safe bringing my daughter, laughing, opening up, and supporting an amazing female artist! If you are looking for a shop that is vibrant, safe, supportive and inclusive. This is it!! I knew when my daughter turned 18 and was getting her first tattoo, Alisha at Asylum was the only one I would trust!"),
    ("Maria Flynn", "After a previous poor experience at a super macho tattoo shop, The Asylum was a breath of fresh air!! Alisha had designs that were exactly what I wanted and took the time to make sure everything was placed just as I wanted. Not only did it look amazing after, she sent me home with an aftercare kit that had everything I need to make sure my tattoo's healed well and looked great after. 10/10 recommend!!"),
    ("Lisa Yetzer", "My sisters and I wanted to get our first tattoo together and decided to go to Asylum since it is a women owned business. The tattoo artist, Alisha, was amazing. We weren’t sure what we wanted to do and Alisha designed something perfect. We decided to select a Y for our last maiden name that my mom had hand written with a heart that my dad drew. We love our tattoos!"),
    ("Kira Clancy", "Alisha has done 4 of my tattoos, and they are always fantastic. She's quick yet still thorough with incredible attention to detail on every piece of the tattoo, from stenciling to needling, I always leave happy. She is very personable and I will continue getting tattoos from her for many years to come!"),
    ("Dawn Burge", "My daughter and I had matching birth month flowers tattooed by Alisha. The fine line was amazing and the tattoos turned out beautifully. So many compliments about the detail!"),
    ("Abby Mandell", "Alisha made my tattoo experience exactly what I wanted: safe, calm, welcoming, and fun! Her space is beautifully curated, she made me feel super comfortable, and I am exceptionally happy with the results. It's beautifully designed, delicate, and has all the little intricacies I communicated with her prior to my appointment. I plan to go back to her for my future tattoos!"),
]


def google_badge(cls=""):
    """Small 5-star line ('5.0 from 233 Google reviews') linking to the homepage reviews."""
    return (f'<a class="g-badge {cls}" href="/#reviews">'
            f'<span class="g-badge__stars" aria-hidden="true">{icon("star") * 5}</span>'
            f'<span><strong>{GOOGLE_RATING}</strong> from {GOOGLE_REVIEW_COUNT} Google reviews</span></a>')


def quotes(limit=None):
    items = REVIEWS[:limit] if limit else REVIEWS
    cards = "".join(f'''<figure class="quote">{stars()}<blockquote><p>&ldquo;{esc(t)}&rdquo;</p></blockquote>
      <figcaption>{esc(n)}<span>Google review</span></figcaption></figure>''' for n, t in items)
    return f'<div class="quotes quotes--wall" data-reviews>{cards}</div>'


def reviews_summary():
    themes = "".join(f"<li>{t}</li>" for t in GOOGLE_THEMES)
    return f'''<div class="rating-card">
  <p class="rating-card__score">{GOOGLE_RATING}</p>
  <div class="rating-card__stars" aria-hidden="true">{icon("star") * 5}</div>
  <p class="rating-card__count">Average from <strong>{GOOGLE_REVIEW_COUNT} Google reviews</strong></p>
  <p class="rating-card__label">What clients mention most</p>
  <ul class="rating-card__themes">{themes}</ul>
  <a class="btn" href="{GOOGLE_REVIEWS_URL}" target="_blank" rel="noopener" aria-label="See all {GOOGLE_REVIEW_COUNT} reviews on Google">See all {GOOGLE_REVIEW_COUNT} reviews {icon("arrow", "i--arrow")}</a>
</div>'''


def faq(title, items, eyebrow="Questions"):
    """Q&A accordion that also becomes FAQPage structured data. items = [(question, answer_html), ...]"""
    d = "".join(f'<details{" open" if i == 0 else ""}><summary>{q}<span class="pm">{icon("plus")}</span></summary>'
                f'<div class="answer"><p>{a}</p></div></details>' for i, (q, a) in enumerate(items))
    return f'''<section class="section" aria-labelledby="faq-title">
  <div class="wrap wrap--narrow">
    <div class="reveal"><p class="eyebrow">{icon("spade")} {eyebrow}</p><h2 id="faq-title">{title}</h2></div>
    <div class="accordion reveal" data-faq>{d}</div>
  </div>
</section>'''


def link(slug):
    return "/" if slug in ("", "home") else "/" + slug


# The Heard monthly giving, shown on /the-heard. One line per month, newest last:
# ("Month Year", "Charity name", dollars donated or None if not known yet, "one line about them", "their website").
# The running total adds up every month that has an amount.
HEARD_GIVING = [
    ("January 2027", "Girls Are Powerful", None,
     "A St. Paul nonprofit dedicated to empowering girls and young women. Inspire. Empower. Lead.",
     "https://girlsarepowerful.org/"),
]


def heard_giving():
    """Monthly giving cards + running total for The Heard page (reads HEARD_GIVING)."""
    cards = []
    for month, charity, amount, about, url in reversed(HEARD_GIVING):
        shown = f'<span class="card__price">${amount:,.0f}</span> donated' if amount is not None else "Amount coming soon"
        name = f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(charity)}</a>' if url else esc(charity)
        cards.append(f'<div class="card"><div class="card__body"><p class="eyebrow">{esc(month)}</p>'
                     f'<h3>{name}</h3>{f"<p>{esc(about)}</p>" if about else ""}'
                     f'<div class="card__meta"><span>{shown}</span></div></div></div>')
    total = sum(e[2] for e in HEARD_GIVING if e[2] is not None)
    total_html = (f'<p class="heard-total reveal">Given together so far: <strong>${total:,.0f}</strong></p>'
                  if total else "")
    return total_html + '<div class="cards reveal-stagger">' + "".join(cards) + "</div>"


HELPERS = dict(img=img, gallery=gallery, strip=strip, mosaic=mosaic, portfolio=portfolio, icon=icon,
               cta=cta, faq=faq, google_badge=google_badge, reviews_summary=reviews_summary, offer=offer, quotes=quotes, stars=stars, link=link, INQUIRY=INQUIRY, EMAIL=EMAIL,
               EMAIL_ALISHA=EMAIL_ALISHA, MAPS=MAPS, GIFT_CARD_URL=GIFT_CARD_URL, CONTACT_FORM_KEY=CONTACT_FORM_KEY, STUDIO=STUDIO,
               INSTAGRAM=INSTAGRAM, TIKTOK=TIKTOK, FACEBOOK=FACEBOOK, heard_form=heard_form, heard_giving=heard_giving)

# ---------------------------------------------------------------- icons
STROKE_ICONS = {"arrow", "check", "x", "plus", "chev-down", "chev-left", "chev-right", "mail", "pin",
                "info", "calendar", "clock", "gift", "users", "alert", "instagram", "close", "heart", "sparkle"}
SPRITE = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true">
<symbol id="i-spade" viewBox="0 0 24 24"><path d="M12 2C9 6 3 9.5 3 14a4.5 4.5 0 0 0 7.6 3.3c-.3 1.9-1.1 3.4-2.6 4.7h8c-1.5-1.3-2.3-2.8-2.6-4.7A4.5 4.5 0 0 0 21 14c0-4.5-6-8-9-12z"/></symbol>
<symbol id="i-star" viewBox="0 0 24 24"><path d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3l-5.9 3.3 1.3-6.6L2.5 9.4l6.6-.8z"/></symbol>
<symbol id="i-arrow" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></symbol>
<symbol id="i-check" viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></symbol>
<symbol id="i-x" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></symbol>
<symbol id="i-close" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></symbol>
<symbol id="i-plus" viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></symbol>
<symbol id="i-chev-down" viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></symbol>
<symbol id="i-chev-left" viewBox="0 0 24 24"><path d="M15 6l-6 6 6 6"/></symbol>
<symbol id="i-chev-right" viewBox="0 0 24 24"><path d="M9 6l6 6-6 6"/></symbol>
<symbol id="i-mail" viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></symbol>
<symbol id="i-pin" viewBox="0 0 24 24"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></symbol>
<symbol id="i-info" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 7.5v.5"/></symbol>
<symbol id="i-calendar" viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 9h18M8 3v4M16 3v4"/></symbol>
<symbol id="i-clock" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></symbol>
<symbol id="i-gift" viewBox="0 0 24 24"><rect x="3" y="8" width="18" height="4" rx="1"/><path d="M5 12v8a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-8M12 8v13M12 8C10 4 6 4 6 6.5S10 8 12 8zm0 0c2-4 6-4 6-1.5S14 8 12 8z"/></symbol>
<symbol id="i-users" viewBox="0 0 24 24"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.5-3.5 3.2-5.5 6.5-5.5s6 2 6.5 5.5"/><circle cx="17" cy="9" r="2.5"/><path d="M16 14.5c2.8 0 4.8 1.6 5.5 4.5"/></symbol>
<symbol id="i-alert" viewBox="0 0 24 24"><path d="M12 3.5l9.5 16.5h-19z"/><path d="M12 10v4M12 17v.5"/></symbol>
<symbol id="i-heart" viewBox="0 0 24 24"><path d="M12 20s-7.5-4.6-9.2-9.3C1.6 7.4 3.8 4.5 7 4.5c2 0 3.7 1.1 5 3 1.3-1.9 3-3 5-3 3.2 0 5.4 2.9 4.2 6.2C19.5 15.4 12 20 12 20z"/></symbol>
<symbol id="i-pause" viewBox="0 0 24 24"><rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/></symbol>
<symbol id="i-play" viewBox="0 0 24 24"><path d="M8 5.5v13a1 1 0 0 0 1.5.86l10.5-6.5a1 1 0 0 0 0-1.72L9.5 4.64A1 1 0 0 0 8 5.5z"/></symbol>
<symbol id="i-sparkle" viewBox="0 0 24 24"><path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5L18 18M6 18l2.5-2.5M15.5 8.5L18 6"/></symbol>
<symbol id="i-instagram" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5v.01"/></symbol>
<symbol id="i-facebook" viewBox="0 0 24 24"><path d="M14 8h3V4h-3c-2.8 0-5 2.2-5 5v2H7v4h2v7h4v-7h3l1-4h-4V9c0-.6.4-1 1-1z"/></symbol>
<symbol id="i-tiktok" viewBox="0 0 24 24"><path d="M16.5 3c.4 2.3 1.8 3.8 4 4v3.2c-1.5 0-2.9-.4-4-1.1v6.4A5.5 5.5 0 1 1 11 10v3.3a2.3 2.3 0 1 0 2.3 2.2V3h3.2z"/></symbol>
</svg>'''

# ---------------------------------------------------------------- navigation
NAV = [
    ("services", "Tattoos", [
        ("fine-line-tattoos-mn", "Fine Line Tattoos"),
        ("group-tattoos-mn", "Group &amp; Matching"),
        ("sticker-sleeve-tattoos-mn", "Sticker Sleeves"),
        ("servicesandpricing", "Pricing"),
    ]),
    ("portfolio", "Portfolio", "portfolio"),
    ("the-heard", "The Heard", "the-heard"),
    ("about", "About", [
        ("artist-alisha-perkins", "Artist Alisha Perkins"),
        ("apprentice-lyla-perkins", "Apprentice Lyla Perkins"),
        ("the-asylum-tattoo-studio-lakeville-mn", "The Studio"),
    ]),
    ("booking", "Booking", [
        ("faqs", "Before You Book"),
        ("booking-contact", "How to Book &amp; Contact"),
        ("pre-post-care", "Aftercare"),
    ]),
    ("gift-cards", "Gift Cards", "gift-cards"),
]

def nav_html(active, slug):
    out = []
    for key, label, target in NAV:
        cur = ' aria-current="page"' if key == active else ""
        if isinstance(target, str):
            out.append(f'<li><a href="{link(target)}"{cur}>{label}</a></li>')
        else:
            subs = "".join(f'<li><a href="{link(s)}"{" aria-current=\"page\"" if s == slug else ""}>{l}</a></li>' for s, l in target)
            out.append(f'''<li class="has-sub"><button class="nav-toggle" type="button" aria-expanded="false" aria-controls="sub-{key}"{' aria-current="page"' if key == active else ''}>{label} {icon("chev-down", "chev")}</button>
<ul class="sub" id="sub-{key}">{subs}</ul></li>''')
    return "".join(out)


def mobile_nav_html(slug):
    groups = [("Explore", [("", "Home"), ("portfolio", "Portfolio"), ("the-heard", "The Heard"), ("blog", "Blog"), ("gift-cards", "Gift Cards")])]
    groups += [(label, target) for key, label, target in NAV if not isinstance(target, str)]
    out = []
    for title, links in groups:
        lis = "".join(f'<li><a href="{link(s)}"{" aria-current=\"page\"" if s == slug else ""}>{l}</a></li>' for s, l in links)
        out.append(f"<h2>{title}</h2><ul>{lis}</ul>")
    return "".join(out)


# ---------------------------------------------------------------- structured data (SEO / AEO)
BIZ_ID = SITE_URL + "/#business"
ALISHA_ID = SITE_URL + "/artist-alisha-perkins#alisha"
ADDRESS = {"@type": "PostalAddress", "streetAddress": "20779 Holyoke Ave, Suite 100",
           "addressLocality": "Lakeville", "addressRegion": "MN", "postalCode": "55044", "addressCountry": "US"}
AREA_SERVED = ["Lakeville", "Apple Valley", "Burnsville", "Farmington", "Prior Lake", "Eagan",
               "Rosemount", "Savage", "Minneapolis", "Saint Paul"]
PACKAGES = [  # name, description, price (USD), unit
    ("Midi-Tattoo", "Less than 2 inches with light detailing", 250, None),
    ("Maxi-Tattoo", "Less than 4 inches with moderate detailing", 375, None),
    ("Bevy", "Up to 3 medium tattoos, roughly 2 inches each, minimal detailing", 400, None),
    ("Sticker Sleeve", "As many sleeve tattoos as fit in 5 hours, usually 5 to 10 medium tattoos", 1250, None),
    ("Baby Beast Tattoo", "Large piece, 6 inches with significant detailing", 500, None),
    ("Mama Beast Tattoo", "Large piece, 8 inches with significant detailing", 750, None),
    ("Big Beast Tattoo", "Large piece, 10 inches with significant detailing", 1000, None),
    ("Full Day Tattoo", "Large piece, 12+ inches with significant detailing", 1250, None),
    ("Ride or Die Posse", "One midi-tattoo shared by two people", 500, None),
    ("Ride or Die Posse to the Max", "One maxi-tattoo shared by two people", 750, None),
    ("Posse Package", "One midi tattoo for 3 or 4 people", 250, "per person"),
    ("Girl Gang 5+", "One midi-tattoo for 5 or more people", 250, "per person"),
]


def business():
    return {
        "@type": ["TattooParlor", "LocalBusiness"], "@id": BIZ_ID,
        "name": "The Asylum", "alternateName": "The Asylum Ink",
        "description": "Women only, appointment only fine line tattoo studio in downtown Lakeville, Minnesota, "
                       "about 20 miles south of Minneapolis and Saint Paul. Black and grey fine line tattoos, "
                       "group and matching tattoos, and sticker sleeves by artist Alisha Perkins.",
        "slogan": "Fine Line Tattoos. Women Only. Safe Space. Elevated experience.",
        "url": SITE_URL + "/", "email": EMAIL,
        "logo": SITE_URL + "/assets/logo-black.png",
        "image": [SITE_URL + "/assets/img/" + i + ".webp" for i in
                  ("0174d0-affb153d9a", "a67e75-d2bdb3664b", "a67e75-831b2f451a", "0174d0-a378fcc8d0")],
        "address": ADDRESS,
        "geo": {"@type": "GeoCoordinates", "latitude": 44.648612, "longitude": -93.2431505},
        "hasMap": MAPS,
        "areaServed": [{"@type": "City", "name": c + ", MN"} for c in AREA_SERVED],
        "priceRange": "$250 to $1,250", "currenciesAccepted": "USD",
        "founder": {"@id": ALISHA_ID}, "employee": {"@id": ALISHA_ID},
        "knowsAbout": ["Fine line tattoos", "Black and grey tattoos", "Group tattoos", "Matching tattoos",
                       "Sticker sleeve tattoos", "Birth flower tattoos", "Script tattoos"],
        "audience": {"@type": "PeopleAudience", "suggestedGender": "female", "suggestedMinAge": 18},
        "publicAccess": False,
        "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": n, "value": True}
                           for n in ("Appointment only", "Women only studio", "Room for groups and a support person")],
        "potentialAction": {"@type": "ReserveAction", "name": "Tattoo inquiry",
                            "target": {"@type": "EntryPoint", "urlTemplate": SITE_URL + INQUIRY}},
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Tattoo packages", "itemListElement": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": n, "description": d},
             "priceSpecification": {"@type": "PriceSpecification", "price": p, "priceCurrency": "USD",
                                    **({"unitText": u} if u else {})}} for n, d, p, u in PACKAGES]},
        "sameAs": [INSTAGRAM, TIKTOK, FACEBOOK],
    }


def alisha():
    return {"@type": "Person", "@id": ALISHA_ID, "name": "Alisha Perkins", "jobTitle": "Tattoo Artist and Owner",
            "url": SITE_URL + "/artist-alisha-perkins", "image": SITE_URL + "/assets/img/0174d0-01452c3772.webp",
            "worksFor": {"@id": BIZ_ID},
            "knowsAbout": ["Fine line tattoos", "Mental health advocacy"],
            "homeLocation": {"@type": "Place", "name": "Lakeville, Minnesota"}}


def strip_tags(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def faq_schema(body):
    """Any `.accordion[data-faq]` on the page becomes FAQPage markup."""
    qa = []
    for m in re.finditer(r"<div class=\"accordion[^\"]*\" data-faq>", body):
        end = body.find("</section>", m.end())
        block = body[m.end(): end if end != -1 else len(body)]
        for d in re.findall(r"<details[^>]*>(.*?)</details>", block, re.S):
            q = re.search(r"<summary>(.*?)<span class=\"pm\">", d, re.S)
            a = re.search(r"<div class=\"answer\">(.*)</div>", d, re.S)
            if q and a:
                ans = re.sub(r'<p><a class="link-arrow".*?</p>', "", a.group(1), flags=re.S)
                qa.append((strip_tags(q.group(1)), strip_tags(ans)))
    return qa


def breadcrumb_schema(body, canonical):
    m = re.search(r'<nav class="breadcrumb"[^>]*>(.*?)</nav>', body, re.S)
    if not m:
        return None
    parts = re.split(r'<span aria-hidden="true">.*?</span>', m.group(1))
    items = []
    for i, part in enumerate(parts, 1):
        a = re.search(r'href="([^"]+)"[^>]*>(.*?)</a>', part)
        name = strip_tags(a.group(2) if a else part)
        url = (SITE_URL + (a.group(1) if a.group(1) != "/" else "/")) if a else (canonical if i == len(parts) else None)
        if url:  # Google requires a URL on every crumb; skip label-only groupings like "Services"
            items.append({"@type": "ListItem", "position": len(items) + 1, "name": name, "item": url})
    return {"@type": "BreadcrumbList", "itemListElement": items}


def structured_data(page, body, canonical, og_img):
    slug = page["slug"]
    graph = [business(), alisha(),
             {"@type": "WebSite", "@id": SITE_URL + "/#website", "url": SITE_URL + "/", "name": "The Asylum",
              "publisher": {"@id": BIZ_ID}, "inLanguage": "en-US"}]
    webpage = {"@type": "AboutPage" if slug in ("artist-alisha-perkins", "the-asylum-tattoo-studio-lakeville-mn")
               else "ContactPage" if slug == "booking-contact" else "WebPage",
               "@id": canonical + "#webpage", "url": canonical, "name": page["title"], "description": page["description"],
               "isPartOf": {"@id": SITE_URL + "/#website"}, "about": {"@id": BIZ_ID},
               "primaryImageOfPage": og_img, "inLanguage": "en-US"}
    bc = breadcrumb_schema(body, canonical)
    if bc:
        webpage["breadcrumb"] = bc
    graph.append(webpage)
    qa = faq_schema(body)
    if qa:
        graph.append({"@type": "FAQPage", "@id": canonical + "#faq", "isPartOf": {"@id": canonical + "#webpage"},
                      "mainEntity": [{"@type": "Question", "name": q,
                                      "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]})
    if page.get("service"):
        name, low, high = (page["service"].split("|") + ["", ""])[:3]
        graph.append({"@type": "Service", "@id": canonical + "#service", "name": name, "serviceType": "Tattooing",
                      "description": page["description"], "provider": {"@id": BIZ_ID},
                      "areaServed": [{"@type": "City", "name": c + ", MN"} for c in AREA_SERVED],
                      "url": canonical, "image": og_img,
                      "offers": {"@type": "AggregateOffer", "priceCurrency": "USD", "lowPrice": low, "highPrice": high or low,
                                 "url": SITE_URL + "/servicesandpricing"}})
    if slug.startswith("post/"):
        graph.append({"@type": "BlogPosting", "@id": canonical + "#article", "headline": page["title"],
                      "description": page["description"], "image": og_img, "datePublished": page.get("date"),
                      "dateModified": page.get("date"), "author": {"@id": ALISHA_ID}, "publisher": {"@id": BIZ_ID},
                      "mainEntityOfPage": {"@id": canonical + "#webpage"}, "inLanguage": "en-US",
                      "articleSection": page.get("section", "Tattoos")})
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph},
                                                                ensure_ascii=False) + "</script>"


def layout(page, body):
    slug, title, desc, active = page["slug"], page["title"], page["description"], page.get("nav", "")
    canonical = SITE_URL + ("/" if slug == "" else "/" + slug)
    og_img = SITE_URL + "/assets/img/" + page.get("image", "0174d0-affb153d9a") + ".webp"
    ld = structured_data(page, body, canonical, og_img)
    year = datetime.date.today().year
    hidden = page.get("hidden") == "yes"  # unlisted page: noindex, no sitemap, no Heard band/pop-up
    inquiry = page.get("inquiry") or INQUIRY
    new_tab = ' target="_blank" rel="noopener"' if inquiry.startswith("http") else ""
    return f'''<!doctype html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{'<meta name="robots" content="noindex, nofollow">' if hidden else ""}
<link rel="canonical" href="{canonical}">
<link rel="alternate" type="application/rss+xml" title="The Asylum blog" href="/blog-feed.xml">
<meta name="geo.region" content="US-MN">
<meta name="geo.placename" content="Lakeville, Minnesota">
<meta name="geo.position" content="44.648612;-93.2431505">
<meta name="ICBM" content="44.648612, -93.2431505">
<meta property="og:locale" content="en_US">
<meta property="og:type" content="{"article" if slug.startswith("post/") else "website"}">
<meta property="og:site_name" content="The Asylum">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#faf7f4">
<link rel="icon" href="/assets/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400..700;1,6..96,400..700&family=Nunito+Sans:ital,opsz,wght@0,6..12,400..800;1,6..12,400&display=swap">
<link rel="stylesheet" href="/assets/css/site.css?v={asset_version("css/site.css")}">
{'<link rel="preload" as="image" href="/assets/video/hero-poster.webp" media="(min-width: 861px)" fetchpriority="high">' if slug == "" else ""}
<script>document.documentElement.classList.add("js")</script>
{ld}
</head>
<body>
{SPRITE}
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="/" aria-label="The Asylum home page"><img src="/assets/logo-black.png" alt="The Asylum" width="800" height="663"></a>
    <nav class="nav" aria-label="Main"><ul>{nav_html(active, slug)}</ul></nav>
    <div class="header-cta"><a class="btn btn--pink" href="{inquiry}"{new_tab}>Inquire {icon("arrow", "i--arrow")}</a></div>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="mobile-menu"><span class="label">Menu</span><span class="bars" aria-hidden="true"></span></button>
  </div>
</header>
<nav class="mobile-menu" id="mobile-menu" aria-label="Mobile">
  {mobile_nav_html(slug)}
  <a class="btn btn--pink" href="{inquiry}"{new_tab}>Start your inquiry {icon("arrow", "i--arrow")}</a>
</nav>
<main id="main">
{body}
</main>
{"" if hidden or slug in ("the-heard", "apprentice-lyla-perkins") else heard_signup()}
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <img src="/assets/logo-light.png" alt="The Asylum" width="800" height="663" loading="lazy">
        <p>Fine line tattoos for women. A safe space and an elevated experience, by appointment only.</p>
        {google_badge("g-badge--footer")}
      </div>
      <div>
        <h2>Location</h2>
        <address><a href="{MAPS}" target="_blank" rel="noopener">20779 Holyoke Ave, Suite 100<br>Lakeville, MN 55044</a><br><small>Back side of the building, off Howland Ave</small><br><br>
        <a href="mailto:{EMAIL}">{EMAIL}</a></address>
      </div>
      <div>
        <h2>Tattoos</h2>
        <ul>
          <li><a href="/fine-line-tattoos-mn">Fine Line Tattoos</a></li>
          <li><a href="/group-tattoos-mn">Group &amp; Matching</a></li>
          <li><a href="/sticker-sleeve-tattoos-mn">Sticker Sleeves</a></li>
          <li><a href="/servicesandpricing">Pricing</a></li>
          <li><a href="/portfolio">Portfolio</a></li>
          <li><a href="/gift-cards">Gift Cards</a></li>
        </ul>
      </div>
      <div>
        <h2>The Asylum</h2>
        <ul>
          <li><a href="/artist-alisha-perkins">Artist Alisha Perkins</a></li>
          <li><a href="/apprentice-lyla-perkins">Apprentice Lyla Perkins</a></li>
          <li><a href="/the-asylum-tattoo-studio-lakeville-mn">The Studio</a></li>
          <li><a href="/faqs">Before You Book</a></li>
          <li><a href="/booking-contact">How to Book &amp; Contact</a></li>
          <li><a href="/pre-post-care">Aftercare</a></li>
          <li><a href="/the-heard">The Heard</a></li>
          <li><a href="/blog">Blog</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <span>&copy; {year} The Asylum &middot; Lakeville, Minnesota</span>
      <ul class="socials">
        <li><a href="{INSTAGRAM}" target="_blank" rel="noopener" aria-label="Instagram">{icon("instagram")}</a></li>
        <li><a href="{TIKTOK}" target="_blank" rel="noopener" aria-label="TikTok">{icon("tiktok")}</a></li>
        <li><a href="{FACEBOOK}" target="_blank" rel="noopener" aria-label="Facebook">{icon("facebook")}</a></li>
      </ul>
    </div>
  </div>
</footer>
<div class="sticky-cta"><a class="btn btn--pink" href="{inquiry}"{new_tab}>Start your inquiry {icon("arrow", "i--arrow")}</a></div>
<dialog class="lightbox" id="lightbox" aria-label="Image viewer">
  <span class="lb-count"></span>
  <figure><img alt=""><figcaption></figcaption></figure>
  <button class="lb-btn lb-close" type="button" aria-label="Close">{icon("close")}</button>
  <button class="lb-btn lb-prev" type="button" aria-label="Previous image">{icon("chev-left")}</button>
  <button class="lb-btn lb-next" type="button" aria-label="Next image">{icon("chev-right")}</button>
</dialog>
<script src="/assets/js/site.js?v={asset_version("js/site.js")}" defer></script>
</body>
</html>
'''


# ---------------------------------------------------------------- build
META_RE = re.compile(r"^\s*<!--(.*?)-->", re.S)
EXPR_RE = re.compile(r"\{\{(.+?)\}\}", re.S)


def render(text):
    return EXPR_RE.sub(lambda m: str(eval(m.group(1).strip(), {"__builtins__": {}}, HELPERS)), text)


def main():
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    shutil.copytree(os.path.join(SRC, "assets"), os.path.join(DIST, "assets"),
                    ignore=shutil.ignore_patterns("dims.txt"))
    pages_dir = os.path.join(SRC, "pages")
    urls, built = [], []
    for dirpath, _, files in os.walk(pages_dir):
        for fn in sorted(files):
            if not fn.endswith(".html"):
                continue
            path = os.path.join(dirpath, fn)
            rel = os.path.relpath(path, pages_dir).replace("\\", "/")[:-5]
            slug = "" if rel == "index" else rel
            raw = open(path, encoding="utf-8").read()
            meta = {}
            m = META_RE.match(raw)
            if m:
                for line in m.group(1).strip().splitlines():
                    k, _, v = line.partition(":")
                    meta[k.strip()] = v.strip()
                raw = raw[m.end():]
            page = {"slug": slug, **meta}
            body = render(raw)
            out_html = layout(page, body)
            out_dir = os.path.join(DIST, slug) if slug else DIST
            os.makedirs(out_dir, exist_ok=True)
            open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8").write(out_html)
            urls.append(SITE_URL + ("/" + slug if slug else "/"))
            built.append((page, body))
    build_finder()
    write_extras(built)
    print(f"Built {len(urls)} pages -> {DIST}")


def build_finder():
    """The Tattoo Finder (/tattoo-finder) is one self-contained page with its own styles,
    so it skips the site layout. It emails through the same Web3Forms key as the contact form."""
    raw = open(os.path.join(SRC, "finder", "tattoo-finder.html"), encoding="utf-8").read()
    # Same page twice: Alisha's (/tattoo-finder) and apprentice Lyla's (/tattoo-finder-lyla),
    # which shows Lyla's prices and emails her inbox through her own Web3Forms key.
    for folder, artist, key in (("tattoo-finder", "alisha", CONTACT_FORM_KEY),
                                ("tattoo-finder-lyla", "lyla", LYLA_FORM_KEY)):
        out_dir = os.path.join(DIST, folder)
        os.makedirs(out_dir, exist_ok=True)
        open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8").write(
            raw.replace("__FORM_KEY__", key).replace("__ARTIST__", artist))


def write_extras(built):
    today = datetime.date.today().isoformat()
    # sitemap with images (helps Google Images + local pack photos)
    rows = []
    for page, body in sorted(built, key=lambda pb: pb[0]["slug"]):
        if page.get("hidden") == "yes":
            continue  # unlisted pages stay out of the sitemap
        loc = SITE_URL + ("/" + page["slug"] if page["slug"] else "/")
        imgs = list(dict.fromkeys(re.findall(r'src="/assets/img/(?:sm/)?([^"]+?)\.webp"', body)))[:30]
        im = "".join(f"<image:image><image:loc>{SITE_URL}/assets/img/{i}.webp</image:loc></image:image>" for i in imgs)
        rows.append(f"<url><loc>{loc}</loc><lastmod>{page.get('date', today)}</lastmod>{im}</url>")
    open(os.path.join(DIST, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">' + "".join(rows) + "</urlset>")

    # robots: everyone welcome, AI answer engines named explicitly
    bots = ["Googlebot", "Bingbot", "OAI-SearchBot", "ChatGPT-User", "GPTBot", "ClaudeBot", "Claude-SearchBot",
            "PerplexityBot", "Google-Extended", "Applebot-Extended"]
    open(os.path.join(DIST, "robots.txt"), "w").write(
        "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")

    # RSS at the same URL the Wix blog used
    posts = sorted([p for p, _ in built if p["slug"].startswith("post/")], key=lambda p: p.get("date", ""), reverse=True)
    items = "".join(
        f"<item><title>{esc(p['title'])}</title><link>{SITE_URL}/{p['slug']}</link><guid>{SITE_URL}/{p['slug']}</guid>"
        f"<pubDate>{datetime.datetime.strptime(p['date'], '%Y-%m-%d').strftime('%a, %d %b %Y 12:00:00 +0000')}</pubDate>"
        f"<description>{esc(p['description'])}</description></item>" for p in posts)
    open(os.path.join(DIST, "blog-feed.xml"), "w", encoding="utf-8").write(
        f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>The Asylum blog</title>'
        f"<link>{SITE_URL}/blog</link><description>Tips, tricks and inspiration for your next tattoo.</description>"
        f"<language>en-us</language>{items}</channel></rss>")

    # llms.txt — a plain-language summary for AI assistants
    pages = {p["slug"]: p for p, _ in built}
    def ln(slug, label=None):
        p = pages[slug]
        return f"- [{label or p['title']}]({SITE_URL}/{slug}): {p['description']}"
    pk = "\n".join(f"- {n}: {d}: ${p:,}{' ' + u if u else ''}" for n, d, p, u in PACKAGES)
    open(os.path.join(DIST, "llms.txt"), "w", encoding="utf-8").write(f"""# The Asylum

> A women only, appointment only fine line tattoo studio in downtown Lakeville, Minnesota (Twin Cities south metro, about 20 miles south of Minneapolis and Saint Paul). Owner and artist: Alisha Perkins.

## Key facts
- Address: 20779 Holyoke Ave, Suite 100, Lakeville, MN 55044. Entrance at the back of the building, off Howland Ave.
- Email: {EMAIL}. No public phone number.
- Hours: by appointment only. No walk-ins.
- Who: tattoos only those who identify as women. 18 or older only (Minnesota law). Children are not allowed in the studio unless okayed by The Asylum ahead of time.
- Style: fine line, black and greyscale; very small amounts of color.
- Placements not offered: ribs, feet, stomach, sternum, neck, fingers (hands are fine).
- How to book: submit the tattoo inquiry form ({SITE_URL}{INQUIRY}), wait for a reply, then book and pay a non-refundable deposit. One reschedule allowed with 72+ hours' notice; under 24 hours is charged 50%; no-shows 100%.
- Design: Alisha creates the design before the appointment and reviews it with the client before starting.
- Groups: matching tattoos for pairs and groups of 5+; the studio has room for groups and a support person.
- Gift cards available online: https://app.squareup.com/gift/MLNTE7CNZNKCY/order

## Prices (USD)
{pk}

## Pages
{ln("servicesandpricing")}
{ln("fine-line-tattoos-mn")}
{ln("group-tattoos-mn")}
{ln("sticker-sleeve-tattoos-mn")}
{ln("faqs")}
{ln("booking-contact")}
{ln("pre-post-care")}
- Deposits & cancellation policy: {SITE_URL}/faqs#deposits
{ln("artist-alisha-perkins")}
{ln("apprentice-lyla-perkins")}
{ln("the-asylum-tattoo-studio-lakeville-mn")}
{ln("portfolio")}
{ln("gift-cards")}
{ln("the-heard")}

## Articles
""" + "\n".join(ln(p["slug"]) for p in posts) + "\n")


if __name__ == "__main__":
    main()
