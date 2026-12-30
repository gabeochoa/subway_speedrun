#pragma once
// Things that are only there some days. In a station's things file,
//   some .3 work
// puts every thing, block and sound after it, until the next some line, in one group that is there on that
// share of the seeds. The seed alone chooses, so the same seed is always the same day, and one group name
// means the same day wherever it is written. The seeds people already have times on never change.
//   musician NAME
// is the same for one of the acts in musicians.h, which is where the rule for who is playing lives:
// a musician's floor is there the days they are, kept seeds included, because a station where the
// usual seed had everybody in it at once would not be the thing the rule is for.
#include "musicians.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <sstream>
#include <string>
#include <string_view>

struct Some {
  float share = 1;
  std::string group;  // empty is every day
};

// Reads a some line, and says whether the line was one.
inline bool some_days(const std::string &line, Some &now) {
  std::istringstream in(line);
  std::string word;
  if (!(in >> word) || (word != "some" && word != "musician")) return false;
  Some got;
  std::string extra;
  const bool ok = word == "musician" ? bool(in >> got.group) && musicians::known(got.group) : bool(in >> got.share >> got.group) && std::isfinite(got.share);
  if (!ok || in >> extra) {
    // Keeping the previous group would quietly put every prop after a typo in that group.
    std::fprintf(stderr, "ignoring a malformed seeded line, and the things after it are there every day: %s\n", line.c_str());
    now = {};
    return true;
  }
  now = word == "musician" ? got : Some{std::clamp(got.share, 0.f, 1.f), got.group};
  return true;
}

inline bool there_today(const Some &some, std::string_view seed, unsigned number) {
  if (some.group.empty()) return true;
  if (musicians::known(some.group)) return musicians::picked(some.group, number);
  for (std::string_view kept : {"48", "8", "5", "11", "1", "4", "14", "51", "UNIONSQ", "K7MPXR", "ABCDEF"})
    if (seed == kept) return false;  // these trips stay the trips they were, to the step
  uint32_t h = 2166136261u;
  for (char c : some.group) h = (h ^ static_cast<uint8_t>(c)) * 16777619u;
  h ^= number + 0x9E3779B9u, h ^= h >> 16, h *= 2246822519u, h ^= h >> 13, h *= 3266489917u, h ^= h >> 16;
  return static_cast<float>(h >> 8) / 16777216.f < some.share;
}
