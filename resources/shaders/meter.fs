in vec2 uv; uniform sampler2D picture, last; uniform float took; uniform vec3 lens; out vec4 result;
// How bright it is, more so in the middle, and what a phone makes of it by now.
void main() {
  float sum = 0.0, all = 0.0;
  for (int i = 0; i < 24; i++) for (int j = 0; j < 14; j++) {
    vec2 u = (vec2(i, j) + .5) / vec2(24, 14) - .5; float w = 1.6 - dot(u, u) * 2.0;
    sum += w * log2(clamp(dot(textureLod(picture, u * lens.z + .5, 0.0).rgb, vec3(.3, .59, .11)), .004, 4.0)); all += w;
  }
  float want = clamp(exp2((log2(.17) - sum / all) * .45), .72, 1.7), was = texelFetch(last, ivec2(0), 0).r;
  result = vec4(was <= 0.0 ? want : mix(was, want, 1.0 - exp(-took / (want < was ? .30 : .85))), exp2(sum / all), 0, 1);
}
