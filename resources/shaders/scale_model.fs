in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
void main() {
  // A lens that can only hold a strip of the station in focus.
  float away = abs(uv.y - .46);
  float blur = smoothstep(.10, .42, away);
  float r = blur * blur * 13.0 / size.y;
  vec3 c = at(uv) * 2.0;
  float weight = 2.0;
  for (int i = 0; i < 16; i++) {
    float a = float(i) * 2.39996;
    float d = r * sqrt((float(i) + .5) / 16.0);
    c += at(uv + vec2(cos(a) / aspect, sin(a)) * d);
    weight += 1.0;
  }
  c /= weight;
  float l = dot(c, vec3(.299, .587, .114));
  c = mix(vec3(l), c, 1.34);
  c = (c - .5) * 1.10 + .53;
  c *= 1.0 - .20 * smoothstep(.55, 1.15, length((uv - .5) * vec2(aspect, 1)));
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
