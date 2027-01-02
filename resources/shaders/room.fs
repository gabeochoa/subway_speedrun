in vec3 P; in vec3 G; in vec3 N; in vec2 uv; in vec2 lm; in vec2 hm; flat in vec3 tint; flat in float fade; uniform float inner, dirt, printed; uniform int is_glass, see_through, yellow, water, mezz, wall, ceil, door_count, chrome; uniform vec4 doors[24];
uniform sampler2D color, bumps, baked, hue, border; uniform samplerCube cubemap; uniform float brightest; uniform vec3 cam; uniform vec4 look; uniform float metal, tinted; uniform int use_grid, is_lamp;
uniform vec2 bay; uniform float ceiling, level; uniform vec4 walls, lie; uniform vec3 floor_c, wall_c, roof_c, lamp_c; uniform vec4 lamps[8]; uniform int lamp_count;
out vec4 result;
#ifdef CAR  // only a car asks for these, and sending them along with every corner of the station is slow
flat in vec4 frame; flat in vec4 lifted; flat in vec2 climb;
#endif
// What a shiny surface sees: a box with the bay's lamps repeated along it.
vec3 mirror(vec3 p, vec3 r, float rough) {
  vec3 q = sign(r + 1e-9) * max(abs(r), vec3(1e-4));
  float tx = (r.x > 0.0 ? walls.y - p.x : walls.x - p.x) / q.x, tz = (r.z > 0.0 ? walls.w - p.z : walls.z - p.z) / q.z, ty = (r.y > 0.0 ? ceiling - p.y : -p.y) / q.y, side = min(tx, tz);
  if (side < ty) return wall_c * (.55 + .45 * smoothstep(-.2, 2.4, p.y + r.y * side));
  if (r.y < 0.0) return floor_c;
  if (ty <= .02) return roof_c;
  vec3 h = p + r * ty; float d = (.05 + rough * 1.6) * ty * .45 + .02, k = 0.0; vec2 b = vec2(mod(h.x, bay.x), mod(-h.z, bay.y));
  for (int i = 0; i < lamp_count; i++) { vec4 l = lamps[i]; vec2 o = abs(b - l.xy); o = min(o, bay - o); k += (1.0 - smoothstep(l.z - d * .3, l.z + d, o.x)) / (1.0 + d * .67 / l.z) * (1.0 - smoothstep(l.w - d, l.w + d, o.y)); }
  return roof_c + lamp_c * k;
}
// The light picture is either whole colors, or brightness with the color kept apart, small.
vec3 light_here() {
  if (use_grid == 1) return grid_light(G, normalize(N)) * lm.x;
  if (brightest == 0.0) return texture(baked, lm).rgb;
  float b = texture(baked, lm).r; vec2 h = texture(hue, hm).rg; return b * b * brightest * 3.0 * vec3(h.x, 1.0 - h.x - h.y, h.y);
}
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float cloud(vec2 p) {  // a dice at each of four corners, and what two of them have in common is worked out once
  vec2 i = floor(p), f = fract(p); f *= f * (3.0 - 2.0 * f);
  vec2 x = fract(vec2(i.x, i.x + 1.0) * 123.34), y = fract(vec2(i.y, i.y + 1.0) * 456.21), dx = x * (x + 45.32), dy = y * (y + 45.32);
  vec2 low = dx + dy.x, high = dx + dy.y, a = fract((x + low) * (y.x + low)), b = fract((x + high) * (y.y + high));
  return mix(mix(a.x, a.y, f.x), mix(b.x, b.y, f.x), f.y);
}
#ifdef CAR
// Something at slope at, seen through a smear this tall.
float above(float slope, float at, float smear) { return smoothstep(at - smear, at + smear, slope); }
float glint(float slope, float at, float half_tall, float smear) { float w = half_tall + smear, o = (slope - at) / w; return exp(-o * o * 1.6) * half_tall / w; }
// What the side of a car sees across the platform: the yellow edge, the floor, columns and people, and the lamps.
// Steel is brushed along the car, so it smears all that up and down.  Glass does not.
vec3 platform(vec3 p, vec3 r, float along, float way, float smear) {
  float o = max(abs(r.x), .04), up = r.y / o, h = p.y + .02, s = smear;
  vec3 c = mix(mix(vec3(.02), vec3(.31, .24, .11), above(up, -h / .15, s)), floor_c * 2.4, above(up, -h / .72, s));
  c = mix(c, wall_c * .80, above(up, -h / 7.0, s)); c = mix(c, roof_c * .40, above(up, (2.8 - h) / 7.0, s));
  c += lamp_c * (glint(up, (2.95 - h) / .60, .05, s) * .34 + glint(up, (2.95 - h) / 3.9, .02, s) * .22 + glint(up, (2.95 - h) / 7.2, .02, s) * .60);
  float t = 1.13 / o, z = along + r.z * way * t, w = .17 + (.02 + smear * .07) * t, d = abs(mod(z + 2.25, 4.5) - 2.25), row = (1.0 - smoothstep(w * .45, w + .10, d)) * min(1.0, .5 / w);
  row *= above(up, -h / 1.13, s) * (1.0 - above(up, (2.7 - h) / 1.13, s)); 
  float far = along + r.z * way * 3.2 / o, crowd = smoothstep(.52, .80, cloud(vec2(far * 1.15, 7.0))) * above(up, -h / 3.2, s) * (1.0 - above(up, (1.65 - h) / 3.2, s * .8));
  c *= 1.0 - .62 * crowd * min(1.0, 3.0 * o); return mix(c, tint * .13 + .010, row * .92);
}
// And what the inside of a car sees: the other side of it.
vec3 cabin(vec3 p, vec3 r, float along, float way, float smear) {
  float o = max(abs(r.x), .06), up = r.y / o, h = p.y, d = 1.5 * inner, s = smear + .02; vec3 c = mix(vec3(.022, .022, .024), vec3(.13, .135, .17), above(up, (.40 - h) / d, s));
  c = mix(c, vec3(.30, .30, .29), above(up, (.86 - h) / d, s)); c = mix(c, vec3(.44, .42, .39), above(up, (1.72 - h) / d, s)); c += lamp_c * .8 * glint(up, (2.06 - h) / d, .03, s);
  float z = along + r.z * way * d / o; return c * (.62 + .60 * cloud(vec2(z * 1.7, 3.0)));
}
// A car turns everything round to face the way it does.  For a door leaf, lifted.w says which of its faces looks out.
vec3 car_shine(vec3 n, vec3 r, float rough, bool sharp) {
  float s = sin(frame.w), c = cos(frame.w); vec3 v = P - frame.xyz; v.y -= dot(climb, v.xz); v = vec3(c * v.x - s * v.z, v.y, s * v.x + c * v.z); n = vec3(c * n.x - s * n.z, n.y, s * n.x + c * n.z); r = vec3(c * r.x - s * r.z, r.y, s * r.x + c * r.z);
  bool leaf = lifted.w < 0.0, outer = leaf || abs(v.x) > inner; float side = leaf ? lifted.w + 2.0 : sign(v.x), along = lifted.x - lifted.z * v.z;
  if (abs(n.y) > .6 || abs(n.z) > .8) { if (!outer) { vec3 k = vec3(2.16, 1.29, 1); v *= k; r *= k; } return mirror(v, r, rough) * (abs(n.z) > .8 && outer ? .7 : 1.0); }
  r.z += sharp ? 0.0 : .10 * (cloud(vec2(along * 2.3, 1.0)) - .5) * abs(r.x);
  if (outer && n.x * side > 0.0) return platform(v, r, along, -lifted.z, sharp ? .015 : .42);
  return cabin(v, r, along, -lifted.z, sharp ? .02 : .34);
}
#endif
vec3 shine_at(vec3 n, vec3 r, float rough, bool sharp) {
#ifdef CAR
  if (inner != 0.0) return car_shine(n, r, rough, sharp);
#endif
  vec3 p = P - vec3(0, level + P.y - G.y + dot(lie.zw, P.xz), 0); mat2 t = mat2(lie.x, -lie.y, lie.y, lie.x); p.xz = t * p.xz; r.xz = t * r.xz; if (n.y > .7) p.y = 0.0; return mirror(p, r, rough); }
