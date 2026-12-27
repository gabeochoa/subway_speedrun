in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
float bayer(vec2 p) {
  int x = int(mod(p.x, 4.0)), y = int(mod(p.y, 4.0));
  float m[16] = float[](0.,8.,2.,10., 12.,4.,14.,6., 3.,11.,1.,9., 15.,7.,13.,5.);
  return (m[y * 4 + x] + .5) / 16.0 - .5;
}
void main() {
  vec2 dots = vec2(384.0, 216.0);
  if (aspect < 1.0) dots = vec2(216.0, 384.0);
  vec2 cell = floor(uv * dots);
  vec2 q = (cell + .5) / dots;
  // No texture filtering worth the name, and only so many colors to go round.
  vec3 c = at(q);
  float l = dot(c, vec3(.299, .587, .114));
  c = mix(vec3(l), c, 1.28);
  c = pow(clamp(c, 0.0, 1.0), vec3(.92));
  vec3 levels = vec3(6.0, 7.0, 6.0);
  c = floor(clamp(c + bayer(cell) / levels, 0.0, 1.0) * levels + .5) / levels;
  c = c * .94 + vec3(.015, .01, .035);
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
