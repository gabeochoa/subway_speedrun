#pragma once
// The loop one escalator step follows. The step stays level the whole way, as real ones do,
// so a distance along the loop is all the game needs to place it.
#include <cmath>

struct EscalatorPoint { float d, h; };

struct Escalator {
  static constexpr float RISE = 8.03f;                 // floor to floor
  static constexpr float RUN = 13.908368f;             // RISE / tan(30 degrees), so the climb starts at d 0
  static constexpr float LANDING = .90f;               // flat landing past each end of the climb
  static constexpr float PITCH = .40f;                 // one step every 40 cm of chain
  static constexpr int STEPS = 90;
  static constexpr float LOOP = PITCH * STEPS;         // the flats below are solved to make this exact
  static constexpr float SPEED = .50f;                 // metres a second along the chain
  static constexpr float BEND = 1.20f;                 // radius where the steps flatten out
  static constexpr float TURN = .27f;                  // radius round each end, under the comb plate

private:
  static constexpr float ANGLE = .52359878f;                       // 30 degrees
  static constexpr float TANGENT = .32153903f;                     // BEND * tan(15 degrees)
  static constexpr float ARC = BEND * ANGLE;
  static constexpr float STRAIGHT = 2 * RISE - 2 * TANGENT;        // the 30 degree part between the bends
  static constexpr float UPPER = (LOOP - 2 * 3.14159265f * TURN) / 2;
  static constexpr float FLAT = (UPPER - 2 * ARC - STRAIGHT) / 2;  // about .239, the level run at each end
  static constexpr float FIRST = -TANGENT - FLAT;                  // centre of a step as it leaves the bottom comb

  // The run people stand on: level, a round bend onto the slope, the slope, a bend back to level, level.
  // The bends are tangent to both the landing and the slope, so there is no kink for a step to jump over.
  static EscalatorPoint upper(float s) {
    if (s < FLAT) return {FIRST + s, 0};
    s -= FLAT;
    if (s < ARC) {
      float a = s / BEND;
      return {-TANGENT + BEND * std::sin(a), BEND * (1 - std::cos(a))};
    }
    s -= ARC;
    if (s < STRAIGHT) {
      float d = -TANGENT + BEND * .5f + s * .8660254f;
      return {d, d * .57735027f};
    }
    s -= STRAIGHT;
    if (s < ARC) {
      float a = ANGLE - s / BEND;
      return {RUN + TANGENT - BEND * std::sin(a), RISE - BEND * (1 - std::cos(a))};
    }
    return {RUN + TANGENT + (s - ARC), RISE};
  }

public:
  // Where a step is after travelling `distance` metres from the bottom comb, going up.
  // d is the middle of the tread and h is the top of the tread, which is also the origin of
  // escalator_step.room, so the game places the piece at (x, h, -d) with no turn of its own.
  // Past the top comb the step runs round a half circle and back down 54 cm under the run it
  // came up, hidden in the truss, then round the bottom and up again. Any distance works.
  static EscalatorPoint step_at(float distance) {
    float s = std::fmod(distance, LOOP);
    if (s < 0) s += LOOP;
    constexpr float half = 3.14159265f * TURN;
    if (s < UPPER) return upper(s);
    s -= UPPER;
    if (s < half) {
      float a = s / TURN;
      return {RUN - FIRST + TURN * std::sin(a), RISE - TURN + TURN * std::cos(a)};
    }
    s -= half;
    if (s < UPPER) {
      EscalatorPoint p = upper(UPPER - s);
      return {p.d, p.h - 2 * TURN};
    }
    float a = (s - UPPER) / TURN;
    return {FIRST - TURN * std::sin(a), -TURN - TURN * std::cos(a)};
  }
};
