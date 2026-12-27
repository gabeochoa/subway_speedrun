// The camera on your chest: wide lens, glare, a little colour and grain. Shared by the picture and the face squares.
uniform sampler2D picture, glare; uniform float aspect, time; uniform vec3 lens;
float grain(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec2 bend(vec2 f) { vec2 c = (f - .5) * vec2(aspect, 1); float r = dot(c, c); c *= (1.0 + lens.x * r + lens.y * r * r) * lens.z; return c / vec2(aspect, 1) + .5; }
#ifdef DOTS
uniform float exposure;  // 1 is what it always was
uniform bool phone; uniform sampler2D light;
vec3 film(vec3 c, vec2 f, vec2 u) {
  c *= exposure;
  if (phone) {  // even to the corners, open in the dark parts, white where it is bright, and hardly any grain left
    c = (c * texelFetch(light, ivec2(0), 0).r + texture(glare, u).rgb * .17 + .001) * vec3(.995, 1.0, 1.0); c = mix(vec3(dot(c, vec3(.3, .59, .11))), c, .78) * mix(1.0, .95, smoothstep(.45, 1.1, length((f - .5) * vec2(aspect, 1)))) * 1.04;
    c = pow(clamp((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0.0, 1.0), vec3(1.0 / 2.2));
    return c + (grain(floor(gl_FragCoord.xy / 2.6) + fract(time * 7.13) * vec2(311, 173)) - .5) * .020 * (1.1 - dot(c, vec3(.33)));
  }
  c = (c + texture(glare, u).rgb * .10) * vec3(1.0, .985, 1.08); c = mix(vec3(dot(c, vec3(.3, .59, .11))), c, .86) * mix(1.0, .42, smoothstep(.35, 1.08, length((f - .5) * vec2(aspect, 1)))) * 1.26;
  c = pow(clamp((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0.0, 1.0), vec3(1.0 / 2.2)); c = mix(c, smoothstep(0.0, 1.0, c), .22) * .965 + .018;
  float n = grain(floor(gl_FragCoord.xy / 1.6) + fract(time * 7.13) * vec2(311, 173)) - .5, m = grain(floor(gl_FragCoord.xy / 3.2) + fract(time * 3.7) * vec2(97, 41)) - .5; return c + (n * .045 + vec3(m, -m * .4, m * .7) * .03) * (1.15 - dot(c, vec3(.33)));
}
#endif
