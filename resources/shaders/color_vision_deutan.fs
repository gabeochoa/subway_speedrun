in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
void main() {
  vec3 c = texture(picture, uv).rgb;
  // Machado's numbers for this kind of sight, at full strength.
  mat3 m = mat3(0.367322, 0.280085, -0.011820, 0.860646, 0.672501, 0.042940, -0.227968, 0.047413, 0.968881);
  result = vec4(clamp(m * c, 0.0, 1.0), 1);
}
