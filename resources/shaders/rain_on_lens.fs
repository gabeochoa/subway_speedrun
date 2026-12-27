in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
// One layer of drops. Each drop sits in its own cell, grows, then runs down and starts again.
vec3 drops(vec2 u, float cells, float speed, float seed, inout float cover) {
  vec2 g = vec2(u.x * aspect, u.y) * cells;
  vec2 id = floor(g);
  float luck = dice(id + seed);
  if (luck < .42) return vec3(0);
  float life = fract(time * speed * (.5 + luck) + luck * 9.0);
  vec2 center = id + vec2(.25 + .5 * dice(id + seed + 3.0), .72);
  center.y -= smoothstep(.55, 1.0, life) * 1.5;
  center.x += sin(life * 9.0 + luck * 20.0) * .035 * smoothstep(.55, 1.0, life);
  vec2 q = g - center;
  q.y *= .82;
  float r = (.07 + .10 * luck) * smoothstep(0.0, .18, life);
  float d = length(q);
  float inside = smoothstep(r, r * .82, d);
  if (inside <= 0.0) return vec3(0);
  cover = max(cover, inside);
  // A drop is a little lens: it shows the street upside down, and catches the light at the top.
  vec2 bent = u - vec2(q.x / aspect, q.y) / cells * 1.35;
  vec3 seen = at(bent) * .98 + .015;
  float shine = smoothstep(r * .55, 0.0, length(q - vec2(-r * .35, r * .42)));
  float rim = smoothstep(r * .78, r, d);
  return seen * (1.0 - rim * .45) + shine * .30;
}
void main() {
  vec3 c = at(uv);
  c *= vec3(.88, .92, 1.02);  // wet evening light
  float cover = 0.0;
  vec3 big = drops(uv, 9.0, .13, 11.0, cover);
  if (cover > 0.0) c = mix(c, big, cover * .94);
  float small_cover = 0.0;
  vec3 small = drops(uv, 23.0, .07, 47.0, small_cover);
  if (small_cover > 0.0) c = mix(c, small, small_cover * .88);
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
