in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;  // one dot: this look reads only the dot it writes, so it can share a pass with its neighbours
// The car on battery light: everything drops away, and the red sign is nearly all that is left.
void main() {
  vec3 c = texture(picture, uv).rgb;
  float red = smoothstep(.10, .30, c.r - max(c.g, c.b)) * smoothstep(.18, .45, c.r);
  vec3 dim = c * vec3(.23, .24, .29) + vec3(.008, .009, .014);
  result = vec4(mix(dim, c * .92, red), 1);
}
