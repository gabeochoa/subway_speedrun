in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;  // one dot: this look reads only the dot it writes, so it can share a pass with its neighbours
void main() {
  // With the ceilings already dark, only the middle tones still need bringing down, and only a little.
  vec3 c = texture(picture, uv).rgb; float l = dot(c, vec3(.3, .59, .11));
  c *= 1.0 - .13 * smoothstep(.38, .72, l) * (1.0 - smoothstep(.93, .995, l));
  c *= vec3(1.012, 1.0, .978);
  c += vec3(.008, .006, .003) * (1.0 - smoothstep(0.0, .25, l));
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
