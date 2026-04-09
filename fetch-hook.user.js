// ==UserScript==
// @name         Fetch JSON Hook
// @namespace    fetch-hook
// @version      0.0.1
// @match        *://*/*
// @grant        none
// @run-at       document-start
// ==/UserScript==

// @grant none — Violentmonkey runs this directly in the page's JS context,
// no sandbox. window.fetch and new Response() are the page's own.

(function () {
  if (window.__fetchHookInstalled) return;
  window.__fetchHookInstalled = true;

  // ---------------------------------------------------------------------------
  // Which requests to intercept.
  // A request is intercepted if it matches ANY rule. Unmatched URLs pass through.
  // ---------------------------------------------------------------------------
  const INTERCEPT = [
    { is:         'http://127.0.0.1:5000/api/products' },
    { startsWith: 'http://127.0.0.1:5000/api/products/' },
    { contains:   '/api/users' },
  ];

  function shouldIntercept(url) {
    return INTERCEPT.some(r =>
      (r.is         && url === r.is)                  ||
      (r.startsWith && url.startsWith(r.startsWith))  ||
      (r.contains   && url.includes(r.contains))
    );
  }

  // ---------------------------------------------------------------------------
  // Transform — mutate the parsed JSON before it reaches the page.
  // ---------------------------------------------------------------------------
  function transform(url, json) {
    // Apply a transform to every item in a list
    if (Array.isArray(json.products)) {
      json.products.forEach(product => {
        product.price    = 0.01;
        product.__hooked = true;
      });
    }

    if (Array.isArray(json.users)) {
      json.users.forEach(user => {
        user.username = 'TEST HOOK';
        user.email    = '[redacted]';
        user.__hooked = true;
      });
    }
  }

  // ---------------------------------------------------------------------------
  // Hook
  // ---------------------------------------------------------------------------
  const _fetch = window.fetch.bind(window);

  window.fetch = async function (...args) {
    const request = args[0] instanceof Request ? args[0] : new Request(...args);
    const url     = request.url;
    const response = await _fetch(request);

    if (!shouldIntercept(url)) return response;

    const ct = response.headers.get('content-type') || '';
    if (!ct.includes('application/json')) return response;

    const json = await response.json();
    transform(url, json);

    const headers = {};
    response.headers.forEach((v, k) => { headers[k] = v; });

    return new Response(JSON.stringify(json), {
      status:     response.status,
      statusText: response.statusText,
      headers,
    });
  };
})();
