layout(location = 0) in vec4 skin; layout(location = 1) in vec4 place; layout(location = 2) in vec4 act; layout(location = 3) in vec3 slide;
uniform mat4 vp; uniform usampler2DArray motion; uniform vec3 low[40]; uniform vec3 size[40]; uniform vec3 sit_low[40]; uniform vec3 sit_size[40]; uniform vec3 clips; uniform int first_point, smooth_moves; uniform float longer;
out vec2 uv; out vec3 P; out vec3 N; out vec3 E; out float shade; flat out vec4 who;
vec3 unfold(uint v) { vec2 f = vec2(float(v & 255u), float(v >> 8)) / 255.0 * 2.0 - 1.0; vec3 n = vec3(f, 1.0 - abs(f.x) - abs(f.y)); float t = max(-n.z, 0.0); n.xy += mix(vec2(t), vec2(-t), vec2(greaterThanEqual(n.xy, vec2(0.0)))); return n; }
// Every frame of moving is a row of numbers, every point on the body a column.
void pose(int k, int base, float n, float f, out vec3 p, out vec3 g) {
  int i = gl_VertexID - first_point; if (smooth_moves == 0) f = floor(f + .5);
  int a = int(mod(f, n)), b = int(mod(float(a) + 1.0, n)); float m = fract(f);
  uvec4 q = texelFetch(motion, ivec3(i, base + a, k), 0); p = vec3(q.xyz); g = unfold(q.w);
  if (smooth_moves == 1) { uvec4 r = texelFetch(motion, ivec3(i, base + b, k), 0); p = mix(p, vec3(r.xyz), m); g = mix(g, unfold(r.w), m); }
}
void main() {
  int k = int(act.w); float luck = fract(act.w), rest = smooth_moves == 1 ? smoothstep(0.0, 1.0, act.z) : step(.5, act.z); vec3 p = vec3(0), g = vec3(0), p2, g2;
  if (act.z > 1.5) {  // sitting down, on a seat that is .46 off the floor
    pose(k, int(clips.x + clips.y), clips.z, act.y, p, g); vec3 seat = vec3(0, .46, 0); p = (sit_low[k] + p / 65535.0 * sit_size[k] - seat) * (.95 + .1 * luck) + seat;
  } else {
    if (rest < 1.0) pose(k, 0, clips.x, act.x, p, g);
    if (rest > 0.0) { pose(k, int(clips.x), clips.y, act.y, p2, g2); p = mix(p, p2, rest); g = mix(g, g2, rest); }
    p = (low[k] + p / 65535.0 * size[k]) * (.95 + .1 * luck); p.z *= 1.0 + longer * (1.0 - rest) * smoothstep(1.05, .25, p.y);
    p.y += slide.z * p.z * smoothstep(1.0, .2, p.y);  // on stairs, the foot in front lands higher or lower than the one behind
  }
  float s = sin(place.w), c = cos(place.w); mat3 turn = mat3(c, 0, -s, 0, 1, 0, s, 0, c);
  P = turn * p + place.xyz + vec3(slide.x, 0, slide.y); N = normalize(turn * g); uv = skin.xy; shade = clamp(.18 + skin.z * 1.05, 0.0, 1.0); who = vec4(k, luck, skin.w, 0);
  E = grid_light(P - vec3(slide.x, place.y, slide.y), N) * shade;  // light is measured from the floor, and inside a train it travels along
  gl_Position = vp * vec4(P, 1);
}
