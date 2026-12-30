(function () {
  var root = document.documentElement;
  var script = document.currentScript;
  var stage = (script && script.getAttribute("data-stage")) || "home";
  var calm = matchMedia("(prefers-reduced-motion: reduce)");
  var MOTION_KEY = "207studio-motion";

  var NOISE = [
    "float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }",
    "float noise(vec2 p) {",
    "  vec2 i = floor(p), f = fract(p);",
    "  f = f * f * (3.0 - 2.0 * f);",
    "  return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);",
    "}",
    "float fbm(vec2 p) {",
    "  float sum = 0.0, amp = 0.5;",
    "  for (int i = 0; i < 5; i++) { sum += amp * noise(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 3.1; amp *= 0.5; }",
    "  return sum;",
    "}"
  ].join("\n");

  var QUAD = "attribute vec2 corner; varying vec2 spot; void main() { spot = corner * 0.5 + 0.5; gl_Position = vec4(corner, 0.0, 1.0); }";

  var VISTA = [
    "precision highp float;",
    "uniform vec2 size;",
    "uniform float time, horizon, glide, altitude, yaw, day, dune, veil, gust, ceiling;",
    "uniform vec4 planet;",
    "uniform vec2 sun, moonSpot;",
    "uniform vec4 nebula;",
    NOISE,
    "const float FAR = 95.0;",
    "const float LENS = 1.15;",
    "float crest(float phase, float lean) {",
    "  float t = fract(phase);",
    "  float r = min(t / lean, (1.0 - t) / (1.0 - lean));",
    "  return r * r * (1.55 - 0.55 * r);",
    "}",
    "float terrain(vec2 p) {",
    "  float bend = noise(p * vec2(0.05, 0.075)) * 1.25;",
    "  float valley = smoothstep(0.8, 11.0, abs(p.x + 1.6 * sin(p.y * 0.05)));",
    "  float tall = crest(p.x * 0.074 + p.y * 0.031 + bend, 0.66) * mix(0.62, 3.3, valley) * (0.5 + 0.7 * noise(p * 0.06 + 3.0));",
    "  float low = crest(p.x * 0.19 - p.y * 0.052 + noise(p * 0.12 + 7.0) * 1.1, 0.62);",
    "  return tall + low * 0.34;",
    "}",
    "vec3 slope(vec2 p, float reach) {",
    "  float e = 0.012 + reach * 0.0022;",
    "  float h = terrain(p);",
    "  return normalize(vec3(h - terrain(p + vec2(e, 0.0)), e, h - terrain(p + vec2(0.0, e))));",
    "}",
    "float shadow(vec3 p, vec3 light) {",
    "  float open = 1.0, t = 0.12;",
    "  for (int i = 0; i < 12; i++) {",
    "    vec3 q = p + light * t;",
    "    open = min(open, 9.0 * (q.y - terrain(q.xz)) / t);",
    "    if (open < 0.0) break;",
    "    t *= 1.5;",
    "  }",
    "  return smoothstep(0.0, 1.0, clamp(open, 0.0, 1.0));",
    "}",
    "void main() {",
    "  vec2 p = (gl_FragCoord.xy - 0.5 * size) / size.y;",
    "  vec2 heart = planet.xy;",
    "  float radius = planet.z;",
    "  vec2 toSun = vec2(cos(sun.x), sin(sun.x));",
    "  vec2 sunAt = heart + toSun * radius;",
    "  vec2 fromSun = p - sunAt;",
    "  float sunNear = exp(-abs(fromSun.x) * 1.7);",

    "  float up = clamp((p.y - horizon) * 1.2, 0.0, 1.0);",
    "  vec3 nightSky = mix(vec3(0.030, 0.036, 0.078), vec3(0.010, 0.012, 0.024), smoothstep(0.0, 0.75, up));",
    "  float band = exp(-pow((p.y - 0.13 - p.x * 0.34) * 2.6, 2.0));",
    "  vec2 drift = p * 2.3 + vec2(glide * 0.006, 0.0);",
    "  float cloud = fbm(drift + fbm(drift * 1.7 + 4.0) * 1.3);",
    "  float dust = fbm(drift * 2.4 + 9.0);",
    "  nightSky += nebula.rgb * nebula.a * (0.18 + band) * smoothstep(0.32, 0.95, cloud) * 0.95;",
    "  nightSky += vec3(0.30, 0.17, 0.07) * nebula.a * band * band * smoothstep(0.42, 0.95, cloud * 0.6 + dust * 0.55) * 0.55;",
    "  vec3 daySky = mix(vec3(0.985, 0.905, 0.770), vec3(0.965, 0.932, 0.876), smoothstep(0.0, 0.62, up));",
    "  daySky += vec3(0.030, 0.014, -0.012) * (cloud - 0.5);",
    "  vec3 color = mix(nightSky, daySky, day);",
    "  float cover = day;",

    "  vec2 q = p - heart;",
    "  float d = length(q);",
    "  float edge = 1.5 / size.y;",
    "  float disc = smoothstep(0.0, -2.0 * edge, d - radius);",
    "  float facing = clamp(dot(q / max(d, 0.0001), toSun) * 0.5 + 0.5, 0.0, 1.0);",
    "  float beam = pow(facing, 3.0 + 26.0 * smoothstep(0.5, 1.6, radius));",
    "  if (d < radius) {",
    "    float bulge = sqrt(max(radius * radius - d * d, 0.0)) / radius;",
    "    vec3 n = vec3(q / radius, bulge);",
    "    float lit = smoothstep(0.0, 0.95, dot(n.xy, toSun) - mix(0.62, 3.0, smoothstep(0.42, 1.2, radius)) * bulge);",
    "    float bands = fbm(vec2(q.x * 2.2 / radius + 3.0, q.y * 9.0 / radius) + fbm(q * 3.0 / radius) * 1.5);",
    "    vec3 rock = mix(vec3(0.34, 0.155, 0.060), vec3(0.95, 0.62, 0.30), bands);",
    "    vec3 body = vec3(0.010, 0.011, 0.020) + rock * lit * 1.35 * planet.w;",
    "    float inner = exp((d - radius) * 30.0);",
    "    body += vec3(1.0, 0.56, 0.20) * inner * beam * 0.50 * planet.w;",
    "    vec3 pale = daySky * mix(vec3(0.955, 0.915, 0.850), vec3(1.0, 0.975, 0.935), bands);",
    "    color = mix(color, mix(body, pale, day), disc);",
    "    cover = max(cover, disc);",
    "  }",
    "  float air = max(d - radius, 0.0);",
    "  vec3 halo = vec3(1.0, 0.86, 0.62) * exp(-air * 120.0) * 0.95;",
    "  halo += vec3(1.0, 0.55, 0.19) * exp(-air * 26.0) * 0.50;",
    "  halo += vec3(0.62, 0.21, 0.09) * exp(-air * 7.5) * 0.30;",
    "  halo += vec3(0.10, 0.13, 0.36) * exp(-air * 3.0) * 0.20;",
    "  color += halo * (0.07 + 0.93 * beam) * planet.w * (1.0 - disc) * (1.0 - day);",
    "  color += vec3(1.0, 0.98, 0.92) * exp(-air * 30.0) * (0.25 + 0.75 * beam) * (1.0 - disc) * day * 0.11;",
    "  cover = max(cover, clamp(exp(-air * 26.0) * beam * planet.w, 0.0, 1.0));",

    "  float flare = length(fromSun);",
    "  vec3 blaze = vec3(1.0, 0.90, 0.72) * 0.0052 / (flare * flare * 7.0 + 0.0036);",
    "  blaze += vec3(1.0, 0.62, 0.28) * exp(-flare * 7.0) * 0.42;",
    "  blaze += vec3(1.0, 0.70, 0.40) * exp(-abs(fromSun.y) * 230.0) * exp(-abs(fromSun.x) * 3.1) * 0.42;",
    "  color += blaze * sun.y * mix(1.0, 0.22, day);",

    "  float ring = abs(length(q * vec2(1.0, 1.0 + 0.05 * sin(sun.x))) - radius * 1.085 - 0.012);",
    "  float ringLight = smoothstep(edge * 1.1, 0.0, ring) * pow(facing, 5.0);",
    "  color += mix(vec3(0.85, 0.66, 0.38), vec3(-0.22, -0.26, -0.32), day) * ringLight * 0.30;",

    "  vec2 moonAt = moonSpot * vec2(size.x / size.y, 1.0);",
    "  vec2 m = p - moonAt;",
    "  float moonSize = 0.021;",
    "  float md = length(m);",
    "  if (dune > 0.01 && md < moonSize * 1.2) {",
    "    vec3 mn = vec3(m / moonSize, sqrt(max(1.0 - dot(m, m) / (moonSize * moonSize), 0.0)));",
    "    float mlit = smoothstep(-0.05, 0.7, dot(mn, normalize(vec3(0.78, -0.42, 0.22))));",
    "    float mdisc = smoothstep(edge, -edge, md - moonSize) * dune;",
    "    vec3 moon = vec3(0.90, 0.83, 0.72) * mlit * (0.72 + 0.5 * noise(m * 190.0)) + vec3(0.014, 0.016, 0.028);",
    "    color = mix(color, mix(moon, daySky * (1.0 - 0.10 * mlit), day), mdisc);",
    "    cover = max(cover, mdisc);",
    "  }",

    "  if (dune > 0.004 && p.y < horizon + 0.30) {",
    "    vec3 eye = vec3(0.0, altitude, glide);",
    "    vec3 ray = normalize(vec3(p.x, p.y - horizon, LENS));",
    "    float c = cos(yaw), s = sin(yaw);",
    "    ray.xz = mat2(c, -s, s, c) * ray.xz;",
    "    float t = 0.4, before = 0.4, gap = 1.0, wisp = 10.0;",
    "    bool hit = false;",
    "    for (int i = 0; i < 150; i++) {",
    "      vec3 at = eye + ray * t;",
    "      gap = at.y - terrain(at.xz);",
    "      if (gap < 0.0008 * t) { hit = true; break; }",
    "      wisp = min(wisp, gap / (0.6 + t * 0.10));",
    "      before = t;",
    "      t += max(gap * 0.55, 0.008 + t * 0.0021);",
    "      if (t > FAR || (ray.y > 0.0 && at.y > 4.6)) break;",
    "    }",
    "    vec3 nightHaze = mix(vec3(0.052, 0.040, 0.052), vec3(0.62, 0.30, 0.115), sunNear * (0.35 + 0.65 * planet.w));",
    "    vec3 dayHaze = vec3(0.985, 0.900, 0.760);",
    "    vec3 haze = mix(nightHaze, dayHaze, day);",
    "    float gustLine = noise(vec2(p.x * 7.0 - time * (0.9 + gust * 2.2), p.y * 26.0 + time * 0.12));",
    "    if (!hit && ray.y < 0.0) { hit = true; before = t; }",
    "    if (hit) {",
    "      for (int i = 0; i < 5; i++) {",
    "        float mid = 0.5 * (before + t);",
    "        vec3 at = eye + ray * mid;",
    "        if (at.y < terrain(at.xz)) t = mid; else before = mid;",
    "      }",
    "      vec3 at = eye + ray * t;",
    "      vec3 n = slope(at.xz, t);",
    "      float ripple = sin((at.x * 0.86 + at.z * 0.42) * 21.0 + noise(at.xz * 1.6) * 7.0 + noise(at.xz * 0.5) * 9.0);",
    "      float fine = noise(at.xz * vec2(46.0, 40.0)) - 0.5;",
    "      float close = exp(-t * 0.17);",
    "      n = normalize(n + vec3(ripple * 0.17 + fine * 0.18, 0.0, ripple * 0.08 + fine * 0.14) * close);",
    "      vec3 light = normalize(mix(vec3(0.86, 0.27, 0.46), vec3(0.74, 0.52, -0.16), day));",
    "      float sunlit = shadow(at + vec3(0.0, 0.02, 0.0), light);",
    "      float key = max(dot(n, light), 0.0) * sunlit;",
    "      float graze = pow(1.0 - max(dot(n, -ray), 0.0), 4.0);",
    "      vec3 grain = mix(vec3(0.80, 0.50, 0.24), vec3(0.94, 0.66, 0.36), noise(at.xz * 0.33 + 2.0));",
    "      vec3 lit = grain * vec3(1.62, 1.12, 0.70) * key;",
    "      lit += grain * mix(vec3(0.050, 0.062, 0.135), vec3(0.090, 0.070, 0.095), n.y);",
    "      lit += vec3(1.0, 0.54, 0.20) * graze * 0.34 * (0.25 + 0.75 * sunNear) * (0.35 + 0.65 * sunlit);",
    "      float glint = step(0.9965, hash(floor(at.xz * 90.0))) * close * key;",
    "      lit += vec3(1.0, 0.84, 0.56) * glint * 0.7;",
    "      vec3 dayGrain = mix(vec3(0.905, 0.690, 0.445), vec3(0.965, 0.775, 0.540), noise(at.xz * 0.33 + 2.0));",
    "      vec3 noon = dayGrain * (vec3(0.70, 0.665, 0.69) + vec3(0.50, 0.42, 0.29) * key);",
    "      vec3 ground = mix(lit, noon, day);",
    "      float sheet = noise(vec2(at.x * 0.55 - time * (1.5 + gust * 3.0), at.z * 3.4 + noise(at.xz * 0.7) * 2.0));",
    "      sheet *= noise(vec2(at.x * 0.16 - time * 0.45, at.z * 0.4 + 5.0));",
    "      sheet = smoothstep(0.34, 0.78, sheet) * (0.30 + gust * 0.65);",
    "      ground = mix(ground, mix(vec3(0.98, 0.62, 0.30) * (0.16 + 0.84 * sunlit), vec3(1.0, 0.90, 0.74), day), sheet * 0.52);",
    "      float far = 1.0 - exp(-pow(t * 0.026, 1.45));",
    "      ground = mix(ground, haze, far);",
    "      color = mix(color, ground * mix(dune, 1.0, day), mix(1.0, clamp(dune * 1.6, 0.0, 1.0), day));",
    "      cover = 1.0;",
    "    } else {",
    "      float spray = exp(-wisp * 34.0) * smoothstep(0.30, 0.85, gustLine) * (0.55 + gust);",
    "      float low = exp(-max(p.y - horizon, 0.0) * 34.0);",
    "      vec3 mist = haze * (low * 0.72 + spray * 0.85) * dune;",
    "      color = mix(color + mist, mix(color, haze, clamp((low + spray * 0.8) * dune, 0.0, 1.0)), day);",
    "      cover = max(cover, clamp(low + spray, 0.0, 1.0) * dune);",
    "    }",
    "  }",

    "  vec3 film = color * (2.51 * color + 0.03) / (color * (2.43 * color + 0.59) + 0.14);",
    "  vec3 dusk = mix(color, film, 0.62) * veil;",
    "  dusk /= 1.0 + max(dusk.r, max(dusk.g, dusk.b)) * ceiling;",
    "  color = mix(dusk, mix(vec3(0.965, 0.932, 0.876), color, veil), day);",
    "  color += (hash(gl_FragCoord.xy + fract(time)) - 0.5) / 190.0;",
    "  gl_FragColor = vec4(clamp(color, 0.0, 1.0), clamp(cover, 0.0, 1.0));",
    "}"
  ].join("\n");

  var PRINT = [
    "precision mediump float;",
    "varying vec2 spot;",
    "uniform sampler2D frame;",
    "uniform vec2 grid;",
    "float glow(vec4 c) { return dot(c.rgb, vec3(0.299, 0.587, 0.114)); }",
    "void main() {",
    "  vec4 mid = texture2D(frame, spot);",
    "  float nw = glow(texture2D(frame, spot + vec2(-1.0, 1.0) / grid)), ne = glow(texture2D(frame, spot + vec2(1.0, 1.0) / grid));",
    "  float sw = glow(texture2D(frame, spot + vec2(-1.0, -1.0) / grid)), se = glow(texture2D(frame, spot + vec2(1.0, -1.0) / grid));",
    "  float m = glow(mid);",
    "  float low = min(m, min(min(nw, ne), min(sw, se))), high = max(m, max(max(nw, ne), max(sw, se)));",
    "  vec2 along = vec2((sw + se) - (nw + ne), (nw + sw) - (ne + se));",
    "  float ease = max((nw + ne + sw + se) * 0.03125, 0.0078);",
    "  along = clamp(along / (min(abs(along.x), abs(along.y)) + ease), -8.0, 8.0) / grid;",
    "  vec4 tight = 0.5 * (texture2D(frame, spot + along * (1.0 / 3.0 - 0.5)) + texture2D(frame, spot + along * (2.0 / 3.0 - 0.5)));",
    "  vec4 wide = tight * 0.5 + 0.25 * (texture2D(frame, spot - along * 0.5) + texture2D(frame, spot + along * 0.5));",
    "  float g = glow(wide);",
    "  gl_FragColor = g < low || g > high ? tight : wide;",
    "}"
  ].join("\n");

  var MOTE = [
    "attribute vec4 place;",
    "attribute vec4 tone;",
    "attribute float turn;",
    "uniform vec2 size;",
    "varying vec4 shade;",
    "varying vec3 shape;",
    "void main() {",
    "  gl_Position = vec4(place.xy / size * 2.0 - 1.0, 0.0, 1.0);",
    "  float span = place.z + place.w;",
    "  gl_PointSize = span + 2.0;",
    "  shade = tone;",
    "  shape = vec3(turn, place.z / (span + 2.0), place.w / (span + 2.0));",
    "}"
  ].join("\n");

  var GLOW = [
    "precision mediump float;",
    "uniform float solid;",
    "varying vec4 shade;",
    "varying vec3 shape;",
    "void main() {",
    "  vec2 p = gl_PointCoord - 0.5;",
    "  float c = cos(shape.x), s = sin(shape.x);",
    "  p = vec2(c * p.x - s * p.y, s * p.x + c * p.y);",
    "  float tail = shape.z > 0.01 ? smoothstep(-0.5, 0.42, p.x / max(shape.z + shape.y, 0.01)) : 1.0;",
    "  p.x = max(abs(p.x) - shape.z * 0.5, 0.0);",
    "  float r = length(p) / max(shape.y * 0.5, 0.001);",
    "  float a = shade.a * tail * exp(-r * r * 2.6) * step(r, 1.5);",
    "  gl_FragColor = vec4(shade.rgb * a, a * solid);",
    "}"
  ].join("\n");

  var SCENES = {
    horizon: { horizon: -0.285, altitude: 2.0, x: 0.0, top: -0.115, radius: 1.42, glow: 1.0, angle: 1.335, sun: 1.0, dune: 1.0, veil: 1.0, haze: 0.60, tint: [0.16, 0.21, 0.52], sand: 1.0, stars: 1.0, cap: 0.0, orbit: 0 },
    chamber: { horizon: -0.86, altitude: 4.2, x: 0.0, top: -0.385, radius: 2.1, glow: 0.62, angle: 1.62, sun: 0.30, dune: 0.0, veil: 0.80, haze: 0.42, tint: [0.10, 0.20, 0.58], sand: 0.22, stars: 0.8, cap: 1.1, orbit: 100 },
    fleet: { horizon: -1.10, altitude: 5.0, x: 0.70, top: 0.40, radius: 0.44, glow: 0.66, angle: 2.35, sun: 0.22, dune: 0.0, veil: 0.78, haze: 1.15, tint: [0.22, 0.19, 0.60], sand: 0.10, stars: 1.25, cap: 1.5, orbit: 408 },
    worlds: { horizon: -1.10, altitude: 5.0, x: -0.78, top: 0.18, radius: 0.92, glow: 0.62, angle: 0.62, sun: 0.26, dune: 0.0, veil: 0.76, haze: 0.85, tint: [0.09, 0.32, 0.42], sand: 0.12, stars: 1.0, cap: 1.7, orbit: 2000 },
    core: { horizon: -1.00, altitude: 5.0, x: 0.10, top: -0.44, radius: 2.8, glow: 0.45, angle: 1.50, sun: 0.10, dune: 0.0, veil: 0.80, haze: 1.05, tint: [0.34, 0.17, 0.50], sand: 0.06, stars: 1.35, cap: 1.6, orbit: 35786 },
    landing: { horizon: -0.20, altitude: 2.3, x: 0.0, top: 0.005, radius: 1.30, glow: 1.15, angle: 1.70, sun: 1.2, dune: 1.0, veil: 0.92, haze: 0.70, tint: [0.24, 0.17, 0.46], sand: 1.0, stars: 0.9, cap: 0.0, orbit: 0 },
    approach: { horizon: -0.40, altitude: 2.1, x: 0.0, top: -0.265, radius: 1.60, glow: 0.90, angle: 1.32, sun: 0.80, dune: 1.0, veil: 0.94, haze: 0.62, tint: [0.16, 0.21, 0.52], sand: 0.8, stars: 0.9, cap: 0.45, orbit: 0 },
    drift: { horizon: -1.00, altitude: 4.4, x: 0.0, top: -0.47, radius: 2.4, glow: 0.40, angle: 1.62, sun: 0.0, dune: 0.0, veil: 0.70, haze: 0.62, tint: [0.12, 0.17, 0.46], sand: 0.10, stars: 0.8, cap: 1.6, orbit: 408 }
  };

  function mix(a, b, t) { return a + (b - a) * t; }
  function clamp(v, lo, hi) { return Math.min(Math.max(v, lo), hi); }
  function ease(t) { t = clamp(t, 0, 1); return t * t * t * (t * (t * 6 - 15) + 10); }
  function approach(from, to, rate, dt) { return to + (from - to) * Math.exp(-rate * dt); }
  function blend(a, b, t) {
    var out = {}, dim = b.cap > a.cap ? Math.min(t * 3, 1) : Math.max(t * 3 - 2, 0);
    Object.keys(a).forEach(function (key) {
      out[key] = key === "tint" ? a.tint.map(function (v, i) { return mix(v, b.tint[i], t); }) : mix(a[key], b[key], t);
    });
    out.cap = mix(a.cap, b.cap, dim);
    return out;
  }

  var canvas = document.createElement("canvas");
  canvas.className = "cosmos";
  canvas.setAttribute("aria-hidden", "true");
  var options = { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: "high-performance", failIfMajorPerformanceCaveat: true };
  var gl = canvas.getContext("webgl", options), slow = false;
  if (!gl) {
    options.failIfMajorPerformanceCaveat = false;
    canvas = canvas.cloneNode(false);
    gl = canvas.getContext("webgl", options);
    slow = true;
  }
  if (!gl || !gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT).precision) return;

  function build(vertex, fragment) {
    var program = gl.createProgram();
    [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]].forEach(function (part) {
      var shader = gl.createShader(part[0]);
      gl.shaderSource(shader, part[1]);
      gl.compileShader(shader);
      gl.attachShader(program, shader);
    });
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      if (!gl.isContextLost()) console.error(gl.getProgramInfoLog(program), gl.getAttachedShaders(program).map(function (s) { return gl.getShaderInfoLog(s); }).join("\n"));
      return null;
    }
    var spots = { program: program };
    for (var i = gl.getProgramParameter(program, gl.ACTIVE_UNIFORMS) - 1; i >= 0; i--) {
      var name = gl.getActiveUniform(program, i).name;
      spots[name] = gl.getUniformLocation(program, name);
    }
    return spots;
  }

  var MOTE_FLOATS = 9;
  var small = Math.min(innerWidth, innerHeight) < 600;
  var STAR_COUNT = small ? 1100 : 3000;
  var FLYER_COUNT = small ? 260 : 620;
  var SAND_COUNT = small ? 700 : 2400;
  var motes = new Float32Array((STAR_COUNT + FLYER_COUNT + SAND_COUNT) * MOTE_FLOATS);
  var vista, print, mote, quad, cloud, frame, texture, pointLimit;

  function setUp() {
    vista = build(QUAD, VISTA);
    print = build(QUAD, PRINT);
    mote = build(MOTE, GLOW);
    if (!vista || !print || !mote) return false;
    quad = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, quad);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    cloud = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, cloud);
    gl.bufferData(gl.ARRAY_BUFFER, motes.byteLength, gl.DYNAMIC_DRAW);
    texture = gl.createTexture();
    frame = gl.createFramebuffer();
    pointLimit = Math.min(gl.getParameter(gl.ALIASED_POINT_SIZE_RANGE)[1], 420);
    return true;
  }
  if (!setUp()) return;

  var STAR_TONES = [[0.80, 0.87, 1.0], [0.62, 0.74, 1.0], [1.0, 0.95, 0.86], [1.0, 0.82, 0.52]];
  function starTone() {
    var roll = Math.random();
    return STAR_TONES[roll < 0.46 ? 0 : roll < 0.62 ? 1 : roll < 0.86 ? 2 : 3];
  }
  var stars = [], flyers = [], grains = [], i;
  for (i = 0; i < STAR_COUNT; i++) {
    var inBand = Math.random() < 0.42, along = Math.random() * 2.6 - 1.3;
    stars.push({
      x: along,
      y: inBand ? 0.13 + along * 0.34 + (Math.random() + Math.random() + Math.random() - 1.5) * 0.30 : Math.random() * 1.3 - 0.65,
      light: Math.pow(Math.random(), 3.0) * 0.95 + 0.17,
      beat: Math.random() * 6.28,
      pace: 0.5 + Math.random() * 1.9,
      tone: starTone()
    });
  }
  for (i = 0; i < FLYER_COUNT; i++) flyers.push({ x: Math.random() * 6 - 3, y: Math.random() * 4 - 2, z: Math.random() * 3 + 0.05, tone: starTone() });
  function seed(grain, anywhere) {
    var depth = Math.pow(Math.random(), 1.7);
    grain.depth = depth;
    grain.x = anywhere ? Math.random() : -0.04;
    grain.lift = Math.pow(Math.random(), 1.9);
    grain.vx = 0;
    grain.vy = 0;
    grain.beat = Math.random() * 6.28;
    grain.light = 0.2 + Math.random() * 0.8;
    grain.trail = Math.pow(Math.random(), 2.2);
    grain.y = null;
    return grain;
  }
  for (i = 0; i < SAND_COUNT; i++) grains.push(seed({}, true));

  var width = 0, height = 0, density = 1, quality = 1, frameWidth = 0, frameHeight = 0, marks = [];
  var paused = false;
  try { paused = localStorage.getItem(MOTION_KEY) === "still"; } catch (e) {}
  function mode() { return stage === "read" ? "backdrop" : slow || calm.matches ? "still" : paused ? "paused" : "live"; }
  function fixedView() { return mode() === "backdrop" || mode() === "still"; }

  function survey() {
    if (stage !== "home") {
      marks = [{ scene: "approach", top: 0 }, { scene: "drift", top: height, span: height * 0.62 }];
      return;
    }
    marks = [].map.call(document.querySelectorAll("[data-scene]"), function (el) {
      return { scene: el.getAttribute("data-scene"), top: el.getBoundingClientRect().top + scrollY, el: el };
    });
  }

  function fit() {
    var box = canvas.getBoundingClientRect();
    width = Math.max(Math.round(box.width), 1);
    height = Math.max(Math.round(box.height), 1);
    density = Math.min(devicePixelRatio || 1, 2);
    canvas.width = Math.round(width * density);
    canvas.height = Math.round(height * density);
    size();
    survey();
  }

  function size() {
    var base = fixedView() ? density : Math.min(density, 1.35);
    frameWidth = Math.max(Math.round(width * base * quality), 2);
    frameHeight = Math.max(Math.round(height * base * quality), 2);
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, frameWidth, frameHeight, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.bindFramebuffer(gl.FRAMEBUFFER, frame);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, texture, 0);
  }

  var clock = 0, glide = 0, seen = scrollY, speed = 0, warp = 0, holding = false, pulseUntil = 0;
  var day = root.getAttribute("data-look") === "paper" ? 1 : 0;
  var pointer = { x: 0.5, y: 0.5, vx: 0, vy: 0, wake: 0, panX: 0, panY: 0 };

  function sceneAt(scroll) {
    if (!marks.length) return SCENES.horizon;
    var now = SCENES[marks[0].scene];
    for (var n = 1; n < marks.length; n++) {
      var t = ease((scroll + height - marks[n].top) / (marks[n].span || height));
      if (t > 0) now = blend(now, SCENES[marks[n].scene], t);
    }
    return now;
  }

  var used = 0;
  function put(x, y, core, streak, r, g, b, a, angle) {
    if (a < 0.004) return;
    var at = used * MOTE_FLOATS;
    motes[at] = x * density;
    motes[at + 1] = y * density;
    motes[at + 2] = core * density;
    motes[at + 3] = Math.min(streak * density, pointLimit - core * density - 2);
    motes[at + 4] = r;
    motes[at + 5] = g;
    motes[at + 6] = b;
    motes[at + 7] = a;
    motes[at + 8] = angle;
    used++;
  }

  function traceStars(view, dt) {
    var night = (1 - day) * view.stars * mix(1, view.veil, 0.5), aspect = width / height;
    if (night < 0.01) return;
    var panX = pointer.panX * 0.012, panY = pointer.panY * 0.010, turn = clock * 0.0011;
    var c = Math.cos(turn), s = Math.sin(turn), lift = (view.horizon - SCENES.horizon.horizon) * 0.06;
    stars.forEach(function (star) {
      var x = star.x * c - star.y * s, y = star.x * s + star.y * c;
      var px = ((x + panX) / aspect + 0.5) * width, py = (y + panY + lift + 0.5) * height;
      if (px < -4 || px > width + 4 || py < -4 || py > height + 4) return;
      var twinkle = 0.78 + 0.22 * Math.sin(clock * star.pace + star.beat);
      put(px, py, 1.25 + star.light * 2.1, 0, star.tone[0], star.tone[1], star.tone[2], Math.min(star.light * twinkle * night, 1), 0);
    });
    var travel = (0.035 + Math.min(Math.abs(speed) * 0.00042, 1.5) + warp * 2.1) * (speed < -40 ? -1 : 1);
    var focusX = pointer.panX * 0.05, focusY = 0.10 + pointer.panY * 0.04;
    flyers.forEach(function (star) {
      star.z -= travel * dt;
      if (star.z < 0.05) { star.z += 3; star.x = Math.random() * 6 - 3; star.y = Math.random() * 4 - 2; }
      if (star.z > 3.05) star.z -= 3;
      var x = star.x / star.z * 0.5, y = star.y / star.z * 0.5;
      if (Math.abs(x) > aspect || Math.abs(y) > 1) return;
      var fade = Math.min((3.05 - star.z) * 1.4, 1), near = 1 / (0.35 + star.z);
      var streak = Math.hypot(x, y) * Math.abs(travel) * 0.034 / star.z * height;
      put(((x + focusX) / aspect + 0.5) * width, (y + focusY + 0.5) * height, 0.8 + near * 1.15, streak < 1.5 ? 0 : streak, star.tone[0], star.tone[1], star.tone[2], fade * Math.min(near * 0.62, 0.95) * night, Math.atan2(y, x));
    });
  }

  function traceSand(view, dt) {
    var amount = view.sand * (1 + warp * 0.6);
    if (amount < 0.02) return;
    var blow = 0.055 + warp * 0.55 + Math.min(Math.abs(speed) * 0.00005, 0.16);
    var floor = clamp(view.horizon + 0.5, -0.1, 0.6), aspect = width / height, count = Math.round(SAND_COUNT * clamp(amount, 0.12, 1));
    for (var n = 0; n < count; n++) {
      var g = grains[n], near = 0.35 + g.depth * 1.5;
      if (g.y === null) g.y = mix(-0.02, floor + 0.05 + g.lift * 0.42, Math.random());
      var swirl = Math.sin(g.x * 9 + clock * 0.42 + g.beat) + Math.sin(g.y * 13 - clock * 0.31 + g.beat * 1.7);
      var aimX = blow * near * (0.75 + 0.35 * Math.sin(clock * 0.23 + g.y * 5)), aimY = swirl * 0.0085 * near + warp * 0.03 * Math.sin(g.beat);
      var dx = (g.x - pointer.x) * aspect, dy = g.y - pointer.y, reach = Math.exp(-(dx * dx + dy * dy) * 34) * pointer.wake;
      aimX += (pointer.vx * 0.55 - dy * 1.5 * Math.sign(pointer.vx || 1)) * reach;
      aimY += (pointer.vy * 0.55 + dx * 1.5 * Math.sign(pointer.vx || 1)) * reach;
      g.vx = approach(g.vx, aimX, 3.2, dt);
      g.vy = approach(g.vy, aimY, 3.2, dt);
      g.x += g.vx * dt;
      g.y += g.vy * dt;
      if (g.x > 1.05 || g.x < -0.08 || g.y < -0.08 || g.y > 1.08) { seed(g, false); continue; }
      var height01 = clamp((floor + 0.46 - g.y) / 0.42, 0, 1);
      var flicker = 0.6 + 0.4 * Math.sin(clock * (1.1 + near) + g.beat);
      var alpha = g.light * flicker * height01 * Math.min(amount * 1.4, 1) * mix(0.66, 0.46, day) * mix(1, 0.5, g.depth);
      var pace = Math.hypot(g.vx * width, g.vy * height), core = 0.85 + g.depth * g.depth * g.depth * 2.1;
      put(g.x * width, g.y * height, core, Math.min(pace * (0.012 + 0.17 * g.trail), 90), mix(1.0, 0.70, day), mix(0.74, 0.42, day), mix(0.40, 0.13, day), alpha, Math.atan2(g.vy * height, g.vx * width));
    }
  }

  function drawMotes(from, count, solid) {
    if (!count) return;
    gl.useProgram(mote.program);
    gl.uniform2f(mote.size, canvas.width, canvas.height);
    gl.uniform1f(mote.solid, solid);
    gl.bindBuffer(gl.ARRAY_BUFFER, cloud);
    [["place", 4, 0], ["tone", 4, 16], ["turn", 1, 32]].forEach(function (part) {
      var spot = gl.getAttribLocation(mote.program, part[0]);
      gl.enableVertexAttribArray(spot);
      gl.vertexAttribPointer(spot, part[1], gl.FLOAT, false, MOTE_FLOATS * 4, part[2]);
    });
    gl.drawArrays(gl.POINTS, from, count);
    gl.disableVertexAttribArray(gl.getAttribLocation(mote.program, "tone"));
    gl.disableVertexAttribArray(gl.getAttribLocation(mote.program, "turn"));
  }

  function fill(program) {
    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, quad);
    var spot = gl.getAttribLocation(program, "corner");
    gl.enableVertexAttribArray(spot);
    gl.vertexAttribPointer(spot, 2, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }

  function paint(view, dt) {
    var aspect = width / height, radius = view.radius * clamp(aspect / 1.6, 0.52, 1.25), panX = pointer.panX, panY = pointer.panY;
    gl.bindFramebuffer(gl.FRAMEBUFFER, frame);
    gl.viewport(0, 0, frameWidth, frameHeight);
    gl.disable(gl.BLEND);
    gl.useProgram(vista.program);
    gl.uniform2f(vista.size, frameWidth, frameHeight);
    gl.uniform1f(vista.time, clock % 4000);
    gl.uniform1f(vista.horizon, mix(view.horizon, Math.max(view.horizon, -0.36), day) + panY * 0.010);
    gl.uniform1f(vista.glide, glide % 6000);
    gl.uniform1f(vista.altitude, mix(view.altitude, Math.min(view.altitude, 2.2), day));
    gl.uniform1f(vista.yaw, panX * 0.030);
    gl.uniform1f(vista.day, day);
    gl.uniform1f(vista.dune, view.dune);
    gl.uniform1f(vista.veil, mix(view.veil, clamp(1 - view.cap * 0.42, 0.42, 1), day));
    gl.uniform1f(vista.ceiling, view.cap * (aspect < 0.8 ? mix(1, 2.4, clamp((view.cap - 0.45) * 2, 0, 1)) : 1));
    gl.uniform1f(vista.gust, clamp(warp + Math.abs(speed) * 0.0001, 0, 1));
    gl.uniform4f(vista.planet, view.x * clamp(aspect / 1.6, 0.4, 1.3) - panX * 0.010, view.top - radius + panY * 0.006, radius, view.glow);
    gl.uniform2f(vista.sun, view.angle + (1.6 - clamp(aspect, 0.4, 1.6)) * 0.08, view.sun * (1 + warp * 0.5));
    if (aspect < 0.8) gl.uniform2f(vista.moonSpot, 0.375, 0.355);
    else if (stage === "home") gl.uniform2f(vista.moonSpot, -0.425, 0.105);
    else gl.uniform2f(vista.moonSpot, 0.44, 0.33);
    gl.uniform4f(vista.nebula, view.tint[0], view.tint[1], view.tint[2], view.haze);
    fill(vista.program);

    used = 0;
    traceStars(view, dt);
    var starCount = used;
    traceSand(view, dt);
    gl.bindBuffer(gl.ARRAY_BUFFER, cloud);
    gl.bufferSubData(gl.ARRAY_BUFFER, 0, motes.subarray(0, used * MOTE_FLOATS));

    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.clearColor(0, 0, 0, 1);
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE);
    drawMotes(0, starCount, 0);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.useProgram(print.program);
    gl.uniform2f(print.grid, frameWidth, frameHeight);
    fill(print.program);
    drawMotes(starCount, used - starCount, day);
  }

  var last = 0, request = 0, samples = 0, total = 0, previousAverage = 0, settled = false, average = 0;
  function judge(delta) {
    if (settled || document.hidden || delta > 60) return;
    total += delta;
    if (++samples < 50) return;
    average = total / samples;
    samples = total = 0;
    if (previousAverage && average > previousAverage * 0.93) {
      quality = Math.min(quality / 0.8, 1);
      settled = true;
      size();
    } else if (average > 19.5 && quality > 0.42) {
      previousAverage = average;
      quality *= 0.8;
      size();
    } else previousAverage = 0;
  }

  function tick(now) {
    request = requestAnimationFrame(tick);
    var delta = last ? now - last : 16.7, dt = Math.min(delta / 1000, 0.05);
    last = now;
    judge(delta);
    var target = scrollY, was = seen, flow = paused ? 0 : dt;
    seen = approach(seen, target, 7.5, dt);
    if (Math.abs(target - seen) < 0.05) seen = target;
    speed = approach(speed, (seen - was) / Math.max(dt, 0.001), 9, dt);
    warp = approach(warp, holding || now < pulseUntil ? 1 : 0, holding || now < pulseUntil ? 2.4 : 1.5, dt);
    day = approach(day, root.getAttribute("data-look") === "paper" ? 1 : 0, 3.4, dt);
    if (day < 0.002) day = 0;
    if (day > 0.998) day = 1;
    pointer.panX = approach(pointer.panX, pointer.x * 2 - 1, 2.6, dt);
    pointer.panY = approach(pointer.panY, pointer.y * 2 - 1, 2.6, dt);
    pointer.wake = approach(pointer.wake, 0, 1.5, dt);
    pointer.vx = approach(pointer.vx, 0, 2.6, dt);
    pointer.vy = approach(pointer.vy, 0, 2.6, dt);
    clock += flow * (1 + warp * 0.7);
    glide += flow * (0.34 + warp * 5.2 + clamp(speed * 0.0011, -1.2, 2.2));
    root.style.setProperty("--warp", warp.toFixed(3));
    paint(sceneAt(seen), flow);
    if (paused && seen === target && (day === 0 || day === 1)) { cancelAnimationFrame(request); request = last = 0; }
  }
  function wake() { if (paused && !request && !fixedView() && !document.hidden) request = requestAnimationFrame(tick); }

  function poster() {
    var view = SCENES[stage === "read" ? "drift" : marks.length ? marks[0].scene : "approach"];
    clock = 14;
    glide = speed = warp = 0;
    day = root.getAttribute("data-look") === "paper" ? 1 : 0;
    for (var n = 0; n < 24; n++) { used = 0; traceSand(view, 0.05); }
    paint(view, 0);
  }

  function run() {
    cancelAnimationFrame(request);
    request = last = 0;
    root.setAttribute("data-cosmos", mode());
    fit();
    if (fixedView()) { poster(); return; }
    seen = scrollY;
    if (!document.hidden) request = requestAnimationFrame(tick);
  }

  document.body.insertBefore(canvas, document.body.firstChild);
  run();

  var resizing = 0;
  addEventListener("resize", function () {
    clearTimeout(resizing);
    resizing = setTimeout(function () {
      var box = canvas.getBoundingClientRect();
      if (Math.round(box.width) === width && Math.round(box.height) === height) { survey(); return; }
      fit();
      if (fixedView()) poster(); else wake();
    }, 120);
  });
  if ("ResizeObserver" in window) new ResizeObserver(function () { survey(); }).observe(document.body);
  if (calm.addEventListener) calm.addEventListener("change", run);
  document.addEventListener("visibilitychange", function () {
    cancelAnimationFrame(request);
    request = 0;
    last = 0;
    if (!document.hidden && !fixedView()) request = requestAnimationFrame(tick);
  });
  addEventListener("scroll", wake, { passive: true });
  new MutationObserver(function () { if (fixedView()) poster(); else wake(); }).observe(root, { attributes: true, attributeFilter: ["data-look"] });

  addEventListener("pointermove", function (e) {
    var x = e.clientX / width, y = 1 - e.clientY / height;
    pointer.vx = clamp(pointer.vx + (x - pointer.x) * 9, -1.6, 1.6);
    pointer.vy = clamp(pointer.vy + (y - pointer.y) * 9, -1.6, 1.6);
    pointer.wake = Math.min(pointer.wake + Math.hypot(x - pointer.x, y - pointer.y) * 9, 1);
    pointer.x = x;
    pointer.y = y;
  }, { passive: true });

  var QUIET = "a, button, input, select, textarea, summary, details, label, pre, code, h1, h2, h3, p, dl, li, img, figure, article, table, [data-cmp]";
  function release() { holding = false; root.classList.remove("is-warping"); }
  function hold() { holding = true; root.classList.add("is-warping"); }
  addEventListener("pointerdown", function (e) {
    if (mode() !== "live" || e.button || !e.target.closest) return;
    var trigger = e.target.closest("[data-warp]");
    if (trigger || (e.pointerType === "mouse" && !e.target.closest(QUIET))) hold();
  });
  ["pointerup", "pointercancel", "blur"].forEach(function (name) { addEventListener(name, release); });
  document.addEventListener("selectstart", function (e) { if (holding) e.preventDefault(); });

  canvas.addEventListener("webglcontextlost", function (e) { e.preventDefault(); cancelAnimationFrame(request); });
  canvas.addEventListener("webglcontextrestored", function () { if (setUp()) run(); });

  window.__cosmos = {
    pulse: function () { if (mode() === "live") pulseUntil = performance.now() + 1100; },
    pause: function (value) {
      paused = value;
      try { if (paused) localStorage.setItem(MOTION_KEY, "still"); else localStorage.removeItem(MOTION_KEY); } catch (e) {}
      root.setAttribute("data-cosmos", mode());
      if (!request) { last = 0; request = requestAnimationFrame(tick); }
    },
    paused: function () { return paused; },
    altitude: function () { return sceneAt(seen).orbit; },
    state: function () { return { quality: quality, average: average, speed: speed, warp: warp, day: day, mode: mode(), scroll: seen, frame: [frameWidth, frameHeight], motes: used }; }
  };
})();
