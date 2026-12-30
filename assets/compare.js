(function () {
  var section = document.querySelector("[data-compare]");
  if (!section) return;
  function all(root, selector) { return [].slice.call(root.querySelectorAll(selector)); }
  var pages = all(section, "[data-compare-page]");
  var tabs = all(section, "[data-compare-tabs] button");
  var panes = all(section, "[data-pane]");
  var ZOOM = 3.4, page = pages[0], fx = 0.5, fy = 0.25;

  function within(value, low, high) { return Math.min(Math.max(value, low), Math.max(low, high)); }

  function frameOn(shot) {
    var mark = shot.querySelector(".compare-mark");
    if (!mark) {
      mark = document.createElement("span");
      mark.className = "compare-mark";
      shot.appendChild(mark);
    }
    return mark;
  }

  function draw() {
    all(page, "[data-side]").forEach(function (side) {
      var image = side.querySelector("img"), width = image.clientWidth, height = image.clientHeight;
      if (!width) return;
      var zoom = within(image.naturalWidth / width || ZOOM, 1.5, ZOOM);
      panes.filter(function (pane) { return pane.getAttribute("data-pane") === side.getAttribute("data-side"); }).forEach(function (pane, order) {
        var seenWidth = pane.clientWidth, seenHeight = pane.clientHeight;
        var x = within(fx * width * zoom - seenWidth / 2, 0, width * zoom - seenWidth);
        var y = within(fy * height * zoom - seenHeight / 2, 0, height * zoom - seenHeight);
        pane.style.backgroundImage = 'url("' + image.src + '")';
        pane.style.backgroundSize = width * zoom + "px " + height * zoom + "px";
        pane.style.backgroundPosition = -x + "px " + -y + "px";
        if (order) return;
        var mark = frameOn(side.querySelector(".compare-shot"));
        mark.style.left = x / zoom + "px";
        mark.style.top = y / zoom + "px";
        mark.style.width = Math.min(seenWidth / zoom, width) + "px";
        mark.style.height = Math.min(seenHeight / zoom, height) + "px";
      });
    });
  }

  function show(next) {
    var focus = next.getAttribute("data-focus").split(" ");
    page = next;
    fx = +focus[0];
    fy = +focus[1];
    pages.forEach(function (p) { p.hidden = p !== next; });
    tabs.forEach(function (tab) { tab.setAttribute("aria-pressed", String(tab.getAttribute("data-n") === next.getAttribute("data-n"))); });
    draw();
  }

  function aim(e) {
    var shot = e.target.closest(".compare-shot");
    if (!shot) return;
    var box = shot.getBoundingClientRect();
    fx = within((e.clientX - box.left) / box.width, 0, 1);
    fy = within((e.clientY - box.top) / box.height, 0, 1);
    draw();
  }

  pages.forEach(function (p) {
    var pair = p.querySelector(".compare-pair");
    pair.addEventListener("click", aim);
    pair.addEventListener("pointermove", function (e) { if (e.pointerType === "mouse") aim(e); });
    pair.addEventListener("keydown", function (e) {
      var step = { ArrowLeft: [-0.04, 0], ArrowRight: [0.04, 0], ArrowUp: [0, -0.03], ArrowDown: [0, 0.03] }[e.key];
      if (!step) return;
      e.preventDefault();
      fx = within(fx + step[0], 0, 1);
      fy = within(fy + step[1], 0, 1);
      draw();
    });
    all(p, "img").forEach(function (image) { image.addEventListener("load", draw); });
  });
  tabs.forEach(function (tab, at) { tab.addEventListener("click", function () { show(pages[at]); }); });
  window.addEventListener("resize", draw);
  show(page);
})();
