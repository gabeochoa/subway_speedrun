in vec2 uv; in vec4 c; flat in int kind; out vec4 result;
float dice(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float cloud(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3.0 - 2.0 * f); return mix(mix(dice(i), dice(i + vec2(1, 0)), f.x), mix(dice(i + vec2(0, 1)), dice(i + vec2(1, 1)), f.x), f.y); }
void main() {
  float r = length(uv), k = 1.0; if (kind == 0) k = exp(-r * r * 4.5) * (1.0 - smoothstep(.7, 1.0, r)); else if (kind == 1) k = (1.0 - smoothstep(.86, 1.0, r));
  else if (kind == 2) k = (1.0 - smoothstep(.15, 1.0, r + .45 * (cloud(uv * 2.2 + c.rg * 40.0) - .5))) * (.55 + .45 * cloud(uv * 5.0)); else if (kind == 3) k = (1.0 - smoothstep(.3, 1.0, r)) * (.6 + .4 * abs(cos(atan(uv.y, uv.x) * 3.0)));
  if (kind == 5) {  // a drop of water: mostly what is behind it, a dark rim where it bends the light away, one hard glint
    vec2 q = vec2(uv.x / (1.0 - .52 * smoothstep(-.1, 1.0, uv.y)), uv.y);
    float d = length(q), inside = (1.0 - smoothstep(.88, 1.0, d));
    if (inside < .004) discard;
    float rim = smoothstep(.58, .96, d), glint = exp(-dot(uv - vec2(-.34, .28), uv - vec2(-.34, .28)) * 22.0);
    float low = exp(-dot(uv - vec2(.18, -.62), uv - vec2(.18, -.62)) * 7.0);
    result = vec4(c.rgb * (mix(.55, .05, rim) + 3.2 * glint + .8 * low) * inside, c.a * mix(.22, .95, max(rim, glint)) * inside);
    return;
  }
  if (kind == 6) k = exp(-((r - .84) / .09) * ((r - .84) / .09)) + .35 * exp(-((r - .62) / .07) * ((r - .62) / .07));  // a ring on water, and the one behind it
  result = c * k; if (k < .004) discard;
}
