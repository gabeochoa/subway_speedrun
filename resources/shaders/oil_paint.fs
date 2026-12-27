in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float cloud(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3.0 - 2.0 * f); return mix(mix(dice(i), dice(i + vec2(1, 0)), f.x), mix(dice(i + vec2(0, 1)), dice(i + vec2(1, 1)), f.x), f.y); }
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
// Eight sectors around each dot; the flattest one lays the stroke down.
vec3 stroke(vec2 u, float r) {
  vec3 best = vec3(0); float least = 1e9;
  for (int q = 0; q < 8; q++) {
    float a = float(q) * .785398;
    vec2 d = vec2(cos(a), sin(a)), n = vec2(-d.y, d.x);
    vec3 sum = vec3(0), square = vec3(0); float weight = 0.0;
    for (int i = 0; i <= 4; i++) for (int j = -2; j <= 2; j++) {
      if (abs(float(j)) > float(i) * .62 + .5) continue;
      vec2 o = d * float(i) / 4.0 + n * float(j) / 4.0;
      vec3 c = at(u + vec2(o.x / aspect, o.y) * r);
      sum += c; square += c * c; weight += 1.0;
    }
    vec3 mean = sum / weight;
    float spread = dot(square / weight - mean * mean, vec3(.3, .59, .11));
    if (spread < least) least = spread, best = mean;
  }
  return best;
}
void main() {
  float scale = size.y / 1080.0;
  vec3 c = stroke(uv, 11.0 * scale / size.y);
  float l = dot(c, vec3(.299, .587, .114));
  c = mix(vec3(l), c, 1.30);
  c = mix(c, smoothstep(0.0, 1.0, c), .18);
  // Thick paint, and the canvas under it where the paint is thin.
  vec2 p = gl_FragCoord.xy / scale;
  float bristles = cloud(vec2(p.x * .06 + cloud(p * .012) * 7.0, p.y * .55));
  float weave = sin(p.x * 2.4) * sin(p.y * 2.4);
  c *= .90 + .17 * bristles + .025 * weave * (1.0 - l);
  c += (bristles - .5) * .045 * smoothstep(.55, .95, l);
  c *= 1.0 - .14 * smoothstep(.6, 1.15, length((uv - .5) * vec2(aspect, 1)));
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
