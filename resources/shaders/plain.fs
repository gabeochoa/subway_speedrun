in vec2 uv; out vec4 result; void main() { vec3 c = texture(picture, uv).rgb * 1.3; result = vec4(pow(clamp((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0.0, 1.0), vec3(1.0 / 2.2)), 1); }
