from flask import Flask, jsonify, request, render_template_string, send_from_directory
import random
import os

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Fake data
# ---------------------------------------------------------------------------

PRODUCTS = [
    {"id": 1, "name": "Widget A", "price": 9.99,  "stock": 142, "category": "widgets"},
    {"id": 2, "name": "Gadget B", "price": 24.99, "stock": 38,  "category": "gadgets"},
    {"id": 3, "name": "Widget C", "price": 4.49,  "stock": 501, "category": "widgets"},
    {"id": 4, "name": "Doohickey D", "price": 99.00, "stock": 7, "category": "misc"},
]

USERS = [
    {"id": 1, "username": "alice",   "role": "user",  "email": "alice@example.com"},
    {"id": 2, "username": "bob",     "role": "user",  "email": "bob@example.com"},
    {"id": 3, "username": "charlie", "role": "admin", "email": "charlie@example.com"},
]

# ---------------------------------------------------------------------------
# JSON API endpoints
# ---------------------------------------------------------------------------

@app.get("/api/products")
def get_products():
    """Return all products."""
    return jsonify({"products": PRODUCTS, "total": len(PRODUCTS)})

@app.get("/api/products/<int:product_id>")
def get_product(product_id):
    """Return a single product."""
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if not product:
        return jsonify({"error": "not found"}), 404
    return jsonify(product)

@app.post("/api/products/<int:product_id>/purchase")
def purchase_product(product_id):
    """Simulate a purchase POST — returns an order confirmation."""
    body = request.get_json(silent=True) or {}
    qty = body.get("quantity", 1)
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if not product:
        return jsonify({"error": "not found"}), 404
    return jsonify({
        "order_id": random.randint(10000, 99999),
        "product": product["name"],
        "quantity": qty,
        "total": round(product["price"] * qty, 2),
        "status": "confirmed",
    })

@app.get("/api/users")
def get_users():
    """Return all users."""
    return jsonify({"users": USERS})

@app.get("/api/stats")
def get_stats():
    """Return site statistics."""
    return jsonify({
        "visitors_today": 1284,
        "revenue_today": 4821.50,
        "orders_today": 97,
        "conversion_rate": 0.034,
    })

