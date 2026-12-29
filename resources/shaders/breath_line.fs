in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size, amount; out vec4 result;  // one dot: this look reads only the dot it writes, so it can share a pass with its neighbours
// The edges closing in while you run out of breath. On the picture only, before the clock,
// the train or the splits are written, so the writing stays as white as ever.
void main() {
  float e = amount.x, breathe = amount.y;
  float dark = clamp((70.0 + 45.0 * e + 20.0 * breathe) * e / 255.0, 0.0, 135.0 / 255.0);
  float across = (180.0 + 230.0 * e) / (1080.0 * aspect), down = (130.0 + 160.0 * e) / 1080.0;
  float side = dark * clamp(1.0 - min(uv.x, 1.0 - uv.x) / across, 0.0, 1.0);
  float ends = dark * clamp(1.0 - min(uv.y, 1.0 - uv.y) / down, 0.0, 1.0);
  vec3 c = texture(picture, uv).rgb;
  result = vec4(c * (1.0 - side) * (1.0 - ends), 1);
}
