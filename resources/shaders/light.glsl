// Light for anything that moves: three small volumes, one per axis, with the two directions stacked in height.
uniform sampler3D light_x, light_y, light_z;
uniform vec3 grid_x, grid_y, grid_z;  // start, step, count
vec3 grid_light(vec3 p, vec3 n) {
  vec3 u = vec3(((p.x - grid_x.x) / grid_x.y + .5) / grid_x.z, (clamp((p.y - grid_y.x) / grid_y.y, 0.0, grid_y.z - 1.0) + .5) / (2.0 * grid_y.z), ((-p.z - grid_z.x) / grid_z.y + .5) / grid_z.z);
  vec3 w = n * n, down = vec3(lessThan(n, vec3(0.0))) * .5;
  return w.x * textureLod(light_x, u + vec3(0, down.x, 0), 0.0).rgb + w.y * textureLod(light_y, u + vec3(0, down.y, 0), 0.0).rgb + w.z * textureLod(light_z, u + vec3(0, down.z, 0), 0.0).rgb;
}
// Chance, from 0 to 1, in whole numbers. Every graphics card has a sine of its own, and with that one the same seed dressed people
// differently on another computer.
float roll(uvec2 k) {
  uint h = k.x * 0x9E3779B9u ^ k.y * 0x85EBCA6Bu;
  h ^= h >> 15, h *= 0x2C1B3C6Du, h ^= h >> 12, h *= 0x297A2D39u, h ^= h >> 15;
  return float(h >> 8) / 16777216.0;
}
