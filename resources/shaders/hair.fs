in vec2 uv; in vec3 P; in vec3 N; in vec3 E; in float shade; flat in vec4 who; flat in vec3 dye; flat in vec3 cloth;
uniform sampler2DArray photos; uniform vec3 cam; flat in float close;
out vec4 result;
void main() {
  float near = close;
  if (near < .9) {
    float keep = clamp(.12 + .88 * (near - .45) / .45, .12, 1.0);
    vec2 q = floor(gl_FragCoord.xy);
    float bayer = fract(52.9829189 * fract(dot(q, vec2(.06711056, .00583715))));
    if (bayer > keep) discard;
  }
vec4 t = texture(photos, vec3(uv, who.x)); if (t.a < .42) discard; if (cloth.x > 0.0) t.rgb = dye * pow(clamp((dot(t.rgb, vec3(.3333)) + .01) / (cloth.y + .01), .3, 3.0), .8); result = vec4(t.rgb * E, 1); }
