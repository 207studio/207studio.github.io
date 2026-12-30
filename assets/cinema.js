(function () {
  var root = document.documentElement;
  var calm = matchMedia("(prefers-reduced-motion: reduce)");
  var hover = matchMedia("(hover: hover) and (pointer: fine)");
  function all(selector, scope) { return [].slice.call((scope || document).querySelectorAll(selector)); }
  function clamp(v, lo, hi) { return Math.min(Math.max(v, lo), hi); }

  var RISE = ".sec-head, .opener, .metrics > div, .flagship .actions, .caption, .room, .slate, .keys, .grade, .arena, .theater-info, .filmstrip li, .portal-window, .portal-text, .ledger li, .shell, .split, .panel, .plans li, .boundary-map > div, .systems > li, .p-steps li, .p-sec > h2, .compare .cmp, .zero";
  if ("IntersectionObserver" in window && !calm.matches) {
    var watcher = new IntersectionObserver(function (entries) {
      entries.filter(function (entry) { return entry.isIntersecting; }).forEach(function (entry, order) {
        entry.target.style.setProperty("--after", Math.min(order, 5) * 90 + "ms");
        entry.target.classList.add("has-risen");
        watcher.unobserve(entry.target);
      });
    }, { rootMargin: "0px 0px -9% 0px", threshold: 0.06 });
    all(RISE).forEach(function (el) {
      if (el.getBoundingClientRect().top < innerHeight * 0.94) return;
      el.classList.add("will-rise");
      watcher.observe(el);
    });
    addEventListener("beforeprint", function () { all(".will-rise").forEach(function (el) { el.classList.add("has-risen"); }); });
  }

  all(".plans li, .systems > li, .boundary-map > div").forEach(function (card) {
    card.classList.add("lit");
    card.addEventListener("pointermove", function (e) {
      if (!hover.matches) return;
      var box = card.getBoundingClientRect(), x = clamp((e.clientX - box.left) / box.width, 0, 1), y = clamp((e.clientY - box.top) / box.height, 0, 1);
      card.style.setProperty("--mx", (x * 100).toFixed(1) + "%");
      card.style.setProperty("--my", (y * 100).toFixed(1) + "%");
    });
  });

  var monitor = document.querySelector("[data-monitor]"), rail = document.querySelector("[data-rail]");
  var height = rail && rail.querySelector("[data-altitude]"), ticks = rail ? all("a", rail) : [];
  var goals = ticks.map(function (tick) { return document.querySelector(tick.getAttribute("href")); });
  var queued = false, shown = -1;
  function measure() {
    queued = false;
    root.classList.toggle("is-aloft", scrollY > 24);
    if (monitor && !calm.matches) {
      var box = monitor.parentNode.getBoundingClientRect();
      monitor.style.setProperty("--arrive", clamp((innerHeight * 1.02 - box.top) / (innerHeight * 0.72), 0, 1).toFixed(4));
    }
    if (!rail) return;
    var at = 0;
    goals.forEach(function (goal, n) { if (goal && goal.getBoundingClientRect().top < innerHeight * 0.5) at = n; });
    if (at !== shown) {
      ticks.forEach(function (tick, n) { if (n === at) tick.setAttribute("aria-current", "true"); else tick.removeAttribute("aria-current"); });
      shown = at;
    }
    rail.style.setProperty("--journey", clamp(scrollY / Math.max(document.documentElement.scrollHeight - innerHeight, 1), 0, 1).toFixed(4));
  }
  function queue() { if (!queued) { queued = true; requestAnimationFrame(measure); } }
  addEventListener("scroll", queue, { passive: true });
  addEventListener("resize", queue);
  measure();

  if (height && window.__cosmos) {
    var number = new Intl.NumberFormat("en-US"), written = "";
    setInterval(function () {
      if (document.hidden) return;
      var text = number.format(Math.round(window.__cosmos.altitude()));
      if (text !== written) height.textContent = written = text;
    }, 80);
  }

  var fly = document.querySelector("[data-warp]"), pause = document.querySelector("[data-pause]");
  if (fly) {
    fly.addEventListener("click", function () { if (window.__cosmos) window.__cosmos.pulse(); });
    fly.addEventListener("contextmenu", function (e) { e.preventDefault(); });
  }
  function label() {
    var paused = window.__cosmos.paused();
    pause.setAttribute("aria-label", pause.getAttribute(paused ? "data-play" : "data-stop"));
    pause.classList.toggle("is-paused", paused);
  }
  if (pause && window.__cosmos) {
    pause.addEventListener("click", function () { window.__cosmos.pause(!window.__cosmos.paused()); label(); });
    label();
  }
})();
