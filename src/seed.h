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
  // Which station it is in. Only a name that starts with FULT is at Fulton St, and the game
  // only makes one of those when Fulton St or Any was chosen (or for a daily day from its
  // coming date on; see daily.h). Everything else still hashes between the first two, never
  // three, so every number and every old typed name is the same station and the same trip it
  // always was, and its saved bests still belong to that trip. With 115277, 48 and 8 and 1
  // are still at Union Sq, and TIMESSQ is at Times Sq.
  static constexpr std::array<const char *, 3> STATIONS{"union_sq", "times_sq", "fulton_st"};
  bool hard() const { return name.starts_with("FULT"); }
  std::string station() const { return STATIONS[hard() ? 2 : Crowd::scramble(number() * 2246822519u + 115277) % 2]; }

  // For a new trip. Without the ones that look alike, and without vowels so that it never spells anything.
  // Any means all three stations, a third each: the station is drawn first and the name is made
  // for it, so a Fulton St trip carries FULT in its name and can be typed back in anywhere. The
  // plain names have no U in them, so one of those can never wander into Fulton St by accident.
  static Seed any() {
    std::random_device dice;
    return any_for(STATIONS[dice() % STATIONS.size()]);
  }
  static Seed any_hard() { return Seed("FULT" + letters(4)); }
  static Seed any_for(std::string_view station) {
    if (station == STATIONS[2]) return any_hard();
    Seed s(letters(6));
    while ((station == STATIONS[0] || station == STATIONS[1]) && s.station() != station) s = Seed(letters(6));
    return s;
  }
  // The hard seeds in order, for looking through them, and where one of them comes in that order.
  static Seed hard_seed(unsigned n) {
    std::string s = "FULT";
    for (int i = 0; i < 4; i++) s += FROM[n % FROM.size()], n /= static_cast<unsigned>(FROM.size());
    return Seed(s);
  }
  unsigned hard_count() const {
    unsigned n = 0, place = 1;
    if (!hard() || name.size() != 8) return 0;
    for (char c : name.substr(4)) {
      if (FROM.find(c) == std::string_view::npos) return 0;
      n += static_cast<unsigned>(FROM.find(c)) * place, place *= static_cast<unsigned>(FROM.size());
    }
    return n;
  }

private:
  static constexpr std::string_view FROM = "BCDFGHJKLMNPQRSTVWXZ23456789";
  static std::string letters(size_t n) {
    std::random_device dice;
    std::string s;
    while (s.size() < n) s += FROM[dice() % FROM.size()];
    return s;
  }
  bool plain() const { return !name.empty() && name.find_first_not_of("0123456789") == std::string::npos; }
};
