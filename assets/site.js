(function () {
  var menu = document.querySelector("[data-menu]");
  function each(selector, run) { [].forEach.call(document.querySelectorAll(selector), run); }
  function sync() {
    var pref = window.__look ? window.__look.get() : "system";
    each("[data-look-set]", function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-look-set") === pref));
    });
  }
  function toggleLook() {
    var night = document.documentElement.getAttribute("data-look") === "night";
    window.__look.set(night ? "paper" : "night");
    sync();
  }
  function copy(button) {
    var code = button.closest("[data-copy]").querySelector("code");
    if (!code || !navigator.clipboard) return;
    navigator.clipboard.writeText(code.textContent).then(function () {
      var label = button.getAttribute("data-label") || button.textContent;
      button.setAttribute("data-label", label);
      button.textContent = button.getAttribute("data-done");
      clearTimeout(button.restore);
      button.restore = setTimeout(function () { button.textContent = label; }, 1800);
    }, function () {});
  }
  document.addEventListener("click", function (e) {
    var t = e.target;
    if (!t.closest) return;
    var set = t.closest("[data-look-set]"), copyButton = t.closest("[data-copy-button]");
    if (window.__look && set) { window.__look.set(set.getAttribute("data-look-set")); sync(); return; }
    if (window.__look && t.closest("[data-look-toggle]")) { toggleLook(); return; }
    if (copyButton) { copy(copyButton); return; }
    if (menu && menu.open && (!menu.contains(t) || t.closest(".menu-pop a"))) menu.open = false;
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && menu && menu.open) {
      menu.open = false;
      var s = menu.querySelector("summary");
      if (s) s.focus();
    }
  });
  var platform = (navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || navigator.userAgent;
  var os = /win/i.test(platform) ? "windows" : "mac";
  each("[data-os-dl]", function (link) {
    link.href = link.getAttribute("data-href-" + os);
    link.querySelector("[data-os-label]").textContent = link.getAttribute("data-label-" + os);
  });
  sync();
})();
