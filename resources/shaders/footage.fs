in vec2 uv; uniform sampler2D depth; uniform mat4 back, before; uniform float shutter; out vec4 result;
uniform int trains; uniform vec4 track[4]; uniform vec4 body[4]; uniform float wide[4]; uniform vec4 me, me_before;
// Where this was in the last picture. Whatever is in a moving train went along with it, and so did your own legs.
vec3 was(vec3 p) {
  vec2 o = p.xz - me.xy; if (dot(o, o) < .14 && p.y - me.z < 1.5) return vec3(me_before.x + o.x * me_before.w + o.y * me_before.z, p.y, me_before.y - o.x * me_before.z + o.y * me_before.w);
  for (int i = 0; i < trains; i++) {
    vec4 t = track[i], b = body[i]; if (p.y < b.z - .95 || p.y > b.z + 2.8) continue;
    vec2 d = p.xz - t.xy, f = vec2(sin(t.z), -cos(t.z)), r = vec2(-f.y, f.x), q = vec2(dot(d, f), dot(d, r));  // along the track, and to the right of it
    if (t.w != 0.0) { vec2 a = vec2(q.x * t.w, 1.0 - q.y * t.w); q = vec2(atan(a.x, a.y), 1.0 - length(a)) / t.w; }
    if (q.x < b.x || q.x > b.y || abs(q.y) > wide[i]) continue;
    q.x -= b.w; if (t.w != 0.0) q = vec2(sin(t.w * q.x) * (1.0 / t.w - q.y), 1.0 / t.w - cos(t.w * q.x) * (1.0 / t.w - q.y));
    vec2 w = t.xy + f * q.x + r * q.y; return vec3(w.x, p.y, w.y);
  }
  return p;
}
void main() {
  vec2 u = bend(uv); vec4 w = back * vec4(vec3(u, texture(depth, u).r) * 2.0 - 1.0, 1); w /= w.w; vec4 q = before * vec4(was(w.xyz), 1); vec2 v = (u - (q.xy / q.w * .5 + .5)) * shutter; float l = length(v * vec2(aspect, 1)); if (l > .05) v *= .05 / l;
  vec3 c = vec3(0); float j = grain(gl_FragCoord.xy + fract(time) * 91.7) - .5; int n = l * aspect > .0012 ? 7 : 1; for (int i = 0; i < n; i++) c += min(texture(picture, clamp(u + v * ((float(i) + j) / 6.0 - .5) * float(n > 1), .001, .999)).rgb, vec3(14)); c /= float(n);
  if (n == 1 && !phone) { vec2 e = (uv - .5) * dot(uv - .5, uv - .5) * .0035; c.r = mix(c.r, texture(picture, clamp(u + e, .001, .999)).r, .5); c.b = mix(c.b, texture(picture, clamp(u - e, .001, .999)).b, .5); }  // a cheap lens splits the colors, but not where the picture is smeared already
  result = vec4(film(c, uv, u), 1);
}
