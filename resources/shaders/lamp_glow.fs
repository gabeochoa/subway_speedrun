in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
void main() {
  vec3 c = at(uv);
  // Two sizes of glow: a tight one on the tube, and a wide one in the air under it.
  vec3 near = vec3(0), wide = vec3(0);
  for (int i = 0; i < 16; i++) {
    float a = float(i) * 2.39996;
    vec2 d = vec2(cos(a) / aspect, sin(a));
    vec3 s = at(uv + d * (3.0 + 9.0 * sqrt((float(i) + .5) / 16.0)) / size.y);
    near += s * smoothstep(.78, .99, dot(s, vec3(.3, .59, .11)));
    vec3 w = at(uv + d * (14.0 + 46.0 * sqrt((float(i) + .5) / 16.0)) / size.y);
    wide += w * smoothstep(.82, .99, dot(w, vec3(.3, .59, .11)));
  }
  c += near / 16.0 * .58 + wide / 16.0 * .42;
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
