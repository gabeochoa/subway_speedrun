in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;  // one dot: this look reads only the dot it writes, so it can share a pass with its neighbours
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
void main() {
  vec3 c = at(uv);
  float l = dot(c, vec3(.299, .587, .114));
  float sky = smoothstep(.56, .80, uv.y) * smoothstep(.02, .10, c.b - c.r) * (1.0 - smoothstep(.22, .50, l));
  c = pow(clamp(c, 0.0, 1.0), vec3(.72)) * 1.16 + vec3(.05, .055, .06);
  c = mix(vec3(dot(c, vec3(.3, .59, .11))), c, 1.12);
  c *= vec3(1.02, 1.0, .96);
  c = mix(c, mix(vec3(.62, .78, .98), vec3(.30, .55, .95), smoothstep(.62, 1.0, uv.y)), sky * .95);
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
