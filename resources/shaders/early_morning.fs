in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
void main() {
  vec3 c = at(uv);
  float l = dot(c, vec3(.299, .587, .114));
  // The sky has come up pale, and the sun is low enough to gild whatever faces it.
  float sky = smoothstep(.58, .82, uv.y) * smoothstep(.02, .10, c.b - c.r) * smoothstep(.48, .22, l);
  vec3 morning_sky = mix(vec3(.98, .76, .52), vec3(.55, .70, .92), smoothstep(.60, 1.0, uv.y));
  c = c * 1.34 + vec3(.035, .045, .07);
  c = mix(c * vec3(.82, .92, 1.18), c * vec3(1.20, 1.02, .82) + vec3(.10, .05, 0), smoothstep(.18, .68, l));
  float shops = smoothstep(.55, .85, l) * smoothstep(.16, .34, max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b)));
  c *= 1.0 - shops * .22;  // nobody has opened yet
  // Sun coming down the cross street.
  vec3 glow = vec3(0);
  for (int i = 0; i < 12; i++) {
    float a = float(i) * 2.39996;
    vec3 s = at(uv + vec2(cos(a) / aspect, sin(a)) * (8.0 + 70.0 * sqrt((float(i) + .5) / 12.0)) / size.y);
    glow = max(glow, s * smoothstep(.72, .98, dot(s, vec3(.3, .59, .11))));
  }
  c += glow * vec3(1.0, .72, .38) * .10;
  c = mix(c, morning_sky, sky * .92);
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
