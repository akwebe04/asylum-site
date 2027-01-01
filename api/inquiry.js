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
  { name: "Artist", type: "singleSelect", options: { choices: [{ name: "Alisha", color: "pinkLight2" }, { name: "Lyla", color: "yellowLight2" }] } },
  { name: "Status", type: "singleSelect", options: { choices: STATUSES.map(([name, color]) => ({ name, color })) } },
  { name: "Submitted", type: "date", options: { dateFormat: { name: "us" } } },
  { name: "Package", type: "singleLineText" },
  { name: "Price", type: "currency", options: { precision: 0, symbol: "$" } },
  { name: "Idea", type: "multilineText" },
  { name: "Inspiration", type: "multipleAttachments", options: { isReversed: false } },
  { name: "Client photos", type: "multipleAttachments", options: { isReversed: false } },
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
  { name: "Open request", type: "url" },
  { name: "OK to pass to Lyla", type: "checkbox", options: { icon: "check", color: "pinkBright" } },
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

const short = (j) => (j && j.error ? (typeof j.error === "string" ? j.error : [j.error.type, j.error.message].filter(Boolean).join(": ")) : "");

// Airtable treats "OK to pass to Lyla" and "ok to pass to lyla " as the same column name, so match that way.
const norm = (name) => String(name).normalize("NFKC").replace(/\s+/g, " ").trim().toLowerCase();

// Look up the table and work out what each of our fields is really called there, creating the
// table or any missing field. A field that can't be added is left out instead of blocking the inquiry.
// Returns names: { our name: the column's actual name }.
let tableIdCache = "";
let namesCache = null;
async function ensureSchema(token, base) {
  const meta = await airtable(token, `/meta/bases/${base}/tables`);
  if (!meta.ok) return { ok: false, step: "read base", status: meta.status, why: short(meta.json) };
  const table = (meta.json.tables || []).find((t) => t.name === TABLE);
  const names = {};
  const skipped = [];
  if (!table) {
    const made = await airtable(token, `/meta/bases/${base}/tables`, {
      method: "POST",
      body: JSON.stringify({ name: TABLE, description: "Inquiries from the Tattoo Finder on theasylumink.com", fields: FIELDS }),
    });
    if (!made.ok) return { ok: false, step: "create table", status: made.status, why: short(made.json) };
    for (const f of FIELDS) names[f.name] = f.name;
    tableIdCache = made.json.id || "";
  } else {
    tableIdCache = table.id;
    const have = new Map((table.fields || []).map((f) => [norm(f.name), f.name]));
    for (const f of FIELDS) {
      if (have.has(norm(f.name))) {
        names[f.name] = have.get(norm(f.name));
        continue;
      }
      const add = await airtable(token, `/meta/bases/${base}/tables/${table.id}/fields`, { method: "POST", body: JSON.stringify(f) });
      if (add.ok) names[f.name] = f.name;
      else {
        console.error("Airtable field skipped", f.name, add.status, add.json);
        skipped.push({ field: f.name, status: add.status, why: short(add.json) });
      }
    }
  }
  namesCache = names;
  return { ok: true, names, skipped };
}

// Which of our fields an Airtable error is about. Airtable quotes either the column's name or the value it refused.
function blamedField(fields, why) {
  const quoted = (why.match(/"+([^"]+)"+/g) || []).map((q) => q.replace(/"/g, ""));
  return Object.keys(fields).find((k) => {
    const column = (namesCache && namesCache[k]) || k;
    return quoted.some((q) => norm(q) === norm(column) || q === fields[k]);
  });
}

// Our field names -> the table's own. Before the table has been looked up, use ours as they are.
function toColumns(fields) {
  if (!namesCache) return fields;
  const out = {};
  for (const [k, v] of Object.entries(fields)) if (namesCache[k]) out[namesCache[k]] = v;
  return out;
}

