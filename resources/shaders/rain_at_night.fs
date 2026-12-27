in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
void main() {
  vec3 c = at(uv);
  // Wet night: dark between the lamps, and everything bright smeared by the air.
  vec3 glow = vec3(0);
  for (int i = 0; i < 16; i++) {
    float a = float(i) * 2.39996;
    vec3 s = at(uv + vec2(cos(a) / aspect, sin(a)) * (6.0 + 60.0 * sqrt((float(i) + .5) / 16.0)) / size.y);
    glow += s * smoothstep(.55, .97, dot(s, vec3(.3, .59, .11)));
  }
  c = c * vec3(.72, .80, 1.02) + glow / 16.0 * .55;
  // The pavement is the darkest thing in the picture, and the shop windows are in it, smeared down.
  float ground = smoothstep(.50, .40, uv.y) * smoothstep(.75, .42, dot(c, vec3(.3, .59, .11)));
  vec3 mirrored = vec3(0);
  for (int i = 0; i < 7; i++) {
    float y = .94 - uv.y + float(i - 3) * .012;
    float wobble = sin(uv.y * 160.0 + time * 2.2 + float(i)) * .0022 * (.5 - uv.y + .2);
    mirrored += at(vec2(uv.x + wobble, y));
  }
  mirrored /= 7.0;
  c = mix(c, c * vec3(.38, .42, .55) + mirrored * mirrored * .85, ground * .82);
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
