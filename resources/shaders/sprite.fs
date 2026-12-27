in vec2 uv; in vec4 c; flat in int kind; out vec4 result;
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float cloud(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3.0 - 2.0 * f); return mix(mix(dice(i), dice(i + vec2(1, 0)), f.x), mix(dice(i + vec2(0, 1)), dice(i + vec2(1, 1)), f.x), f.y); }
void main() {
  float r = length(uv), k = 1.0; if (kind == 0) k = exp(-r * r * 4.5) * smoothstep(1.0, .7, r); else if (kind == 1) k = smoothstep(1.0, .86, r);
  else if (kind == 2) k = smoothstep(1.0, .15, r + .45 * (cloud(uv * 2.2 + c.rg * 40.0) - .5)) * (.55 + .45 * cloud(uv * 5.0)); else if (kind == 3) k = smoothstep(1.0, .3, r) * (.6 + .4 * abs(cos(atan(uv.y, uv.x) * 3.0)));
  result = c * k; if (k < .004) discard;
}
