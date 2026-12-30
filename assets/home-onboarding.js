(function () {
  var isKo = document.documentElement.lang === "ko";
  var ua = navigator.userAgent || "";
  var plat = (navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || "";
  var os = /Win/i.test(plat) || /Windows/i.test(ua) ? "windows" : "mac";

  function bindTabs(group) {
    var tabs = [].slice.call(group.querySelectorAll('[role="tab"]'));
    var panels = [].slice.call(group.querySelectorAll('[role="tabpanel"]'));
    if (!tabs.length || !panels.length) return;

    function activate(tab, moveFocus) {
      var targetId = tab.getAttribute("aria-controls");
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.setAttribute("tabindex", on ? "0" : "-1");
      });
      panels.forEach(function (p) {
        p.hidden = p.id !== targetId;
      });
      if (moveFocus) tab.focus();
    }

    tabs.forEach(function (tab, idx) {
      tab.addEventListener("click", function () { activate(tab, false); });
      tab.addEventListener("keydown", function (e) {
        var next = null;
        if (e.key === "ArrowRight") next = tabs[(idx + 1) % tabs.length];
        else if (e.key === "ArrowLeft") next = tabs[(idx - 1 + tabs.length) % tabs.length];
        else if (e.key === "Home") next = tabs[0];
        else if (e.key === "End") next = tabs[tabs.length - 1];
        if (next) {
          e.preventDefault();
          activate(next, true);
        }
      });
    });
  }

  [].forEach.call(document.querySelectorAll("[data-tabs]"), bindTabs);

  [].forEach.call(document.querySelectorAll("[data-os-dl]"), function (el) {
    var href = el.getAttribute("data-href-" + os);
    var label = el.getAttribute("data-label-" + os);
    if (href) el.setAttribute("href", href);
    if (label) el.textContent = label;
  });

  document.addEventListener("click", function (e) {
    var btn = e.target && e.target.closest && e.target.closest("[data-copy-target]");
    if (!btn) return;
    var id = btn.getAttribute("data-copy-target");
    var src = document.getElementById(id);
    if (!src) return;
    var text = src.textContent || "";
    var orig = btn.getAttribute("data-copy-label") || btn.textContent;
    btn.setAttribute("data-copy-label", orig);
    function done() {
      btn.textContent = isKo ? "복사됨 ✓" : "Copied ✓";
      btn.setAttribute("data-copied", "true");
      clearTimeout(btn._t);
      btn._t = setTimeout(function () {
        btn.textContent = orig;
        btn.removeAttribute("data-copied");
      }, 1800);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, function () {});
    }
  });
})();
