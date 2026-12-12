// GNUTUX OS slide shows (tools/slides.py): arrows, dots, keyboard, swipe (the
// track scrolls natively) and auto-advance every few seconds. Auto-advance stops
// while the pointer or focus is on the show, when it is off screen or the tab is
// hidden, after the reader moves by hand, and never starts when the system asks
// for reduced motion.
(function () {
  var DELAY = 4500;
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll(".slides").forEach(function (box) {
    var track = box.querySelector(".track");
    var slides = track.querySelectorAll(".slide");
    var dots = box.querySelectorAll(".dots button");
    var toggle = box.querySelector(".toggle");
    var rtl = getComputedStyle(box).direction === "rtl";
    var n = slides.length, cur = 0, timer = null, hover = false, seen = true, stopped = reduce;

    function at() {  // the slide in view; scrollLeft is negative in right-to-left
      return Math.min(n - 1, Math.max(0, Math.round(Math.abs(track.scrollLeft) / track.clientWidth)));
    }
    function show(i) {
      cur = (i + n) % n;
      track.scrollTo({ left: (rtl ? -1 : 1) * cur * track.clientWidth });
      mark();
    }
    function mark() {
      [cur - 1, cur, cur + 1].forEach(function (j) {  // load the pictures around the one in view
        var img = slides[(j + n) % n].querySelector("img");
        if (img.loading === "lazy") img.loading = "eager";
      });
      dots.forEach(function (d, j) { d.setAttribute("aria-current", j === cur ? "true" : "false"); });
    }
    function run() {
      clearInterval(timer);
      timer = null;
      if (!stopped && !hover && seen && !document.hidden) {
        timer = setInterval(function () { show(cur + 1); }, DELAY);
      }
      box.classList.toggle("paused", stopped);
      toggle.setAttribute("aria-label", stopped ? box.dataset.play : box.dataset.pause);
    }
    function byHand(i) { stopped = true; show(i); run(); }

    box.querySelector(".prev").addEventListener("click", function () { byHand(cur - 1); });
    box.querySelector(".next").addEventListener("click", function () { byHand(cur + 1); });
    dots.forEach(function (d, j) { d.addEventListener("click", function () { byHand(j); }); });
    toggle.addEventListener("click", function () { stopped = !stopped; run(); });
    box.addEventListener("keydown", function (ev) {
      var fwd = rtl ? "ArrowLeft" : "ArrowRight", back = rtl ? "ArrowRight" : "ArrowLeft";
      if (ev.key === fwd) { byHand(cur + 1); ev.preventDefault(); }
      else if (ev.key === back) { byHand(cur - 1); ev.preventDefault(); }
    });
    box.addEventListener("mouseenter", function () { hover = true; run(); });
    box.addEventListener("mouseleave", function () { hover = false; run(); });
    box.addEventListener("focusin", function () { hover = true; run(); });
    box.addEventListener("focusout", function () { hover = false; run(); });
    track.addEventListener("touchstart", function () { stopped = true; run(); }, { passive: true });
    var settle;
    track.addEventListener("scroll", function () {
      clearTimeout(settle);
      settle = setTimeout(function () { cur = at(); mark(); }, 120);
    }, { passive: true });
    window.addEventListener("resize", function () { show(cur); });
    document.addEventListener("visibilitychange", run);
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (es) { seen = es[0].isIntersecting; run(); }, { threshold: 0.4 }).observe(box);
    }
    box.classList.add("ready");
    mark();
    run();
  });
})();
