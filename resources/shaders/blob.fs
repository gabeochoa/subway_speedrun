in vec2 uv; out vec4 result;
void main() { float r = length(uv); result = vec4(vec3(1.0 - (exp(-r * r * 5.0) * .55 + exp(-r * r * 28.0) * .32) * smoothstep(1.0, .75, r)), 1); }
