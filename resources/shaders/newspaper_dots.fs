in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
float screen_dot(vec2 p, float turn, float gap, float amount) {
  mat2 r = mat2(cos(turn), -sin(turn), sin(turn), cos(turn));
  vec2 g = r * p / gap;
  float d = length(fract(g) - .5) * 2.0;
  float want = sqrt(clamp(amount, 0.0, 1.0)) * 1.16;
  return smoothstep(want + .10, want - .10, d);
}
void main() {
  float scale = size.y / 1080.0;
  vec2 p = gl_FragCoord.xy / scale;
  float r = 2.2 * scale / size.y;
  vec3 c = (at(uv) * 2.0 + at(uv + vec2(r / aspect, 0)) + at(uv - vec2(r / aspect, 0)) + at(uv + vec2(0, r)) + at(uv - vec2(0, r))) / 6.0;
  float l = dot(c, vec3(.299, .587, .114));
  c = mix(vec3(l), c, 1.18);
  // Each plate sits a hair off the others, the way a press leaves them.
  vec3 shifted = at(uv + vec2(1.6 * scale / size.x, -.8 * scale / size.y));
  float black = 1.0 - max(c.r, max(c.g, c.b));
  vec3 ink = (1.0 - c - black) / max(1.0 - black, .001);
  float gap = 7.0;
  float cyan = screen_dot(p, .2618, gap, ink.r * .92);
  float magenta = screen_dot(p + vec2(1.6, -.8), 1.309, gap, ink.g * .92);
  float yellow = screen_dot(p, 0.0, gap, ink.b * .88);
  float key = screen_dot(p, .7854, gap, black * 1.08);
  vec3 paper = vec3(.93, .905, .845);
  paper *= 1.0 - cyan * vec3(.92, .18, .08);
  paper *= 1.0 - magenta * vec3(.10, .92, .22);
  paper *= 1.0 - yellow * vec3(.04, .10, .94);
  paper *= 1.0 - key * .90;
  result = vec4(clamp(paper, 0.0, 1.0), 1);
}
