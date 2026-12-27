in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
void main() {
  vec2 cell = vec2(960.0, 540.0);
  vec2 q = (floor(uv * cell) + .5) / cell;
  vec3 c = texture(picture, q).rgb;
  float l = dot(c, vec3(.30, .59, .11));
  l = clamp((l - .03) * 1.16, 0.0, 1.0);
  l *= .94 + .06 * sin(uv.y * 540.0 * 3.14159);
  l += (dice(floor(gl_FragCoord.xy / 2.0) + floor(time * 15.0) * 91.0) - .5) * .06;
  l *= 1.0 - .38 * smoothstep(.5, 1.12, length((uv - .5) * vec2(aspect, 1)));
  result = vec4(vec3(clamp(l, 0.0, 1.0)) * vec3(.96, .99, 1.02), 1);
}
