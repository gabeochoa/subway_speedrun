in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
float grey(vec3 c) { return dot(c, vec3(.299, .587, .114)); }
// The flattest quarter of the neighborhood wins, which paints flat shapes with hard edges.
vec3 flat_color(vec2 u, float r) {
  vec3 best = vec3(0); float least = 1e9;
  for (int q = 0; q < 4; q++) {
    vec2 s = vec2(q % 2 == 0 ? -1.0 : 1.0, q < 2 ? -1.0 : 1.0);
    vec3 sum = vec3(0), square = vec3(0);
    for (int i = 0; i <= 3; i++) for (int j = 0; j <= 3; j++) {
      vec3 c = at(u + vec2(s.x * float(i) / 3.0 * r / aspect, s.y * float(j) / 3.0 * r));
      sum += c; square += c * c;
    }
    vec3 mean = sum / 16.0;
    float spread = dot(square / 16.0 - mean * mean, vec3(1));
    if (spread < least) least = spread, best = mean;
  }
  return best;
}
float edge(vec2 u, float r) {
  float tl = grey(at(u + vec2(-r / aspect, r))), t = grey(at(u + vec2(0, r))), tr = grey(at(u + vec2(r / aspect, r)));
  float l = grey(at(u - vec2(r / aspect, 0))), rr = grey(at(u + vec2(r / aspect, 0)));
  float bl = grey(at(u + vec2(-r / aspect, -r))), b = grey(at(u - vec2(0, r))), br = grey(at(u + vec2(r / aspect, -r)));
  return length(vec2(tr + 2.0 * rr + br - tl - 2.0 * l - bl, tl + 2.0 * t + tr - bl - 2.0 * b - br));
}
void main() {
  float scale = size.y / 1080.0;
  vec3 c = flat_color(uv, 5.0 * scale / size.y);
  float l = grey(c);
  float sat = (max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b))) / max(max(c.r, max(c.g, c.b)), .001);
  c = mix(vec3(l), c, mix(.28, 1.32, smoothstep(.10, .34, sat)));  // tile stays tile, and a yellow shirt stays yellow
  float stepped = floor(clamp(l, 0.0, 1.0) * 7.0 + .5) / 7.0;
  c *= l > .004 ? mix(1.0, stepped / l, .78) : 1.0;
  c = mix(c, vec3(.96, .93, .85), .05);
  // Halftone dots only where the station is in shadow.
  vec2 grid = mat2(.866, -.5, .5, .866) * gl_FragCoord.xy / (5.0 * scale);
  float dot_r = length(fract(grid) - .5);
  float dots = smoothstep(.34, .28, dot_r) * smoothstep(.62, .18, l);
  c *= 1.0 - dots * .24;
  float line = smoothstep(.16, .34, edge(uv, 1.6 * scale / size.y));
  line = max(line, smoothstep(.30, .55, edge(uv, 3.2 * scale / size.y)) * .85);
  c = mix(c, vec3(.07, .065, .08), line * .92);
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
