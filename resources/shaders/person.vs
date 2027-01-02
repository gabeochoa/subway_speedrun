layout(location = 0) in vec4 skin; layout(location = 1) in vec4 place; layout(location = 2) in vec4 act; layout(location = 3) in vec3 slide;
uniform mat4 vp; uniform usampler2DArray motion; uniform vec3 low[56]; uniform vec3 size[56]; uniform vec3 sit_low[56]; uniform vec3 sit_size[56]; uniform vec3 play_low[56]; uniform vec3 play_size[56]; uniform vec3 pizza_low[56]; uniform vec3 pizza_size[56]; uniform vec3 punch_low[56]; uniform vec3 punch_size[56]; uniform vec3 coffee_low[56]; uniform vec3 coffee_size[56]; uniform vec4 more_clips; uniform vec3 clips; uniform float drop[56]; uniform int first_point, smooth_moves; uniform float longer, dyed;
uniform vec3 tones[56]; uniform vec4 plain[56];  // everybody's skin, and how light their top, trousers, shoes and hair were before they were dyed
out vec2 uv; out vec3 P; out vec3 N; out vec3 E; out float shade; flat out vec4 who; flat out vec3 dye; flat out vec3 cloth; flat out vec3 tone; flat out float close; uniform vec3 cam;
vec3 unfold(uint v) { vec2 f = vec2(float(v & 255u), float(v >> 8)) / 255.0 * 2.0 - 1.0; vec3 n = vec3(f, 1.0 - abs(f.x) - abs(f.y)); float t = max(-n.z, 0.0); n.xy += mix(vec2(t), vec2(-t), vec2(greaterThanEqual(n.xy, vec2(0.0)))); return n; }
// Every frame of moving is a row of numbers, every point on the body a column.
void pose(int k, int base, float n, float f, out vec3 p, out vec3 g) {
  int i = gl_VertexID - first_point; if (smooth_moves == 0) f = floor(f + .5);
  int a = int(mod(f, n)), b = int(mod(float(a) + 1.0, n)); float m = fract(f);
  uvec4 q = texelFetch(motion, ivec3(i, base + a, k), 0); p = vec3(q.xyz); g = unfold(q.w);
  if (smooth_moves == 1) { uvec4 r = texelFetch(motion, ivec3(i, base + b, k), 0); p = mix(p, vec3(r.xyz), m); g = mix(g, unfold(r.w), m); }
}
// What New Yorkers wear in December, counted off fifty people in the winter walking videos:
// tops 24 black or charcoal, 7 camel or brown, 5 gray, 4 navy, 4 cream, 2 olive, 2 denim, 2 strong; 42 of the 50 in a coat or puffer.
// trousers 20 black, 15 jeans, 6 gray, 4 brown, 3 cream, 2 other. shoes 22 black, 18 white, 10 brown or gray. These rows are those shares.
// ten frames of real winter crowds, a hundred coats: 38 black, 14 charcoal, 8 navy, 4 olive, 10 camel, 8 gray, 5 denim, 3 white, 10 bright
const vec3 TOPS[20] = vec3[](vec3(.010), vec3(.012, .012, .014), vec3(.014), vec3(.016), vec3(.018), vec3(.022), vec3(.026), vec3(.035, .035, .04), vec3(.05, .05, .055), vec3(.07, .07, .075),
  vec3(.012, .02, .055), vec3(.02, .035, .085), vec3(.04, .05, .028), vec3(.20, .13, .07), vec3(.30, .22, .13), vec3(.10, .10, .11), vec3(.18, .18, .19), vec3(.06, .09, .15), vec3(.16, .03, .04), vec3(.03, .07, .16));
