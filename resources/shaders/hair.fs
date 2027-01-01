in vec2 uv; in vec3 P; in vec3 N; in vec3 E; in float shade; flat in vec4 who; flat in vec3 dye; flat in vec3 cloth;
uniform sampler2DArray photos; uniform vec3 cam;
out vec4 result;
void main() {
  // Somebody right at the camera shouldn't fill the screen. A fine dither thins them out from
  // 0.9 m and all but clears them by 0.45 m, without blending order to get wrong.
  float near = distance(P, cam);
  if (near < .9) {
    float keep = clamp((near - .45) / .45, .04, 1.0);
    float hash = fract(sin(dot(floor(gl_FragCoord.xy), vec2(12.9898, 78.233))) * 43758.5453);
    if (hash > keep) discard;
  }
vec4 t = texture(photos, vec3(uv, who.x)); if (t.a < .42) discard; if (cloth.x > 0.0) t.rgb = dye * pow(clamp((dot(t.rgb, vec3(.3333)) + .01) / (cloth.y + .01), .3, 3.0), .8); result = vec4(t.rgb * E, 1); }
