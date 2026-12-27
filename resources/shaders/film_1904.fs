in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
void main() {
  float frame = floor(time * 16.0);
  vec2 weave = (vec2(dice(vec2(frame, 1.0)), dice(vec2(frame, 2.0))) - .5) * vec2(.0022, .0035);
  vec2 u = uv + weave;
  if (u.x < 0.0 || u.x > 1.0 || u.y < 0.0 || u.y > 1.0) { result = vec4(vec3(.05, .035, .02), 1); return; }
  vec2 px = 1.4 / size;
  vec3 c = (at(u) * 2.0 + at(u + vec2(px.x, 0)) + at(u - vec2(px.x, 0)) + at(u + vec2(0, px.y)) + at(u - vec2(0, px.y))) / 6.0;
  float l = dot(c, vec3(.30, .55, .15));
  l = pow(clamp(l, 0.0, 1.0), 1.18);
  l = mix(l, smoothstep(.02, .96, l), .45);
  l *= .90 + .20 * dice(vec2(frame, 7.0));  // the exposure breathes
  l *= 1.0 - .55 * smoothstep(.42, 1.05, length((uv - .5) * vec2(aspect * .82, 1)));
  // Scratches keep their place for a while, then another one takes over.
  for (int i = 0; i < 5; i++) {
    float life = floor(time * (.35 + .13 * float(i)) + float(i) * 9.0);
    float x = dice(vec2(life, float(i) * 31.0));
    float line = exp(-pow((uv.x - x) * size.x / (1.2 + float(i % 2)), 2.0));
    l += line * (.10 + .25 * dice(vec2(float(i), life))) * (.4 + .6 * dice(vec2(floor(uv.y * 90.0), frame + float(i))));
  }
  float dust = step(.9985, dice(floor(gl_FragCoord.xy / 2.0) + frame * 131.0));
  float hairs = step(.9992, dice(floor(gl_FragCoord.xy / 5.0) + frame * 57.0));
  l = l * (1.0 - dust * .8) + hairs * .12;
  l += (dice(gl_FragCoord.xy + frame * 17.0) - .5) * .07;
  vec3 sepia = mix(vec3(.10, .06, .035), vec3(.94, .82, .64), clamp(l, 0.0, 1.0));
  sepia = mix(sepia, vec3(.55, .36, .20), .28 * (1.0 - abs(l - .5) * 2.0));
  result = vec4(clamp(sepia, 0.0, 1.0), 1);
}
