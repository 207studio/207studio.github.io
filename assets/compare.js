(function () {
  function all(root, selector) { return [].slice.call(root.querySelectorAll(selector)); }
  function within(value) { return Math.min(Math.max(value, 0), 100); }
  var calm = matchMedia("(prefers-reduced-motion: reduce)").matches;

  all(document, "[data-cmp]").forEach(function (box) {
    var view = box.querySelector(".cmp-view"), range = box.querySelector(".cmp-range");
    var held = null, origin = null, dragging = false, touched = false, frame = 0;

    function set(percent) {
      percent = within(percent);
      view.style.setProperty("--split", percent + "%");
      range.value = Math.round(percent);
      box.classList.toggle("hide-a", percent < 16);
      box.classList.toggle("hide-b", percent > 84);
    }
    function follow(e) {
      var frameBox = view.getBoundingClientRect();
      set((e.clientX - frameBox.left) / frameBox.width * 100);
    }
    function stop() {
      touched = true;
      cancelAnimationFrame(frame);
    }
    function release() {
      held = null;
      dragging = false;
      box.classList.remove("is-held");
    }

    function grab() {
      dragging = true;
      stop();
      box.classList.add("is-held", "by-pointer");
    }
    function movesSideways(e) {
      var across = Math.abs(e.clientX - origin.x), along = Math.abs(e.clientY - origin.y);
      return across > 4 && across > along;
    }

    view.addEventListener("pointerdown", function (e) {
      if (e.button) return;
      held = e.pointerId;
      origin = { x: e.clientX, y: e.clientY };
      view.setPointerCapture(e.pointerId);
      if (e.pointerType === "mouse") {
        e.preventDefault();
        grab();
        range.focus({ preventScroll: true });
        follow(e);
      }
    });
    view.addEventListener("pointermove", function (e) {
      if (e.pointerId !== held) return;
      if (!dragging && movesSideways(e)) grab();
      if (dragging) follow(e);
    });
    view.addEventListener("pointerup", function (e) {
      if (e.pointerId !== held) return;
      if (!dragging) grab();
      follow(e);
      release();
    });
    view.addEventListener("pointercancel", release);
    range.addEventListener("keydown", function () { box.classList.remove("by-pointer"); });
    range.addEventListener("input", function () { stop(); set(+range.value); });

    function greet() {
      var start = performance.now(), length = 1500;
      function step(now) {
        if (touched) return;
        var t = Math.min((now - start) / length, 1), ease = 1 - Math.pow(1 - t, 3);
        set(82 - 32 * ease);
        if (t < 1) frame = requestAnimationFrame(step);
      }
      frame = requestAnimationFrame(step);
    }

    set(50);
    if (calm || !box.hasAttribute("data-greet") || !("IntersectionObserver" in window)) return;
    set(82);
    var watcher = new IntersectionObserver(function (entries) {
      if (!entries[0].isIntersecting) return;
      watcher.disconnect();
      if (!touched) greet();
    }, { threshold: 0.45 });
    watcher.observe(view);
  });

  var section = document.querySelector("[data-compare]");
  if (!section) return;
  var pages = all(section, "[data-compare-page]"), tabs = all(section, "[data-compare-tabs] button"), scales = all(section, "[data-compare-scale] button");
  tabs.forEach(function (tab, at) {
    tab.addEventListener("click", function () {
      pages.forEach(function (page, n) { page.hidden = n !== at; });
      tabs.forEach(function (other) { other.setAttribute("aria-pressed", String(other === tab)); });
    });
  });
  scales.forEach(function (scale) {
    scale.addEventListener("click", function () {
      section.setAttribute("data-scale", scale.value);
      scales.forEach(function (other) { other.setAttribute("aria-pressed", String(other === scale)); });
    });
  });
  if (tabs.length) tabs[0].click();
})();
