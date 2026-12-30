in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;  // one dot: this look reads only the dot it writes, so it can share a pass with its neighbours
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
void main() {
  vec3 c = at(uv) * vec3(.975, 1.0, 1.035);
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
