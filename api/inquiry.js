// Tattoo Finder → Airtable: saves each inquiry as a card in Alisha's Airtable base,
// with a Status (New, Approved, Declined, Booked, Done) she changes from her phone.
//
// Setup (once): in Vercel → asylum-site → Settings → Environment Variables, add
//   AIRTABLE_TOKEN    a personal access token with scopes data.records:write,
//                     schema.bases:read and schema.bases:write, given access to the base
//   AIRTABLE_BASE_ID  the base's id (starts with "app", it's in the base's web address)
// The "Tattoo requests" table and its fields are created automatically on the first inquiry.
// Until this is set up the function returns 503; the email to Alisha still goes out.
//
// No npm packages: plain calls to the Airtable Web API.

const TABLE = process.env.AIRTABLE_TABLE || "Tattoo requests";
const API = "https://api.airtable.com/v0";
const STATUSES = [["New", "blueLight2"], ["Approved", "greenLight2"], ["Declined", "grayLight2"], ["Booked", "purpleLight2"], ["Done", "tealLight2"]];

const FIELDS = [
  { name: "Name", type: "singleLineText" },
  { name: "Status", type: "singleSelect", options: { choices: STATUSES.map(([name, color]) => ({ name, color })) } },
  { name: "Submitted", type: "date", options: { dateFormat: { name: "us" } } },
  { name: "Package", type: "singleLineText" },
  { name: "Price", type: "currency", options: { precision: 0, symbol: "$" } },
  { name: "Idea", type: "multilineText" },
  { name: "Inspiration", type: "multipleAttachments" },
  { name: "Client photos", type: "multipleAttachments" },
  { name: "Placement", type: "singleLineText" },
  { name: "Size and detail", type: "singleLineText" },
  { name: "Worth knowing", type: "multilineText" },
  { name: "My notes", type: "multilineText" },
  { name: "Email", type: "email" },
  { name: "Phone", type: "phoneNumber" },
  { name: "Booking", type: "singleLineText" },
  { name: "First tattoo", type: "singleLineText" },
  { name: "Color", type: "singleLineText" },
  { name: "Timing", type: "singleLineText" },
  { name: "Heard about us", type: "singleLineText" },
  { name: "Client notes", type: "multilineText" },
  { name: "Full inquiry", type: "multilineText" },
];
const TEXT = FIELDS.filter((f) => /Text$|^email$|^phoneNumber$/.test(f.type)).map((f) => f.name);

const PORTFOLIO_ID = /^[0-9a-f]{6}-[0-9a-f]{10}$/;
const PHOTO_URL = /^https:\/\/[a-z0-9-]+\.public\.blob\.vercel-storage\.com\/tattoo-finder\/[\w./-]+$/i;

function airtable(token, path, init = {}) {
  return fetch(API + path, {
    ...init,
    headers: { authorization: `Bearer ${token}`, "content-type": "application/json", ...(init.headers || {}) },
  }).then(async (r) => ({ ok: r.ok, status: r.status, json: await r.json().catch(() => ({})) }));
}

async function readJson(req, limit) {
  const chunks = [];
  let size = 0;
  for await (const c of req) {
    size += c.length;
    if (size > limit) throw new Error("too large");
    chunks.push(c);
  }
  return JSON.parse(Buffer.concat(chunks).toString("utf8") || "{}");
}

module.exports = async function handler(req, res) {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return res.status(405).json({ error: "Use POST" });
  }
  const token = process.env.AIRTABLE_TOKEN;
  const base = process.env.AIRTABLE_BASE_ID;
  if (!token || !base) return res.status(503).json({ error: "Airtable isn't set up yet" });

  let d;
  try {
    d = await readJson(req, 200 * 1024);
  } catch (e) {
    return res.status(400).json({ error: "Bad request" });
  }

  // Only known fields, as short text. Attachments only from the site's portfolio or the finder's photo store.
  const fields = { Status: "New", Submitted: new Date().toISOString().slice(0, 10) };
  for (const k of TEXT) {
    if (typeof d[k] === "string" && d[k].trim()) fields[k] = d[k].trim().slice(0, 20000);
  }
  if (Number.isFinite(d.Price) && d.Price > 0 && d.Price < 100000) fields.Price = Math.round(d.Price);
  const host = process.env.SITE_HOST || req.headers["x-forwarded-host"] || req.headers.host;
  const insp = (Array.isArray(d.Inspiration) ? d.Inspiration : []).filter((id) => PORTFOLIO_ID.test(id)).slice(0, 60);
  if (insp.length) fields.Inspiration = insp.map((id) => ({ url: `https://${host}/assets/img/${id}.webp`, filename: id + ".webp" }));
  const photos = (Array.isArray(d["Client photos"]) ? d["Client photos"] : []).filter((u) => PHOTO_URL.test(u)).slice(0, 12);
  if (photos.length) fields["Client photos"] = photos.map((url) => ({ url }));
  if (!fields.Name || !fields.Email) return res.status(400).json({ error: "Missing name or email" });

  const create = () =>
    airtable(token, `/${base}/${encodeURIComponent(TABLE)}`, {
      method: "POST",
      body: JSON.stringify({ records: [{ fields }], typecast: true }),
    });

  try {
    let r = await create();
    if (!r.ok && (r.status === 404 || r.status === 403)) {
      // First inquiry: make the table if it isn't there yet, then try again.
      const meta = await airtable(token, `/meta/bases/${base}/tables`);
      const exists = meta.ok && (meta.json.tables || []).some((t) => t.name === TABLE);
      if (!exists) {
        const made = await airtable(token, `/meta/bases/${base}/tables`, {
          method: "POST",
          body: JSON.stringify({ name: TABLE, description: "Inquiries from the Tattoo Finder on theasylumink.com", fields: FIELDS }),
        });
        if (!made.ok) console.error("Airtable table create failed", made.status, made.json);
      }
      r = await create();
    }
    if (!r.ok) {
      console.error("Airtable record failed", r.status, r.json);
      return res.status(502).json({ error: "Couldn't save to Airtable" });
    }
    return res.status(200).json({ ok: true });
  } catch (e) {
    console.error("Airtable error", e);
    return res.status(502).json({ error: "Couldn't save to Airtable" });
  }
};
