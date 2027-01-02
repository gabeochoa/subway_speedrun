layout(location = 0) in vec3 at; layout(location = 1) in vec4 facing; layout(location = 2) in vec2 print; layout(location = 3) in vec2 lit;
layout(location = 4) in vec4 place; layout(location = 5) in vec4 paint; layout(location = 6) in vec4 lift; layout(location = 7) in vec4 lean4;
uniform mat4 vp; uniform int spins; uniform vec2 sheet;  // how tall one picture is on a shared sheet, and how far to the next
out vec3 P; out vec3 G; out vec3 N; out vec2 uv; out vec2 lm; out vec2 hm; uniform sampler2D baked; flat out vec3 tint; flat out float fade;
#ifdef CAR
flat out vec4 frame; flat out vec4 lifted; flat out vec2 climb;
#endif
void main() { vec2 lean = lean4.xy; fade = lean4.z;
  float s = sin(place.w), c = cos(place.w); mat3 turn = mat3(c, 0, -s, 0, 1, 0, s, 0, c);
  vec3 a = at, f = facing.xyz;
  if (spins == 1) { float s2 = sin(lean.x), c2 = cos(lean.x); a.yz = mat2(c2, s2, -s2, c2) * a.yz; f.yz = mat2(c2, s2, -s2, c2) * f.yz; }
  P = turn * a; if (spins == 0) P.y += dot(lean, P.xz); P += place.xyz; G = P - lift.xyz; N = turn * f; uv = vec2(print.x, print.y * sheet.x + paint.w * sheet.y); lm = lit; int i = gl_VertexID & 3; hm = lit + vec2(i == 1 || i == 2 ? -1 : 1, i > 1 ? -1 : 1) / vec2(textureSize(baked, 0)); tint = paint.rgb; gl_Position = vp * vec4(P, 1);
#ifdef CAR
  climb = lean; frame = place; lifted = lift;
#endif
}
