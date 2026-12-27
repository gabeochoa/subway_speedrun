in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
void main() {
  float half_wide = .5 * (9.0 / 16.0) / (size.x / size.y);
  float x = (uv.x - .5) / (2.0 * half_wide) + .5;
  if (x < 0.0 || x > 1.0) { result = vec4(vec3(.012), 1); return; }
  vec3 c = texture(picture, vec2(x, uv.y)).rgb;
  float edge = smoothstep(0.0, .004, x) * smoothstep(1.0, .996, x);
  result = vec4(c * edge, 1);
}
