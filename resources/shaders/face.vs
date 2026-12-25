layout(location = 0) in vec4 face; flat out vec4 f; out vec2 uv;
void main() { f = face; vec2 k = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2.0 - 1.0; uv = face.xy + k * face.z * vec2(1.0 / aspect, 1.25); gl_Position = vec4(uv * 2.0 - 1.0, 0, 1); }
