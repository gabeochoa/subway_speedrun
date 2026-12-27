in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float cloud(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3.0 - 2.0 * f); return mix(mix(dice(i), dice(i + vec2(1, 0)), f.x), mix(dice(i + vec2(0, 1)), dice(i + vec2(1, 1)), f.x), f.y); }
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
float grey(vec2 u) { return dot(at(u), vec3(.299, .587, .114)); }
float hatch(vec2 p, float turn, float gap) {
  vec2 d = vec2(cos(turn), sin(turn));
  float along = dot(p, vec2(-d.y, d.x)), across = dot(p, d);
  float wobble = (cloud(vec2(across * .018, floor(along / gap) * 13.7)) - .5) * 2.4;
  float line = abs(fract((along + wobble) / gap) - .5) * gap;
  float broken = .45 + .55 * cloud(vec2(across * .09, floor(along / gap) * 7.3));
  return smoothstep(1.15, .35, line) * broken;
}
void main() {
  float scale = size.y / 1080.0;
  vec2 p = gl_FragCoord.xy / scale;
  float r = 2.0 * scale / size.y;
  float l = (grey(uv) * 2.0 + grey(uv + vec2(r / aspect, 0)) + grey(uv - vec2(r / aspect, 0)) + grey(uv + vec2(0, r)) + grey(uv - vec2(0, r))) / 6.0;
  float e = 1.5 * scale / size.y;
  float gx = grey(uv + vec2(e / aspect, e)) + 2.0 * grey(uv + vec2(e / aspect, 0)) + grey(uv + vec2(e / aspect, -e)) - grey(uv + vec2(-e / aspect, e)) - 2.0 * grey(uv - vec2(e / aspect, 0)) - grey(uv + vec2(-e / aspect, -e));
  float gy = grey(uv + vec2(-e / aspect, e)) + 2.0 * grey(uv + vec2(0, e)) + grey(uv + vec2(e / aspect, e)) - grey(uv + vec2(-e / aspect, -e)) - 2.0 * grey(uv - vec2(0, e)) - grey(uv + vec2(e / aspect, -e));
  float edge = smoothstep(.10, .42, length(vec2(gx, gy)));
  float dark = clamp(1.0 - pow(clamp(l, 0.0, 1.0), .82) * 1.12, 0.0, 1.0);
  // One direction for shade, crossed where it gets dark, crossed again in the tunnels.
  float lead = 0.0;
  lead += hatch(p, .72, 6.5) * smoothstep(.08, .38, dark) * .62;
  lead += hatch(p, -.62, 6.0) * smoothstep(.38, .66, dark) * .58;
  lead += hatch(p, .08, 5.0) * smoothstep(.66, .90, dark) * .55;
  lead += dark * dark * .34;
  float tooth = .82 + .18 * cloud(p * .9) + .10 * (dice(floor(p)) - .5);
  lead = clamp((lead + edge * .95) * tooth, 0.0, 1.0);
  vec3 paper = vec3(.945, .918, .855) * (.975 + .04 * cloud(p * .025 + 4.0));
  paper *= 1.0 - .05 * smoothstep(.7, 1.2, length((uv - .5) * vec2(aspect, 1)));
  result = vec4(mix(paper, vec3(.13, .125, .12), lead), 1);
}
