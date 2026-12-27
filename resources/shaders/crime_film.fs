in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
float grey(vec3 c) { return dot(c, vec3(.24, .62, .14)); }
void main() {
  float l = grey(at(uv));
  // Halation: the lamps burn into the film around them.
  float glow = 0.0;
  for (int i = 0; i < 12; i++) {
    float a = float(i) * 2.39996;
    for (int j = 1; j <= 3; j++) {
      float r = float(j) * 7.0 / size.y;
      glow += smoothstep(.72, 1.0, grey(at(uv + vec2(cos(a) / aspect, sin(a)) * r))) / float(j);
    }
  }
  glow /= 22.0;
  l = clamp((l - .055) * 1.22, 0.0, 1.0);
  l = l * l * (3.0 - 2.0 * l);
  l = pow(l, 1.28) * 1.06;
  l += glow * .38 * (1.0 - l);
  l *= 1.0 - .42 * smoothstep(.45, 1.12, length((uv - .5) * vec2(aspect, 1)));
  l += (dice(floor(gl_FragCoord.xy / 1.5) + floor(time * 24.0) * 71.0) - .5) * .075 * (1.1 - l);
  result = vec4(vec3(clamp(l, 0.0, 1.02)) * vec3(.985, .995, 1.03), 1);
}
