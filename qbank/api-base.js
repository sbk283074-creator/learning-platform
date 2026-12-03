/* ---------------------------------------------------------------------------
 * qbank/api-base.js
 *
 * Makes the question bank work fully offline against a local backend without
 * touching the deployed bundle.
 *
 * The React bundle (assets/index-*.js) has TWO hosts compiled in, not one:
 *
 *   https://ib-dp-platform-api.pages.dev   every /api/... call   (via fetch)
 *   https://ib-dp-platform.netlify.app     every /figures/... path (via <img src>)
 *
 * Rebuilding it twice would mean shipping two bundles and choosing between them
 * at runtime; instead this file redirects both, only on a local origin. The
 * second host is why a fetch-only shim was not enough: an <img src> is not a
 * fetch, so question images kept coming from the internet - and 404'd for every
 * row that exists only in the local database, because its page images exist only
 * on this disk.
 *
 * Behaviour:
 *   - Served from any non-local host (GitHub Pages, Cloudflare, Netlify): this
 *     file returns immediately and changes nothing. The deployed site keeps
 *     talking to the deployed API and the deployed image host.
 *   - Served from localhost / 127.0.0.1 / ::1: requests to either compiled-in
 *     host are redirected to the local backend, which reads the local
 *     data/app.db and serves public/figures.
 *   - If the local backend is not running, the first request fails and every
 *     subsequent request goes to the deployed host instead, so a stale bookmark
 *     to localhost still shows a working page. Images fall back per-image.
 *   - ?api=<origin> overrides the local target, e.g.
 *       qbank/index.html?api=http://127.0.0.1:3001
 *     Use it to point a deployed page at a local backend, or to test a second
 *     backend on another port.
 *
 * Loaded with a plain (non-defer, non-module) <script> before the bundle, so it
 * patches fetch before any module code runs.
 * ------------------------------------------------------------------------- */
