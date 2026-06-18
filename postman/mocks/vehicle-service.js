const http = require("http");
const PORT = process.env.PORT || 3002;

// ─── helpers ────────────────────────────────────────────────────────────────

function readBody(req) {
  return new Promise((resolve) => {
    let raw = "";
    req.on("data", (chunk) => (raw += chunk));
    req.on("end", () => {
      try { resolve(JSON.parse(raw)); }
      catch { resolve(null); }
    });
  });
}

function json(res, status, body) {
  const payload = JSON.stringify(body);
  res.writeHead(status, {
    "Content-Type": "application/json",
    "Content-Length": Buffer.byteLength(payload),
  });
  res.end(payload);
}

// ─── server ──────────────────────────────────────────────────────────────────

const server = http.createServer(async (req, res) => {
  const { method, url } = req;

  // ── state keys (namespaced) ──────────────────────────────────────────────
  // "vs:vehicles"  → object  { [id]: vehicleObject }
  // "vs:nextId"    → integer auto-increment counter

  // ── GET /health ──────────────────────────────────────────────────────────
  // @endpoint GET /health
  if (method === "GET" && url === "/health") {
    res.writeHead(200, { "Content-Type": "application/json" });
    return res.end(JSON.stringify({ status: "ok" }));
  }

  // ── GET /vehicles ─────────────────────────────────────────────────────────
  // @endpoint GET /vehicles
  if (method === "GET" && url === "/vehicles") {
    const store = (await pm.state.get("vs:vehicles")) || {};
    return json(res, 200, Object.values(store));
  }

  // ── POST /vehicles ────────────────────────────────────────────────────────
  // @endpoint POST /vehicles
  if (method === "POST" && url === "/vehicles") {
    const body = await readBody(req);

    // 400 – missing required fields
    const required = ["nickName", "vin", "make", "model", "year", "miles"];
    if (!body) {
      return json(res, 400, { message: "Request body missing or not valid JSON." });
    }
    for (const field of required) {
      if (body[field] === undefined || body[field] === null || body[field] === "") {
        return json(res, 400, { message: `Request body missing required attribute: ${field}` });
      }
    }

    const store = (await pm.state.get("vs:vehicles")) || {};

    // 409 – duplicate VIN
    const existing = Object.values(store).find((v) => v.vin === body.vin);
    if (existing) {
      return json(res, 409, {
        message: `Vehicle with VIN ${body.vin} already exists. Existing vehicle ID: ${existing.id}`,
      });
    }

    // create
    let nextId = (await pm.state.get("vs:nextId")) || 1;
    const vehicle = {
      id: nextId,
      nickName: body.nickName,
      vin: body.vin,
      make: body.make,
      model: body.model,
      year: String(body.year),
      miles: body.miles,
    };
    store[nextId] = vehicle;
    await pm.state.set("vs:vehicles", store);
    await pm.state.set("vs:nextId", nextId + 1);
    return json(res, 201, vehicle);
  }

  // ── /vehicles/:id  (GET / PATCH / DELETE) ─────────────────────────────────
  const idMatch = url.match(/^\/vehicles\/(\d+)$/);
  if (idMatch) {
    const id = parseInt(idMatch[1], 10);
    const store = (await pm.state.get("vs:vehicles")) || {};

    // ── GET /vehicles/:id ──────────────────────────────────────────────────
    // @endpoint GET /vehicles/:id
    if (method === "GET") {
      if (!store[id]) {
        return json(res, 404, { message: `Vehicle with id: ${id} not found.` });
      }
      return json(res, 200, store[id]);
    }

    // ── PATCH /vehicles/:id ────────────────────────────────────────────────
    // @endpoint PATCH /vehicles/:id
    if (method === "PATCH") {
      if (!store[id]) {
        return json(res, 404, { message: `Vehicle with id: ${id} not found.` });
      }
      const body = await readBody(req);
      if (!body || typeof body !== "object" || Array.isArray(body)) {
        return json(res, 400, { message: "Bad request body." });
      }
      const allowed = ["nickName", "vin", "make", "model", "year", "miles"];
      const hasValid = Object.keys(body).some((k) => allowed.includes(k));
      if (!hasValid) {
        return json(res, 400, { message: "Bad request body." });
      }
      // VIN uniqueness check on update
      if (body.vin) {
        const conflict = Object.values(store).find(
          (v) => v.vin === body.vin && v.id !== id
        );
        if (conflict) {
          return json(res, 409, {
            message: `Vehicle with VIN ${body.vin} already exists. Existing vehicle ID: ${conflict.id}`,
          });
        }
      }
      const updated = { ...store[id] };
      for (const key of allowed) {
        if (body[key] !== undefined) updated[key] = body[key];
      }
      if (updated.year !== undefined) updated.year = String(updated.year);
      store[id] = updated;
      await pm.state.set("vs:vehicles", store);
      return json(res, 200, updated);
    }

    // ── DELETE /vehicles/:id ───────────────────────────────────────────────
    // @endpoint DELETE /vehicles/:id
    if (method === "DELETE") {
      if (!store[id]) {
        return json(res, 404, { message: `Vehicle with id: ${id} not found.` });
      }
      delete store[id];
      await pm.state.set("vs:vehicles", store);
      res.writeHead(204);
      return res.end();
    }
  }

  // ── 404 fallback ──────────────────────────────────────────────────────────
  json(res, 404, { error: "Endpoint not defined" });
});

server.listen(PORT, () => {
  console.log(`Vehicle Service mock running on port ${PORT}`);
});
