(function () {
  var box = document.querySelector("[data-tt-dl]");
  if (!box) return;
  var agent = navigator.userAgent, platform = (navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || "";
  var os = /Win/i.test(platform) || /Windows/i.test(agent) ? "windows" : /Linux|X11/i.test(platform) && !/Android/i.test(agent) ? "linux" : "mac";
  var pick = box.querySelector('[data-tt-os="' + os + '"]');
  if (!pick) return;
  var main = document.querySelector("[data-tt-main]");
  if (main) {
    main.href = pick.href;
    document.querySelector("[data-tt-label]").textContent = pick.getAttribute("data-tt-button");
  }
  pick.setAttribute("aria-current", "true");
})();
