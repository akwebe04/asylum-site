// Vercel serverless function: POST /api/subscribe  { first, email }
// Adds the person to Square Customers so they get Square Marketing emails (The Heard).
//
// Settings (Vercel -> Project -> Settings -> Environment Variables):
//   SQUARE_ACCESS_TOKEN  required. Production access token from developer.squareup.com
//   SQUARE_GROUP_ID      optional. Customer group to put signups in (e.g. "The Heard")
//
// Without SQUARE_ACCESS_TOKEN this returns 503 and the website emails the signup
// to the studio inbox instead (see site.js).

const SQUARE = "https://connect.squareup.com/v2";
const VERSION = "2025-01-23";
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

async function sq(path, method, body) {
  const r = await fetch(SQUARE + path, {
    method,
    headers: {
      Authorization: "Bearer " + process.env.SQUARE_ACCESS_TOKEN,
      "Square-Version": VERSION,
      "Content-Type": "application/json",
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error("Square " + path + " " + r.status + " " + JSON.stringify(j.errors || j));
  return j;
}

module.exports = async (req, res) => {
  if (req.method !== "POST") return res.status(405).json({ ok: false });
  if (!process.env.SQUARE_ACCESS_TOKEN) return res.status(503).json({ ok: false, error: "not_configured" });

  let body = req.body || {};
  if (typeof body === "string") { try { body = JSON.parse(body); } catch { body = {}; } }
  const email = String(body.email || "").trim().toLowerCase().slice(0, 254);
  const first = String(body.first || "").trim().slice(0, 80);
  if (!EMAIL_RE.test(email)) return res.status(400).json({ ok: false, error: "bad_email" });

  try {
    const found = await sq("/customers/search", "POST", {
      query: { filter: { email_address: { exact: email } } },
      limit: 1,
    });
    let customer = found.customers && found.customers[0];
    if (!customer) {
      const made = await sq("/customers", "POST", {
        idempotency_key: "heard-" + email,
        email_address: email,
        given_name: first || undefined,
        note: "Joined The Heard on the website",
      });
      customer = made.customer;
    }
    if (process.env.SQUARE_GROUP_ID && customer && customer.id) {
      await sq("/customers/" + customer.id + "/groups/" + process.env.SQUARE_GROUP_ID, "PUT");
    }
    return res.status(200).json({ ok: true });
  } catch (err) {
    console.error(err);
    return res.status(502).json({ ok: false });
  }
};
