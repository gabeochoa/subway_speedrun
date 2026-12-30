in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
// What a phone does to a picture on the way to its file: it wipes the grain off and the fine texture with it, draws the edges
// a little harder, keeps the color at half the size, and opens the shadows.
const vec3 Y = vec3(.299, .587, .114);
vec3 at(vec2 d) { return texture(picture, clamp(uv + d * max(1.0, min(size.x, size.y) / 1080.0) / size, .001, .999)).rgb; }
void main() {
  vec3 mid = at(vec2(0)), sum = mid, color = mid; float l = dot(mid, Y), all = 1.0, far = 0.0;
  for (int i = 0; i < 8; i++) { float a = float(i) * .7853982 + .39; vec2 d = vec2(cos(a), sin(a));
    vec3 near = at(d * 1.5), next = at(d * 3.0), wide = at(d * 5.5); float ln = dot(near, Y), lx = dot(next, Y);
    float wn = 1.0 / (1.0 + ((ln - l) / .24) * ((ln - l) / .24)), wx = .8 / (1.0 + ((lx - l) / .09) * ((lx - l) / .09));
    sum += near * wn + next * wx; all += wn + wx; color += next + wide * .6; far += dot(wide, Y); }
  vec3 c = sum / all; color /= 1.0 + 8.0 * 1.6; float y = dot(c, Y); y += clamp((y - far / 8.0) * .10, -.016, .016);
  c = vec3(y) + mix(c - dot(c, Y), color - dot(color, Y), .8);
  float k = dot(c, Y); k = clamp(k, 0.0, 1.0); float to = k + .20 * k * (1.0 - k) * (1.0 - k) * (1.0 - k) * smoothstep(.02, .22, k) * 1.9 + .26 * k * k * k * (1.0 - k);
  result = vec4(clamp(c * (k > .004 ? to / k : 1.0), 0.0, 1.0), 1);
}