# ---------------------------------------------------------------------------
# Landing page
# ---------------------------------------------------------------------------

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>fetch-hook demo</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: system-ui, sans-serif; background: #0f0f0f; color: #e0e0e0; padding: 2rem; max-width: 900px; }
    h1 { font-size: 1.3rem; margin-bottom: 0.25rem; }
    .subtitle { color: #666; font-size: 0.85rem; margin-bottom: 1.5rem; }
    .hook-badge { display: inline-block; padding: 0.2rem 0.6rem; border-radius: 4px; font-size: 0.75rem; margin-bottom: 1.5rem; }
    .hook-badge.on  { background: #1a3a1a; color: #4caf50; border: 1px solid #4caf50; }
    .hook-badge.off { background: #3a1a1a; color: #f44336; border: 1px solid #f44336; }
    .section { margin-bottom: 1.75rem; }
    .section-title { font-size: 0.9rem; font-weight: 600; margin-bottom: 0.5rem; display: flex; align-items: center; gap: 0.5rem; }
    .tag { font-size: 0.7rem; padding: 0.1rem 0.45rem; border-radius: 3px; font-weight: normal; }
    .tag-intercepted { background: #1a3a1a; color: #4caf50; border: 1px solid #2d5a2d; }
    .tag-passthrough { background: #2a2a1a; color: #aaa; border: 1px solid #444; }
    .endpoint { font-size: 0.75rem; color: #555; font-weight: normal; font-family: monospace; }
    .card { background: #151515; border: 1px solid #2a2a2a; border-radius: 6px; padding: 1rem; }
    table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
    th { text-align: left; padding: 0.4rem 0.6rem; color: #555; font-weight: normal; border-bottom: 1px solid #222; font-size: 0.75rem; text-transform: uppercase; }
    td { padding: 0.5rem 0.6rem; border-bottom: 1px solid #1a1a1a; }
    tr:last-child td { border-bottom: none; }
    .modified { color: #4caf50; }
    .grid { display: grid; grid-template-columns: 1fr 1fr 1fr 1fr; gap: 0.75rem; }
    .stat-card { background: #151515; border: 1px solid #2a2a2a; border-radius: 6px; padding: 0.75rem 1rem; }
    .stat-label { font-size: 0.7rem; color: #555; text-transform: uppercase; margin-bottom: 0.25rem; }
    .stat-value { font-size: 1.4rem; font-weight: bold; }
    .purchase-form { display: flex; gap: 0.5rem; align-items: center; }
    select, input[type=number] { background: #1e1e1e; border: 1px solid #333; color: #e0e0e0; padding: 0.35rem 0.5rem; border-radius: 4px; font-size: 0.85rem; }
    .btn { background: #1e1e1e; border: 1px solid #333; color: #e0e0e0; padding: 0.35rem 0.75rem; border-radius: 4px; cursor: pointer; font-size: 0.85rem; }
    .btn-buy { background: #1a3a1a; border-color: #4caf50; color: #4caf50; }
    #purchase-result { margin-top: 0.75rem; font-size: 0.85rem; color: #aaa; display: none; }
    pre.raw { background: #0a0a0a; border: 1px solid #222; border-radius: 4px; padding: 0.75rem; font-size: 0.75rem; overflow-x: auto; color: #888; max-height: 180px; overflow-y: auto; }
    .hl { color: #4caf50; }
  </style>
</head>
<body>
  <h1>fetch-hook demo</h1>
  <p class="subtitle">Flask server with JSON endpoints. The userscript intercepts some and passes others through untouched.</p>
  <div id="hook-badge" class="hook-badge off">checking...</div>

  <!-- Stats — NOT intercepted -->
  <div class="section">
    <div class="section-title">
      Stats
      <span class="tag tag-passthrough">not intercepted</span>
      <span class="endpoint">GET /api/stats</span>
    </div>
    <div class="grid">
      <div class="stat-card"><div class="stat-label">Visitors</div><div class="stat-value" id="s-visitors">—</div></div>
      <div class="stat-card"><div class="stat-label">Revenue</div><div class="stat-value" id="s-revenue">—</div></div>
      <div class="stat-card"><div class="stat-label">Orders</div><div class="stat-value" id="s-orders">—</div></div>
      <div class="stat-card"><div class="stat-label">Conversion</div><div class="stat-value" id="s-conversion">—</div></div>
    </div>
  </div>

  <!-- Products — intercepted -->
  <div class="section">
    <div class="section-title">
      Products
      <span class="tag tag-intercepted">intercepted</span>
      <span class="endpoint">GET /api/products — rule: { is: "…/api/products" }</span>
    </div>
    <div class="card">
      <table>
        <thead><tr><th>ID</th><th>Name</th><th>Price</th><th>Stock</th><th>Category</th><th>__hooked</th></tr></thead>
        <tbody id="products-body"><tr><td colspan="6" style="color:#444">loading...</td></tr></tbody>
      </table>
    </div>
  </div>

  <!-- Purchase — NOT intercepted -->
  <div class="section">
    <div class="section-title">
      Purchase
      <span class="tag tag-passthrough">not intercepted</span>
      <span class="endpoint">POST /api/products/:id/purchase</span>
    </div>
    <div class="card">
      <div class="purchase-form">
        <select id="pur-product">
          <option value="1">Widget A</option>
          <option value="2">Gadget B</option>
          <option value="3">Widget C</option>
          <option value="4">Doohickey D</option>
        </select>
        <input type="number" id="pur-qty" value="1" min="1" max="10" style="width:4rem">
        <button class="btn btn-buy" onclick="doPurchase()">Buy</button>
      </div>
      <div id="purchase-result"></div>
    </div>
  </div>

  <!-- Users — intercepted -->
  <div class="section">
    <div class="section-title">
      Users
      <span class="tag tag-intercepted">intercepted</span>
      <span class="endpoint">GET /api/users — rule: { contains: "/api/users" }</span>
    </div>
    <div class="card">
      <table>
        <thead><tr><th>ID</th><th>Username</th><th>Role</th><th>Email</th><th>__hooked</th></tr></thead>
        <tbody id="users-body"><tr><td colspan="5" style="color:#444">loading...</td></tr></tbody>
      </table>
    </div>
  </div>

  <!-- Raw -->
  <div class="section">
    <div class="section-title">Last raw response received by page</div>
    <pre class="raw" id="raw">—</pre>
  </div>

  <script>
    function showRaw(data) {
      const s = JSON.stringify(data, null, 2)
        .replace(/"__hooked":/g, '<span class="hl">"__hooked":</span>')
        .replace(/"TEST HOOK"/g, '<span class="hl">"TEST HOOK"</span>')
        .replace(/"\[redacted\]"/g, '<span class="hl">"[redacted]"</span>')
        .replace(/: 0\.01/g, ': <span class="hl">0.01</span>');
      document.getElementById('raw').innerHTML = s;
    }

    function waitForHook(ms = 500) {
      return new Promise(resolve => {
        if (window.__fetchHookInstalled) return resolve(true);
        const t0 = Date.now();
        const id = setInterval(() => {
          if (window.__fetchHookInstalled || Date.now() - t0 >= ms) {
            clearInterval(id); resolve(!!window.__fetchHookInstalled);
          }
        }, 20);
      });
    }

    waitForHook().then(hooked => {
      const b = document.getElementById('hook-badge');
      b.textContent = hooked ? '✓ hook active' : '✗ hook not detected — install the userscript';
      b.className = 'hook-badge ' + (hooked ? 'on' : 'off');
      loadStats(); loadProducts(); loadUsers();
    });

    async function loadStats() {
      const data = await fetch('/api/stats').then(r => r.json());
      showRaw(data);
      document.getElementById('s-visitors').textContent  = data.visitors_today.toLocaleString();
      document.getElementById('s-revenue').textContent   = '$' + data.revenue_today.toLocaleString();
      document.getElementById('s-orders').textContent    = data.orders_today.toLocaleString();
      document.getElementById('s-conversion').textContent = (data.conversion_rate * 100).toFixed(1) + '%';
    }

    async function loadProducts() {
      const data = await fetch('/api/products').then(r => r.json());
      showRaw(data);
      document.getElementById('products-body').innerHTML = (data.products || []).map(p => `
        <tr>
          <td>${p.id}</td><td>${p.name}</td>
          <td class="${p.__hooked ? 'modified' : ''}">$${p.price.toFixed(2)}</td>
          <td>${p.stock}</td><td>${p.category}</td>
          <td class="${p.__hooked ? 'modified' : ''}">${p.__hooked ? 'true' : '—'}</td>
        </tr>`).join('');
    }

    async function loadUsers() {
      const data = await fetch('/api/users').then(r => r.json());
      showRaw(data);
      document.getElementById('users-body').innerHTML = (data.users || []).map(u => `
        <tr>
          <td>${u.id}</td>
          <td class="${u.__hooked ? 'modified' : ''}">${u.username}</td>
          <td>${u.role}</td>
          <td class="${u.__hooked ? 'modified' : ''}">${u.email}</td>
          <td class="${u.__hooked ? 'modified' : ''}">${u.__hooked ? 'true' : '—'}</td>
        </tr>`).join('');
    }

    async function doPurchase() {
      const id  = document.getElementById('pur-product').value;
      const qty = parseInt(document.getElementById('pur-qty').value, 10);
      const data = await fetch(`/api/products/${id}/purchase`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ quantity: qty }),
      }).then(r => r.json());
      showRaw(data);
      const el = document.getElementById('purchase-result');
      el.style.display = 'block';
      el.innerHTML = `Order #${data.order_id} — ${data.quantity}× ${data.product} — $${data.total} — ${data.status}`;
    }
  </script>
</body>
</html>"""

@app.get("/fetch-hook.user.js")
def serve_userscript():
    """Serve the userscript so Violentmonkey can install it directly from the server."""
    return send_from_directory(
        os.path.dirname(__file__),
        "fetch-hook.user.js",
        mimetype="application/javascript"
    )

@app.get("/")
def index():
    return render_template_string(PAGE)

if __name__ == "__main__":
    app.run(port=5000, debug=True)
