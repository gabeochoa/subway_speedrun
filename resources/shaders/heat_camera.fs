in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
vec3 iron(float t) {
  t = clamp(t, 0.0, 1.0);
  vec3 c = mix(vec3(.02, .01, .08), vec3(.24, .03, .42), smoothstep(0.0, .24, t));
  c = mix(c, vec3(.72, .08, .24), smoothstep(.24, .46, t));
  c = mix(c, vec3(.95, .34, .05), smoothstep(.46, .66, t));
  c = mix(c, vec3(.99, .76, .12), smoothstep(.66, .84, t));
  return mix(c, vec3(1.0, .99, .94), smoothstep(.84, .98, t));
}
void main() {
  // A temperature scale down the right side, the way the camera itself draws one.
  if (uv.x > .972 && uv.x < .988 && uv.y > .18 && uv.y < .82) { result = vec4(iron((uv.y - .18) / .64), 1); return; }
  vec2 px = 1.6 / size;
  vec3 c = (at(uv) * 2.0 + at(uv + vec2(px.x, 0)) + at(uv - vec2(px.x, 0)) + at(uv + vec2(0, px.y)) + at(uv - vec2(0, px.y))) / 6.0;
  float l = dot(c, vec3(.299, .587, .114));
  // Tile and steel sit near the temperature of the room. People and lamps do not.
  float t = l < .82 ? l * .52 : .426 + (l - .82) * 3.2;
  t += .012 * sin(gl_FragCoord.y * 1.7);
  result = vec4(iron(t), 1);
}
