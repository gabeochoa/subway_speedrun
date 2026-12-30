in vec2 uv; uniform sampler2D picture, depth; uniform vec3 lens, eye; uniform mat4 back; uniform float aspect, time; uniform vec2 size; out vec4 result;  // one dot: this look reads only the dot it writes, so it can share a pass with its neighbours
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float smooth_noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(dice(i), dice(i + vec2(1, 0)), f.x), mix(dice(i + vec2(0, 1)), dice(i + 1.0), f.x), f.y); }
vec3 world() { vec2 c0 = (uv - .5) * vec2(aspect, 1); float r = dot(c0, c0); vec2 s = clamp(c0 * (1.0 + lens.x * r + lens.y * r * r) * lens.z / vec2(aspect, 1) + .5, .001, .999); vec4 w = back * vec4(vec3(s, texture(depth, s).r) * 2.0 - 1.0, 1); return w.xyz / w.w; }
void main() {
  vec3 c = texture(picture, uv).rgb; vec3 w = world();
  float away = length(w - eye);
  float k = smoothstep(14.0, 70.0, away);
  c = mix(c, vec3(.34, .35, .38), k * .24);
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
