layout(location = 0) in vec3 at; layout(location = 1) in vec4 facing; layout(location = 2) in vec2 print; layout(location = 3) in vec2 lit;
layout(location = 4) in vec4 place; layout(location = 5) in vec4 paint;
uniform mat4 vp;
out vec3 P; out vec3 N; out vec2 uv; out vec2 lm; flat out vec3 tint;
void main() {
  float s = sin(place.w), c = cos(place.w); mat3 turn = mat3(c, 0, -s, 0, 1, 0, s, 0, c);
  P = turn * at + place.xyz; N = turn * facing.xyz; uv = print + vec2(0, paint.w / 16.0); lm = lit; tint = paint.rgb; gl_Position = vp * vec4(P, 1);
}
