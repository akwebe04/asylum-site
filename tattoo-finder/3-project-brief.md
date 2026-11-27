# Tattoo Finder: project brief

Everything decided so far, plus what's still open. Last updated November 27, 2026.

## The goal

Replace the JotForm inquiry with a guided "Tattoo Finder" that:
- helps clients figure out and describe what they want, in about 3 minutes, on a phone
- matches them to one of The Asylum's packages and shows the price (Alisha confirms the final price when she replies)
- gives Alisha one organized email with everything she needs to reply and start drawing

## Decisions already made

| Topic | Decision |
|---|---|
| Role | The finder replaces the JotForm. Every "Inquire" button on the site will point to it. |
| Delivery | One email per inquiry to asylum@theasylumink.com, with photos as links. The site's contact form already uses Web3Forms (its key is `CONTACT_FORM_KEY` in `build.py`), and the finder would use the same service. Photos would be stored with Vercel Blob. |
| Price | Clients see their matched package and price, e.g. "This sounds like a Maxi-Tattoo, $375." |
| Color | Black and grey only. A client who picks "I was hoping for some color" sees a gentle note, can still send, and Alisha's email flags it. |
| Placements | See "Placement rules" below: some spots are blocked, some show a warning. |
| Groups | Their own path: how many people (including the person booking) and whether everyone gets the same design. |
| Inspiration | Clients heart pieces from Alisha's real portfolio and can add up to 4 of their own photos per tattoo. At least one heart or photo is required (the JotForm required a photo too). |
| Multiple tattoos | Up to 3 per inquiry. Each one gets its own idea, inspiration, spot and size. |
| Starts | The finder opens blank. The preview version has a "Load example" button for demos. |

## The client flow

1. **Who's getting tattooed?** "Just me" or "Me and my people".
   - Just me: how many tattoos this visit? One, two, three, or a sticker sleeve. For 2 or 3, a note says: "Up to 3 tattoos at about 2 inches or less, with minimal detail, can be booked together as a Bevy for $400."
   - Group: how many people (2 to 20), and is everyone getting the same design?
2. **For each tattoo:**
   - *Idea.* "Describe it in detail," with the JotForm's example (don't just write "my kids' names"; write the names, the font, the spot and the size). Theme chips: Script and names, Florals, Birth flowers, Tiny and simple, Wings and critters, Little stories, Matching, Memorial (plus Sticker sleeves on the sleeve path).
   - *Inspiration.* Portfolio gallery grouped by theme, with hearts, and the client's own photo uploads. The color question is on the first tattoo's inspiration step.
   - *Spot.* A tap-on body map with front and back views, a left/right choice, and a list option.
   - *Size and detail* (skipped for sticker sleeves). Sizes compared to everyday objects, an optional exact size in inches, and a detail level: Simple lines, Some detail, Lots of detail.
