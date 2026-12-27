in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
void main() {
  vec3 c = at(uv);
  float l = dot(c, vec3(.3, .59, .11)), dark = 1.0 - smoothstep(.06, .22, l);
  vec2 block = floor(uv * size / 8.0);
  vec3 blocked = at((block + .5) * 8.0 / size);
  blocked = floor(blocked * 64.0 + .5) / 64.0;
  blocked += (vec3(dice(block), dice(block + 7.0), dice(block + 13.0)) - .5) * .008;
  result = vec4(clamp(mix(c, blocked, dark * .36), 0.0, 1.0), 1);
}
