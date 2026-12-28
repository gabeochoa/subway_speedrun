in vec2 uv; in vec3 P; in vec3 N; in vec3 E; flat in vec4 who;
uniform sampler2DArray photos; uniform sampler2D scene_depth; uniform vec3 cam, ghost_color; uniform vec2 picture_size, near_far; uniform float ghost_alpha; uniform int has_depth;
out vec4 result;
// A reflection in a window. Gray clothes in the station's own light, a hint of tint and nothing
// of its own: no glow, no outline, no lines over it, and never brighter than the people around it.
// It moves, and that is enough to find it.
float away(float d) { d = d * 2.0 - 1.0; return 2.0 * near_far.x * near_far.y / (near_far.y + near_far.x - d * (near_far.y - near_far.x)); }
void main() {
  vec4 t = texture(photos, vec3(uv, who.x));
  if (uv.x > .6667 && t.a < .35) discard;  // hair
  float lum = dot(t.rgb, vec3(.3, .59, .11));
  vec3 c = vec3(.30 + .36 * sqrt(lum)) * ghost_color * E;
  float a = ghost_alpha;
  if (uv.x > .6667) a *= smoothstep(.35, .8, t.a);
  // Gone altogether within a metre and a half, and only itself from four metres on.
  a *= smoothstep(1.5, 4.0, distance(cam, P));
  // Where it meets a wall, a column or somebody real, it melts into them instead of ending in a hard line.
  if (has_depth == 1) a *= smoothstep(0.0, .24, away(texture(scene_depth, gl_FragCoord.xy / picture_size).r) - away(gl_FragCoord.z));
  if (a < .004) discard;
  result = vec4(c, a);
}
