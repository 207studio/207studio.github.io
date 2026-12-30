(function () {
  var root = document.querySelector("[data-finder]");
  if (!root) return;
  var asks = [].slice.call(root.querySelectorAll("[data-ask]"));
  function open(ask) {
    asks.forEach(function (a) {
      var on = a === ask;
      a.setAttribute("aria-expanded", String(on));
      document.getElementById(a.getAttribute("aria-controls")).hidden = !on;
    });
  }
  asks.forEach(function (ask, at) {
    ask.addEventListener("click", function () { open(ask); });
    ask.addEventListener("keydown", function (e) {
      var next = { ArrowDown: at + 1, ArrowUp: at - 1, Home: 0, End: asks.length - 1 }[e.key];
      if (next === undefined) return;
      e.preventDefault();
      next = asks[(next + asks.length) % asks.length];
      open(next);
      next.focus();
    });
  });
  open(asks[0]);
})();
