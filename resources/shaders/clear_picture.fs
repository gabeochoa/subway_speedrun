in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
float grain(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec3 tone(vec3 c) { return pow(clamp((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0.0, 1.0), vec3(1.0 / 2.2)); }
vec3 untone(vec3 c) {
  vec3 a = clamp(pow(clamp(c, 0.0, 1.0), vec3(2.2)), 0.0, .985);
  vec3 q = 2.43 * a - 2.51, b = .59 * a - .03;
  return (-b - sqrt(max(b * b - 4.0 * q * .14 * a, 0.0))) / (2.0 * q);
}
void main() {
  vec3 c = texture(picture, uv).rgb;
  // The grain is drawn from the clock and the dot, so it can be taken back off exactly.
  float n = grain(floor(gl_FragCoord.xy / 1.6) + fract(time * 7.13) * vec2(311, 173)) - .5;
  float m = grain(floor(gl_FragCoord.xy / 3.2) + fract(time * 3.7) * vec2(97, 41)) - .5;
  c -= (n * .045 + vec3(m, -m * .4, m * .7) * .03) * (1.15 - dot(c, vec3(.33)));
  // Then undo the finish, lift the dark corners back up, and finish it again.
  vec3 y = clamp((c - .018) / .965, 0.0, 1.0), x = y;
  for (int i = 0; i < 6; i++) x -= (mix(x, smoothstep(0.0, 1.0, x), .22) - y) / (0.78 + .22 * 6.0 * x * (1.0 - x));
  float corners = mix(1.0, .42, smoothstep(.35, 1.08, length((uv - .5) * vec2(aspect, 1))));
  vec3 lit = untone(clamp(x, 0.0, 1.0)) / corners;
  c = mix(tone(lit), smoothstep(0.0, 1.0, tone(lit)), .22) * .965 + .018;
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
