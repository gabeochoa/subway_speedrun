in vec2 uv; uniform sampler2D picture; uniform vec2 dir; uniform float cut; out vec4 result;
// First the bright parts, a quarter the size, with every dot of the big picture counted. Then a wide soft blur, across and then down.
void main() {
  vec3 c = vec3(0);
  if (cut > 0.0) {
    for (int i = 0; i < 4; i++) c += max(min(texture(picture, uv + dir * vec2(i % 2 * 2 - 1, i / 2 * 2 - 1)).rgb, vec3(24)) - cut, 0.0) * .25;
  } else {
    float s = 0.0;
    for (int i = -8; i <= 8; i++) { float w = exp(-float(i * i) / 25.0); c += w * texture(picture, uv + dir * float(i)).rgb; s += w; }
    c /= s;
  }
  result = vec4(c, 1);
}
