in vec3 P; in vec3 G; in vec3 N; in vec2 uv; in vec2 lm; flat in vec3 tint; flat in vec4 frame; flat in float base; uniform float inner;
uniform sampler2D color, bumps, baked, hue; uniform float brightest; uniform vec3 cam; uniform vec4 look; uniform float metal, tinted; uniform int use_grid, is_lamp;
uniform vec2 bay; uniform float ceiling, level; uniform vec4 walls; uniform vec3 floor_c, wall_c, roof_c, lamp_c; uniform vec4 lamps[6]; uniform int lamp_count;
out vec4 result;
// What a shiny surface sees: a box with the bay's lamps repeated along it.
vec3 mirror(vec3 p, vec3 r, float rough) {
  vec3 q = sign(r + 1e-9) * max(abs(r), vec3(1e-4));
  float tx = (r.x > 0.0 ? walls.y - p.x : walls.x - p.x) / q.x, tz = (r.z > 0.0 ? walls.w - p.z : walls.z - p.z) / q.z, ty = (r.y > 0.0 ? ceiling - p.y : -p.y) / q.y, side = min(tx, tz);
  if (side < ty) return wall_c * (.55 + .45 * smoothstep(-.2, 2.4, p.y + r.y * side));
  if (r.y < 0.0) return floor_c;
  if (ty <= .02) return roof_c;
  vec3 h = p + r * ty; float d = (.05 + rough * 1.6) * ty * .45 + .02, k = 0.0; vec2 b = vec2(mod(h.x, bay.x), mod(-h.z, bay.y));
  for (int i = 0; i < lamp_count; i++) { vec4 l = lamps[i]; vec2 o = abs(b - l.xy); o = min(o, bay - o); k += smoothstep(l.z + d, l.z - d * .3, o.x) / (1.0 + d * .67 / l.z) * smoothstep(l.w + d, l.w - d, o.y); }
  return roof_c + lamp_c * k;
}
// The light picture is either whole colors, or brightness with the color kept apart, small.
vec3 light_here() {
  if (use_grid == 1) return grid_light(G, normalize(N)) * lm.x;
  if (brightest == 0.0) return texture(baked, lm).rgb;
  float b = texture(baked, lm).r; vec2 h = texture(hue, lm).rg; return b * b * brightest * 3.0 * vec3(h.x, 1.0 - h.x - h.y, h.y);
}
// A subway car sees its own surroundings: turn everything round to face the way it does.  Inside, the lamps are closer.
vec3 shine_at(vec3 p, vec3 r, float rough) {
  if (inner == 0.0) return mirror(p - vec3(0, level + base, 0), r, rough);
  float s = sin(frame.w), c = cos(frame.w); vec3 v = p - frame.xyz; v = vec3(c * v.x - s * v.z, v.y, s * v.x + c * v.z); r = vec3(c * r.x - s * r.z, r.y, s * r.x + c * r.z);
  if (abs(v.x) < inner) { vec3 k = vec3(2.16, 1.29, 1); v *= k; r *= k; }
  return mirror(v, r, rough);
}
void main() {
  if (is_lamp == 1) { result = vec4(lamp_c * .62, 1); return; }
  vec4 t = texture(color, uv); vec3 a = t.rgb * mix(vec3(1), tint, tinted), g = normalize(N), n = g;
  if (look.w > 0.0) {
    vec3 dp1 = dFdx(P), dp2 = dFdy(P); vec2 d1 = dFdx(uv), d2 = dFdy(uv); vec3 p2 = cross(dp2, n), p1 = cross(n, dp1), T = p2 * d1.x + p1 * d2.x, B = p2 * d1.y + p1 * d2.y; float k = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-12));
    vec2 m = (texture(bumps, uv).rg * 2.0 - 1.0) * vec2(look.w, -look.w); n = normalize(T * k * m.x + B * k * m.y + n * sqrt(max(0.0, 1.0 - dot(m, m))));
  }
  vec3 L = light_here(), v = normalize(cam - P), r = reflect(-v, n);
  float nv = max(dot(n, v), 0.0), F = look.y + (1.0 - look.y) * pow(1.0 - nv, 5.0) * (1.0 - look.x * .8), lum = dot(L, vec3(.33));
  vec3 c = a * L * (1.0 + .35 * (n.y - g.y)) * (1.0 - metal * .75) + shine_at(P, r, look.x) * (.25 + 1.2 * min(lum, 1.0)) * mix(vec3(F), a * 3.0 * (.7 + .3 * F), metal);
  result = vec4(c + look.z * a * t.a, 1);
}
