in vec2 uv; uniform sampler2D picture; uniform float aspect, time; uniform vec2 size; out vec4 result;
// The power is out. Your phone lights the middle of the picture, emergency signs keep their
// color, and now and then the lamps try to come back.
void main() {
  vec3 c = texture(picture, uv).rgb;
  vec2 p = (uv - vec2(.5, .44)) * vec2(aspect, 1.0);
  float cone = smoothstep(.92, .12, length(p));
  float cycle = mod(time, 17.0);
  float trying = smoothstep(13.0, 13.4, cycle) * smoothstep(15.2, 14.6, cycle) * step(.35, fract(time * 7.0));
  float sat = max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b));
  float sign = smoothstep(.12, .34, sat) * smoothstep(.20, .5, max(c.r, max(c.g, c.b)));
  vec3 dark = c * (vec3(.055, .062, .085) + cone * vec3(.78, .74, .66));
  dark += cone * vec3(.030, .028, .022);
  result = vec4(mix(mix(dark, c * .82, sign * .75), c, trying * .82), 1);
}
