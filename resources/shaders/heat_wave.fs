in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
void main() {
  // Air over the tracks will not sit still.
  float shimmer = smoothstep(.72, .25, uv.y);
  vec2 u = uv + vec2(sin(uv.y * 160.0 + time * 7.0) * .0016, sin(uv.x * 90.0 - time * 5.0) * .0012) * shimmer;
  vec3 c = at(u);
  float l = dot(c, vec3(.299, .587, .114));
  c = c * vec3(1.12, 1.02, .84) + vec3(.045, .03, 0);
  c = mix(c, vec3(.72, .66, .56), .10 + .12 * shimmer);
  vec3 glow = vec3(0);
  for (int i = 0; i < 12; i++) {
    float a = float(i) * 2.39996;
    vec3 s = at(uv + vec2(cos(a) / aspect, sin(a)) * (6.0 + 44.0 * sqrt((float(i) + .5) / 12.0)) / size.y);
    glow += s * smoothstep(.76, .98, dot(s, vec3(.3, .59, .11)));
  }
  c += glow / 12.0 * vec3(1.0, .78, .34) * .45;
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
