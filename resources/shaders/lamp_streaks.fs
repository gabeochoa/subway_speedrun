in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
void main() {
  vec3 c = at(uv), streak = vec3(0);
  for (int i = -4; i <= 4; i++) {
    if (i == 0) continue;
    vec3 s = at(uv + vec2(float(i) * 4.5 / size.x, 0));
    streak += s * smoothstep(.78, 1.0, dot(s, vec3(.3, .59, .11))) / (1.0 + abs(float(i)) * .55);
  }
  result = vec4(clamp(c + streak * .11, 0.0, 1.0), 1);
}
