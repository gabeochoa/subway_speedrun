in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
void main() {
  vec3 c = texture(picture, uv).rgb;
  c = c * vec3(.62, .72, .96);
  // Two blinks, the way lightning really comes, then dark again.
  float cycle = mod(time, 9.0);
  float flash = exp(-abs(cycle - 1.0) * 26.0) + .75 * exp(-abs(cycle - 1.22) * 34.0) + .35 * exp(-abs(cycle - 5.7) * 20.0);
  c += flash * (vec3(.72, .80, 1.05) * (.16 + c * .85));
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
