(function () {
  var calm = matchMedia("(prefers-reduced-motion: reduce)");
  var fine = matchMedia("(hover: hover) and (pointer: fine)");
  function one(scope, selector) { return scope.querySelector(selector); }
  function all(scope, selector) { return [].slice.call(scope.querySelectorAll(selector)); }
  function clamp(v, lo, hi) { return Math.min(Math.max(v, lo), hi); }
  function press(buttons, chosen) { buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(b === chosen)); }); }
  function restart(el, name) { el.classList.remove(name); void el.offsetWidth; el.classList.add(name); }
  function whenSeen(el, run, amount) {
    if (!("IntersectionObserver" in window)) { run(); return; }
    var watcher = new IntersectionObserver(function (entries) {
      if (!entries.some(function (entry) { return entry.isIntersecting; })) return;
      watcher.disconnect();
      run();
    }, { threshold: amount });
    watcher.observe(el);
  }

  var demos = {};

  demos.bench = function (bench) {
    var tabs = all(bench, "[data-doc-tabs] button"), docs = all(bench, ".bench-doc"), modes = all(bench, "[data-mode]"), toggle = one(bench, "[data-loupe-toggle]");
    var ZOOM = 2.5, on = false;

    function open(at, focus) {
      tabs.forEach(function (tab, n) {
        tab.setAttribute("aria-selected", String(n === at));
        tab.tabIndex = n === at ? 0 : -1;
        docs[n].hidden = n !== at;
      });
      setMode("visual");
      if (focus) tabs[at].focus();
      if (on) dress(docs[at]);
    }
    tabs.forEach(function (tab, at) {
      tab.addEventListener("click", function () { open(at); });
      tab.addEventListener("keydown", function (e) {
        var next = { ArrowRight: at + 1, ArrowLeft: at - 1, Home: 0, End: tabs.length - 1 }[e.key];
        if (next === undefined) return;
        e.preventDefault();
        open((next + tabs.length) % tabs.length, true);
      });
    });
    function setMode(name) {
      bench.setAttribute("data-mode", name);
      modes.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-mode") === name)); });
    }
    modes.forEach(function (b) { b.addEventListener("click", function () { setMode(b.getAttribute("data-mode")); }); });

    function dress(doc) {
      if (!doc.lens) return;
      all(doc.lens, "i").forEach(function (half, n) {
        var side = n ? "b" : "a", plain = one(doc, ".cmp-" + side + " img").getAttribute("src"), sharp = doc.getAttribute("data-fine-" + side);
        if (half.dressed) return;
        half.dressed = true;
        half.style.backgroundImage = "url('" + plain + "')";
        var image = new Image();
        image.src = sharp;
        image.decode().then(function () { half.style.backgroundImage = "url('" + sharp + "')"; }, function () {});
      });
    }
    function setLoupe(value) {
      on = value;
      toggle.setAttribute("aria-pressed", String(on));
      bench.classList.toggle("has-loupe", on);
      docs.forEach(function (doc) { if (doc.lens && !on) doc.lens.classList.remove("is-up"); });
      if (on) {
        setMode("visual");
        docs.forEach(function (doc) { if (!doc.hidden) { dress(doc); doc.settle(); } });
      }
    }
    toggle.addEventListener("click", function () { setLoupe(!on); });

    docs.forEach(function (doc) {
      var view = one(doc, ".cmp-view"), page = one(doc, ".cmp-b img"), lens = document.createElement("div"), tags = all(doc, ".cmp-tag");
      lens.className = "loupe";
      lens.setAttribute("aria-hidden", "true");
      lens.innerHTML = "<i></i><i></i><span></span><span></span>";
      all(lens, "span").forEach(function (label, n) { label.textContent = tags[n].textContent; });
      view.appendChild(lens);
      doc.lens = lens;
      function aim(x, y) {
        var frame = view.getBoundingClientRect(), sheet = page.getBoundingClientRect(), scale = sheet.width / page.offsetWidth || 1;
        var half = lens.offsetWidth / 2, w = page.offsetWidth * ZOOM, h = page.offsetHeight * ZOOM;
        var left = (x - sheet.left) / scale * ZOOM, top = (y - sheet.top) / scale * ZOOM;
        lens.style.transform = "translate(" + ((x - frame.left) / scale).toFixed(1) + "px," + ((y - frame.top) / scale).toFixed(1) + "px)";
        all(lens, "i").forEach(function (part) {
          part.style.backgroundSize = w.toFixed(1) + "px " + h.toFixed(1) + "px";
          part.style.backgroundPosition = (half - left).toFixed(1) + "px " + (half - top).toFixed(1) + "px";
        });
        lens.classList.add("is-up");
      }
      doc.settle = function () { var box = view.getBoundingClientRect(); aim(box.left + box.width * 0.34, box.top + box.height * 0.44); };
      function shield(e) {
        if (!on) return;
        e.stopImmediatePropagation();
        aim(e.clientX, e.clientY);
      }
      view.addEventListener("pointerdown", function (e) { if (on && e.pointerType !== "mouse") view.setPointerCapture(e.pointerId); shield(e); }, true);
      view.addEventListener("pointermove", shield, true);
      view.addEventListener("touchmove", function (e) { if (on) e.preventDefault(); }, { passive: false });
      view.addEventListener("pointerleave", function (e) { if (on && e.pointerType === "mouse") doc.settle(); });
    });
  };

  demos.room = function (room) {
    var scripts = JSON.parse(one(room, "[data-room-script]").textContent), log = one(room, "[data-log]"), jobs = one(room, "[data-jobs]"), chips = all(room, "[data-ask]");
    var run = 0, asked = false;
    function wait(ms) { return new Promise(function (done) { setTimeout(done, calm.matches ? Math.min(ms, 40) : ms); }); }
    function tail() { log.scrollTop = log.scrollHeight; }
    function add(tag, name, text) {
      var el = document.createElement(tag);
      el.className = name;
      if (text) el.textContent = text;
      log.appendChild(el);
      tail();
      return el;
    }
    async function stream(text, mine) {
      var el = add("p", "say"), step = calm.matches ? text.length : 2;
      for (var at = step; at < text.length + step; at += step) {
        if (mine !== run) return;
        el.textContent = text.slice(0, at);
        tail();
        await wait(17);
      }
    }
    async function play(script, chip) {
      var mine = ++run;
      press(chips, chip);
      add("p", "say say-me", script.ask);
      var card = document.createElement("div");
      card.className = "job is-busy";
      card.innerHTML = "<b></b><ol></ol><div class='job-bar'><i></i></div>";
      one(card, "b").textContent = script.job;
      script.steps.forEach(function (step) { var li = document.createElement("li"); li.textContent = step; one(card, "ol").appendChild(li); });
      await wait(380);
      if (mine !== run) return;
      await stream(script.plan, mine);
      if (mine !== run) return;
      jobs.replaceChildren(card);
      var steps = all(card, "li"), bar = one(card, ".job-bar i");
      for (var n = 0; n < steps.length; n++) {
        steps[n].className = "is-on";
        await wait(620 + (n % 2) * 260);
        if (mine !== run) return;
        steps[n].className = "is-done";
        bar.style.setProperty("--done", (n + 1) / steps.length);
      }
      card.classList.remove("is-busy");
      var by = add("p", "say-by", script.name);
      by.insertBefore(one(room, "[data-face='" + script.bot + "']").content.cloneNode(true), by.firstChild);
      await stream(script.done, mine);
      if (mine !== run) return;
      add("p", "say-file", script.file);
      press(chips, null);
    }
    chips.forEach(function (chip) { chip.addEventListener("click", function () { asked = true; play(scripts[+chip.getAttribute("data-ask")], chip); }); });
    whenSeen(log, function () { setTimeout(function () { if (!asked) play(scripts[0], chips[0]); }, 700); }, 0.7);
  };

  demos.board = function (board) {
    var canvas = one(board, "[data-chalk]"), pens = all(board, "[data-pen]"), hint = one(board, "[data-hint]"), ink = canvas.getContext("2d");
    var tones = { white: "#f7f5ec", gold: "#f9cf4a", mint: "#93e6c4" }, tone = tones.white, strokes = [], ratio = 1, touched = false;
    function dab(x, y, size, colour) {
      ink.fillStyle = colour;
      for (var n = 0; n < 7; n++) {
        var turn = Math.random() * 6.283, reach = Math.sqrt(Math.random()) * size;
        ink.globalAlpha = 0.16 + Math.random() * 0.42;
        var grit = (0.5 + Math.random() * 1.1) * ratio;
        ink.fillRect(x + Math.cos(turn) * reach, y + Math.sin(turn) * reach, grit, grit);
      }
      ink.globalAlpha = 0.22;
      ink.beginPath();
      ink.arc(x, y, size * 0.72, 0, 6.283);
      ink.fill();
      ink.globalAlpha = 1;
    }
    function trail(stroke, from) {
      var w = canvas.width, h = canvas.height, size = Math.max(w * 0.0034, 1.6 * ratio);
      for (var n = Math.max(from, 1); n < stroke.points.length; n++) {
        var a = stroke.points[n - 2] || stroke.points[n - 1], b = stroke.points[n - 1], c = stroke.points[n];
        var ax = (a[0] + b[0]) / 2 * w, ay = (a[1] + b[1]) / 2 * h, cx = (b[0] + c[0]) / 2 * w, cy = (b[1] + c[1]) / 2 * h;
        var length = Math.hypot(cx - ax, cy - ay), count = Math.max(Math.ceil(length / (size * 0.42)), 1);
        for (var k = 0; k < count; k++) {
          var t = k / count, s = 1 - t;
          dab(s * s * ax + 2 * s * t * b[0] * w + t * t * cx, s * s * ay + 2 * s * t * b[1] * h + t * t * cy, size, stroke.tone);
        }
      }
    }
    function fit() {
      var w = canvas.offsetWidth, h = canvas.offsetHeight;
      ratio = Math.min(devicePixelRatio || 1, 2);
      if (!w || (canvas.width === Math.round(w * ratio) && canvas.height === Math.round(h * ratio))) return;
      canvas.width = Math.round(w * ratio);
      canvas.height = Math.round(h * ratio);
      strokes.forEach(function (stroke) { trail(stroke, 1); });
    }
    function spot(e) { return [e.offsetX / canvas.offsetWidth, e.offsetY / canvas.offsetHeight]; }
    var live = null;
    canvas.addEventListener("pointerdown", function (e) {
      if (e.button) return;
      e.preventDefault();
      touched = true;
      fit();
      canvas.setPointerCapture(e.pointerId);
      hint.classList.add("is-gone");
      live = { tone: tone, points: [spot(e)], id: e.pointerId };
      strokes.push(live);
      dab(e.offsetX * ratio, e.offsetY * ratio, Math.max(canvas.width * 0.0034, 1.6 * ratio), tone);
    });
    canvas.addEventListener("pointermove", function (e) {
      if (!live || e.pointerId !== live.id) return;
      live.points.push(spot(e));
      trail(live, live.points.length - 1);
    });
    ["pointerup", "pointercancel"].forEach(function (name) { canvas.addEventListener(name, function () { live = null; }); });
    pens.forEach(function (pen) { pen.addEventListener("click", function () { tone = tones[pen.getAttribute("data-pen")]; press(pens, pen); }); });
    one(board, "[data-wipe]").addEventListener("click", function () {
      touched = true;
      strokes = [];
      ink.clearRect(0, 0, canvas.width, canvas.height);
      hint.classList.remove("is-gone");
    });
    fit();
    addEventListener("resize", fit);
    whenSeen(canvas, function () {
      fit();
      if (touched) return;
      var doodle = { tone: tones.white, points: [] }, total = 58, at = 0;
      strokes.push(doodle);
      function draw() {
        if (touched && at < total) { return; }
        for (var n = 0; n < (calm.matches ? total : 2) && at <= total; n++, at++) {
          var t = at / total;
          doodle.points.push([0.30 + t * 0.40, 0.868 - Math.sin(t * 6.6 + 0.2) * 0.036 * (0.5 + t * 0.6)]);
          trail(doodle, doodle.points.length - 1);
        }
        if (at <= total) requestAnimationFrame(draw);
      }
      setTimeout(draw, 350);
    }, 0.6);

    var face = one(board, "[data-clock]"), box = face.parentNode, go = one(board, "[data-timer]"), FULL = 300, left = FULL, end = 0, beat = 0;
    function show() { var s = Math.ceil(left); face.textContent = String(Math.floor(s / 60)).padStart(2, "0") + ":" + String(s % 60).padStart(2, "0"); }
    function halt() {
      clearInterval(beat);
      beat = 0;
      go.classList.remove("is-running");
      go.setAttribute("aria-label", go.getAttribute("data-start"));
    }
    go.addEventListener("click", function () {
      if (beat) { halt(); return; }
      if (left <= 0) left = FULL;
      box.classList.remove("is-up");
      end = performance.now() + left * 1000;
      go.classList.add("is-running");
      go.setAttribute("aria-label", go.getAttribute("data-stop"));
      beat = setInterval(function () {
        left = Math.max((end - performance.now()) / 1000, 0);
        show();
        if (!left) { halt(); box.classList.add("is-up"); }
      }, 200);
    });
    one(board, "[data-timer-reset]").addEventListener("click", function () { halt(); left = FULL; box.classList.remove("is-up"); show(); });
  };

  demos.remote = function (remote) {
    var surface = one(remote, "[data-surface]"), cursor = one(remote, "[data-cursor]"), toast = one(remote, "[data-toast]"), toggles = all(remote, "[data-menu-toggle]");
    var now = { x: 0.56, y: 0.44 }, goal = { x: 0.56, y: 0.44 }, request = 0, hush = 0;
    function place() { cursor.style.transform = "translate(" + (now.x * surface.offsetWidth).toFixed(1) + "px," + (now.y * surface.offsetHeight).toFixed(1) + "px)"; }
    function glide() {
      now.x += (goal.x - now.x) * 0.42;
      now.y += (goal.y - now.y) * 0.42;
      place();
      request = Math.abs(goal.x - now.x) + Math.abs(goal.y - now.y) > 0.0005 ? requestAnimationFrame(glide) : 0;
    }
    function point(x, y) { goal.x = clamp(x, 0, 0.985); goal.y = clamp(y, 0, 0.98); if (!request) request = requestAnimationFrame(glide); }
    function follow(e) { var box = surface.getBoundingClientRect(); point((e.clientX - box.left) / box.width, (e.clientY - box.top) / box.height); }
    function ripple(x, y) {
      var ring = document.createElement("i");
      ring.className = "ripple";
      ring.style.left = x * 100 + "%";
      ring.style.top = y * 100 + "%";
      surface.appendChild(ring);
      setTimeout(function () { ring.remove(); }, 650);
    }
    function open(value) {
      remote.classList.toggle("is-open", value);
      remote.classList.add("was-opened");
      toggles.forEach(function (b) { b.setAttribute("aria-pressed", String(value)); });
    }
    surface.addEventListener("pointermove", follow);
    surface.addEventListener("pointerdown", function (e) { follow(e); var box = surface.getBoundingClientRect(); ripple((e.clientX - box.left) / box.width, (e.clientY - box.top) / box.height); });
    toggles.forEach(function (b) { b.addEventListener("click", function () { open(!remote.classList.contains("is-open")); }); });
    function strike(key) {
      var name = key.getAttribute("data-key"), target = one(remote, "[data-spot='" + name + "']");
      open(true);
      var x = (target.offsetLeft + target.offsetWidth / 2) / surface.offsetWidth, y = (target.offsetTop + target.offsetHeight / 2) / surface.offsetHeight;
      point(x, y);
      ripple(x, y);
      [target, key].forEach(function (el) { el.classList.add("is-hit"); setTimeout(function () { el.classList.remove("is-hit"); }, 320); });
      var cap = one(key, "kbd").textContent, label = key.lastChild.textContent;
      toast.textContent = cap + "  " + label;
      toast.classList.add("is-up");
      clearTimeout(hush);
      hush = setTimeout(function () { toast.classList.remove("is-up"); }, 1100);
    }
    var keys = all(remote, "[data-key]");
    keys.forEach(function (key) { key.addEventListener("click", function () { strike(key); }); });
    surface.addEventListener("click", function (e) {
      if (!remote.classList.contains("is-open")) return;
      var hit = keys.filter(function (key) {
        var box = one(remote, "[data-spot='" + key.getAttribute("data-key") + "']").getBoundingClientRect();
        return e.clientX > box.left - 6 && e.clientX < box.right + 6 && e.clientY > box.top - 3 && e.clientY < box.bottom + 3;
      })[0];
      if (hit) strike(hit);
    });
    place();
    addEventListener("resize", place);
  };

  demos.grade = function (grade) {
    var students = all(grade, "[data-student]"), right = one(grade, "[data-right]"), rate = one(grade, "[data-rate]"), mean = one(grade, "[data-mean]"), POINTS = 5;
    function next() { return students.filter(function (s) { return !s.hasAttribute("data-mark"); })[0]; }
    function tally() {
      var marked = students.filter(function (s) { return s.hasAttribute("data-mark"); }), good = marked.filter(function (s) { return s.getAttribute("data-mark") === "o"; });
      right.textContent = good.length;
      rate.textContent = marked.length ? Math.round(good.length / marked.length * 100) + "%" : "–";
      mean.textContent = marked.length ? (good.length / marked.length * POINTS).toFixed(1) : "–";
      var up = next();
      students.forEach(function (s) { s.classList.toggle("is-next", s === up); });
    }
    function mark(student, value) {
      if (student.getAttribute("data-mark") === value) student.removeAttribute("data-mark"); else student.setAttribute("data-mark", value);
      all(student, "[data-grade]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-grade") === student.getAttribute("data-mark"))); });
      tally();
    }
    students.forEach(function (student) {
      all(student, "[data-grade]").forEach(function (b) { b.addEventListener("click", function () { mark(student, b.getAttribute("data-grade")); }); });
    });
    grade.addEventListener("keydown", function (e) {
      var value = { KeyO: "o", KeyX: "x" }[e.code] || { o: "o", x: "x" }[e.key.toLowerCase()];
      if (!value || e.metaKey || e.ctrlKey || e.altKey) return;
      e.preventDefault();
      var holder = e.target.closest("[data-student]"), student = holder || next();
      if (!student) return;
      if (holder && holder.getAttribute("data-mark") === value) return;
      mark(student, value);
    });
    tally();
  };

  demos.arena = function (arena) {
    var picks = all(arena, "[data-class]"), cells = all(arena, "[data-cell]"), say = one(arena, "[data-say]"), start = say.textContent, chosen = picks[0], turn = 0;
    var RIVALS = [6, 13, 17];
    function reach(cell) {
      var at = cells.indexOf(cell), row = Math.floor(at / 5), col = at % 5;
      return JSON.parse(chosen.getAttribute("data-reach")).map(function (step) { return [row + step[0], col + step[1]]; }).filter(function (p) { return p[0] >= 0 && p[0] < 5 && p[1] >= 0 && p[1] < 5; }).map(function (p) { return cells[p[0] * 5 + p[1]]; });
    }
    function clear() { cells.forEach(function (c) { c.classList.remove("in-reach", "is-aim", "is-struck"); }); }
    function preview(cell) {
      clear();
      cells.forEach(function (c) { c.style.setProperty("--stone", getComputedStyle(chosen).getPropertyValue("--stone")); });
      reach(cell).forEach(function (c) { c.classList.add("in-reach"); });
      if (!cell.firstChild) cell.classList.add("is-aim");
    }
    function put(cell, kind) {
      var stone = document.createElement("i");
      stone.className = "stone stone-" + kind;
      cell.appendChild(stone);
    }
    function set() {
      turn++;
      cells.forEach(function (c) { c.replaceChildren(); });
      clear();
      RIVALS.forEach(function (at) { put(cells[at], "foe"); });
      say.textContent = start;
    }
    picks.forEach(function (pick) { pick.addEventListener("click", function () { chosen = pick; press(picks, pick); clear(); }); });
    cells.forEach(function (cell) {
      cell.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse" && !cell.firstChild) preview(cell); });
      cell.addEventListener("focus", function () { if (cell.matches(":focus-visible") && !cell.firstChild) preview(cell); });
      cell.addEventListener("click", function () {
        if (cell.firstChild) return;
        preview(cell);
        cell.classList.remove("is-aim");
        put(cell, chosen.getAttribute("data-class"));
        var struck = reach(cell).filter(function (c) { return one(c, ".stone-foe"); });
        struck.forEach(function (c) { restart(c, "is-struck"); });
        var full = cells.every(function (c) { return c.firstChild; });
        say.textContent = full ? arena.getAttribute("data-full") : arena.getAttribute("data-placed").replace("{name}", chosen.textContent) + " " + arena.getAttribute("data-foe").replace("{n}", struck.length);
      });
    });
    one(arena, "[data-again]").addEventListener("click", set);
    set();
  };

  demos.dock = function (dock) {
    var links = all(dock, "a"), goals = links.map(function (a) { return document.querySelector(a.getAttribute("href")); });
    dock.addEventListener("pointermove", function (e) {
      if (!fine.matches || calm.matches) return;
      links.forEach(function (a) {
        var box = a.getBoundingClientRect(), away = Math.abs(e.clientX - box.left - box.width / 2);
        a.style.setProperty("--grow", (1 + 0.46 * Math.exp(-away * away / 4200)).toFixed(3));
      });
    });
    dock.addEventListener("pointerleave", function () { links.forEach(function (a) { a.style.setProperty("--grow", 1); }); });
    if (!("IntersectionObserver" in window)) return;
    var watcher = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        var a = links[goals.indexOf(entry.target)];
        if (entry.isIntersecting) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
      });
    }, { rootMargin: "-45% 0px -45% 0px" });
    goals.slice(1).forEach(function (goal) { watcher.observe(goal); });
  };

  demos.theater = function (theater) {
    var screen = one(theater, "[data-screen]"), still = one(theater, "[data-still]"), slot = one(theater, "[data-slot]"), enter = one(theater, "[data-enter]"), leave = one(theater, "[data-leave]"), worlds = all(theater, "[data-world]"), outside = one(theater, "[data-world-link]");
    var chosen = worlds[0], visible = true;
    function rest() { if (window.__cosmos && window.__cosmos.rest) window.__cosmos.rest(theater.classList.contains("is-live") && visible); }
    function close(focus) {
      if (!theater.classList.contains("is-live")) return;
      slot.replaceChildren();
      theater.classList.remove("is-live");
      leave.hidden = true;
      rest();
      if (focus) enter.focus();
    }
    function pick(world) {
      if (world === chosen) return;
      close(false);
      chosen = world;
      worlds.forEach(function (w) { if (w === world) w.setAttribute("aria-current", "true"); else w.removeAttribute("aria-current"); });
      var name = world.getAttribute("data-name");
      still.classList.add("is-leaving");
      still.src = one(world, "img").getAttribute("src");
      still.alt = still.getAttribute("data-alt").replace("{name}", name);
      still.decode().catch(function () {}).then(function () { requestAnimationFrame(function () { still.classList.remove("is-leaving"); }); });
      one(theater, "[data-world-meta]").textContent = world.getAttribute("data-meta");
      one(theater, "[data-world-name]").textContent = name;
      one(theater, "[data-world-desc]").textContent = world.getAttribute("data-desc");
      outside.href = world.href;
    }
    worlds.forEach(function (world) {
      world.addEventListener("click", function (e) {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
        e.preventDefault();
        pick(world);
        var box = screen.getBoundingClientRect();
        if (box.top < -box.height * 0.4) screen.scrollIntoView({ block: "center", behavior: calm.matches ? "auto" : "smooth" });
      });
    });
    enter.addEventListener("click", function () {
      var frame = document.createElement("iframe");
      frame.src = chosen.href;
      frame.title = chosen.getAttribute("data-name");
      frame.allow = "autoplay; fullscreen; gamepad";
      frame.allowFullscreen = true;
      slot.replaceChildren(frame);
      theater.classList.add("is-live");
      leave.hidden = false;
      rest();
      screen.scrollIntoView({ block: "center", behavior: calm.matches ? "auto" : "smooth" });
      frame.addEventListener("load", function () { frame.focus({ preventScroll: true }); });
    });
    leave.addEventListener("click", function () { close(true); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(true); });
    if ("IntersectionObserver" in window) new IntersectionObserver(function (entries) { visible = entries[0].isIntersecting; rest(); }, { threshold: 0.5 }).observe(screen);
  };

  demos.ledger = function (ledger) {
    var rows = all(ledger, "[data-tool-row]"), pages = all(ledger, ".shell-page");
    function light(at) {
      rows.forEach(function (row, n) {
        row.classList.toggle("is-lit", n === at);
        one(row, "h3 button").setAttribute("aria-expanded", String(n === at));
        pages[n].hidden = n !== at;
      });
    }
    rows.forEach(function (row, at) {
      row.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse") light(at); });
      row.addEventListener("click", function () { light(at); });
      one(row, "h3 button").addEventListener("focus", function () { light(at); });
    });
  };

  demos.starbot = function (button) {
    var drawing = one(button, "svg"), NS = "http://www.w3.org/2000/svg", SLICES = 9, OUTLINE = [[46, 11], [50, 6.2], [54, 11], [63, 37], [89, 46], [93.8, 50], [89, 54], [63, 63], [54, 89], [50, 93.8], [46, 89], [37, 63], [11, 54], [6.2, 50], [11, 46], [37, 37]];
    var goal = { x: 0, y: 0, w: 0 }, now = { x: 0, y: 0, w: 0 }, smile = 0, request = 0, near = false;
    function part(fill) { var p = document.createElementNS(NS, "path"); p.setAttribute("fill", fill); drawing.appendChild(p); return p; }
    var slices = [], eyes;
    for (var n = 0; n < SLICES; n++) slices.push(part(n === SLICES - 1 ? "#f3d27c" : "#cfa24a"));
    eyes = [part("#141622"), part("#141622")];
    addEventListener("pointermove", function (e) {
      if (!near) return;
      var box = drawing.getBoundingClientRect(), dx = e.clientX - box.left - box.width / 2, dy = e.clientY - box.top - box.height / 2, d = Math.hypot(dx, dy);
      if (d < 2) return;
      goal.w = d / (d + 80);
      goal.x = dx / d * goal.w;
      goal.y = dy / d * goal.w;
    }, { passive: true });
    button.addEventListener("click", function () { smile = performance.now() + 1800; if (calm.matches) { draw(performance.now()); setTimeout(function () { draw(performance.now()); }, 1850); } });
    function draw(time) {
      ["x", "y", "w"].forEach(function (k) { now[k] += (goal[k] - now[k]) * 0.16; });
      var t = calm.matches ? 1 : time / 1000, happy = time < smile, wave = 6.2832 * t, sway = 1 - 0.7 * now.w;
      var yaw = -0.30 + 0.06 * sway * Math.sin(wave / 6.1) + now.w * (now.x * 0.32 + 0.30), pitch = 0.20 + 0.035 * sway * Math.sin(wave / 4.7 + 1) + now.w * (-now.y * 0.18 - 0.10);
      var roll = 1.4 * Math.sin(wave / 5.3 + 2) * 0.01745, lift = -0.45 * (1 - Math.cos(wave / 3.4));
      if (happy) {
        var hop = (t % 0.92) / 0.92;
        lift = -12 * hop * (1 - hop);
        roll = 4.2 * Math.sin(wave / 1.84) * 0.01745;
        yaw += 0.10 * Math.sin(wave / 1.84 + 0.6);
      }
      var cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch), cr = Math.cos(roll), sr = Math.sin(roll);
      function cast(x, y, z, scale) {
        var dx = (x - 50) * (scale || 1), dy = (y - 50) * (scale || 1), rx = cy * dx + sy * z, ry = sy * sp * dx + cp * dy - cy * sp * z;
        return (50 + cr * rx - sr * ry).toFixed(2) + " " + (50 + sr * rx + cr * ry + lift).toFixed(2);
      }
      slices.forEach(function (slice, i) {
        var u = -1 + 2 * i / (SLICES - 1), scale = 1 - 0.08 * (1 - Math.sqrt(Math.max(0, 1 - u * u)));
        var q = OUTLINE.map(function (p) { return cast(p[0], p[1], u * 9.5, scale); }), path = "M" + q[0];
        for (var k = 1; k < 16; k += 2) path += "Q" + q[k] + " " + q[(k + 1) % 16];
        slice.setAttribute("d", path + "Z");
      });
      var cycle = t % 4.2, blink = cycle > 3.92 && cycle < 4.11 ? Math.sin((cycle - 3.92) / 0.19 * Math.PI) : 0, w = 6.38, h = 17.54;
      eyes.forEach(function (eye, i) {
        var x = (i ? 63.5 : 48.5) + now.x * 1.68, y = 50 + now.y * 1.22;
        if (happy) {
          eye.setAttribute("d", "M" + cast(x - 0.72 * w, y + 0.10 * h, 10.1) + "Q" + cast(x, y - 0.42 * h, 10.1) + " " + cast(x + 0.72 * w, y + 0.10 * h, 10.1));
          eye.setAttribute("fill", "none");
          eye.setAttribute("stroke", "#141622");
          eye.setAttribute("stroke-width", "3.83");
          eye.setAttribute("stroke-linecap", "round");
          return;
        }
        var open = Math.max(w * 0.38, h * (1 - blink)), shift = (h - open) * 0.18, straight = Math.max(0, (open - w) / 2), path = "";
        for (var k = 0; k < 20; k++) {
          var a = k / 20 * 6.2832, up = Math.sin(a);
          path += (k ? "L" : "M") + cast(x + Math.cos(a) * w / 2, y + shift + up * w / 2 + (up >= 0 ? straight : -straight), 10.1);
        }
        eye.setAttribute("d", path + "Z");
        eye.setAttribute("fill", "#141622");
        eye.removeAttribute("stroke");
      });
      request = near && !calm.matches && !document.hidden ? requestAnimationFrame(draw) : 0;
    }
    draw(0);
    function stir() { if (near && !request) request = requestAnimationFrame(draw); }
    if ("IntersectionObserver" in window) new IntersectionObserver(function (entries) { near = entries[0].isIntersecting; stir(); }).observe(button);
    document.addEventListener("visibilitychange", stir);
  };

  all(document, "[data-live]").forEach(function (el) { demos[el.getAttribute("data-live")](el); });
})();
