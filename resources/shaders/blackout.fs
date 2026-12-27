in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
void main() {
  vec3 c = at(uv);
  float l = dot(c, vec3(.299, .587, .114));
  // The station goes out. What is left is battery light, red signs, and screens people are holding.
  vec3 dark = c * vec3(.20, .24, .34) + vec3(.012, .016, .030);
  float red = smoothstep(.18, .42, c.r - max(c.g, c.b)) * smoothstep(.25, .55, c.r);
  float around = 0.0;
  for (int i = 0; i < 8; i++) { float a = float(i) * .7854; around += dot(at(uv + vec2(cos(a) / aspect, sin(a)) * 26.0 / size.y), vec3(.3, .59, .11)); }
  around /= 8.0;
  // A dead fluorescent tube is a big bright shape in the baked light. A phone is a small one.
  float screen = smoothstep(.80, .98, l) * smoothstep(.03, .12, c.b - c.r);
  dark += c * red * .95;
  dark += vec3(1.0, .16, .08) * red * .25;
  // Emergency lamps and phones were drawn into the scene far brighter than tile, so they survive the cut.
  dark += c * screen * .92;
  vec3 glow = vec3(0);
  for (int i = 0; i < 16; i++) {
    float a = float(i) * 2.39996;
    for (int j = 1; j <= 3; j++) {
      vec3 s = at(uv + vec2(cos(a) / aspect, sin(a)) * float(j * j) * 6.0 / size.y);
      glow += s * smoothstep(.85, .99, dot(s, vec3(.3, .59, .11))) * smoothstep(.03, .12, s.b - s.r) / float(j);
      glow += vec3(1.0, .12, .06) * smoothstep(.20, .45, s.r - max(s.g, s.b)) * .35 / float(j);
    }
  }
  dark += glow / 26.0;
  result = vec4(clamp(dark, 0.0, 1.0), 1);
}
