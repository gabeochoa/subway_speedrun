in vec2 uv; uniform sampler2D picture, depth; uniform vec3 lens; uniform float aspect, time; uniform vec2 size; out vec4 result;
vec3 at(vec2 u) { return texture(picture, clamp(u, .001, .999)).rgb; }
void main() {
  vec2 c0 = (uv - .5) * vec2(aspect, 1); float r = dot(c0, c0);
  vec2 scene = c0 * (1.0 + lens.x * r + lens.y * r * r) * lens.z / vec2(aspect, 1) + .5;
  float d = texture(depth, clamp(scene, .001, .999)).r * 2.0 - 1.0;
  float away = 2.0 * .05 * 160.0 / (160.0 + .05 - d * (160.0 - .05));
  float k = smoothstep(9.0, 46.0, away);
  vec2 px = (1.0 + k * 2.4) / size;
  vec3 soft = (at(uv + vec2(px.x, 0)) + at(uv - vec2(px.x, 0)) + at(uv + vec2(0, px.y)) + at(uv - vec2(0, px.y)) + at(uv)) * .2;
  vec3 c = mix(at(uv), soft, k * .85);
  c = mix(c, vec3(.36, .35, .33), k * .10);  // and the air takes a little contrast out of it
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
