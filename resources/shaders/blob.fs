in vec2 uv; flat in float fade; out vec4 result;
void main() { float r = length(uv); result = vec4(vec3(1.0 - fade * ( (exp(-r * r * 5.0) * .55 + exp(-r * r * 28.0) * .32) * (1.0 - smoothstep(.75, 1.0, r)))), 1); }
