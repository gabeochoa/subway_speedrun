in vec2 uv; uniform sampler2D picture, depth; uniform vec3 lens, eye; uniform mat4 back; uniform float aspect, time; uniform vec2 size; out vec4 result;  // one dot: this look reads only the dot it writes, so it can share a pass with its neighbours
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float smooth_noise(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(dice(i), dice(i + vec2(1, 0)), f.x), mix(dice(i + vec2(0, 1)), dice(i + 1.0), f.x), f.y);
}
void main() {
  vec3 c = texture(picture, uv).rgb;
  vec2 c0 = (uv - .5) * vec2(aspect, 1); float r = dot(c0, c0);
  vec2 scene = clamp(c0 * (1.0 + lens.x * r + lens.y * r * r) * lens.z / vec2(aspect, 1) + .5, .001, .999);
  vec4 w = back * vec4(vec3(scene, texture(depth, scene).r) * 2.0 - 1.0, 1); w /= w.w;
  float above = smoothstep(.45, 1.15, w.y - eye.y);
  float lamp = smoothstep(.78, .96, dot(c, vec3(.3, .59, .11)));
  float grime = smooth_noise(w.xz * .55) * .6 + smooth_noise(w.xz * 2.3) * .4;
  vec3 ceiling = c * vec3(.52, .49, .45) * (.78 + grime * .38);
  ceiling = mix(ceiling, vec3(.10, .085, .07), smoothstep(.72, .95, grime) * .55);  // the stains themselves
  result = vec4(clamp(mix(c, ceiling, above * (1.0 - lamp)), 0.0, 1.0), 1);
}
