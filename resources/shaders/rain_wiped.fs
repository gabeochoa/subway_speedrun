in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float cloud(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3.0 - 2.0 * f); return mix(mix(dice(i), dice(i + vec2(1, 0)), f.x), mix(dice(i + vec2(0, 1)), dice(i + vec2(1, 1)), f.x), f.y); }
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
void main() {
  // One wipe with a sleeve: most of it goes, and what is left is streaks and a few drops at the edges.
  float streak = smoothstep(.55, .9, cloud(vec2(uv.x * 2.0, uv.y * 34.0) + 9.0));
  vec2 bent = uv + vec2(streak * .006, (cloud(uv * 18.0) - .5) * .004 * streak);
  vec3 c = at(bent);
  float bright = smoothstep(.7, .98, dot(at(uv + vec2(0, .08)), vec3(.3, .59, .11)));
  c += streak * bright * .12;
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
