in vec2 uv; uniform sampler2D picture; uniform sampler2D depth; uniform mat4 back; uniform vec3 eye, lens; uniform float aspect, time; uniform vec2 size; out vec4 result;
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
vec2 bend(vec2 f) { vec2 c = (f - .5) * vec2(aspect, 1); float r = dot(c, c); c *= (1.0 + lens.x * r + lens.y * r * r) * lens.z; return c / vec2(aspect, 1) + .5; }
void main() {
  vec3 c = at(uv);
  // Night, and everything bright smeared a little by the wet air.
  vec3 glow = vec3(0);
  for (int i = 0; i < 16; i++) {
    float a = float(i) * 2.39996;
    vec3 s = at(uv + vec2(cos(a) / aspect, sin(a)) * (6.0 + 54.0 * sqrt((float(i) + .5) / 16.0)) / size.y);
    glow += s * smoothstep(.55, .97, dot(s, vec3(.3, .59, .11)));
  }
  c = c * c * vec3(1.05, 1.18, 1.55) + c * vec3(.10, .13, .22) + glow / 16.0 * .38;

  // Only the ground is wet. The depth says where it is, so cars, poles and people keep their own faces.
  vec2 u = bend(uv);
  vec4 w = back * vec4(vec3(u, texture(depth, u).r) * 2.0 - 1.0, 1); w /= w.w;
  vec3 n = normalize(cross(dFdx(w.xyz), dFdy(w.xyz)) + 1e-9);
  float ground = smoothstep(.72, .92, abs(n.y)) * exp(-((w.y - (eye.y - 1.38)) / .55) * ((w.y - (eye.y - 1.38)) / .55));
  float far = length(w.xz - eye.xz);
  if (ground > .01) {
    // Wet asphalt is dark, and whatever is bright above a spot is dragged down it, broken by the rain
    // hitting it. Nearer ground reflects less, the way water does.
    vec3 smear = vec3(0); float weight = 0.0;
    for (int i = 1; i <= 24; i++) {
      float up = float(i) * .0085 * (1.0 + far * .12);
      float wobble = sin(w.x * 9.0 + w.z * 13.0 + time * 5.0 + float(i) * 1.7) * .0022;
      vec3 s = at(uv + vec2(wobble, up));
      float k = smoothstep(.62, .98, dot(s, vec3(.3, .59, .11))) / (2.0 + float(i) * .55);
      smear += s * s * k, weight += k;
    }
    float ripple = .97 + .03 * sin(w.x * 17.0 + time * 5.0) * sin(w.z * 13.0 - time * 4.0);
    vec3 wet = c * vec3(.34, .38, .50) + smear * ripple * (1.6 + 2.6 * smoothstep(1.0, 9.0, far));
    c = mix(c, wet, ground * .92);
  }

  // Drops on the lens, where a chest camera would get them: a few beads up top, and now and then one
  // heavy enough to run down and leave a clear track behind it.
  vec2 p = uv * vec2(aspect, 1);
  for (int i = 0; i < 20; i++) {
    float h = dice(vec2(float(i), 17.0)), h2 = dice(vec2(float(i), 43.0)), h3 = dice(vec2(float(i), 71.0));
    bool runs = i % 4 == 0;
    float cycle = fract(time / (7.0 + h3 * 9.0) + h2);
    vec2 q = vec2((.06 + .88 * h) * aspect + (runs ? sin(cycle * 19.0 + h * 40.0) * .006 : 0.0),
                  runs ? .92 - cycle * .78 : .48 + .48 * h2);
    float r = (runs ? .013 : .005 + .008 * h3) * (runs ? smoothstep(0.0, .08, cycle) * (1.0 - smoothstep(.82, 1.0, cycle)) : 1.0);
    vec2 d = p - q;
    if (runs) {  // the track it cleared, still wet at the edges
      float track = (1.0 - smoothstep(.002, .007, abs(d.x))) * smoothstep(0.0, .05, d.y) * (1.0 - smoothstep(.25, .80, d.y));
      c += vec3(.025, .03, .04) * track;
    }
    float inside = r > 0.0 ? 1.0 - smoothstep(r * .72, r, length(d * vec2(1.0, runs ? .72 : 1.0))) : 0.0;  // a bead with no radius yet has no inside
    if (inside > .01) {
      vec3 through = at(uv - d * vec2(2.6 / aspect, 2.6));  // the street upside down in the bead
      float rim = smoothstep(.45, 1.0, length(d) / max(r, 1e-4));
      c = mix(c, through * vec3(.75, .85, 1.15) + vec3(.35) * exp(-dot(d - vec2(-r * .35, r * .35), d - vec2(-r * .35, r * .35)) / (r * r * .08)), inside * mix(.72, .95, rim));
    }
  }
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