// Years of feet, leaks and steel dust.  It follows the station, so no two tiles of a picture look the same.
float grime(vec3 n) {
  if (abs(n.y) > .6) {
    float worn = .74 + .22 * cloud(G.xz * .47) + .20 * cloud(G.xz * 1.9 + 9.0) + .12 * cloud(G.xz * 7.3 + 5.0);
    return worn * (1.06 - .16 * smoothstep(.45, .85, cloud(G.xz * .16 + 31.0))) * (1.0 - .22 * smoothstep(.66, .84, cloud(G.xz * .85 + 17.0)));
  }
  float u = abs(n.x) > abs(n.z) ? G.z : G.x; return .78 + .16 * cloud(vec2(u * .8, G.y * .7)) + .26 * cloud(vec2(u * 5.5 + 3.0, G.y * .45));
}
// The yellow edge: most of it is old and pitted, and here and there somebody has put in a new tile.
vec3 scuffed(vec3 a) {
  float near = 1.0 - smoothstep(.006, .025, max(fwidth(G.x), fwidth(G.z))), old = smoothstep(.35, .75, cloud(G.xz * 2.3 + 4.0)), pits = smoothstep(.62, .78, cloud(G.xz * 52.0)) * old;
  a *= dice(floor(G.xz / .61) * .731 + 3.1) > .8 ? 1.08 : .84; return mix(a * (1.0 - .16 * old), vec3(.05, .045, .035), .7 * near * pits + .10 * (1.0 - near) * old);
}
void main() {
  if (fade < 1.0) { vec2 q = floor(gl_FragCoord.xy); if (fract(52.9829189 * fract(dot(q, vec2(.06711056, .00583715)))) > fade) discard; }
#ifdef DOORS  // only walls with a service door near them get this brush, for the same reason gates get theirs: a discard anywhere in the shader stops the graphics card skipping what is hidden, even when the uniform says no
  if (wall == 1) for (int i = 0; i < door_count; i++) {  // a real opening where a service door stands
    vec2 q = P.xz - doors[i].xy; float c = cos(doors[i].z), s = sin(doors[i].z);
    if (abs(c * q.x - s * q.y) < .58 && abs(s * q.x + c * q.y) < .20 && P.y > doors[i].w - .05 && P.y < doors[i].w + 2.27) discard;
  }
#endif
  if (is_lamp == 1) { result = vec4(lamp_c * .62, 1); return; }
  if (is_glass == 1) {
    vec3 n = normalize(N), v = normalize(cam - P), r = reflect(-v, n); float F = .07 + .93 * pow(max(1.0 - max(dot(n, v), 0.0), 0.0), 4.0);
    if (abs(bay.x - 3.2) < .01 && abs(ceiling - 4.8) < .01) F *= .22;  // Fulton Center glass: a light reflection, not a second hall
    result = vec4(min(shine_at(n, r, .02, true), vec3(5)) * F, .16 + .84 * F); return;
  }
  vec4 t = texture(color, uv);
#ifdef HOLES  // as soon as a shader may leave dots out, the graphics card can no longer skip what is hidden. So only gates and grates get this one
  if (t.a < .08) discard;
#endif
  vec3 a = t.rgb * mix(vec3(1), tint, tinted), g = normalize(N), n = g; if (dirt > 0.0) a *= mix(1.0, grime(g), dirt); if (yellow == 1) a = scuffed(a);
  if (look.w > 0.0) {
    vec3 dp1 = dFdx(P), dp2 = dFdy(P); vec2 d1 = dFdx(uv), d2 = dFdy(uv); vec3 p2 = cross(dp2, n), p1 = cross(n, dp1), T = p2 * d1.x + p1 * d2.x, B = p2 * d1.y + p1 * d2.y; float k = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-12));
    vec2 m = (texture(bumps, uv).rg * 2.0 - 1.0) * vec2(look.w, -look.w); n = normalize(T * k * m.x + B * k * m.y + n * sqrt(max(0.0, 1.0 - dot(m, m))));
  }
  if (water == 1 && abs(g.y) > .7) {  // a film of water is never quite flat, so a lamp in it breaks up instead of sitting there whole
    vec2 w = G.xz;
    n = normalize(n + vec3(sin(w.x * 19.0 + sin(w.y * 7.0) * 2.0) + .5 * sin(w.x * 47.0 - w.y * 29.0), 0.0,
                           sin(w.y * 23.0 + sin(w.x * 6.0) * 2.0) + .5 * sin(w.y * 53.0 + w.x * 27.0)) * .0025);
  }
  vec3 L = printed > 0.0 ? min(light_here(), vec3(printed)) : light_here(), v = normalize(cam - P), r = reflect(-v, n);
  if (ceil == 1) L = mix(L, vec3(dot(L, vec3(.33))), .38) * .85 * pow(max(dot(L, vec3(.33)), .01), -.75);  // even paint: bake noise smoothed away, a soft pool round each lamp  // light beige gray paint, measured in the walks, not brown
  if (mezz != 0) L *= 3.1 * pow(max(dot(L, vec3(.33)), .01), -.38);  // slow pools under the lamps, dark between them, as measured in the walks
  float nv = clamp(dot(n, v), 0.0, 1.0), F = look.y + (1.0 - look.y) * pow(1.0 - nv, 5.0) * (1.0 - look.x * .8), lum = dot(L, vec3(.33));
  if (yellow == 1) F = look.y + (F - look.y) * .12;  // rubber full of little domes is no mirror, not even along it
  if (chrome == 1) { result = vec4(texture(cubemap, r).rgb * .75 + a * L * .12, 1); return; }   // the station itself, in the direction the eye is mirrored to
  vec3 c = a * L * (1.0 + .35 * (n.y - g.y)) * (1.0 - metal * .92) + (mezz != 0 ? vec3(0) : shine_at(g, r, look.x, false)) * (.25 + 1.2 * min(lum, 1.0)) * mix(vec3(F), a * 2.7 * (.7 + .3 * F), metal);
  if (mezz != 0) {  // replaced tiles by place, one small spot in about sixty square metres
    if (roll(uvec2(ivec2(floor(P.xz / .9)))) > .992) c *= vec3(1.10, 1.12, 1.16);
    // the tubes as soft long reflections on worn waxed tile, and nothing else bright. The
    // lower rooms get one long soft glow down the row, never the broken dashes a bay at a
    // time used to cut it into.
    vec3 hit = P + r * (2.85 / max(r.y, .05));
    if (mezz == 5) {  // Broadway tile is mostly matte, with only a little worn shine toward the tubes
      vec2 q = mat2(.974, -.225, .225, .974) * hit.xz; vec2 cell = abs(mod(q, 4.57) - 2.285);
      c += vec3(1.04, 1.00, .94) * (1.0 - smoothstep(1.65, 2.10, cell.x)) * (1.0 - smoothstep(.07, .58, abs(cell.y - 1.705))) * (.004 + .065 * pow(1.0 - nv, 3.0));
    } else if (mezz >= 3) {  // the real tube rows: two long bright spots a 4.57 m bay, in that hall's own frame, never bands sideways across the floor
      vec2 q = (mezz == 3 ? mat2(.875, -.485, .485, .875) : mat2(.974, -.225, .225, .974)) * hit.xz; vec2 cell = abs(mod(q, 4.57) - 2.285);
      c += vec3(1.08, 1.05, 1.00) * (1.0 - smoothstep(1.65, 2.10, cell.x)) * (1.0 - smoothstep(.07, .58, abs(cell.y - 1.705))) * (.012 + .33 * pow(1.0 - nv, 3.0));
    } else {
      vec2 q = mat2(.94, -.34, .34, .94) * hit.xz; vec2 cell = abs(mod(q, 3.6) - 1.8);
      c += mezz == 2 ? vec3(1.02, 1.05, 1.07) * (1.0 - smoothstep(.10, .85, cell.y)) * (.008 + .105 * pow(1.0 - nv, 5.0))
                     : vec3(1.05, 1.08, 1.10) * (1.0 - smoothstep(.7, 1.4, cell.x)) * (1.0 - smoothstep(.08, .34, cell.y)) * (.012 + .16 * pow(1.0 - nv, 5.0));
    }
  }
  if (water == 1) {  // looking down it only darkens the tile. Along it, it is a mirror
    float here = .02 + .98 * pow(1.0 - nv, 5.0);  // Schlick: a few percent from above, nearly everything along it
    // The tubes over it, found from the reflected ray itself: a prop does not know which hall's lamps it is under.
    vec3 hit = P + r * (2.85 / max(r.y, .05));
    vec2 q = mat2(.94, -.34, .34, .94) * hit.xz;
    vec2 cell = abs(mod(q, 3.6) - 1.8);
    float tube = (1.0 - smoothstep(1.05, 1.35, cell.x)) * (1.0 - smoothstep(.055, .11, cell.y));
    float column = 0.0;
    for (int i = 1; i <= 10; i++) {  // a painted column standing in the reflected ray, before the ceiling
      vec3 q = P + r * (float(i) * .45);
      vec2 g2 = abs(mod(q.xz + vec2(14.7, 36.3), 4.57) - 2.285);
      column = max(column, (1.0 - smoothstep(.18, .34, length(g2))) * (1.0 - smoothstep(2.2, 2.9, q.y - P.y)));
    }
    vec3 seen = a * L + vec3(.02, .10, .05) * column * here * 3.0 + vec3(1.15, 1.18, 1.22) * tube * here * 2.2 * (.4 + min(lum, 1.0));
    if (abs(bay.x - 3.2) < .01 && abs(ceiling - 4.8) < .01) {  // Fulton Center's slate alone: its plan is the only 3.2 bay under a 4.8 ceiling
      // Plain dark slate. The old version reflected a repeating bay of round lamps that do
      // not hang in those places, so every concourse floor got a regular grid of white dots.
      // These segments are the lamp strips tools/fulton_st.py really builds, in station x and
      // d with their height. A soft streak runs toward the viewer from each strip and shows
      // only at a low angle. From above, the slate is just slate. Its baked light is mostly
      // neutralised too, or shop and screen pools tint whole stones green and brown.
      vec3 rr = reflect(-v, g); float graze = pow(1.0 - nv, 4.0), streak = 0.0;
      vec4 strips[23] = vec4[23](
        vec4(-116, -96, -6, 7.74), vec4(-108, -93, -14, 7.74), vec4(-141, -126, -24, 7.74), vec4(-108, -96, -24, 7.74),
        vec4(-141, -126, -30, 7.74), vec4(-120, -100, -30, 7.74), vec4(-141, -128, -36, 7.74), vec4(-122, -104, -36, 7.74),
        vec4(-140, -124, -40.5, 7.74), vec4(-118, -109, -40.5, 7.74),
        vec4(-162, -142, -16, 7.58), vec4(-162, -142, -21, 7.58), vec4(-180, -170, -28, 7.42), vec4(-180, -172, -8, 7.42),
        vec4(-146, -134, 12, 15.88), vec4(-128, -114, 12, 15.88), vec4(-140, -122, 6, 15.88), vec4(-140, -122, 0, 15.88),
        vec4(-150, -140, -10, 15.88), vec4(-122, -112, -10, 15.88), vec4(-146, -126, -22, 15.88),
        vec4(-144, -130, -30, 15.88), vec4(-124, -115, -30, 15.88));
      int lo = P.y < 8.0 ? 0 : P.y < 13.0 ? 14 : 23, hi = P.y < 8.0 ? 14 : 23;
      for (int i = lo; i < hi; i++) {
        vec4 q = strips[i];
        vec3 up = P + rr * ((q.w - P.y) / max(rr.y, .05));  // where this floor spot's reflected ray meets the strip's height
        vec2 hit = vec2(up.x, -up.z);
        float far = length(vec2(hit.x - clamp(hit.x, q.x, q.y), hit.y - q.z));
        streak = max(streak, exp(-pow(far / .48, 2.0)));  // blurred to about a metre wide
      }
      vec2 rel = P.xz - vec2(-131.0, 11.0); float rad = length(rel), ang = atan(rel.y, rel.x);
      float ring = P.y < 8.0 ? 8.4 : P.y < 13.0 ? 8.2 : P.y < 18.0 ? 11.0 : P.y < 23.0 ? 12.4 : -10.0;
      float stripe = exp(-pow((rad - ring) / 1.15, 2.0)) * (.55 + .45 * cloud(vec2(ang * 3.0, rad * .8)));
      vec3 screen = mix(vec3(.05, .28, 1.0), vec3(.55, .18, .95), .5 + .5 * sin(ang * 3.0 + 1.2));
      screen += vec3(.55) * smoothstep(.75, 1.0, sin(ang * 4.0 - .6));
      seen = a * mix(vec3(dot(L, vec3(.33))), L, .15) * 13.0 + vec3(1.0, .92, .80) * streak * .12 * graze * (.35 + min(lum, 1.0))
           + screen * stripe * (.01 + .125 * graze) * (.4 + min(lum, 1.0));  // half the old violet
    }
    result = vec4(seen, clamp(t.a * (1.0 + 1.7 * here), 0.0, 1.0));
    return;
  }
#ifdef HOLES
  result = vec4(c, clamp((t.a - .5) / max(fwidth(t.a), 1e-3) + .5, 0.0, 1.0));  // smooth edges round what is left out
#else
  result = see_through == 1 ? vec4(c, t.a) : vec4(c + look.z * a * t.a, 1);
#endif
}