const vec3 TROUSERS[12] = vec3[](vec3(.012), vec3(.016), vec3(.02), vec3(.028), vec3(.04, .04, .045), vec3(.025, .04, .08), vec3(.04, .065, .12), vec3(.07, .11, .18), vec3(.13, .18, .27), vec3(.14, .14, .15), vec3(.16, .11, .065), vec3(.20, .18, .15));
const vec3 FEET[12] = vec3[](vec3(.012), vec3(.016), vec3(.02), vec3(.03), vec3(.05), vec3(.42, .41, .39), vec3(.48, .47, .45), vec3(.38, .37, .36), vec3(.44), vec3(.10, .06, .03), vec3(.18, .11, .06), vec3(.16, .16, .17));
const vec3 SUITS[7] = vec3[](vec3(.012, .016, .036), vec3(.04, .04, .045), vec3(.010), vec3(.014), vec3(.09, .09, .095), vec3(.02, .035, .08), vec3(.055, .042, .028));
const vec3 HAIR[16] = vec3[](vec3(.011, .010, .009), vec3(.012, .010, .009), vec3(.010, .009, .009), vec3(.014, .011, .009), vec3(.012, .010, .010), vec3(.016, .012, .010), vec3(.024, .015, .010), vec3(.028, .017, .010),
  vec3(.034, .020, .012), vec3(.055, .030, .016), vec3(.080, .046, .022), vec3(.22, .14, .065), vec3(.30, .29, .27), vec3(.17, .17, .17), vec3(.17, .035, .014), vec3(.10, .03, .17));
