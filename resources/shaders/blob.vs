layout(location = 1) in vec4 place; layout(location = 3) in vec3 slide; uniform mat4 vp; out vec2 uv;
void main() { uv = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2.0 - 1.0; float s = sin(place.w), c = cos(place.w); vec2 q = uv * vec2(.46, .56); gl_Position = vp * vec4(place.x + slide.x + q.x * c + q.y * s, place.y + .008 + slide.z * q.y, place.z + slide.y + q.y * c - q.x * s, 1); }
