#pragma once
// Who is down here. One row says everything about a kind of person: change a number and the crowd changes with it.
#include <array>
#include <cstdint>

enum Who : uint8_t { LOCAL, HURRIED, PHONE, VISITOR, TOURIST };
enum Clothes : uint8_t { EVERYDAY = 1, WORK = 2, DAY_OUT = 4, HAS_PHONE = 8 };  // the last one is for bodies that know how to hold one

struct Persona {
  const char *name;
  float alone, together;  // how many of the people on their own are this, and how many of the pairs and threes
  float slow, fast;       // metres a second
  float forgets;          // the chance of getting it wrong, every time the way splits
  float stops, standing;  // how many times a minute they stop dead, and for about how many seconds
  float wrong_side;       // how many of them keep left
  float drifts;           // how much they weave about
  float makes_room;       // how much they step aside for other people
  uint8_t wears;          // any of these
};

inline constexpr std::array<Persona, 5> PERSONAS{{
    //                alone  pairs   slow   fast  forgets  stops  for  wrong side  drifts  room  wears
    {"local",          .50f,  .35f, 1.35f, 1.75f,    .02f,  .3f,  1.f,       .01f,     0,    1, EVERYDAY | WORK},
    {"in a hurry",     .13f,     0, 1.80f, 2.10f,       0,    0,    0,          0,     0,    1, EVERYDAY | WORK},
    {"on their phone", .14f,     0,  .85f, 1.15f,    .06f,  1.5f, 2.f,       .10f,     1, .35f, HAS_PHONE},
    {"visitor",        .12f,  .25f, 1.10f, 1.40f,    .15f,  1.5f, 2.f,       .10f,     0,    1, EVERYDAY},
    {"tourist",        .11f,  .40f,  .85f, 1.15f,    .40f,   5.f, 3.5f,      .45f,  .25f,  .6f, DAY_OUT},
}};
