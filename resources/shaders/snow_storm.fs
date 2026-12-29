in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;  // one dot: this look reads only the dot it writes, so it can share a pass with its neighbours
void main() {
  vec3 c = texture(picture, uv).rgb;
  float l = dot(c, vec3(.299, .587, .114));
  c = mix(vec3(l), c, .55);
  c = mix(c * 1.12 + .06, vec3(.78, .81, .86), .38 + .28 * smoothstep(.3, .9, uv.y));
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
