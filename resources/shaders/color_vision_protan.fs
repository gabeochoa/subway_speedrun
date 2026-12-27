in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
void main() {
  vec3 c = texture(picture, uv).rgb;
  // Machado's numbers for this kind of sight, at full strength.
  mat3 m = mat3(0.152286, 0.114503, -0.003882, 1.052583, 0.786281, -0.048116, -0.204868, 0.099216, 1.051998);
  result = vec4(clamp(m * c, 0.0, 1.0), 1);
}
