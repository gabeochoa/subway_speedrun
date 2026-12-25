in vec2 uv; uniform sampler2D depth; uniform mat4 back, before; uniform float shutter; out vec4 result;
void main() {
  vec2 u = bend(uv); vec4 w = back * vec4(vec3(u, texture(depth, u).r) * 2.0 - 1.0, 1); w /= w.w; vec4 q = before * w; vec2 v = (u - (q.xy / q.w * .5 + .5)) * shutter; float l = length(v * vec2(aspect, 1)); if (l > .05) v *= .05 / l;
  vec3 c = vec3(0); float j = grain(gl_FragCoord.xy + fract(time) * 91.7) - .5; int n = l * aspect > .0012 ? 7 : 1; for (int i = 0; i < n; i++) c += min(texture(picture, clamp(u + v * ((float(i) + j) / 6.0 - .5) * float(n > 1), .001, .999)).rgb, vec3(14)); c /= float(n);
  vec2 e = (uv - .5) * dot(uv - .5, uv - .5) * .0035; c.r = mix(c.r, texture(picture, clamp(u + e, .001, .999)).r, .5); c.b = mix(c.b, texture(picture, clamp(u - e, .001, .999)).b, .5); result = vec4(film(c, uv, u), 1);
}
