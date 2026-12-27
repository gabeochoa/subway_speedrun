in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
void main() {
  float frame = floor(time * 29.97);
  vec2 u = uv;
  // The tape never sits quite still, and the top of the picture bends now and then.
  u.x += (dice(vec2(floor(uv.y * 486.0), frame)) - .5) * .0009 + sin(uv.y * 9.0 + time * 2.0) * .00035;
  u.x += smoothstep(.94, 1.0, uv.y) * (dice(vec2(frame, 3.0)) - .5) * .012;
  float switch_band = smoothstep(.030, .012, uv.y);
  u.x += switch_band * (.035 + .02 * sin(time * 7.0));
  // About 240 lines of picture, sharpened harder than they can bear.
  vec2 cell = vec2(640.0, 486.0);
  vec2 q = (floor(u * cell) + .5) / cell;
  float px = 1.0 / cell.x;
  vec3 c = at(q) * 1.55 - (at(q - vec2(px * 1.6, 0)) + at(q + vec2(px * 1.6, 0))) * .275;
  // Color was recorded at a quarter of that, a little late, and it bleeds sideways.
  vec3 color = vec3(0);
  for (int i = -4; i <= 4; i++) color += at(vec2(q.x + float(i) * .0062 + .0035, q.y)) * (1.0 - abs(float(i)) / 5.5);
  color /= 5.91;
  float l = dot(c, vec3(.299, .587, .114)), lc = dot(color, vec3(.299, .587, .114));
  c = vec3(l) + (color - lc) * 1.28;
  c = mix(c, c * vec3(1.06, .98, 1.10), .65);
  c = c * .88 + .075 + vec3(.012, 0.0, .020);  // blacks the tape could not hold
  // A tracking band rolls through every few seconds.
  float band_y = fract(1.0 - time / 7.3);
  float band = exp(-pow((uv.y - band_y) * 26.0, 2.0)) * step(.55, fract(time / 7.3 + .4));
  c += band * ((dice(vec2(floor(uv.x * 320.0), frame)) - .35) * .16);
  float noise = dice(vec2(floor(gl_FragCoord.x / 2.0), floor(uv.y * 486.0) + frame * 517.0)) - .5;
  c += noise * .055 + switch_band * (dice(gl_FragCoord.xy + frame) - .5) * .55;
  c *= .97 + .03 * sin(uv.y * 486.0 * 3.14159);  // interlaced lines
  c *= 1.0 - .18 * smoothstep(.55, 1.15, length((uv - .5) * vec2(aspect, 1)));
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
