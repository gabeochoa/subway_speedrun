#pragma once
// The loop one escalator step follows. The step stays level the whole way, as real ones do,
// so a distance along the loop is all the game needs to place it.
#include <cmath>

struct EscalatorPoint { float d, h; };

struct Escalator {
  float rise = 8.03f, run = 13.908368f;                // floor to floor, and how far it gets on the way. The climb starts at d 0
  static constexpr float PITCH = .40f;                 // one step every 40 cm of chain
  static constexpr float SPEED = .50f;                 // metres a second along the chain
  static constexpr float BEND = 1.20f;                 // radius where the steps flatten out
  static constexpr float TURN = .27f;                  // radius round each end, under the comb plate

private:
  static constexpr float HALF = 3.14159265f * TURN;    // half way round, at either end
  float angle() const { return std::atan2(rise, run); }
  float tangent() const { return BEND * std::tan(angle() / 2); }
  float arc() const { return BEND * angle(); }
  float straight() const { return std::hypot(rise, run) - 2 * tangent(); }    // the steep part between the bends
  float above() const { return loop() / 2 - HALF; }
  float flat() const { return (above() - 2 * arc() - straight()) / 2; }      // about 24 cm level at each end: whatever makes the loop come out in whole steps
  float first() const { return -tangent() - flat(); }                        // centre of a step as it leaves the bottom comb

  // The run people stand on: level, a round bend onto the slope, the slope, a bend back to level, level.
  // The bends are tangent to both the landing and the slope, so there is no kink for a step to jump over.
  EscalatorPoint upper(float s) const {
    if (s < flat()) return {first() + s, 0};
    s -= flat();
    if (s < arc()) return {-tangent() + BEND * std::sin(s / BEND), BEND * (1 - std::cos(s / BEND))};
    s -= arc();
    if (s < straight()) return {(tangent() + s) * std::cos(angle()), (tangent() + s) * std::sin(angle())};
    s -= straight();
    if (const float a = angle() - s / BEND; s < arc()) return {run + tangent() - BEND * std::sin(a), rise - BEND * (1 - std::cos(a))};
    return {run + tangent() + (s - arc()), rise};
  }

public:
  int steps() const { return static_cast<int>(std::lround(2 * (.48f + 2 * arc() + straight() + HALF) / PITCH)); }
  float loop() const { return PITCH * static_cast<float>(steps()); }

  // Where a step is after travelling `distance` metres from the bottom comb, going up.
  // d is the middle of the tread and h is the top of the tread, which is also the origin of
  // escalator_step.room, so the game places the piece at (x, h, -d) with no turn of its own.
  // Past the top comb the step runs round a half circle and back down 54 cm under the run it
  // came up, hidden in the truss, then round the bottom and up again. Any distance works.
  EscalatorPoint step_at(float distance) const {
    float s = std::fmod(distance, loop());
    if (s < 0) s += loop();
    if (s < above()) return upper(s);
    s -= above();
    if (s < HALF) return {run - first() + TURN * std::sin(s / TURN), rise - TURN + TURN * std::cos(s / TURN)};
    s -= HALF;
    if (s < above()) {
      const EscalatorPoint p = upper(above() - s);
      return {p.d, p.h - 2 * TURN};
    }
    const float a = (s - above()) / TURN;
    return {first() - TURN * std::sin(a), -TURN - TURN * std::cos(a)};
  }
};
