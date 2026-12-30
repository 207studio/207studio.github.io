(function () {
  var root = document.documentElement;
  var script = document.currentScript;
  var stage = (script && script.getAttribute("data-stage")) || "home";
  var calm = matchMedia("(prefers-reduced-motion: reduce)");
  var MOTION_KEY = "207studio-motion";
  var PHOTOS = { sky: "/assets/cosmos/milkyway-sky.webp", moon: "/assets/cosmos/moon-lro.webp", dawn: "/assets/cosmos/orbital-sunrise.webp", limb: "/assets/cosmos/orbital-limb.webp" };
  var TILE = 72;

  var HEADER = `#version 300 es
precision highp float;
precision highp int;
precision highp sampler2D;
const float TILE = ${TILE}.0;
`;

  var QUAD = `#version 300 es
in vec2 corner; out vec2 spot;
void main() { spot = corner * 0.5 + 0.5; gl_Position = vec4(corner, 0.0, 1.0); }`;

  var SHAPE = HEADER + `
in vec2 spot;
out vec4 land;
float hash(vec2 p) {
  uint h = uint(p.x) * 374761393u + uint(p.y) * 668265263u;
  h = (h ^ (h >> 13)) * 1274126177u;
  return float(h ^ (h >> 16)) / 4294967295.0;
}
float noise(vec2 p, float cells, float salt) {
  p = p / TILE * cells;
  vec2 i = floor(p), f = p - i;
  f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
  vec2 a = mod(i, cells) + salt, b = mod(i + 1.0, cells) + salt;
  return mix(mix(hash(a), hash(vec2(b.x, a.y)), f.x), mix(hash(vec2(a.x, b.y)), hash(b), f.x), f.y);
}
vec2 barchan(float phase, float brink) {
  float t = fract(phase);
  float u = t / brink, v = (t - brink) / (1.0 - brink);
  float knife = 1.0 - sqrt((1.0 - min(u, 1.0)) * (1.0 - min(u, 1.0)) + 0.0004);
  float stoss = mix(u * u * (3.0 - 2.0 * u), knife, 0.42);
  float slip = (1.0 - v) * (0.62 + 0.38 * (1.0 - v));
  float plume = t < brink ? smoothstep(0.90, 1.0, u) : exp(-v * 3.4);
  return vec2(t < brink ? stoss : slip, plume);
}
vec2 dunes(vec2 p) {
  float bend = (noise(p, 4.0, 11.0) - 0.5) * 1.75 + (noise(p, 9.0, 23.0) - 0.5) * 0.52 + (noise(p, 21.0, 31.0) - 0.5) * 0.07;
  float turn = (noise(p, 5.0, 47.0) - 0.5) * 1.9 + (noise(p, 12.0, 53.0) - 0.5) * 0.40;
  vec2 great = barchan((-4.0 * p.x + p.y) / TILE + bend, 0.66);
  vec2 star = barchan((-6.0 * p.x - 5.0 * p.y) / TILE + turn, 0.64);
  float tall = 3.7 * (0.30 + 0.95 * smoothstep(0.12, 0.88, noise(p, 5.0, 71.0)));
  float mid = 2.0 * smoothstep(0.22, 0.80, noise(p, 6.0, 83.0));
  float base = 1.5 * noise(p, 3.0, 97.0);
  float a = great.x * tall, b = star.x * mid + 0.15 * a;
  float k = 0.16, d = clamp(0.5 + 0.5 * (a - b) / k, 0.0, 1.0);
  float h = mix(b, a, d) + k * d * (1.0 - d);
  vec2 small = barchan((-15.0 * p.x + 4.0 * p.y) / TILE + bend * 1.6 + (noise(p, 16.0, 7.0) - 0.5) * 0.9, 0.68);
  h += small.x * 0.26 * smoothstep(0.35, 0.75, noise(p, 10.0, 61.0)) * (1.0 - great.y);
  h += base + 0.05 * noise(p, 34.0, 5.0);
  return vec2(h, mix(star.y * mid / 2.0, great.y * tall / 3.7, d));
}
void main() {
  vec2 p = spot * TILE;
  float e = 0.011;
  vec2 h = dunes(p);
  land = vec4(h.x, (dunes(p + vec2(e, 0.0)).x - dunes(p - vec2(e, 0.0) + TILE).x) / (2.0 * e), (dunes(p + vec2(0.0, e)).x - dunes(p - vec2(0.0, e) + TILE).x) / (2.0 * e), h.y);
}`;

  var GROUND = `
uniform sampler2D dunes, grit;
float lane(float z) { return 2.6 * sin(z * 0.043) + 1.2 * sin(z * 0.019 + 1.0); }
float swell(vec2 p) {
  float open = smoothstep(1.5, 15.0, abs(p.x - lane(p.y)));
  return mix(0.34, 1.0, open) * (0.86 + 0.30 * sin(p.x * 0.037 + 1.1) * sin(p.y * 0.029 + 0.4));
}
vec4 terrain(vec2 p, float lod) { return textureLod(dunes, p / TILE, lod) * vec4(vec3(swell(p)), 1.0); }
`;

  var PATH = HEADER + GROUND + `
in vec2 spot;
out vec4 mark;
uniform float from, span;
void main() {
  float z = from + spot.x * span, top = 0.0;
  for (int i = -2; i <= 2; i++) for (int j = 0; j < 4; j++) top = max(top, terrain(vec2(lane(z) + float(i) * 0.8, z + float(j) * 0.9), 2.0).x);
  float v = clamp(top / 8.0, 0.0, 0.999) * 255.0;
  mark = vec4(floor(v) / 255.0, fract(v), 0.0, 1.0);
}`;

  var VISTA = HEADER + GROUND + `
in vec2 spot;
out vec4 light;
uniform vec2 size;
uniform float time, horizon, glide, altitude, yaw, day, dune, gust, lens, haze, orbital, spin, detail;
uniform vec4 planet, ready;
uniform vec2 sun, pan;
uniform vec3 moonSpot;
uniform sampler2D sky, moon, dawn, limb;
const float FAR = 175.0;

float grain(vec2 p) {
  vec2 i = floor(p), f = p - i;
  f = f * f * (3.0 - 2.0 * f);
  return textureLod(grit, (i + f + 0.5) / 256.0, 0.0).r;
}
float drift(vec2 p) {
  float sum = 0.0, amp = 0.5;
  for (int i = 0; i < 5; i++) { sum += amp * grain(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 7.3; amp *= 0.5; }
  return sum;
}
vec3 unfilm(vec3 c) {
  c = pow(c, vec3(2.2));
  vec3 a = 2.51 - 2.43 * c, b = 0.03 - 0.59 * c;
  return (-b + sqrt(max(b * b + 4.0 * a * 0.14 * c, 0.0))) / (2.0 * a);
}
vec3 linear(vec3 c) { return pow(c, vec3(2.2)); }
float sway(float v, float reach) { return reach * sin(v / reach); }

float sunlit(vec3 from, vec3 ray, float lod) {
  float open = 1.0, t = 0.10;
  for (int i = 0; i < 24; i++) {
    vec3 at = from + ray * t;
    if (at.y > 7.5) break;
    open = min(open, 15.0 * (at.y - terrain(at.xz, lod).x) / t);
    if (open < 0.0) return 0.0;
    t *= 1.27;
  }
  return open * open * (3.0 - 2.0 * open);
}
float velvet(vec3 n, vec3 l, vec3 v) {
  float nl = max(dot(n, l), 0.0), nv = max(dot(n, v), 0.0);
  float s = dot(l, v) - nl * nv;
  float t = s > 0.0 ? max(max(nl, nv), 0.05) : 1.0;
  return nl * (0.70 + 0.42 * s / t);
}
vec3 aurora(float arc, float high, vec3 near, float beam) {
  float scale = mix(3900.0, 2300.0, orbital);
  float h = high * scale;
  vec3 air = vec3(1.0, 0.36, 0.08) * exp(-abs(h + 90.0) / 70.0) * 0.8 + vec3(0.16, 0.36, 0.80) * exp(-max(h, 0.0) / 120.0) * smoothstep(-120.0, 10.0, h) * 0.55;
  float along = sway(arc * scale, 760.0);
  float a = 0.1757 + along / 8426.9;
  float rise = clamp(h - 105.0 - along * 0.040, -520.0, 380.0);
  vec2 at = vec2(-512.6 + (8426.9 + rise) * sin(a), 8801.7 - (8426.9 + rise) * cos(a)) / vec2(1920.0, 1080.0);
  vec3 shot = linear(textureLod(dawn, at, 0.0).rgb);
  shot = max(shot - 0.0012, 0.0) * smoothstep(-500.0, -330.0, rise) * smoothstep(380.0, 60.0, rise);
  vec3 low = mix(air, shot * vec3(1.5, 1.25, 1.35), ready.z);
  if (orbital < 0.01) return low;
  float b = 0.5144 + sway(arc * scale, 620.0) / 8173.5;
  float lift = clamp(h - 4.0, -30.0, 200.0);
  vec2 on = vec2(-3289.5 + (8173.5 + lift) * sin(b), 7530.8 - (8173.5 + lift) * cos(b)) / vec2(1920.0, 1080.0);
  vec3 ring = linear(textureLod(limb, on, 0.0).rgb);
  ring = max(ring - 0.0008, 0.0) * smoothstep(-28.0, -14.0, lift) * smoothstep(200.0, 130.0, lift);
  return mix(low, mix(air, ring * vec3(1.6, 1.5, 1.7), ready.w), orbital);
}

void main() {
  vec2 p = (gl_FragCoord.xy - 0.5 * size) / size.y;
  vec2 heart = planet.xy;
  float radius = planet.z;
  vec2 toSun = vec2(cos(sun.x), sin(sun.x));
  vec2 sunAt = heart + toSun * (radius + 0.004);
  vec2 fromSun = p - sunAt;
  float sunNear = exp(-length(fromSun * vec2(1.0, 1.7)) * 1.9);
  float up = clamp(p.y - horizon, 0.0, 1.2);

  float turn = spin + 0.42;
  vec2 dome = (p + pan * 0.02 - vec2(0.0, 0.08)) * vec2(-1.0, 1.0);
  dome = mat2(cos(turn), sin(turn), -sin(turn), cos(turn)) * dome;
  vec2 over = 0.5 + dome * vec2(0.5625, -1.0) * 0.96 + vec2(0.0, -0.02);
  vec3 raw = linear(texture(sky, over).rgb);
  vec3 cloudy = linear(textureLod(sky, over, 3.6).rgb) * 0.5 + linear(textureLod(sky, over, 4.6).rgb) * 0.5;
  vec3 sparkle = max(raw - cloudy * 1.25, 0.0);
  float glow = dot(cloudy, vec3(0.3, 0.5, 0.2));
  float dense = smoothstep(0.016, 0.115, glow);
  vec3 stars = max(min(raw, cloudy * 1.35) - vec3(0.0030, 0.0110, 0.0215), 0.0);
  stars = mix(vec3(dot(stars, vec3(0.33))), stars, 1.12) * vec3(1.18, 0.95, 0.98) * (0.55 + 2.3 * dense);
  stars += sparkle * (0.055 + 0.42 * dense);
  vec3 deep = mix(vec3(0.0050, 0.0062, 0.0170), vec3(0.0016, 0.0020, 0.0058), smoothstep(0.0, 0.75, up));
  vec3 night = deep + stars * ready.x * haze * smoothstep(-0.02, 0.34, up + 0.10);

  float veilTop = smoothstep(0.0, 0.85, up);
  vec3 dayTone = mix(vec3(0.960, 0.886, 0.772), vec3(0.640, 0.742, 0.822), veilTop * veilTop * (3.0 - 2.0 * veilTop));
  dayTone += vec3(0.030, 0.012, -0.020) * sunNear + (drift(p * vec2(1.6, 5.0) + vec2(time * 0.004, 0.0)) - 0.5) * vec3(0.030, 0.026, 0.020) * (1.0 - veilTop * 0.5);
  vec3 noon = unfilm(clamp(dayTone, 0.0, 0.985));
  vec3 color = mix(night, noon, day);
  float cover = day;

  vec2 q = p - heart;
  float d = length(q), edge = 1.2 / size.y;
  float disc = smoothstep(edge, -edge, d - radius);
  float facing = clamp(dot(q / max(d, 0.0001), toSun) * 0.5 + 0.5, 0.0, 1.0);
  float beam = pow(facing, 2.0 + 30.0 * smoothstep(0.5, 1.7, radius));
  float broad = pow(facing, 3.2 + 4.0 * smoothstep(0.5, 1.7, radius));
  float power = planet.w * (1.0 - day);
  if (disc > 0.0) {
    float bulge = sqrt(max(radius * radius - d * d, 0.0)) / radius;
    vec3 n = vec3(q / radius, bulge);
    vec3 key = normalize(vec3(toSun, mix(0.10, -0.75, smoothstep(0.45, 1.2, radius))));
    float lit = max(dot(n, key), 0.0);
    lit = lit * smoothstep(-0.02, 0.22, dot(n, key));
    vec2 on = 0.5 + vec2(q.x, -q.y) / radius * 0.462;
    float relief = mix(drift(q * 5.0 / radius), linear(texture(moon, on).rgb).r * 1.7, ready.y);
    float cloud = drift(vec2(q.x * 3.0, q.y * 11.0) / radius + drift(q * 4.0 / radius) * 1.6);
    vec3 rock = mix(vec3(0.115, 0.040, 0.018), vec3(0.62, 0.36, 0.19), relief) * (0.62 + 0.8 * drift(q * 22.0 / radius));
    rock = mix(rock, vec3(0.80, 0.62, 0.48), smoothstep(0.50, 0.80, cloud) * 0.55);
    vec3 body = vec3(0.0010, 0.0012, 0.0030) + rock * lit * vec3(1.7, 1.45, 1.25) * planet.w;
    vec3 pale = noon * mix(vec3(0.90, 0.84, 0.76), vec3(1.02, 0.98, 0.92), relief * 0.6 + lit * 0.4);
    color = mix(color, mix(body, mix(noon, pale, 0.40 * smoothstep(horizon - 0.02, horizon + 0.25, p.y)), day), disc);
    cover = max(cover, disc);
  }
  float arc = atan(q.x, q.y) * radius;
  float thick = mix(clamp(radius / 1.3, 0.34, 1.0), 1.0, 0.0);
  vec3 air = aurora(arc / thick, (d - radius) / thick, vec3(0.0), beam);
  air *= mix(vec3(1.0), vec3(0.10, 0.30, 0.92), orbital * (1.0 - 0.70 * beam));
  color += air * power * (0.035 + 0.42 * broad + 2.1 * beam);
  color += vec3(0.055, 0.13, 0.34) * exp(-max(d - radius, 0.0) * 9.0) * (1.0 - disc) * power * broad * 0.20;
  color += vec3(1.0, 0.42, 0.13) * exp(-max(d - radius, 0.0) * 15.0) * (1.0 - disc) * power * beam * 0.32;
  cover = max(cover, clamp(dot(air, vec3(0.6)) * power * (0.1 + broad * 2.0), 0.0, 1.0));

  float flare = length(fromSun);
  float risen = smoothstep(-0.010, 0.006, d - radius);
  vec3 blaze = vec3(1.0, 0.86, 0.62) * 46.0 * exp(-flare * flare * 21000.0) * (0.25 + 0.75 * risen);
  blaze += vec3(1.0, 0.66, 0.34) * 0.0058 / (flare * flare * 3.2 + 0.0030);
  blaze += vec3(1.0, 0.44, 0.15) * exp(-flare * 5.6) * 0.34;
  color += blaze * sun.y * (1.0 - day);
  color += vec3(1.0, 0.90, 0.72) * exp(-flare * 3.4) * 0.55 * day * sun.y;

  vec2 moonAt = moonSpot.xy * vec2(size.x / size.y, 1.0);
  vec2 m = (p - moonAt) / moonSpot.z;
  float md = length(m);
  if (md < 1.02 && moonSpot.z > 0.001) {
    vec3 mn = vec3(m, sqrt(max(1.0 - md * md, 0.0)));
    vec3 key = normalize(vec3(0.84, -0.40, -0.34));
    float mu = dot(mn, key);
    vec2 tilt = mat2(0.94, 0.34, -0.34, 0.94) * m;
    vec3 rock = mix(vec3(0.34), linear(texture(moon, 0.5 + vec2(tilt.x, -tilt.y) * 0.467).rgb), ready.y);
    float phase = smoothstep(-0.03, 0.30, mu) * (mu + 0.12) / (max(mu, 0.0) + mn.z * 0.55 + 0.10);
    float rim = smoothstep(1.0 + 1.4 * edge / moonSpot.z, 1.0 - 1.4 * edge / moonSpot.z, md);
    vec3 lit = rock * vec3(1.10, 1.02, 0.90) * phase * 2.3 + rock * vec3(0.004, 0.006, 0.012);
    float solid = rim * clamp(phase * 3.0, 0.0, 1.0);
    color = mix(color, mix(lit, color * (1.0 + 1.5 * rock * phase), day), mix(solid, rim * 0.85, day));
    cover = max(cover, solid);
  }
  color += vec3(0.30, 0.34, 0.46) * 0.012 * exp(-max(md - 1.0, 0.0) * 1.6) * (1.0 - day) * step(0.001, moonSpot.z);

  if (dune > 0.004 && p.y < horizon + 0.34) {
    vec3 eye = vec3(lane(glide), altitude, glide);
    vec3 ray = normalize(vec3(p.x, p.y - horizon, lens));
    float c = cos(yaw), s = sin(yaw);
    ray.xz = mat2(c, -s, s, c) * ray.xz;
    vec3 beamDir = normalize(mix(vec3(0.84, 0.215, 0.44), vec3(0.80, 0.42, 0.26), day));
    float pixel = TILE / float(textureSize(dunes, 0).x) * size.y * lens;
    float t = 0.6, before = 0.6, gap = 1.0, last = 1.0, plume = 0.0;
    bool hit = false;
    vec4 here;
    for (int i = 0; i < 200; i++) {
      vec3 at = eye + ray * t;
      here = terrain(at.xz, max(log2(t / pixel * 1.4), 0.0));
      gap = at.y - here.x;
      if (gap < 0.0006 * t) { hit = true; break; }
      float stride = max(gap * 0.68, 0.008 + t * 0.0022);
      if (here.w > 0.04 && gap < 1.1) {
        float curl = grain(vec2(at.x * 1.7 + time * (2.4 + gust * 9.0), at.z * 0.55) + at.y * 1.4) * grain(vec2(at.x * 0.5 + time * (1.1 + gust * 4.0), at.z * 1.9));
        plume += here.w * here.w * exp(-gap * mix(7.5, 3.6, gust)) * smoothstep(0.16, 0.62, curl) * min(stride, 0.7) * (0.55 + gust * 1.7) * (1.0 - plume);
      }
      before = t; last = gap;
      t += stride;
      if (t > FAR || (ray.y > 0.0 && at.y > 7.0)) break;
    }
    if (!hit && ray.y < -0.004 && t > FAR) { hit = true; t = FAR; }
    vec3 mist = mix(vec3(0.0105, 0.0115, 0.0270), vec3(0.62, 0.225, 0.062), clamp(sunNear * sunNear * 1.15 * min(sun.y, 1.2) + 0.035, 0.0, 1.0));
    mist += vec3(1.0, 0.50, 0.18) * exp(-flare * 5.0) * 0.42 * sun.y;
    vec3 dust = mix(mist, unfilm(clamp(vec3(0.968, 0.880, 0.752) + vec3(0.02, 0.012, 0.0) * sunNear, 0.0, 0.985)), day);
    if (hit) {
      if (t < FAR) {
        t = mix(before, t, clamp(last / max(last - gap, 0.0001), 0.0, 1.0));
        for (int i = 0; i < 2; i++) t += (eye.y + ray.y * t - terrain(eye.xz + ray.xz * t, max(log2(t / pixel * 1.4), 0.0)).x) * 0.6;
      }
      vec3 at = eye + ray * t;
      float lod = max(log2(t / pixel * 1.2), 0.0);
      vec4 land = terrain(at.xz, lod);
      vec2 slope = land.yz;
      float stoss = smoothstep(-0.40, -0.12, -slope.x);
      float near = exp(-t * t * 0.0015), mid = exp(-t * t * 0.00042);
      float warp = grain(at.xz * 0.42) * 15.0 + grain(at.xz * 1.35 + 9.0) * 5.2 + grain(at.xz * 4.1) * 1.1;
      float comb = dot(at.xz, vec2(-41.0, 8.5)) + warp;
      float broadComb = dot(at.xz, vec2(-8.6, 2.6)) + grain(at.xz * 0.23 + 4.0) * 12.0;
      float strength = stoss * (0.45 + 0.75 * grain(at.xz * 0.30 + 3.0));
      float wave = cos(comb + 0.55 * sin(comb)) * 0.235 * near * strength;
      float roll = cos(broadComb + 0.5 * sin(broadComb)) * 0.085 * mid * strength;
      vec2 micro = (vec2(grain(at.xz * 46.0), grain(at.xz * 46.0 + 31.0)) - 0.5) * 0.20 * exp(-t * 0.30);
      vec2 rough = (vec2(grain(at.xz * 7.0), grain(at.xz * 7.0 + 57.0)) - 0.5) * 0.10 * mid;
      vec3 n = normalize(vec3(-slope.x + wave + roll + micro.x + rough.x, 1.0, -slope.y - (wave + roll) * 0.22 + micro.y + rough.y));
      vec3 flat3 = normalize(vec3(-slope.x, 1.0, -slope.y));
      float open = sunlit(at + flat3 * (0.018 + t * 0.0012), beamDir, max(lod, 1.0));
      float hollow = clamp(0.62 + (land.x - terrain(at.xz, 6.0).x) * 0.34, 0.16, 1.0);
      hollow *= 1.0 - 0.22 * near * strength * (0.5 - 0.5 * sin(comb));
      float key = velvet(n, beamDir, -ray) * open;
      float tint = grain(at.xz * 0.21 + 2.0) * 0.6 + grain(at.xz * 2.3) * 0.25 + grain(at.xz * 38.0) * 0.15 * near;
      vec3 sand = mix(vec3(0.40, 0.232, 0.124), vec3(0.60, 0.385, 0.222), tint);
      sand *= 1.0 - 0.16 * near * strength * smoothstep(0.2, 0.9, sin(comb));
      vec3 sunTone = mix(vec3(4.3, 2.28, 1.10) * (0.30 + 0.70 * min(sun.y, 1.1)), vec3(2.92, 2.34, 1.62), day);
      vec3 skyTone = mix(vec3(0.038, 0.058, 0.150), vec3(0.168, 0.212, 0.320), day);
      vec3 lit = sand * sunTone * key;
      lit += sand * skyTone * hollow * (0.55 + 0.45 * n.y);
      lit += sand * sand * sunTone * (0.055 + 0.05 * day) * (1.0 - hollow * 0.6) * (0.4 + 0.6 * max(-n.x, 0.0) + 0.3 * open);
      float grazing = pow(1.0 - max(dot(n, -ray), 0.0), 5.0);
      float ahead = pow(max(dot(ray, beamDir), 0.0), 3.0);
      lit += sunTone * vec3(0.9, 0.62, 0.36) * grazing * ahead * (0.10 + 0.45 * open) * mix(0.55, 0.20, day);
      vec2 cell = floor(at.xz * 120.0);
      float quartz = step(0.9935, textureLod(grit, (cell + 0.5) / 256.0, 0.0).r) * exp(-t * 0.22) * open;
      lit += sunTone * quartz * (0.18 + 0.9 * pow(grain(cell * 0.37 + pan * 9.0), 3.0)) * 0.55 * (1.0 - day * 0.5);
      float streamer = grain(vec2(at.x * 0.9 + time * (1.9 + gust * 9.0), at.z * 3.1 + grain(at.xz * 0.8) * 2.0)) * grain(vec2(at.x * 0.23 + time * 0.7, at.z * 0.7 + 5.0));
      streamer = smoothstep(0.30, 0.72, streamer) * (0.10 + gust * 0.75) * stoss;
      lit = mix(lit, sand * sunTone * (0.10 + 0.62 * open) + skyTone * 0.10, streamer * 0.6);
      float far = 1.0 - exp(-pow(t * mix(0.0165, 0.0125, day), 1.65));
      float settle = exp(-max(at.y - 0.6, 0.0) * 0.55);
      far = clamp(far + (1.0 - exp(-t * 0.020)) * settle * 0.24 * (1.0 - far), 0.0, 1.0);
      lit = mix(lit, dust, far);
      color = mix(color, lit, dune);
      cover = max(cover, dune);
    } else {
      float low = exp(-up * 21.0) * smoothstep(-0.02, 0.01, up + 0.02);
      color = mix(color, dust, low * 0.80 * dune);
      cover = max(cover, low * dune);
    }
    plume = clamp(plume, 0.0, 0.92) * dune;
    vec3 golden = mix(vec3(2.1, 1.02, 0.42) * (0.16 + 1.5 * sunNear * sun.y), vec3(1.65, 1.40, 1.02), day);
    color = mix(color, golden, plume * mix(0.80, 0.62, day));
    cover = max(cover, plume);
  }
  light = vec4(max(color, 0.0), clamp(cover, 0.0, 1.0));
}`;

  var PRINT = HEADER + `
in vec2 spot;
out vec4 ink;
uniform sampler2D frame;
uniform vec2 grid, sunSpot, page;
uniform float time, warp, day, veil, ceiling, flare, levels;
float glow(vec3 c) { float g = dot(c, vec3(0.299, 0.587, 0.114)); return sqrt(g / (1.0 + g)); }
float hash(vec2 p) {
  uint h = uint(p.x) * 374761393u + uint(p.y) * 668265263u + uint(fract(time) * 8191.0) * 2246822519u;
  h = (h ^ (h >> 13)) * 1274126177u;
  return float(h ^ (h >> 16)) / 4294967295.0;
}
vec3 soft(vec2 at, float lod) {
  vec2 e = exp2(lod) * 0.75 / grid;
  return 0.25 * (textureLod(frame, at + vec2(e.x, e.y), lod).rgb + textureLod(frame, at + vec2(-e.x, e.y), lod).rgb + textureLod(frame, at + vec2(e.x, -e.y), lod).rgb + textureLod(frame, at - e, lod).rgb);
}
vec4 lens(vec2 at) {
  vec4 mid = textureLod(frame, at, 0.0);
  vec2 e = 1.0 / grid;
  float nw = glow(textureLod(frame, at + vec2(-e.x, e.y), 0.0).rgb), ne = glow(textureLod(frame, at + e, 0.0).rgb);
  float sw = glow(textureLod(frame, at - e, 0.0).rgb), se = glow(textureLod(frame, at + vec2(e.x, -e.y), 0.0).rgb);
  float m = glow(mid.rgb), low = min(m, min(min(nw, ne), min(sw, se))), high = max(m, max(max(nw, ne), max(sw, se)));
  if (high - low < 0.035) return mid;
  vec2 along = vec2((sw + se) - (nw + ne), (nw + sw) - (ne + se));
  along = clamp(along / (min(abs(along.x), abs(along.y)) + 0.012), -6.0, 6.0) * e;
  vec4 a = textureLod(frame, at - along / 6.0, 0.0), b = textureLod(frame, at + along / 6.0, 0.0);
  float wa = 1.0 / (1.0 + glow(a.rgb)), wb = 1.0 / (1.0 + glow(b.rgb));
  return (a * wa + b * wb) / (wa + wb);
}
vec3 film(vec3 c) { return clamp(c * (2.51 * c + 0.03) / (c * (2.43 * c + 0.59) + 0.14), 0.0, 1.0); }
void main() {
  vec2 away = spot - vec2(0.5, 0.56);
  vec4 shot = lens(spot);
  if (warp > 0.01) {
    float jitter = hash(gl_FragCoord.xy);
    vec4 sum = vec4(0.0);
    for (int i = 0; i < 10; i++) sum += textureLod(frame, spot - away * warp * 0.105 * (float(i) + jitter) / 10.0, 0.0);
    shot = mix(shot, sum / 10.0, smoothstep(0.02, 0.24, dot(away, away)) * min(warp * 1.5, 1.0));
  }
  vec3 bloom = soft(spot, 2.0) * 0.22 + soft(spot, 3.5) * 0.24 + soft(spot, 5.0) * 0.28 + soft(spot, min(6.5, levels)) * 0.26;
  vec3 color = mix(shot.rgb, bloom, mix(0.085, 0.045, day));

  float aspect = grid.x / grid.y;
  vec2 off = (spot - sunSpot) * vec2(aspect, 1.0);
  vec3 core = textureLod(frame, sunSpot, 3.0).rgb;
  float seen = clamp(dot(core, vec3(0.3)) * 0.35, 0.0, 1.0) * flare * (1.0 - day);
  color += vec3(1.0, 0.62, 0.34) * exp(-abs(off.y) * 260.0) * exp(-abs(off.x) * 2.7) * 0.42 * seen;
  color += vec3(0.45, 0.60, 1.0) * exp(-abs(off.y) * 620.0) * exp(-abs(off.x) * 1.5) * 0.15 * seen;
  vec2 axis = (vec2(0.5) - sunSpot) * vec2(aspect, 1.0);
  for (int i = 0; i < 3; i++) {
    float k = 0.72 + float(i) * 0.58;
    float r = length(off - axis * k), wide = 0.020 + 0.020 * float(i);
    color += mix(vec3(1.0, 0.45, 0.18), vec3(0.20, 0.50, 0.85), float(i) * 0.5) * smoothstep(wide, wide * 0.55, r) * (0.35 + 0.65 * smoothstep(wide * 0.4, wide * 0.95, r)) * 0.0085 * seen;
  }
  float corner = dot(away, away);
  color *= mix(1.0 - corner * 0.62, 1.0, day);

  vec3 tone = pow(film(color), vec3(1.0 / 2.2));
  vec3 dusk = tone * veil;
  dusk /= 1.0 + max(dusk.r, max(dusk.g, dusk.b)) * ceiling;
  vec3 paper = mix(vec3(0.949, 0.918, 0.862), tone, veil);
  tone = mix(dusk, paper, day);
  float g = (hash(gl_FragCoord.xy) + hash(gl_FragCoord.xy + 517.0) - 1.0);
  float bright = dot(tone, vec3(0.3, 0.6, 0.1));
  tone += g * mix(0.014 + 0.040 * sqrt(bright) * (1.0 - bright), 0.013, day);
  ink = vec4(clamp(tone, 0.0, 1.0), shot.a);
}`;

  var MOTE = `#version 300 es
in vec4 place;
in vec4 tone;
in float turn;
uniform vec2 size;
out vec4 shade;
out vec3 shape;
void main() {
  gl_Position = vec4(place.xy / size * 2.0 - 1.0, 0.0, 1.0);
  float span = place.z + place.w;
  gl_PointSize = span + 2.0;
  shade = tone;
  shape = vec3(turn, place.z / (span + 2.0), place.w / (span + 2.0));
}`;

  var GLOW = `#version 300 es
precision highp float;
uniform float solid;
in vec4 shade;
in vec3 shape;
out vec4 ink;
void main() {
  vec2 p = gl_PointCoord - 0.5;
  float c = cos(shape.x), s = sin(shape.x);
  p = vec2(c * p.x - s * p.y, s * p.x + c * p.y);
  float tail = shape.z > 0.01 ? smoothstep(-0.5, 0.42, p.x / max(shape.z + shape.y, 0.01)) : 1.0;
  p.x = max(abs(p.x) - shape.z * 0.5, 0.0);
  float r = length(p) / max(shape.y * 0.5, 0.001);
  float a = shade.a * tail * exp(-r * r * 2.6) * step(r, 1.5);
  ink = vec4(shade.rgb * a, a * solid);
}`;

  var SCENES = {
    horizon: { horizon: -0.17, altitude: 1.9, x: 0.10, top: -0.082, radius: 3.6, glow: 1.0, angle: 1.497, sun: 1.0, dune: 1.0, veil: 1.0, haze: 1.0, orbital: 0, sand: 1.0, stars: 0.75, cap: 0.0, orbit: 0 },
    chamber: { horizon: -0.86, altitude: 4.2, x: 0.0, top: -0.335, radius: 2.6, glow: 0.9, angle: 1.72, sun: 0.40, dune: 0.0, veil: 0.92, haze: 0.62, orbital: 1, sand: 0.0, stars: 0.8, cap: 0.55, orbit: 100 },
    fleet: { horizon: -1.10, altitude: 5.0, x: 0.74, top: 0.42, radius: 0.40, glow: 0.62, angle: 2.45, sun: 0.0, dune: 0.0, veil: 0.84, haze: 0.74, orbital: 1, sand: 0.0, stars: 1.1, cap: 0.9, orbit: 408 },
    worlds: { horizon: -1.10, altitude: 5.0, x: -0.70, top: 0.42, radius: 1.10, glow: 0.60, angle: 0.72, sun: 0.10, dune: 0.0, veil: 0.80, haze: 0.60, orbital: 1, sand: 0.0, stars: 1.0, cap: 1.0, orbit: 2000 },
    core: { horizon: -1.00, altitude: 5.0, x: 0.10, top: -0.42, radius: 3.0, glow: 0.62, angle: 1.50, sun: 0.10, dune: 0.0, veil: 0.84, haze: 0.95, orbital: 1, sand: 0.0, stars: 1.25, cap: 0.9, orbit: 35786 },
    landing: { horizon: -0.12, altitude: 2.4, x: -0.12, top: -0.035, radius: 2.8, glow: 1.0, angle: 1.64, sun: 0.80, dune: 1.0, veil: 0.92, haze: 0.90, orbital: 0, sand: 1.0, stars: 0.9, cap: 0.10, orbit: 0 },
    approach: { horizon: -0.29, altitude: 2.1, x: 0.10, top: -0.19, radius: 1.9, glow: 0.90, angle: 1.38, sun: 0.80, dune: 1.0, veil: 0.94, haze: 0.70, orbital: 0, sand: 0.8, stars: 0.9, cap: 0.30, orbit: 0 },
    drift: { horizon: -1.00, altitude: 4.4, x: 0.0, top: -0.46, radius: 2.6, glow: 0.45, angle: 1.62, sun: 0.0, dune: 0.0, veil: 0.72, haze: 0.50, orbital: 1, sand: 0.0, stars: 0.8, cap: 1.3, orbit: 408 }
  };

  function mix(a, b, t) { return a + (b - a) * t; }
  function clamp(v, lo, hi) { return Math.min(Math.max(v, lo), hi); }
  function ease(t) { t = clamp(t, 0, 1); return t * t * t * (t * (t * 6 - 15) + 10); }
  function approach(from, to, rate, dt) { return to + (from - to) * Math.exp(-rate * dt); }
  function blend(a, b, t) {
    var out = {}, dim = b.cap > a.cap ? Math.min(t * 2.4, 1) : Math.max(t * 2.4 - 1.4, 0);
    Object.keys(a).forEach(function (key) { out[key] = mix(a[key], b[key], t); });
    out.cap = mix(a.cap, b.cap, dim);
    return out;
  }

  function giveUp() { root.setAttribute("data-cosmos", "photo"); }

  var canvas = document.createElement("canvas");
  canvas.className = "cosmos";
  canvas.setAttribute("aria-hidden", "true");
  var options = { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: "high-performance", failIfMajorPerformanceCaveat: true };
  var gl = canvas.getContext("webgl2", options), slow = false;
  if (!gl) {
    options.failIfMajorPerformanceCaveat = false;
    canvas = canvas.cloneNode(false);
    gl = canvas.getContext("webgl2", options);
    slow = true;
  }
  if (!gl) { giveUp(); return; }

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
  var STAR_COUNT = small ? 700 : 1700;
  var FLYER_COUNT = small ? 240 : 620;
  var SAND_COUNT = small ? 380 : 1300;
  var LAND = small ? 1024 : 2048, STOPS = 512, REACH = 720;
  var motes = new Float32Array((STAR_COUNT + FLYER_COUNT + SAND_COUNT) * MOTE_FLOATS);
  var vista, print, mote, quad, cloud, frame, texture, land, grit, pointLimit, ridge, photos = {}, ready = {};

  function sheet(filter, wrapS, wrapT) {
    var made = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, made);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, filter);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrapS);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrapT);
    return made;
  }
  function attach(unit, map) { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, map); }

  function shapeLand() {
    var shape = build(QUAD, SHAPE), path = build(QUAD, PATH), bench = gl.createFramebuffer();
    if (!shape || !path) return false;
    var precise = gl.getExtension("OES_texture_float_linear") && !small;
    land = sheet(gl.LINEAR_MIPMAP_LINEAR, gl.REPEAT, gl.REPEAT);
    gl.texImage2D(gl.TEXTURE_2D, 0, precise ? gl.RGBA32F : gl.RGBA16F, LAND, LAND, 0, gl.RGBA, precise ? gl.FLOAT : gl.HALF_FLOAT, null);
    gl.bindFramebuffer(gl.FRAMEBUFFER, bench);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, land, 0);
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) return false;
    gl.viewport(0, 0, LAND, LAND);
    gl.disable(gl.BLEND);
    fill(shape.program);
    gl.bindTexture(gl.TEXTURE_2D, land);
    gl.generateMipmap(gl.TEXTURE_2D);

    var strip = sheet(gl.NEAREST, gl.CLAMP_TO_EDGE, gl.CLAMP_TO_EDGE), bytes = new Uint8Array(STOPS * 4);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, STOPS, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, strip, 0);
    gl.viewport(0, 0, STOPS, 1);
    gl.useProgram(path.program);
    attach(0, land);
    gl.uniform1i(path.dunes, 0);
    gl.uniform1f(path.from, 0);
    gl.uniform1f(path.span, REACH);
    fill(path.program);
    gl.readPixels(0, 0, STOPS, 1, gl.RGBA, gl.UNSIGNED_BYTE, bytes);
    var raw = [];
    for (var n = 0; n < STOPS; n++) raw.push((bytes[n * 4] + bytes[n * 4 + 1] / 255) / 255 * 8);
    ridge = raw.map(function (v, at) {
      var sum = 0, weight = 0;
      for (var k = -9; k <= 9; k++) { var w = Math.exp(-k * k / 30); sum += Math.max(raw[clamp(at + k, 0, STOPS - 1)], v * 0.96) * w; weight += w; }
      return sum / weight;
    });
    gl.deleteFramebuffer(bench);
    gl.deleteTexture(strip);
    gl.deleteProgram(shape.program);
    gl.deleteProgram(path.program);
    return true;
  }
  function footing(z) {
    var at = clamp(z / REACH, 0, 0.9999) * (STOPS - 1), low = Math.floor(at);
    return mix(ridge[low], ridge[Math.min(low + 1, STOPS - 1)], at - low);
  }

  function setUp() {
    if (!gl.getExtension("EXT_color_buffer_float") && !gl.getExtension("EXT_color_buffer_half_float")) return false;
    vista = build(QUAD, VISTA);
    print = build(QUAD, PRINT);
    mote = build(MOTE, GLOW);
    if (!vista || !print || !mote) return false;
    quad = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, quad);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    if (!shapeLand()) return false;
    var specks = new Uint8Array(256 * 256), roll = 20701;
    for (var n = 0; n < specks.length; n++) { roll = (Math.imul(roll, 1103515245) + 12345) & 0x7fffffff; specks[n] = roll >> 16; }
    grit = sheet(gl.LINEAR, gl.REPEAT, gl.REPEAT);
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, 256, 256, 0, gl.RED, gl.UNSIGNED_BYTE, specks);
    cloud = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, cloud);
    gl.bufferData(gl.ARRAY_BUFFER, motes.byteLength, gl.DYNAMIC_DRAW);
    texture = sheet(gl.LINEAR_MIPMAP_LINEAR, gl.CLAMP_TO_EDGE, gl.CLAMP_TO_EDGE);
    frame = gl.createFramebuffer();
    pointLimit = Math.min(gl.getParameter(gl.ALIASED_POINT_SIZE_RANGE)[1], 420);
    Object.keys(PHOTOS).forEach(function (name) {
      photos[name] = sheet(gl.LINEAR, gl.CLAMP_TO_EDGE, gl.CLAMP_TO_EDGE);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([0, 0, 0, 255]));
      ready[name] = { on: false, seen: 0 };
    });
    return true;
  }
  if (!setUp()) { giveUp(); return; }

  function develop() {
    Object.keys(PHOTOS).forEach(function (name) {
      var image = new Image();
      image.decoding = "async";
      image.src = PHOTOS[name];
      image.decode().then(function () {
        if (gl.isContextLost()) return;
        var wrap = name === "sky" ? gl.MIRRORED_REPEAT : gl.CLAMP_TO_EDGE;
        gl.activeTexture(gl.TEXTURE0);
        gl.bindTexture(gl.TEXTURE_2D, photos[name]);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, image);
        gl.generateMipmap(gl.TEXTURE_2D);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap);
        ready[name].on = true;
        if (fixedView()) { ready[name].seen = 1; poster(); } else wake();
      }, function () {});
    });
  }

  var STAR_TONES = [[0.72, 0.82, 1.0], [0.60, 0.72, 1.0], [1.0, 0.96, 0.90], [1.0, 0.80, 0.56]];
  function starTone() {
    var roll = Math.random();
    return STAR_TONES[roll < 0.40 ? 0 : roll < 0.58 ? 1 : roll < 0.86 ? 2 : 3];
  }
  var stars = [], flyers = [], grains = [], i;
  for (i = 0; i < STAR_COUNT; i++) stars.push({ x: Math.random() * 2.6 - 1.3, y: Math.random() * 1.5 - 0.75, light: Math.pow(Math.random(), 5.5) * 1.05 + 0.10, beat: Math.random() * 6.28, pace: 0.5 + Math.random() * 1.9, tone: starTone() });
  for (i = 0; i < FLYER_COUNT; i++) flyers.push({ x: Math.random() * 6 - 3, y: Math.random() * 4 - 2, z: Math.random() * 3 + 0.05, tone: starTone() });
  function seed(grain, anywhere) {
    grain.depth = Math.pow(Math.random(), 1.9);
    grain.x = anywhere ? Math.random() : 1.04;
    grain.lift = Math.pow(Math.random(), 2.4);
    grain.vx = 0;
    grain.vy = 0;
    grain.beat = Math.random() * 6.28;
    grain.light = 0.15 + Math.random() * 0.85;
    grain.trail = Math.pow(Math.random(), 2.2);
    grain.y = null;
    return grain;
  }
  for (i = 0; i < SAND_COUNT; i++) grains.push(seed({}, true));

  var width = 0, height = 0, density = 1, quality = 1, frameWidth = 0, frameHeight = 0, marks = [];
  var paused = false, resting = false;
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
    var base = fixedView() ? density : Math.min(density, 1.5);
    frameWidth = Math.max(Math.round(width * base * quality), 2);
    frameHeight = Math.max(Math.round(height * base * quality), 2);
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, frameWidth, frameHeight, 0, gl.RGBA, gl.HALF_FLOAT, null);
    gl.bindFramebuffer(gl.FRAMEBUFFER, frame);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, texture, 0);
  }

  var OPENING = 31;
  var clock = 0, glide = OPENING, seen = scrollY, speed = 0, warp = 0, holding = false, pulseUntil = 0;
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
    var night = (1 - day) * view.stars * mix(1, view.veil, 0.5) / (1 + view.cap * 0.35), aspect = width / height;
    if (night < 0.01) return;
    var panX = pointer.panX * 0.012, panY = pointer.panY * 0.010, turn = clock * 0.0011;
    var c = Math.cos(turn), s = Math.sin(turn), lift = (view.horizon - SCENES.horizon.horizon) * 0.06;
    stars.forEach(function (star) {
      var x = star.x * c - star.y * s, y = star.x * s + star.y * c;
      var px = ((x + panX) / aspect + 0.5) * width, py = (y + panY + lift + 0.5) * height;
      if (px < -4 || px > width + 4 || py < -4 || py > height + 4) return;
      var twinkle = 0.80 + 0.20 * Math.sin(clock * star.pace + star.beat);
      put(px, py, 0.95 + star.light * 1.7, 0, star.tone[0], star.tone[1], star.tone[2], Math.min(star.light * twinkle * night, 1), 0);
    });
    var travel = (0.020 + Math.min(Math.abs(speed) * 0.00042, 1.5) + warp * 2.3) * (speed < -40 ? -1 : 1);
    var focusX = pointer.panX * 0.05, focusY = 0.06 + pointer.panY * 0.04, rush = clamp((Math.abs(travel) - 0.03) * 3, 0, 1);
    if (rush < 0.02) return;
    flyers.forEach(function (star) {
      star.z -= travel * dt;
      if (star.z < 0.05) { star.z += 3; star.x = Math.random() * 6 - 3; star.y = Math.random() * 4 - 2; }
      if (star.z > 3.05) star.z -= 3;
      var x = star.x / star.z * 0.5, y = star.y / star.z * 0.5;
      if (Math.abs(x) > aspect || Math.abs(y) > 1) return;
      var fade = Math.min((3.05 - star.z) * 1.4, 1), near = 1 / (0.35 + star.z);
      var streak = Math.hypot(x, y) * Math.abs(travel) * 0.040 / star.z * height;
      put(((x + focusX) / aspect + 0.5) * width, (y + focusY + 0.5) * height, 0.7 + near * 0.95, streak < 1.5 ? 0 : streak, star.tone[0], star.tone[1], star.tone[2], fade * Math.min(near * 0.62, 0.95) * night * rush, Math.atan2(y, x));
    });
  }

  function traceSand(view, dt) {
    var amount = view.sand * (0.42 + warp * 1.2 + pointer.wake * 0.4);
    if (amount < 0.02) return;
    var blow = 0.045 + warp * 0.75 + Math.min(Math.abs(speed) * 0.00005, 0.16);
    var floor = clamp(view.horizon + 0.5, -0.1, 0.6), aspect = width / height, count = Math.round(SAND_COUNT * clamp(amount, 0.12, 1));
    for (var n = 0; n < count; n++) {
      var g = grains[n], near = 0.35 + g.depth * 1.5;
      if (g.y === null) g.y = mix(-0.02, floor + 0.02 + g.lift * (0.12 + warp * 0.35), Math.random());
      var swirl = Math.sin(g.x * 9 + clock * 0.42 + g.beat) + Math.sin(g.y * 13 - clock * 0.31 + g.beat * 1.7);
      var aimX = -blow * near * (0.75 + 0.35 * Math.sin(clock * 0.23 + g.y * 5)), aimY = swirl * 0.0065 * near + warp * 0.05 * (0.5 + Math.sin(g.beat));
      var dx = (g.x - pointer.x) * aspect, dy = g.y - pointer.y, reach = Math.exp(-(dx * dx + dy * dy) * 34) * pointer.wake;
      aimX += (pointer.vx * 0.55 - dy * 1.5 * Math.sign(pointer.vx || 1)) * reach;
      aimY += (pointer.vy * 0.55 + dx * 1.5 * Math.sign(pointer.vx || 1)) * reach;
      g.vx = approach(g.vx, aimX, 3.2, dt);
      g.vy = approach(g.vy, aimY, 3.2, dt);
      g.x += g.vx * dt;
      g.y += g.vy * dt;
      if (g.x < -0.05 || g.x > 1.08 || g.y < -0.08 || g.y > 1.08) { seed(g, false); continue; }
      var height01 = clamp((floor + 0.14 + warp * 0.4 - g.y) / 0.16, 0, 1);
      var flicker = 0.6 + 0.4 * Math.sin(clock * (1.1 + near) + g.beat);
      var alpha = g.light * flicker * height01 * Math.min(amount * 1.2, 1) * mix(0.40, 0.30, day) * mix(1, 0.6, g.depth);
      var pace = Math.hypot(g.vx * width, g.vy * height), core = 0.55 + g.depth * g.depth * g.depth * 1.3;
      put(g.x * width, g.y * height, core, Math.min(pace * (0.008 + 0.06 * g.trail), 120), mix(1.0, 0.78, day), mix(0.72, 0.54, day), mix(0.42, 0.28, day), alpha, Math.atan2(g.vy * height, g.vx * width));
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
    for (var n = 0; n < 4; n++) gl.disableVertexAttribArray(n);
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
    var aspect = width / height, tall = clamp(aspect / 1.6, 0.42, 1.25), panX = pointer.panX, panY = pointer.panY;
    var radius = view.radius * mix(1, tall, 0.55), dune = mix(view.dune, 1, day), skyline = mix(view.horizon, Math.max(view.horizon, -0.37), day) + panY * 0.008;
    var heartX = view.x * tall - panX * 0.010, heartY = view.top - radius + panY * 0.005, angle = view.angle + (1 - Math.min(tall, 1)) * 0.10;
    var strength = view.sun * (1 + warp * 0.35);
    Object.keys(ready).forEach(function (name) { if (ready[name].on) ready[name].seen = Math.min(ready[name].seen + dt / 1.4, 1); });

    gl.bindFramebuffer(gl.FRAMEBUFFER, frame);
    gl.viewport(0, 0, frameWidth, frameHeight);
    gl.disable(gl.BLEND);
    gl.useProgram(vista.program);
    [["dunes", land], ["grit", grit], ["sky", photos.sky], ["moon", photos.moon], ["dawn", photos.dawn], ["limb", photos.limb]].forEach(function (pair, unit) {
      attach(unit, pair[1]);
      gl.uniform1i(vista[pair[0]], unit);
    });
    gl.uniform2f(vista.size, frameWidth, frameHeight);
    gl.uniform1f(vista.time, clock % 4000);
    gl.uniform1f(vista.horizon, skyline);
    gl.uniform1f(vista.glide, glide);
    gl.uniform1f(vista.altitude, footing(glide) + mix(view.altitude, Math.min(view.altitude, 2.2), day));
    gl.uniform1f(vista.yaw, panX * 0.026 - 0.05);
    gl.uniform1f(vista.day, day);
    gl.uniform1f(vista.dune, dune);
    gl.uniform1f(vista.lens, 1.12 - warp * 0.26);
    gl.uniform1f(vista.haze, view.haze);
    gl.uniform1f(vista.orbital, view.orbital);
    gl.uniform1f(vista.spin, clock * 0.0011 + (view.horizon - SCENES.horizon.horizon) * 0.16);
    gl.uniform1f(vista.gust, clamp(warp + Math.abs(speed) * 0.00008, 0, 1));
    gl.uniform4f(vista.planet, heartX, heartY, radius, view.glow);
    gl.uniform2f(vista.sun, angle, strength);
    gl.uniform2f(vista.pan, panX, panY);
    gl.uniform4f(vista.ready, ease(ready.sky.seen), ease(ready.moon.seen), ease(ready.dawn.seen), ease(ready.limb.seen));
    if (aspect < 0.8) gl.uniform3f(vista.moonSpot, stage === "home" ? -0.31 + 0.62 * Math.min(1, Math.max(0, (0.10 - view.x) / 0.22)) : 0.30, stage === "home" ? 0.042 : 0.335, 0.030 * view.dune);
    else gl.uniform3f(vista.moonSpot, stage === "home" ? -0.405 : 0.43, stage === "home" ? 0.030 : 0.33, (stage === "home" ? 0.052 : 0.034) * view.dune);
    fill(vista.program);
    attach(0, texture);
    gl.generateMipmap(gl.TEXTURE_2D);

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
    gl.useProgram(print.program);
    gl.uniform1i(print.frame, 0);
    gl.uniform2f(print.grid, frameWidth, frameHeight);
    gl.uniform2f(print.sunSpot, (heartX + Math.cos(angle) * (radius + 0.004)) / aspect + 0.5, heartY + Math.sin(angle) * (radius + 0.004) + 0.5);
    gl.uniform1f(print.time, clock * 7.31 % 1);
    gl.uniform1f(print.warp, warp);
    gl.uniform1f(print.day, day);
    gl.uniform1f(print.veil, mix(view.veil, clamp(1 - view.cap * 0.30, 0.55, 1), day));
    gl.uniform1f(print.ceiling, view.cap * (aspect < 0.8 ? 1.4 : 1));
    gl.uniform1f(print.flare, Math.min(strength, 1));
    gl.uniform1f(print.levels, Math.floor(Math.log2(Math.max(frameWidth, frameHeight))));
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
    var goal = root.getAttribute("data-look") === "paper" ? 1 : 0;
    day = Math.abs(goal - day) < 0.004 ? goal : approach(day, goal, 3.4, dt);
    pointer.panX = approach(pointer.panX, pointer.x * 2 - 1, 2.6, dt);
    pointer.panY = approach(pointer.panY, pointer.y * 2 - 1, 2.6, dt);
    pointer.wake = approach(pointer.wake, 0, 1.5, dt);
    pointer.vx = approach(pointer.vx, 0, 2.6, dt);
    pointer.vy = approach(pointer.vy, 0, 2.6, dt);
    clock += flow * (1 + warp * 0.7);
    glide += flow * (0.16 + warp * 7.5 + clamp(speed * 0.0008, -0.9, 1.6));
    if (glide > REACH - 40) glide = OPENING;
    if (glide < 4) glide = 4;
    root.style.setProperty("--warp", warp.toFixed(3));
    paint(sceneAt(seen), flow || (paused ? dt : 0));
    var developed = Object.keys(ready).every(function (name) { return !ready[name].on || ready[name].seen === 1; });
    if (paused && developed && seen === target && (day === 0 || day === 1)) { cancelAnimationFrame(request); request = last = 0; }
  }
  function wake() { if (paused && !resting && !request && !fixedView() && !document.hidden) request = requestAnimationFrame(tick); }

  function chapter() {
    if (stage === "read") return "drift";
    return marks.reduce(function (name, mark) { return mark.top <= scrollY + height * 0.55 ? mark.scene : name; }, marks.length ? marks[0].scene : "approach");
  }
  var shown = "", turning = 0;
  function turn() {
    if (mode() !== "still" || turning || chapter() === shown) return;
    canvas.classList.add("is-turning");
    turning = setTimeout(function () {
      turning = 0;
      poster();
      canvas.classList.remove("is-turning");
    }, calm.matches ? 0 : 260);
  }
  function poster() {
    shown = chapter();
    var view = SCENES[shown];
    seen = scrollY;
    clock = 14;
    glide = OPENING;
    speed = warp = 0;
    day = root.getAttribute("data-look") === "paper" ? 1 : 0;
    paint(view, 0);
  }

  function run() {
    cancelAnimationFrame(request);
    request = 0;
    last = 0;
    root.setAttribute("data-cosmos", mode());
    fit();
    if (fixedView()) poster(); else request = requestAnimationFrame(tick);
  }

  document.body.insertBefore(canvas, document.body.firstChild);
  run();
  develop();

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
    if (!document.hidden && !resting && !fixedView()) request = requestAnimationFrame(tick);
  });
  addEventListener("scroll", function () { wake(); turn(); }, { passive: true });
  new MutationObserver(function () { if (fixedView()) poster(); else wake(); }).observe(root, { attributes: true, attributeFilter: ["data-look"] });

  addEventListener("pointermove", function (e) {
    var x = e.clientX / width, y = 1 - e.clientY / height;
    pointer.vx = clamp(pointer.vx + (x - pointer.x) * 9, -1.6, 1.6);
    pointer.vy = clamp(pointer.vy + (y - pointer.y) * 9, -1.6, 1.6);
    pointer.wake = Math.min(pointer.wake + Math.hypot(x - pointer.x, y - pointer.y) * 9, 1);
    pointer.x = x;
    pointer.y = y;
  }, { passive: true });

  var QUIET = "a, button, input, select, textarea, summary, details, label, pre, code, h1, h2, h3, p, dl, li, img, figure, article, table, canvas, iframe, [data-cmp], [data-live]";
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
  canvas.addEventListener("webglcontextrestored", function () { if (setUp()) { run(); develop(); } });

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
    seek: function (z) { glide = z; },
    rest: function (value) {
      if (resting === value) return;
      resting = value;
      cancelAnimationFrame(request);
      request = last = 0;
      if (!resting && !fixedView() && !document.hidden) request = requestAnimationFrame(tick);
    },
    state: function () { return { quality: quality, average: average, speed: speed, warp: warp, day: day, glide: glide, mode: mode(), scroll: seen, frame: [frameWidth, frameHeight], motes: used }; }
  };
})();
