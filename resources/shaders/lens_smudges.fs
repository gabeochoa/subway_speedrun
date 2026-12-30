in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float cloud(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3.0 - 2.0 * f); return mix(mix(dice(i), dice(i + vec2(1, 0)), f.x), mix(dice(i + vec2(0, 1)), dice(i + vec2(1, 1)), f.x), f.y); }
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
float print_at(vec2 p, vec2 center, float turn, float scale) {
  vec2 q = (p - center) / scale;
  q = mat2(cos(turn), -sin(turn), sin(turn), cos(turn)) * q;
  q.x *= 1.45;
  float rings = .5 + .5 * sin(length(q) * 46.0 + cloud(q * 3.0) * 5.0);
  return (1.0 - smoothstep(.35, 1.0, length(q))) * (.35 + .65 * rings);
}
void main() {
  vec3 c = at(uv);
  // You only see what is on the glass when something bright shines into it.
  vec3 light = vec3(0);
  for (int i = 0; i < 16; i++) {
    float a = float(i) * 2.39996;
    vec3 s = at(uv + vec2(cos(a) / aspect, sin(a)) * (12.0 + 260.0 * sqrt((float(i) + .5) / 16.0)) / size.y);
    light = max(light, s * smoothstep(.80, .98, dot(s, vec3(.3, .59, .11))) * (1.0 - .55 * sqrt((float(i) + .5) / 16.0)));
  }
  vec2 p = vec2(uv.x * aspect, uv.y);
  float dirt = 0.0;
  dirt += print_at(p, vec2(.34 * aspect, .30), .5, .13) * .9;
  dirt += print_at(p, vec2(.78 * aspect, .72), -.4, .10) * .75;
  dirt += print_at(p, vec2(.62 * aspect, .16), 1.1, .08) * .6;
  dirt += smoothstep(.62, .9, cloud(p * vec2(3.0, 9.0) + 7.0)) * .22;  // wiped with a sleeve, sideways
  dirt += smoothstep(.78, .96, cloud(p * 26.0)) * .18;
  c += light * dirt * .38;
  c = mix(c, c + light * .35, clamp(dirt, 0.0, 1.0) * .5);
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
