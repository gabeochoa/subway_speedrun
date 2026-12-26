layout(location = 0) in vec3 at; layout(location = 1) in vec4 facing; layout(location = 2) in vec2 print; layout(location = 3) in vec2 lit;
layout(location = 4) in vec4 place; layout(location = 5) in vec4 paint; layout(location = 6) in vec4 lift;
uniform mat4 vp; uniform vec2 sheet;  // how tall one picture is on a shared sheet, and how far to the next
out vec3 P; out vec3 G; out vec3 N; out vec2 uv; out vec2 lm; flat out vec3 tint; flat out vec4 frame; flat out float base;
void main() {
  float s = sin(place.w), c = cos(place.w); mat3 turn = mat3(c, 0, -s, 0, 1, 0, s, 0, c);
  P = turn * at + place.xyz; G = P - lift.xyz; N = turn * facing.xyz; uv = vec2(print.x, print.y * sheet.x + paint.w * sheet.y); lm = lit; tint = paint.rgb; frame = vec4(place.xyz, place.w); base = lift.y; gl_Position = vp * vec4(P, 1);
}
