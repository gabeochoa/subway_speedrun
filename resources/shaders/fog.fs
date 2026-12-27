in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
void main() {
  vec3 c = at(uv);
  float l = dot(c, vec3(.299, .587, .114));
  c = mix(c, vec3(.58, .62, .68), .34 + .30 * smoothstep(.35, .85, uv.y));
  // Lamps carry further than buildings do, as soft balls.
  vec3 glow = vec3(0);
  for (int i = 0; i < 16; i++) {
    float a = float(i) * 2.39996;
    for (int j = 1; j <= 3; j++) {
      vec3 s = at(uv + vec2(cos(a) / aspect, sin(a)) * float(j * j) * 7.0 / size.y);
      glow += s * smoothstep(.58, .96, dot(s, vec3(.3, .59, .11))) / float(j);
    }
  }
  c += glow / 55.0 * vec3(1.0, .88, .70);
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
