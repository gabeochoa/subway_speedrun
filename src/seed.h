#pragma once
// A seed is up to eight letters and numbers. The same one is the same trip with the same people, whoever plays it.
#include "crowd.h"
#include <array>
#include <random>
#include <string>
#include <string_view>

struct Seed {
  static constexpr size_t LONGEST = 8;
  std::string name = "1";

  Seed() = default;
  explicit Seed(std::string_view typed) : name(clean(typed)) {
    if (plain()) name.erase(0, std::min(name.find_first_not_of('0'), name.size() - 1));
    if (name.empty()) name = "1";
  }
  bool operator==(const Seed &) const = default;

  // Small letters count as capitals, and anything that is not a letter or a number is left out.
  static std::string clean(std::string_view typed) {
    std::string out;
    for (char c : typed) {
      if (c >= 'a' && c <= 'z') c = static_cast<char>(c - 'a' + 'A');
      if (((c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9')) && out.size() < LONGEST) out += c;
    }
    return out;
  }
  // A number stands for itself, so 48 is still 48. Letters make a number bigger than any you could type.
  unsigned number() const {
    if (plain()) return static_cast<unsigned>(std::stoul(name));
    uint32_t h = 2166136261u;
    for (char c : name) h = (h ^ static_cast<uint8_t>(c)) * 16777619u;
    return Crowd::scramble(h) | 1u << 31;
  }
  // Which station it is in. With 115277 the seeds that were always there, 48 and 8 and 1, are still at Union Sq, and TIMESSQ is at Times Sq.
  static constexpr std::array<const char *, 2> STATIONS{"union_sq", "times_sq"};
  std::string station() const { return STATIONS[Crowd::scramble(number() * 2246822519u + 115277) % STATIONS.size()]; }

  // For a new trip. Without the ones that look alike, and without vowels so that it never spells anything.
  static Seed any() {
    static constexpr std::string_view FROM = "BCDFGHJKLMNPQRSTVWXZ23456789";
    std::random_device dice;
    std::string s;
    while (s.size() < 6) s += FROM[dice() % FROM.size()];
    return Seed(s);
  }

private:
  bool plain() const { return !name.empty() && name.find_first_not_of("0123456789") == std::string::npos; }
};
