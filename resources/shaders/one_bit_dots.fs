in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
float bayer(vec2 p) {
  int x = int(mod(p.x, 8.0)), y = int(mod(p.y, 8.0));
  float m[64] = float[](
     0.,32., 8.,40., 2.,34.,10.,42., 48.,16.,56.,24.,50.,18.,58.,26.,
    12.,44., 4.,36.,14.,46., 6.,38., 60.,28.,52.,20.,62.,30.,54.,22.,
     3.,35.,11.,43., 1.,33., 9.,41., 51.,19.,59.,27.,49.,17.,57.,25.,
    15.,47., 7.,39.,13.,45., 5.,37., 63.,31.,55.,23.,61.,29.,53.,21.);
  return (m[y * 8 + x] + .5) / 64.0;
}
void main() {
  float scale = max(1.0, floor(size.y / 540.0));
  vec2 cell = floor(gl_FragCoord.xy / scale);
  vec2 q = (cell + .5) * scale / size;
  float l = dot(at(q), vec3(.24, .62, .14));
  // The station lives in the middle tones, so the dots get them.
  l = clamp((l - .04) * 1.14, 0.0, 1.0);
  l = mix(l, l * l * (3.0 - 2.0 * l), .35);
  float on = step(bayer(cell), l);
  result = vec4(mix(vec3(.06, .06, .07), vec3(.95, .94, .90), on), 1);
}
