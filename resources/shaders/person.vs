layout(location = 0) in vec4 skin; layout(location = 1) in vec4 place; layout(location = 2) in vec4 act;
uniform mat4 vp; uniform usampler2DArray motion; uniform vec3 low[32]; uniform vec3 size[32]; uniform vec2 clips; uniform int first_point, smooth_moves;
out vec2 uv; out vec3 P; out vec3 N; out vec3 E; out float shade; flat out vec4 who;
vec3 unfold(uint v) { vec2 f = vec2(float(v & 255u), float(v >> 8)) / 255.0 * 2.0 - 1.0; vec3 n = vec3(f, 1.0 - abs(f.x) - abs(f.y)); float t = max(-n.z, 0.0); n.xy += mix(vec2(t), vec2(-t), vec2(greaterThanEqual(n.xy, vec2(0.0)))); return n; }
void main() {
  // Every frame of walking is a row of numbers, every point on the body a column.
  int i = gl_VertexID - first_point, k = int(act.w + .5); bool still = act.y > .5; float n = still ? clips.y : clips.x; int base = still ? int(clips.x) : 0; float f = act.x;
  if (smooth_moves == 0) f = floor(f + .5);
  int a = int(mod(f, n)), b = int(mod(float(a) + 1.0, n)); float m = fract(f);
  uvec4 q = texelFetch(motion, ivec3(i, base + a, k), 0); vec3 p = vec3(q.xyz), g = unfold(q.w);
  if (smooth_moves == 1) { uvec4 r = texelFetch(motion, ivec3(i, base + b, k), 0); p = mix(p, vec3(r.xyz), m); g = mix(g, unfold(r.w), m); }
  p = (low[k] + p / 65535.0 * size[k]) * (.95 + .1 * act.z);
  float s = sin(place.w), c = cos(place.w); mat3 turn = mat3(c, 0, -s, 0, 1, 0, s, 0, c);
  P = turn * p + place.xyz; N = normalize(turn * g); uv = skin.xy; shade = clamp(.18 + skin.z * 1.05, 0.0, 1.0); who = vec4(act.w, act.z, skin.w, 0);
  E = grid_light(P, N) * shade; gl_Position = vp * vec4(P, 1);
}
