in vec2 uv; in vec3 P; in vec3 N; in vec3 E; in float shade; flat in vec4 who;
uniform sampler2DArray photos; uniform vec3 cam;
out vec4 result;
void main() { vec4 t = texture(photos, vec3(uv, who.x)); if (t.a < .42) discard; result = vec4(t.rgb * E, 1); }