(function () {
  'use strict';

  var REMOTE = 'https://ib-dp-platform-api.pages.dev';
  var FIG_REMOTE = 'https://ib-dp-platform.netlify.app';
  var FIG_PREFIX = FIG_REMOTE + '/figures/';
  var DEFAULT_LOCAL = 'http://127.0.0.1:3001';

  var params = new URLSearchParams(window.location.search);
  var override = params.get('api');

  var isLocalOrigin = /^(localhost|127\.0\.0\.1|0\.0\.0\.0|\[::1\])$/.test(
    window.location.hostname
  );

  // Nothing to do unless we are local or explicitly pointed somewhere.
  if (!override && !isLocalOrigin) return;

  var target = (override || DEFAULT_LOCAL).replace(/\/+$/, '');
  if (target === REMOTE) return;

  var originalFetch = window.fetch.bind(window);
  var mode = 'local'; // flips to 'remote' on the first network failure
  var localAlive = true;

  // Once the backend is known dead, stop pointing images at it and put back any
  // that were already redirected. Without this, an outage leaves every figure
  // pointing at a closed port even though the text has fallen back fine.
  function goRemote(err) {
    if (mode !== 'local') return;
    mode = 'remote';
    localAlive = false;
    var imgs = document.querySelectorAll('img');
    for (var i = 0; i < imgs.length; i++) {
      var s = imgs[i].getAttribute('src');
      if (s && s.indexOf(target + '/figures/') === 0 && imgs[i].__figRemote) {
        imgs[i].setAttribute('src', imgs[i].__figRemote);
      }
    }
    console.warn(
      '[qbank] local API at ' + target + ' is not reachable - using the deployed API instead.',
      err
    );
    showOfflineNote();
  }

  // The fallback is deliberately silent at the network level, but NOT silent to
  // the reader: the deployed copy is older than the local database (it is missing
  // whole papers), and a page that quietly shows incomplete data is worse than
  // one that says so. Only ever shown on a local origin, where the local bank is
  // the expected source.
  function showOfflineNote() {
    if (document.getElementById('qbank-offline-note')) return;
    if (!document.body) {
      document.addEventListener('DOMContentLoaded', showOfflineNote, { once: true });
      return;
    }
    var d = document.createElement('div');
    d.id = 'qbank-offline-note';
    d.textContent =
      'Local question bank offline - showing the older deployed copy. ' +
      'Double-click "Start DP Learning.command" to use your full local bank.';
    d.style.cssText =
      'position:fixed;left:0;right:0;bottom:0;z-index:2147483000;' +
      'padding:9px 16px;background:#7f1d1d;color:#fff;text-align:center;' +
      'font:13px/1.4 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;' +
      'box-shadow:0 -2px 10px rgba(0,0,0,.28)';
    document.body.appendChild(d);
  }

  function rewrite(input, url) {
    var rest = url.slice(REMOTE.length);
    return { url: target + rest, rest: rest };
  }

  window.fetch = function (input, init) {
    var url;
    if (typeof input === 'string') url = input;
    else if (input && typeof input.url === 'string') url = input.url;
    else return originalFetch(input, init);

    if (url.indexOf(REMOTE) !== 0) return originalFetch(input, init);

    var r = rewrite(input, url);

    if (mode === 'remote') return originalFetch(REMOTE + r.rest, init);

    var localInput =
      typeof input === 'string' ? r.url : new Request(r.url, input);

    return originalFetch(localInput, init).catch(function (err) {
      if (mode !== 'local') throw err;
      goRemote(err);
      return originalFetch(REMOTE + r.rest, init);
    });
  };

  console.info('[qbank] API base -> ' + target + ' (local data/app.db)');

  /* ---- images -------------------------------------------------------------
   * The bundle writes <img src="https://ib-dp-platform.netlify.app/figures/x">,
   * which the fetch patch above never sees. Point those at the local backend,
   * and keep the remote URL as a per-image fallback so a question whose page
   * image is missing locally still renders from the deployed host.
   *
   * React renders these after mount and re-renders them on navigation, so a
   * one-off sweep is not enough - observe the document instead.
   */
  function localiseImage(img) {
    if (!localAlive) return;
    var src = img.getAttribute('src');
    if (!src) return;

    // Two forms reach us: the absolute CDN URL the bundle emits when it was
    // built with VITE_IMG_BASE_*, and a bare "/figures/..." path from a build
    // without it. Both must be localised, or the local page 404s against the
    // static server (which has no figures directory).
    var rel = null;
    if (src.indexOf(FIG_PREFIX) === 0) rel = src.slice(FIG_PREFIX.length);
    else if (src.indexOf('/figures/') === 0) rel = src.slice('/figures/'.length);
    if (rel === null) return;

    // Remember the remote URL we have already handled for this element. Setting
    // src below fires the MutationObserver again; without this guard the failed
    // local image would be restored to remote by the error handler, rewritten to
    // local by the observer, fail again, and ping-pong forever. React reuses the
    // node across re-renders, so the marker has to be the URL itself rather than
    // a boolean - a genuinely different image must still be redirected.
    if (img.__figRemote === src) return;
    img.__figRemote = src;

    var remote = src;
    var localSrc = target + '/figures/' + rel;
    img.setAttribute('src', localSrc);
    img.addEventListener('error', function onError() {
      img.removeEventListener('error', onError);
      // One image missing locally: restore just this one. __figRemote is left in
      // place so the observer will not redirect it a second time.
      if (img.getAttribute('src') === localSrc) img.setAttribute('src', remote);
    });
  }

  function localiseWithin(root) {
    if (!root.querySelectorAll) return;
    var imgs = root.querySelectorAll('img');
    for (var i = 0; i < imgs.length; i++) localiseImage(imgs[i]);
  }

  localiseWithin(document);

  new MutationObserver(function (records) {
    for (var i = 0; i < records.length; i++) {
      var rec = records[i];
      if (rec.type === 'attributes') {
        localiseImage(rec.target);
        continue;
      }
      for (var j = 0; j < rec.addedNodes.length; j++) {
        var node = rec.addedNodes[j];
        if (node.nodeType !== 1) continue;
        if (node.tagName === 'IMG') localiseImage(node);
        else localiseWithin(node);
      }
    }
  }).observe(document.documentElement, {
    childList: true,
    subtree: true,
    attributes: true,
    attributeFilter: ['src'],
  });
})();
