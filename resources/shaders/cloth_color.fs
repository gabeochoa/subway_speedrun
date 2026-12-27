in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
void main() {
  vec3 c = at(uv);
  float l = dot(c, vec3(.3, .59, .11)), pure = max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b));
  float k = smoothstep(.16, .42, pure) * (1.0 - smoothstep(.72, .92, l)) * smoothstep(.04, .16, l);
  c = mix(c, vec3(l) + (c - l) * .68, k);
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
