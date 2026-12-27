in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
// Real letters, five by seven, picked by how bright that spot is: a space for black, then . i t f L C O M and W for white.
float letter(int which, vec2 inside) {
  int rows[70] = int[](
    0,0,0,0,0,0,0,          // space
    0,0,0,0,0,12,12,         // .
    4,0,12,4,4,4,14,         // i
    4,4,14,4,4,5,2,          // t
    6,5,14,4,4,4,4,          // f
    16,16,16,16,16,16,31,    // L
    14,17,16,16,16,17,14,    // C
    14,17,17,17,17,17,14,    // O
    17,27,21,21,17,17,17,    // M
    17,17,17,21,21,27,17);   // W
  int x = clamp(int(inside.x * 5.0), 0, 4), y = clamp(int((1.0 - inside.y) * 7.0), 0, 6);
  return float((rows[which * 7 + y] >> (4 - x)) & 1);
}
void main() {
  float scale = size.y / 1080.0;
  vec2 cell_size = vec2(18.0, 26.0) * scale;  // about a hundred letters across, so they stay letters
  vec2 cell = floor(gl_FragCoord.xy / cell_size);
  vec2 inside = fract(gl_FragCoord.xy / cell_size);
  vec2 q = (cell + .5) * cell_size / size;
  vec3 c = vec3(0);
  for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) c += at(q + vec2(float(i), float(j)) * cell_size / size * .32);
  c /= 9.0;
  float l = dot(c, vec3(.299, .587, .114));
  int which = clamp(int(pow(clamp((l - .03) * 1.22, 0.0, 1.0), .85) * 10.0), 0, 9);
  float ink = 0.0;
  if (inside.x > .10 && inside.x < .90 && inside.y > .08 && inside.y < .92) ink = letter(which, (inside - vec2(.10, .08)) / vec2(.80, .84));
  // The color of the spot, lifted enough that dark green columns still print.
  vec3 color = mix(vec3(l), c, 1.35);
  color = color / max(max(color.r, max(color.g, color.b)), .16) * clamp(.34 + l * 1.05, 0.0, 1.12);
  result = vec4(clamp(color * ink, 0.0, 1.0), 1);
}
