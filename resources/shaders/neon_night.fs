in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
float grey(vec3 c) { return dot(c, vec3(.299, .587, .114)); }
void main() {
  vec3 c = at(uv);
  float l = grey(c);
  // Bright things nearby, and bright things above: glow in the air, and their color running down a wet floor.
  vec3 glow = vec3(0), streak = vec3(0);
  for (int i = 0; i < 12; i++) {
    float a = float(i) * 2.39996;
    for (int j = 1; j <= 3; j++) {
      float r = float(j * j) * 5.0 / size.y;
      vec3 s = at(uv + vec2(cos(a) / aspect, sin(a)) * r);
      glow += s * smoothstep(.62, .98, grey(s)) / float(j);
    }
  }
  glow /= 20.0;
  for (int j = 1; j <= 10; j++) {
    vec3 s = at(uv + vec2(0, float(j) * .020));
    streak += s * smoothstep(.66, .98, grey(s)) * (1.0 - float(j) / 12.0);
  }
  streak /= 5.5;
  // The station after the last train: blue dark, and whatever still has power.
  vec3 dark = mix(vec3(.012, .025, .075), vec3(.05, .16, .28), clamp(l * 1.3, 0.0, 1.0));
  vec3 color = mix(vec3(l), c, 1.9);
  float warm = clamp((c.r - c.b) * 2.4, 0.0, 1.0);
  vec3 lit = mix(vec3(.05, .75, .95), vec3(1.0, .16, .62), warm) * pow(clamp(l, 0.0, 1.0), 2.2) * 1.25;
  vec3 out_c = dark * (.35 + .65 * l) + color * pow(l, 1.7) * .55 + lit * .72;
  out_c += glow * vec3(.35, .75, 1.0) * .75 + glow.r * vec3(.75, .08, .35) * .55;
  out_c += streak * vec3(.20, .55, .85) * smoothstep(.62, .18, uv.y) * .70;
  out_c += streak.r * vec3(.65, .05, .30) * smoothstep(.62, .18, uv.y) * .45;
  out_c *= 1.0 - .35 * smoothstep(.5, 1.15, length((uv - .5) * vec2(aspect, 1)));
  result = vec4(clamp(out_c, 0.0, 1.0), 1);
}
