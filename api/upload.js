// Tattoo Finder photo upload: stores one client photo in Vercel Blob and returns its link.
//
// Setup (once, in Vercel): Storage → Create → Blob (public access) → connect it to the
// asylum-site project. That adds the BLOB_READ_WRITE_TOKEN environment variable this uses.
// Until then this returns 503 and the finder still sends the inquiry, noting that the
// photos didn't come through.
//
// No npm packages: it calls the Blob API the same way the official @vercel/blob put() does.

const MAX_BYTES = 4 * 1024 * 1024; // Vercel functions accept request bodies up to 4.5 MB
const TYPES = { "image/jpeg": "jpg", "image/png": "png", "image/webp": "webp", "image/gif": "gif", "image/heic": "heic" };

module.exports = async function handler(req, res) {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return res.status(405).json({ error: "Use POST" });
  }
  const token = process.env.BLOB_READ_WRITE_TOKEN;
  if (!token) return res.status(503).json({ error: "Photo storage isn't set up yet" });

  const type = String(req.headers["content-type"] || "").split(";")[0].trim().toLowerCase();
  if (!TYPES[type]) return res.status(415).json({ error: "Photos only" });

  const chunks = [];
  let size = 0;
  for await (const chunk of req) {
    size += chunk.length;
    if (size > MAX_BYTES) return res.status(413).json({ error: "Photo is too large" });
    chunks.push(chunk);
  }
  if (!size) return res.status(400).json({ error: "No photo" });
  const body = Buffer.concat(chunks);

  const day = new Date().toISOString().slice(0, 10);
  const pathname = `tattoo-finder/${day}/photo.${TYPES[type]}`;
  const storeId = token.split("_")[3] || "";

  try {
    const r = await fetch("https://vercel.com/api/blob/?" + new URLSearchParams({ pathname }), {
      method: "PUT",
      body,
      headers: {
        authorization: `Bearer ${token}`,
        "x-api-version": "13",
        "x-vercel-blob-store-id": storeId,
        "x-vercel-blob-access": "public",
        "x-add-random-suffix": "1",
        "x-content-type": type,
        "x-content-length": String(body.length),
      },
    });
    const out = await r.json().catch(() => ({}));
    if (!r.ok || !out.url) {
      console.error("Blob upload failed", r.status, out);
      return res.status(502).json({ error: "Upload failed" });
    }
    return res.status(200).json({ url: out.url });
  } catch (e) {
    console.error("Blob upload error", e);
    return res.status(502).json({ error: "Upload failed" });
  }
};
