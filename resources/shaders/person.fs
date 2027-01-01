in vec2 uv; in vec3 P; in vec3 N; in vec3 E; in float shade; flat in vec4 who; flat in vec3 dye; flat in vec3 cloth; flat in vec3 tone;
uniform sampler2DArray photos; uniform vec3 cam; uniform float cut;
out vec4 result;
// Same clothes, other dye. Folds and shadows stay, so do prints, white shirts under a jacket, and skin.
vec3 dress(vec3 a) {
  if (cloth.x > 1.5) return dye;  // tights and closed winter shoes are one dark colour, with the light and the shape doing the rest
  float g = dot(a, vec3(.3333)), r = (g + .02) / (cloth.y + .02); if (uv.x > .6667) return dye * pow(clamp((g + .01) / (cloth.y + .01), .3, 3.0), .8);  // hair
  float much = 1.0 - smoothstep(3.0, 5.0, r); if (cloth.y > .18) much *= smoothstep(.12, .35, r);
  if (cloth.z > 0.0) much *= 1.0 - smoothstep(.95, .98, dot(normalize(a + 1e-5), normalize(tone))) * smoothstep(.18, .4, g / dot(tone, vec3(.3333)));
  if (cloth.z > 1.5) much = 1.0;
  float weave = .90 + .14 * roll(uvec2(uv * 420.0));  // cloth, not plastic
  return mix(a, dye * weave * pow(clamp(r, .25, 2.2), .8), much);
}
void main() {
  if (cut > 0.0 && (uv.x > .6667 || distance(P, cam) < cut)) discard;
  // Somebody right at the camera shouldn't fill the screen. A fine dither thins them out from
  // 0.9 m and all but clears them by 0.45 m, without blending order to get wrong.
  float near = distance(P, cam);
  if (near < .9) {
    float keep = clamp((near - .45) / .45, .04, 1.0);
    float hash = fract(sin(dot(floor(gl_FragCoord.xy), vec2(12.9898, 78.233))) * 43758.5453);
    if (hash > keep) discard;
  }
  vec3 a = texture(photos, vec3(uv, who.x)).rgb; if (cloth.x > 0.0) a = dress(a);
  float rim = pow(max(1.0 - max(dot(normalize(N), normalize(cam - P)), 0.0), 0.0), 4.0); result = vec4(a * E + E * rim * .035, 1);
}
