flat in vec4 f; in vec2 uv; uniform sampler2D depth; uniform vec2 near_far; out vec4 result;
float away(vec2 u) { float d = texture(depth, u).r * 2.0 - 1.0; return 2.0 * near_far.x * near_far.y / (near_far.y + near_far.x - d * (near_far.y - near_far.x)); }
void main() {
  if (f.w < .9) { float keep = clamp(.12 + .88 * (f.w - .45) / .45, .12, 1.0); vec2 q = floor(gl_FragCoord.xy); if (fract(52.9829189 * fract(dot(q, vec2(.06711056, .00583715)))) > keep) discard; }
  float cell = f.z * 2.0 / 5.0; vec2 a = vec2(aspect, 1), g = floor((uv - f.xy) * a / cell + .5) * cell; if (away(bend(f.xy + g / a)) < f.w - .45) discard;
  vec3 s = vec3(0); for (int i = 0; i < 9; i++) s += min(texture(picture, bend(f.xy + (g + (vec2(i % 3, i / 3) - 1.0) * cell * .33) / a)).rgb, vec3(4)); result = vec4(film(s / 9.0, uv, bend(uv)), 1);
}
