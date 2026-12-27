layout(location = 0) in vec3 at; layout(location = 1) in vec2 corner; layout(location = 2) in vec4 paint; layout(location = 3) in float shape;
uniform mat4 vp; uniform vec3 cam; out vec2 uv; out vec4 c; flat out int kind;
void main() { uv = corner; c = paint * smoothstep(.12, .5, distance(at, cam)); kind = int(shape + .5); gl_Position = vp * vec4(at, 1); }
