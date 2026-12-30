in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;  // one dot: this look reads only the dot it writes, so it can share a pass with its neighbours
void main() {
  vec3 c = texture(picture, uv).rgb; float l = dot(c, vec3(.3, .59, .11));
  // Middle tones down, shadows keep their warm colour. Nothing bright gets lifted: the tubes are already white,
  // and lifting them took the tile with them.
  c = mix(pow(max(c, vec3(0.0)), vec3(1.30)) * 1.04, c, smoothstep(.78, .98, l));
  c *= vec3(1.012, 1.0, .978);
  c += vec3(.010, .007, .003) * (1.0 - smoothstep(0.0, .25, l));
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
