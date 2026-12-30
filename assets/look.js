(function () {
  var d = document.documentElement, key = "207studio-look", pref = "night", light = null;
  var SKY = { night: "#05060b", paper: "#f6efe2" };
  try { var s = localStorage.getItem(key); if (s === "system" || s === "paper") pref = s; } catch (e) {}
  try { light = matchMedia("(prefers-color-scheme: light)"); } catch (e) {}
  function apply() {
    var look = pref === "system" ? (light && light.matches ? "paper" : "night") : pref;
    d.setAttribute("data-look", look);
    d.setAttribute("data-look-pref", pref);
    var tint = document.querySelector('meta[name="theme-color"]');
    if (tint) tint.setAttribute("content", SKY[look]);
  }
  apply();
  d.classList.add("js");
  if (light && light.addEventListener) light.addEventListener("change", function () { if (pref === "system") apply(); });
  window.__look = {
    get: function () { return pref; },
    set: function (value) {
      pref = value === "system" || value === "paper" ? value : "night";
      try { if (pref === "night") localStorage.removeItem(key); else localStorage.setItem(key, pref); } catch (e) {}
      apply();
    }
  };
})();