module.exports = async function handler(req, res) {
  const token = (process.env.AIRTABLE_TOKEN || "").trim();
  const base = process.env.AIRTABLE_BASE_ID;

  // GET = a health check that writes no records: open /api/inquiry in a browser to see what's wrong.
  if (req.method === "GET") {
    const out = { tokenSet: !!token, baseIdSet: !!base, baseIdLooksRight: !!base && /^app[A-Za-z0-9]{14}$/.test(base.trim()) };
    if (token && base && /[?&]setup=1/.test(req.url || "")) {
      // ?setup=1 also creates the table and any missing fields (no records).
      out.setup = await ensureSchema(token, base.trim());
    }
    if (token && base) {
      const meta = await airtable(token, `/meta/bases/${base.trim()}/tables`);
      out.canReadBase = meta.ok;
      if (!meta.ok) out.problem = `Airtable said ${meta.status} ${short(meta.json)}`;
      else {
        const t = (meta.json.tables || []).find((x) => x.name === TABLE);
        out.tableExists = !!t;
        out.tables = (meta.json.tables || []).map((x) => x.name);
        if (t) out.missingFields = FIELDS.map((f) => f.name).filter((n) => !(t.fields || []).some((f) => norm(f.name) === norm(n)));
      }
    }
    out.ok = !!(out.canReadBase && (out.tableExists ? !out.missingFields.length : true));
    return res.status(200).json(out);
  }
  if (req.method !== "POST") {
    res.setHeader("Allow", "GET, POST");
    return res.status(405).json({ error: "Use POST" });
  }
  if (!token || !base) return res.status(503).json({ error: "Airtable isn't set up yet" });
  const baseId = base.trim();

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
  fields.Artist = d.Artist === "Lyla" ? "Lyla" : "Alisha"; // which Tattoo Finder it came from
  if (d.PassToLyla === true && fields.Artist === "Alisha") fields["OK to pass to Lyla"] = true; // client ticked the box on Alisha's finder
  if (Number.isFinite(d.Price) && d.Price > 0 && d.Price < 100000) fields.Price = Math.round(d.Price);
  const host = process.env.SITE_HOST || req.headers["x-forwarded-host"] || req.headers.host;
  const insp = (Array.isArray(d.Inspiration) ? d.Inspiration : []).filter((id) => PORTFOLIO_ID.test(id)).slice(0, 60);
  if (insp.length) fields.Inspiration = insp.map((id) => ({ url: `https://${host}/assets/img/${id}.webp`, filename: id + ".webp" }));
  const photos = (Array.isArray(d["Client photos"]) ? d["Client photos"] : []).filter((u) => PHOTO_URL.test(u)).slice(0, 12);
  if (photos.length) fields["Client photos"] = photos.map((url) => ({ url }));
  if (!fields.Name || !fields.Email) return res.status(400).json({ error: "Missing name or email" });

  const create = (f = fields) =>
    airtable(token, `/${baseId}/${encodeURIComponent(TABLE)}`, {
      method: "POST",
      body: JSON.stringify({ records: [{ fields: toColumns(f) }], typecast: true }),
    });

  const leftOut = [];
  try {
    let r = await create();
    if (!r.ok && [403, 404, 422].includes(r.status)) {
      // First inquiry (no table yet), or a field is missing or named a little differently: sort that out, then try again.
      const sc = await ensureSchema(token, baseId);
      if (!sc.ok) {
        console.error("Airtable setup failed", sc);
        return res.status(502).json({ error: "Couldn't set up the Airtable table", detail: sc });
      }
      leftOut.push(...sc.skipped.filter((x) => x.field in fields).map((x) => `${x.field} (${x.why || x.status})`));
      r = await create();
      // Still refused: leave out the column Airtable complains about and try again, so one bad
      // column can't lose the whole inquiry. The full text is always in "Full inquiry" and the email.
      const keep = { ...fields };
      for (let i = 0; i < 6 && r.status === 422; i++) {
        const why = short(r.json);
        const bad = blamedField(keep, why);
        if (bad && bad !== "Name") {
          leftOut.push(`${bad} (${why})`);
          delete keep[bad];
        } else {
          const core = ["Name", "Email", "Artist", "Status", "Full inquiry"];
          const extra = Object.keys(keep).filter((k) => !core.includes(k));
          if (!extra.length) break;
          leftOut.push(`${extra.join(", ")} (${why})`);
          extra.forEach((k) => delete keep[k]);
        }
        r = await create(keep);
      }
      if (leftOut.length) console.error("Airtable saved without", leftOut);
    }
    if (!r.ok) {
      console.error("Airtable record failed", r.status, r.json);
      return res.status(502).json({ error: "Couldn't save to Airtable", detail: { status: r.status, why: short(r.json) } });
    }
    // A link that opens this request in Airtable, for the inquiry email.
    let link = "";
    try {
      if (!tableIdCache) {
        const meta = await airtable(token, `/meta/bases/${baseId}/tables`);
        const t = meta.ok && (meta.json.tables || []).find((x) => x.name === TABLE);
        if (t) tableIdCache = t.id;
      }
      const rec = r.json.records && r.json.records[0] && r.json.records[0].id;
      if (tableIdCache && rec) link = `https://airtable.com/${baseId}/${tableIdCache}/${rec}`;
      // Save the link on the record too, so Airtable's own emails can include it (pick "Open request").
      if (link) {
        const patch = () =>
          airtable(token, `/${baseId}/${encodeURIComponent(TABLE)}/${rec}`, { method: "PATCH", body: JSON.stringify({ fields: toColumns({ "Open request": link }) }) });
        let p = await patch();
        if (!p.ok && p.status === 422) {
          if ((await ensureSchema(token, baseId)).ok) p = await patch();
        }
        if (!p.ok) console.error("Airtable link save failed", p.status, p.json);
      }
    } catch (e) {}
    return res.status(200).json({ ok: true, link, leftOut });
  } catch (e) {
    console.error("Airtable error", e);
    return res.status(502).json({ error: "Couldn't save to Airtable" });
  }
};
