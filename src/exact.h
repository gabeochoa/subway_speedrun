#pragma once
// Math that comes out the same on every computer, because a seed has to. The system's own sine can differ in its last digit
// from one macOS to the next, and in a crowd a last digit is enough to send somebody another way a minute later.
// It takes the build as well: -ffast-math lets every compiler round in its own way, so build.zig leaves it off.
#include <algorithm>
#include <cmath>

namespace exact {
inline float sin(double a) {
  static constexpr double HALF = 3.141592653589793;
  double x = a - 2 * HALF * std::floor(a / (2 * HALF) + .5);
  if (x > HALF / 2) x = HALF - x;
  else if (x < -HALF / 2) x = -HALF - x;
  const double q = x * x;
  return static_cast<float>(x * (1 + q * (-1. / 6 + q * (1. / 120 + q * (-1. / 5040 + q * (1. / 362880 + q * (-1. / 39916800 + q / 6227020800.)))))));
}
inline float cos(double a) { return sin(a + 1.5707963267948966); }
inline float atan2(double y, double x) {
  const double u = std::fabs(x), v = std::fabs(y), most = std::max(u, v);
  if (most == 0) return 0;
  double t = std::min(u, v) / most, turn = 0;
  if (t > .41421356237) t = (t - 1) / (t + 1), turn = .7853981633974483;
  const double q = t * t;
  double a = turn + t * (1 - q * (1. / 3 - q * (1. / 5 - q * (1. / 7 - q * (1. / 9 - q * (1. / 11 - q * (1. / 13 - q * (1. / 15 - q / 17))))))));
  if (v > u) a = 1.5707963267948966 - a;
  if (x < 0) a = 3.141592653589793 - a;
  return static_cast<float>(y < 0 ? -a : a);
}
// Four at once, the same to the last digit.
using Four = double __attribute__((ext_vector_type(4)));
inline Four atan2(Four y, Four x) {
  const Four u = __builtin_elementwise_abs(x), v = __builtin_elementwise_abs(y), most = u > v ? u : v, least = u > v ? v : u;
  Four t = least / (most == 0 ? Four(1) : most);
  const auto over = t > .41421356237;
  t = over ? (t - 1) / (t + 1) : t;
  const Four turn = over ? Four(.7853981633974483) : Four(0), q = t * t;
  Four a = turn + t * (1 - q * (1. / 3 - q * (1. / 5 - q * (1. / 7 - q * (1. / 9 - q * (1. / 11 - q * (1. / 13 - q * (1. / 15 - q / 17))))))));
  a = v > u ? 1.5707963267948966 - a : a;
  a = x < 0 ? 3.141592653589793 - a : a;
  a = y < 0 ? -a : a;
  return most == 0 ? Four(0) : a;
}
inline float exp(double a) {
  const double n = std::floor(a * 1.4426950408889634 + .5), r = a - n * .6931471805599453;
  return static_cast<float>(std::ldexp(1 + r * (1 + r * (1. / 2 + r * (1. / 6 + r * (1. / 24 + r * (1. / 120 + r * (1. / 720 + r / 5040)))))), static_cast<int>(n)));
}
inline float hypot(double a, double b) { return static_cast<float>(std::sqrt(a * a + b * b)); }
}  // namespace exact