3. **Details.** First tattoo? When are you hoping to come in (As soon as I can, In the next 1 to 2 months, I have a date in mind, I'm flexible)? Anything else you want noted?
4. **Your match.** The package, the price, and a line for each tattoo. Then:
   - the bundle disclaimer, when a Bevy, Sticker Sleeve or group package is matched
   - the deposit line: "You'll book with a non-refundable deposit once Alisha replies. You can reschedule once with 72+ hours' notice."
   - links to the deposit policy and pricing pages
5. **Send.**
   - Asks for first and last name, email, phone, and how they heard about The Asylum. All are required, as on the JotForm.
   - Three required checkboxes: 18 or older; identifies as a woman; has read Before You Book and the deposit policy. On the group path, the first two say "Everyone getting tattooed…".
6. **Thank-you screen**, with the 3 next steps: Alisha replies, confirms the design and price, then the client books on Square with a deposit.

**While they answer:** on desktop, a "Your tattoo" box beside the questions fills in as they go. On phones, a bar at the bottom shows "Your match" and the price. Before a package is matched, it says "Taking shape" and "Your package appears once you pick a size."

## Packages and prices

These come from the pricing page. If prices change, update both the website and the finder.

| Package | What it is | Price |
|---|---|---|
| Midi-Tattoo | Less than 2 inches, light detailing | $250 |
| Maxi-Tattoo | Less than 4 inches, moderate detailing | $375 |
| Baby Beast | About 6 inches, significant detailing | $500 |
| Mama Beast | About 8 inches, significant detailing | $750 |
| Big Beast | About 10 inches, significant detailing | $1,000 |
| Full Day | 12+ inches, significant detailing | $1,250 |
| Bevy | Up to 3 tattoos, about 2 inches each, minimal detailing | $400 |
| Sticker Sleeve | As many as fit in 5 hours, usually 5 to 10 tattoos | $1,250 |
| Ride or Die Posse | One midi-tattoo shared by two people | $500 |
| Ride or Die Posse to the Max | One maxi-tattoo shared by two people | $750 |
| Posse Package | One midi tattoo for 3 or 4 people | $250 per person |
| Girl Gang 5+ | One midi-tattoo for 5 or more people | $250 per person |

## How the finder picks a package

**Size buckets:**

| Size | Package |
|---|---|
| Under 2 in | Midi |
| 2 to 4 in | Maxi |
| 4 to 6 in | Baby Beast |
| 6 to 8 in | Mama Beast |
| 8 to 10 in | Big Beast |
| 10 to 12 in | Big Beast |
| 12 in and up | Full Day |

**Detail adjustments:**
- "Lots of detail" on a Midi or Maxi size moves it up one package. Alisha's email flags this as "Lots of detail at a small size".
- "Simple lines" on a Beast size or bigger keeps the package, and the email flags "Big but simple: you may want to quote lower".

**Solo, 2 or 3 tattoos:** if every one is under 2 inches and none has lots of detail, the match is a Bevy ($400), and the finder shows the savings compared with booking them separately. Otherwise, each tattoo gets its own package and the prices are added up.

**Solo, sticker sleeve:** Sticker Sleeve, $1,250.

**Group, same design:**

| People | Size | Match |
|---|---|---|
| 2 | Midi size | Ride or Die ($500) |
| 2 | Maxi size | Ride or Die to the Max ($750) |
| 3 or 4 | Midi size | Posse ($250 each) |
| 5 or more | Midi size | Girl Gang ($250 each) |

Anything bigger is priced as one solo package per person and flagged "Too big for a group package". A Girl Gang design with lots of detail is flagged too.

**Group, different designs:** "from $250 each", flagged for Alisha to quote each person.

**Always:** "Alisha confirms the final price when she replies."

**Please review:** these rules are a first draft. Alisha should confirm or change them.

## Placement rules

**Blocked.** Shown hatched on the body map and can't be picked. These come from the JotForm:
- sternum
- chest
- sides of ribs
- stomach
- feet

The message reads: "The Asylum doesn't tattoo the sternum, chest, sides of ribs, stomach or feet. Forearm, upper arm, shoulder blade, spine and thigh are all lovely alternatives."

**Allowed with a "fades faster" warning.** Flagged in Alisha's email:
- hands
- fingers
- ear
- inner lip

**Allowed:**
- behind the ear
- back of neck
- collarbone
- shoulder
- inner upper arm
- back of upper arm
- inner forearm
- outer forearm
- wrist
- shoulder blade
- spine
- lower back
- hip
- front of thigh
- back of thigh
- shin
- calf
- ankle

Each allowed spot has a short friendly note, e.g. "Inner forearm: the most requested spot at The Asylum." Alisha should check that these notes sound right.

## What Alisha's email contains

**The header:**
- **Subject:** "Tattoo inquiry: [package] · [client name] · [first placement]"
- **Reply-to:** the client's email, so hitting Reply goes straight to her.

**The body:**
1. **Suggested package** and price, with a line for each tattoo.
2. **Worth knowing.** Automatic flags:
   - a warned placement
   - a color request
   - lots of detail at a small size
   - big but simple
   - too big for a group package
   - different designs in a group
   - first tattoo
   - wants the next opening
   - has a date in mind
   - no inspiration picked
3. **Client.**
   - name, email, phone
   - solo or group
   - first tattoo
   - color
   - timing
   - how they heard about The Asylum
   - notes
   - the boxes they confirmed
4. **Each tattoo.**
   - their description, word for word
   - placement, size and detail
   - themes
   - the portfolio pieces they hearted, shown as thumbnails
   - links to their own photos

## The portfolio photos in the finder

39 pieces from the website's portfolio, sorted into 8 themes. Each is listed in the code by its website image name and a short description. On the website, the photos are in `src/assets/img/sm/`.

| Theme | Pieces |
|---|---|
| Script and names | 6 |
| Florals | 8 |
| Birth flowers | 3 |
| Tiny and simple | 6 |
| Wings and critters | 4 |
| Little stories | 5 |
| Matching | 4 |
| Sticker sleeves | 3 |

To add or swap a piece, ask Claude to edit the `INSP` list in the code.

## Look and feel

The finder matches theasylumink.com:
- **Colors:** paper `#FAF7F4`, ink `#161215`, hot pink `#F2037F` (always with black text on it), and pink for text `#C4006F`.
- **Type:** Bodoni Moda for headings, set bold because the thin version was hard to read, and Nunito Sans for body text.
- **Shapes:** arched frames on the portfolio photos.

**Changes already made from feedback:**
- removed the "Fine line · Women only · Lakeville, MN" line above the title
- bolder headings
- the "Your tattoo" label
- "Up to 3" wording on the Bevy note
- the "Your package appears once you pick a size" note in the phone bar

## Still open: decisions for Alisha

1. **Where approved requests live**, so you can go back and draw from them. You had this in JotForm's back end. The options:
   - **Airtable (recommended).** Free, with a phone app. Each request becomes a card with its photos attached. Drag cards from New to Approved to Booked to Done, and use a gallery of approved designs to sketch from.
   - **Keep JotForm.** The finder submits into your existing JotForm, so requests show up in the JotForm inbox you already use. It's the least change for you. Getting photos through is harder, and your hearted portfolio picks would arrive as links.
   - **Notion.** Like Airtable. Good if you already use Notion.
   - **A private, password-protected page on your own website.** The most custom option, and the most work.
2. **Your process.** What do you do between reading a request and booking it: approve or decline, add your own notes, track deposits and dates? The answer shapes the back end.
3. **Wording.** Read every client-facing sentence and make it sound like you.
4. **Package rules.** Confirm the matching rules above, especially detail bumps and group sizes.
5. **Placement notes.** Confirm the friendly notes and the blocked and warned lists.
6. **Anything the JotForm did that the finder doesn't.** For example, automatic emails to the client or an approval step.

## Putting it on the website (later)

- **Where things live:**
  - The website code is on GitHub (repository `akwebe04/asylum-site`) and is hosted on Vercel.
  - The finder would live at theasylumink.com/tattoo-finder.
  - Every "Inquire" button points to the JotForm link in `build.py` (`INQUIRY`). Change that to `/tattoo-finder`.
- **Setup needed:**
  - Create a Vercel Blob store for client photos: in Vercel, open Storage, choose Create, then Blob, and connect it to the `asylum-site` project.
  - Connect the back end chosen in "Still open".
- **Before launch:** test a real inquiry from a phone, from start to finish.
- **Access:** Alisha (or whoever builds this) needs access to the GitHub repository and the Vercel project. Claude Code can make the website changes once that's set up.