float dice(float luck, float n) { return roll(uvec2(uint(luck * 1048576.0), uint(n))); }
void wear(int k, float luck) {
  int part = int(skin.w * 128.0 + .5), what = part & 7; bool cover = part >= 64; dye = vec3(0); cloth = vec3(0, 1, 0); tone = tones[k];
  if (what == 0 || dyed == 0.0) return;
  if (dyed == 2.0) {  // you, always: a pale jacket, dark trousers, white shoes. The sleeves and shoes you see of yourself, and the one person a station camera can be told from the crowd
    dye = what == 2 ? vec3(.018, .022, .045) : what == 3 ? vec3(.66, .65, .62) : what == 5 ? vec3(.014, .011, .009) : vec3(.58, .55, .48);
    cloth = vec3(1, plain[k][what == 4 ? 0 : what == 5 ? 3 : what - 1], 0);
    return;
  }
  if (what >= 6) { dye = what == 6 ? vec3(.020, .019, .018) : vec3(.016, .012, .009); cloth = vec3(2, 1, 0); return; }  // dark tights, and closed shoes where a scan wore sandals
  float n = what == 4 ? 1.0 : float(what), d = dice(luck, n), keep = what == 1 ? .05 : what == 2 ? .10 : what == 5 ? .45 : what == 3 ? .12 : .30; if ((part & 8) == 0 && dice(luck, n + 10.0) < keep) return;  // 8: there is bare skin to be covered in that color, so it always is
  dye = (what == 1 ? TOPS[int(d * 20.0)] : what == 2 ? TROUSERS[int(d * 12.0)] : what == 3 ? FEET[int(d * 12.0)] : what == 5 ? HAIR[int(d * 16.0)] : SUITS[int(d * 7.0)]) * (.8 + .4 * dice(luck, n + 20.0));
  cloth = cover ? vec3(1, dot(tone, vec3(.3333)), 2) : vec3(1, plain[k][what == 4 ? 0 : what == 5 ? 3 : what - 1], 0);
}
void main() {
  int arms = int(skin.w * 128.0 + .5) & 48;  // 16 is the left one, which has no phone in it, and 32 the right one
  int k = int(act.w); float luck = fract(act.w), rest = smooth_moves == 1 ? smoothstep(0.0, 1.0, act.z) : step(.5, act.z); vec3 p = vec3(0), g = vec3(0), p2, g2;
  int play_row = int(clips.x + clips.y + clips.z), pizza_row = play_row + int(more_clips.x), punch_row = pizza_row + int(more_clips.y), coffee_row = punch_row + int(more_clips.z);
  if (act.z >= 21.5) {
    pose(k, punch_row, more_clips.z, min(act.y, more_clips.z - 1.0), p, g); p = (punch_low[k] + p / 65535.0 * punch_size[k]) * (.95 + .1 * luck); if (p.z > .12) p.z = .12 + (p.z - .12) * act.x;
  } else if (act.z >= 20.5) {
    pose(k, coffee_row, more_clips.w - 1.0, act.x / 3.0, p, g);
    pose(k, coffee_row + int(more_clips.w) - 1, 1.0, 0.0, p2, g2);
    float standing = smoothstep(0.0, 1.0, act.y); p = mix(p, p2, standing); g = mix(g, g2, standing);
    p = (coffee_low[k] + p / 65535.0 * coffee_size[k]) * (.95 + .1 * luck);
    p.y += slide.z * p.z * (1.0 - smoothstep(.2, 1.0, p.y));
  } else   if (act.z >= 19.5) {  // carrying: eight walk frames and standing, arms under the box in every one
    pose(k, pizza_row, more_clips.y - 1.0, act.x / 3.0, p, g);
    pose(k, pizza_row + int(more_clips.y) - 1, 1.0, 0.0, p2, g2);
    float standing = smoothstep(0.0, 1.0, act.y); p = mix(p, p2, standing); g = mix(g, g2, standing);
    p = (pizza_low[k] + p / 65535.0 * pizza_size[k]) * (.95 + .1 * luck);
    p.y += slide.z * p.z * (1.0 - smoothstep(.2, 1.0, p.y));
  } else if (act.z >= 9.5) {  // playing: two frames a way, five standing and then four sitting
    int way = int(act.z - 10.0 + .5); pose(k, play_row + way * 2, 2.0, act.y, p, g); p = play_low[k] + p / 65535.0 * play_size[k];
    vec3 seat = way >= 5 ? vec3(0, .46, 0) : vec3(0); p = (p - seat) * (.95 + .1 * luck) + seat;
  } else if (act.z > 1.5 && act.z < 3.0) {  // sitting down, on a seat that is .46 off the floor
    pose(k, int(clips.x + clips.y), clips.z, mod(act.y, clips.z), p, g); vec3 seat = vec3(0, .46, 0); p = sit_low[k] + p / 65535.0 * sit_size[k];
    if (act.z > 2.25) { pose(k, int(clips.x), clips.y, act.y, p2, g2); p2 = low[k] + p2 / 65535.0 * size[k] - vec3(0, drop[k], 0); float busy = arms == 16 ? smoothstep(.93, 1.03, p2.y) : smoothstep(.58, .74, p2.y); p = mix(p, p2, busy); g = mix(g, g2, busy); }
    p = (p - seat) * (.95 + .1 * luck) + seat;
  } else {
    float busy = rest;
    if (rest < 1.0 || act.z >= 3.0) pose(k, 0, clips.x, act.x, p, g);
    if (rest > 0.0) pose(k, int(clips.x), clips.y, act.y, p2, g2);
    if (act.z >= 3.0) {  // walking along with a phone out: the legs walk, the free arm swings a little, and the rest is busy
      vec3 q = low[k] + p2 / 65535.0 * size[k]; busy = arms == 0 ? smoothstep(.92, 1.08, q.y) : arms == 16 ? mix(.55, 1.0, smoothstep(1.15, 1.38, q.y)) : 1.0; busy = mix(busy, 1.0, smoothstep(0.0, 1.0, act.z - 3.0));
    }
    if (busy > 0.0) { p = mix(p, p2, busy); g = mix(g, g2, busy); }
    p = (low[k] + p / 65535.0 * size[k]) * (.95 + .1 * luck); p.z *= 1.0 + longer * (1.0 - rest) * (1.0 - smoothstep(.25, 1.05, p.y));
    p.y += slide.z * p.z * (1.0 - smoothstep(.2, 1.0, p.y));  // on stairs, the foot in front lands higher or lower than the one behind
  }
  float s = sin(place.w), c = cos(place.w); mat3 turn = mat3(c, 0, -s, 0, 1, 0, s, 0, c);
  P = turn * p + place.xyz + vec3(slide.x, 0, slide.y); N = normalize(turn * g); uv = skin.xy; shade = clamp(.18 + skin.z * 1.05, 0.0, 1.0); who = vec4(k, luck, 0, 0); wear(k, luck);
  E = grid_light(P - vec3(slide.x, place.y, slide.y), N) * shade;  // light is measured from the floor, and inside a train it travels along
  close = act.z >= 21.5 ? 9.0 : distance(place.xyz + vec3(slide.x, 1.2, slide.y), cam);  // anybody who has turned on you stays solid, or the joke dies
  gl_Position = vp * vec4(P, 1);
}
