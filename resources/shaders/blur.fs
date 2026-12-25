in vec2 uv; uniform sampler2D picture; uniform vec2 dir; uniform float cut; out vec4 result;
void main() { vec3 c = vec3(0); float s = 0.0; for (int i = -4; i <= 4; i++) { float x = float(i) * 1.7, w = exp(-x * x / 18.0); c += w * max(min(texture(picture, uv + dir * x).rgb, vec3(24)) - cut, 0.0); s += w; } result = vec4(c / s, 1); }
