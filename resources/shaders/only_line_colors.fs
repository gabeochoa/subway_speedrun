in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
void main() {
  vec3 c = at(uv);
  float hi = max(c.r, max(c.g, c.b)), lo = min(c.r, min(c.g, c.b));
  float l = dot(c, vec3(.299, .587, .114));
  float sat = hi <= .001 ? 0.0 : (hi - lo) / hi;
  // Painted steel and coats keep a little of themselves. A bullet is printed flat and pure, so it keeps all of it.
  float keep = smoothstep(.46, .72, sat) * smoothstep(.10, .24, hi);
  keep = max(keep, smoothstep(.34, .55, sat) * smoothstep(.55, .80, hi));
  vec3 grey = vec3(clamp((l - .03) * 1.08, 0.0, 1.0)) * vec3(.99, .995, 1.01);
  vec3 color = mix(vec3(l), c, 1.22);
  result = vec4(clamp(mix(grey, color, keep), 0.0, 1.0), 1);
}
