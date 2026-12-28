in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
// A station camera and the recorder behind it: a little soft, most of the colour gone, the
// blacks lifted and the whites held down, blocks where the recorder ran out of room, and noise
// that moves. No scan lines to speak of. These are not old televisions.
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
void main() {
  vec2 dot_ = 1.0 / size;
  vec3 c = texture(picture, uv).rgb * .4;
  c += texture(picture, uv + vec2(dot_.x * 1.6, 0)).rgb * .15 + texture(picture, uv - vec2(dot_.x * 1.6, 0)).rgb * .15;
  c += texture(picture, uv + vec2(0, dot_.y * 1.6)).rgb * .15 + texture(picture, uv - vec2(0, dot_.y * 1.6)).rgb * .15;
  // The recorder thinks in blocks, and the busier a block is the more it shows.
  vec2 block = vec2(8.0) / size;
  vec3 held = texture(picture, (floor(uv / block) + .5) * block).rgb;
  float busy = clamp(length(c - held) * 2.2, 0.0, 1.0);
  c = mix(c, held, .06 + .24 * busy);
  c = floor(c * 56.0 + .5) / 56.0;
  float l = dot(c, vec3(.30, .59, .11));
  c = mix(vec3(l), c, .26);
  c = .075 + c * .80;                                   // lower contrast, and nothing quite black
  c *= vec3(.97, 1.0, 1.03);                            // the cold cast of a cheap sensor indoors
  float grain = dice(floor(gl_FragCoord.xy / 1.5) + floor(time * 24.0) * 131.0) - .5;
  c += grain * (.016 + .030 * (1.0 - l));                // noise lives in the dark
  c += (dice(vec2(floor(time * 24.0), floor(gl_FragCoord.y))) - .5) * .012;
  c *= 1.0 - .30 * smoothstep(.45, 1.15, length((uv - .5) * vec2(aspect, 1)));
  result = vec4(clamp(c, 0.0, 1.0), 1);
}
