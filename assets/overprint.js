(function () {
  var root = document.querySelector("[data-op]");
  if (!root) return;
  var PAGE_WIDTH_PT = 595.28, REACH = 0.24;
  var stage = root.querySelector("[data-op-stage]");
  var sheet = root.querySelector(".op-sheet");
  var grip = root.querySelector("[data-op-grip]");
  var read = root.querySelector("[data-op-read]");
  var views = [].slice.call(root.querySelectorAll("[data-op-view]"));
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)");
  var x = 0, y = 0, vx = 0, vy = 0, frame = 0, start = null;

  function signed(value) { return (value < 0 ? "−" : "+") + Math.abs(value).toFixed(1); }

  function draw() {
    var scale = PAGE_WIDTH_PT / sheet.clientWidth;
    var away = Math.abs(x) > 0.05 || Math.abs(y) > 0.05;
    root.style.setProperty("--shift-x", x.toFixed(2) + "px");
    root.style.setProperty("--shift-y", y.toFixed(2) + "px");
    root.classList.toggle("is-away", away);
    read.textContent = away ? signed(x * scale) + " pt, " + signed(y * scale) + " pt" : read.getAttribute("data-hint");
  }

  function show(name) {
    root.setAttribute("data-view", name);
    views.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-op-view") === name)); });
  }

  function settle() {
    cancelAnimationFrame(frame);
    if (calm.matches) { x = y = 0; draw(); return; }
    vx = vy = 0;
    (function step() {
      vx = (vx - x * 0.11) * 0.74;
      vy = (vy - y * 0.11) * 0.74;
      x += vx;
      y += vy;
      if (Math.abs(x) + Math.abs(y) + Math.abs(vx) + Math.abs(vy) < 0.12) { x = y = 0; draw(); return; }
      draw();
      frame = requestAnimationFrame(step);
    })();
  }

  function clamp(value) {
    var reach = sheet.clientWidth * REACH;
    return reach * Math.tanh(value / reach);
  }

  function begin(e) {
    if (e.button) return;
    cancelAnimationFrame(frame);
    root.classList.add("is-touched");
    show("both");
    start = { px: e.clientX - x, py: e.clientY - y };
    e.currentTarget.setPointerCapture(e.pointerId);
    root.classList.add("is-held");
  }
  function move(e) {
    if (!start) return;
    x = clamp(e.clientX - start.px);
    y = clamp(e.clientY - start.py);
    draw();
  }
  function end() {
    if (!start) return;
    start = null;
    root.classList.remove("is-held");
    settle();
  }
  [stage, grip].forEach(function (surface) {
    surface.addEventListener("pointerdown", begin);
    surface.addEventListener("pointermove", move);
    surface.addEventListener("pointerup", end);
    surface.addEventListener("pointercancel", end);
  });

  grip.addEventListener("keydown", function (e) {
    var point = sheet.clientWidth / PAGE_WIDTH_PT;
    var step = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
    if (e.key === "Escape") { settle(); return; }
    if (!step) return;
    e.preventDefault();
    cancelAnimationFrame(frame);
    show("both");
    x = clamp(x + step[0] * point);
    y = clamp(y + step[1] * point);
    draw();
  });
  grip.addEventListener("blur", settle);
  views.forEach(function (b) { b.addEventListener("click", function () { show(b.getAttribute("data-op-view")); }); });
})();
