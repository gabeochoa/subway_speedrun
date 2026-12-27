in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
void main() {
  vec3 c = at(uv);
  float l = dot(c, vec3(.299, .587, .114));
  // Five past seven: the last of the sun on the brick, and blue where it cannot reach.
  vec3 warm = c * vec3(1.16, .94, .72) + vec3(.10, .045, .0) * smoothstep(.35, .9, l);
  vec3 shade = c * vec3(.62, .76, 1.14) + vec3(.0, .012, .045);
  c = mix(shade, warm, smoothstep(.12, .62, l));
  float sky = smoothstep(.55, .92, uv.y) * smoothstep(.25, .55, l);
  c = mix(c, c * vec3(1.12, .82, .78) + vec3(.06, .015, .03), sky * .7);
  // Street lights come on early and they are not white.
  vec3 glow = vec3(0);
  for (int i = 0; i < 12; i++) {
    float a = float(i) * 2.39996;
    for (int j = 1; j <= 3; j++) {
      vec3 s = at(uv + vec2(cos(a) / aspect, sin(a)) * float(j * j) * 4.0 / size.y);
      glow += s * smoothstep(.70, .98, dot(s, vec3(.3, .59, .11))) / float(j);
    }
  }
  c += glow / 20.0 * vec3(1.0, .62, .28) * .65;
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
