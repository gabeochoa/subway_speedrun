in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
void main() {
  vec3 c = texture(picture, uv).rgb;
  // Machado's numbers for this kind of sight, at full strength.
  mat3 m = mat3(1.255528, -0.078411, 0.004733, -0.076749, 0.930809, 0.691367, -0.178779, 0.147602, 0.303900);
  result = vec4(clamp(m * c, 0.0, 1.0), 1);
}
