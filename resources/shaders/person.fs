in vec2 uv; in vec3 P; in vec3 N; in vec3 E; in float shade; flat in vec4 who;
uniform sampler2DArray photos; uniform vec3 cam; uniform float cut;
out vec4 result;
vec3 dress(vec3 a, float luck) {  // same clothes, other dye: skin stays skin
  float g = dot(a, vec3(.33)), skin = smoothstep(.03, .12, a.r - a.b) * smoothstep(.12, .35, a.r);
  vec3 dye = .5 + .5 * cos(6.2832 * (vec3(0, .33, .67) + fract(luck * 5.7))); vec3 c = mix(vec3(g), a, .45 + .5 * fract(luck * 7.0)) * (.45 + .75 * fract(luck * 3.7));
  return mix(mix(c, g * (.35 + dye * .9), step(.62, fract(luck * 11.3)) * .7), a, skin);
}
void main() {
  if (cut > 0.0 && (uv.x > .3333 || distance(P, cam) < cut)) discard;
  vec3 a = texture(photos, vec3(uv, who.x)).rgb; if (uv.x < .6667) a = dress(a, who.y);
  float rim = pow(1.0 - max(dot(normalize(N), normalize(cam - P)), 0.0), 4.0); result = vec4(a * E + E * rim * .035, 1);
}
