(function () {
  var D = JSON.parse(document.getElementById("data").textContent), T = D.t;
  var byId = {}; D.apps.forEach(function (a) { byId[a.id] = a; });
  var state = { plat: "all", cat: "all", q: "" };
  var q = document.getElementById("q"), empty = document.getElementById("empty");
  function apply() {
    var any = false, words = state.q.toLowerCase().split(/\s+/).filter(Boolean);
    document.querySelectorAll(".cat").forEach(function (sec) {
      var vis = 0, catOk = state.cat === "all" || sec.dataset.cat === state.cat;
      sec.querySelectorAll(".app").forEach(function (c) {
        var ok = catOk && (state.plat === "all" || (" " + c.dataset.plat + " ").indexOf(" " + state.plat + " ") >= 0)
          && words.every(function (w) { return c.dataset.q.indexOf(w) >= 0; });
        c.hidden = !ok; if (ok) vis++;
      });
      sec.hidden = vis === 0; if (vis) any = true;
    });
    empty.hidden = any;
  }
  function chips(id, key) {
    document.getElementById(id).addEventListener("click", function (ev) {
      var b = ev.target.closest(".chip"); if (!b) return;
      this.querySelectorAll(".chip").forEach(function (c) { c.classList.toggle("on", c === b); });
      state[key] = b.dataset[key]; apply();
    });
  }
  chips("plats", "plat"); chips("cats", "cat");
  q.addEventListener("input", function () { state.q = q.value; apply(); });

  var dlg = document.getElementById("dlg"), body = document.getElementById("dlgbody");
  function esc(s) { var d = document.createElement("div"); d.textContent = s == null ? "" : String(s); return d.innerHTML; }
  function size(n) { return n > 1048576 ? (n / 1048576).toFixed(n > 104857600 ? 0 : 1) + " MB" : Math.max(1, Math.round(n / 1024)) + " KB"; }
  function icon(a, cls) {
    var card = document.querySelector('.app[data-id="' + CSS.escape(a.id) + '"] .ico');
    return '<span class="ico">' + (card ? card.innerHTML : "") + "</span>";
  }
  function plIcon(p) {
    var b = document.querySelector('.chip[data-plat="' + p + '"] svg');
    return b ? b.outerHTML : "";
  }
  function show(id) {
    var a = byId[id]; if (!a) return;
    var h = '<div class="dh">' + icon(a) + "<div><h2>" + esc(a.name[D.lang]) + '</h2><div class="meta">';
    var meta = [];
    if (a.version) meta.push(esc(T.version) + ' <span dir="ltr">' + esc(a.version) + "</span>");
    if (a.updated) meta.push(esc(T.updated) + ' <span dir="ltr">' + esc(a.updated) + "</span>");
    if (a.license && a.license !== "NOASSERTION") meta.push(esc(T.license) + " " + esc(a.license));
    h += meta.join(" · ") + (a.fork ? "<br>" + esc(T.fork) : "") + '</div></div><button type="button" class="x" aria-label="' + esc(T.close) + '">×</button></div>';
    if (a.shots.length) h += '<div class="gal">' + a.shots.map(function (s) { return '<img loading="lazy" alt="" src="' + esc(D.media + s) + '">'; }).join("") + "</div>";
    h += "<p>" + esc(a.desc[D.lang]) + "</p>";
    a.platforms.forEach(function (p) {
      var items = a.assets.filter(function (x) { return x.platform === p; });
      var s = '<div class="dsec"><h3>' + plIcon(p) + esc(D.plat[p]) + "</h3>";
      if (p === "web" && a.web) s += '<div class="dl"><a class="btn gold" href="' + esc(a.web) + '">' + esc(T.open) + "</a></div>";
      else if (p === "cli") s += "<p>" + esc(T.cli_hint) + "</p>";
      if (items.length) {
        s += '<div class="dl">' + items.map(function (x) {
          var dup = items.filter(function (y) { return y.kind === x.kind; }).length > 1;
          var extra = dup ? (x.arch || x.name) : "";
          return '<a class="btn ' + (x === items[0] ? "gold" : "glass") + '" href="' + esc(x.url) + '">' + esc(T.download) + " " +
            esc(T.kinds[x.kind] || x.kind) + (extra ? ' <small dir="ltr">' + esc(extra) + "</small>" : "") +
            " <small>" + size(x.size) + "</small></a>";
        }).join("") + "</div>";
        var sums = items.filter(function (x) { return x.sha256; });
        if (sums.length) s += '<details class="sums"><summary>' + esc(T.sha) + "</summary>" + sums.map(function (x) {
          return '<div class="sha"><span dir="ltr">' + esc(x.name) + '</span><code>' + esc(x.sha256) +
            '</code><button type="button" data-copy="' + esc(x.sha256) + '">' + esc(T.copy) + "</button></div>";
        }).join("") + "</details>";
        if (p === "android" && a.qr) s += '<div class="qr"><img alt="QR" src="' + esc(D.media + a.qr) + '"><span>' + esc(T.scan) + "</span></div>";
      }
      if (p !== "web" && p !== "cli" && !items.length && a.page) s += '<div class="dl"><a class="btn glass" href="' + esc(a.page) + '">' + esc(T.page) + "</a></div>";
      h += s + "</div>";
    });
    h += '<div class="links"><a class="btn glass" href="' + esc(a.repo) + '">' + esc(T.source) + "</a>";
    if (a.page) h += '<a class="btn glass" href="' + esc(a.page) + '">' + esc(T.page) + "</a>";
    h += "</div>";
    body.innerHTML = h;
    if (!dlg.open) dlg.showModal();
    if (location.hash !== "#" + id) history.replaceState(null, "", "#" + encodeURIComponent(id));
  }
  document.addEventListener("click", function (ev) {
    var c = ev.target.closest(".app"); if (c) { show(c.dataset.id); return; }
    if (ev.target.closest(".x") || ev.target === dlg) dlg.close();
    var cp = ev.target.closest("[data-copy]");
    if (cp) navigator.clipboard.writeText(cp.dataset.copy).then(function () {
      cp.textContent = T.copied; setTimeout(function () { cp.textContent = T.copy; }, 1500);
    });
  });
  dlg.addEventListener("close", function () { history.replaceState(null, "", location.pathname + location.search); });
  if (location.hash.length > 1) show(decodeURIComponent(location.hash.slice(1)));
  apply();
})();
