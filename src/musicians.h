#pragma once
// Who is playing today. A station with everybody in it at once is a concert hall, and a station
// with nobody in it is just a corridor, so the seed picks: usually one musician, sometimes two,
// now and then none, and never three. A group counts as one. Two who share a pitch never share a
// day either, because the gallery has room for a cello or a saw and not for both at once.
//
// This file is the whole rule, and it is meant to travel as it is. A musician of your own is one
// line in the roster below, a `musician NAME` line at the top of its things file so its blocks are
// only on the floor the days it is there (by_the_seed.h asks this file), and one question in its
// header, musicians::there("NAME", g.station->name, g.options.seed.number()), asked by the people,
// the things and the sound alike. The gear itself belongs in the header's things, not in the
// things file, so that turning the idea off takes the person and their kit away together. The
// blocks stay with the seed alone: a trip is the same floor however somebody's switches are set,
// or a best time would only mean a switch was off. For a picture, pick a seed the musician is
// there on. There is no switch that forces one in, on purpose, because a forced musician would
// be a floor nobody else had.
//
// Nothing here touches the crowd's dice. Every person in the station has dice of their own, and
// this is a hash of the seed and a name beside them, so the same seed is the same trip, the same
// trains and the same people coming in. What changes is only the floor a musician is standing on:
// nobody walks round an invisible cello any more, and nobody can walk through a real one.
#include <algorithm>
#include <cstdint>
#include <string_view>
#include <vector>

namespace musicians {
struct Act {
  std::string_view name, station, pitch;  // pitch: acts with the same one never play the same day
};

// Everybody who plays, by station. The preacher and the churro cart are not musicians, and they
// are there every day, the way they are in the real station.
inline constexpr Act ROSTER[] = {
    {"pan_flute_player", "union_sq", "hall_railing"},
    {"sax_player", "union_sq", "hall_wall"},
    {"cello_player", "union_sq", "gallery"},
    {"musical_saw", "union_sq", "gallery"},
    {"guitar_and_harmonica", "union_sq", "l_platform"},
    {"bucket_drummer", "union_sq", "corridor_east"},
    {"hare_krishna", "union_sq", "main_mezzanine"},
    {"steel_pan", "union_sq", "bway_platform"},
    {"harmony_singers", "times_sq", "main_hall_east"},
    {"lip_sync_singer", "times_sq", "mural"},
    {"fulton_sax", "fulton_st", "ac_mezzanine"},
    {"fulton_guitar", "fulton_st", "dey_passage"},
};

inline const Act *known(std::string_view name) {
  for (const Act &a : ROSTER)
    if (a.name == name) return &a;
  return nullptr;
}

// One number from the seed and some words, nothing to do with the simulation's own dice.
inline uint32_t dice(unsigned seed, std::string_view words, uint32_t salt = 0) {
  uint32_t h = 2166136261u ^ salt;
  for (char c : words) h = (h ^ static_cast<uint8_t>(c)) * 16777619u;
  h ^= seed + 0x9E3779B9u, h ^= h >> 16, h *= 2246822519u, h ^= h >> 13, h *= 3266489917u;
  return h ^ (h >> 16);
}
inline float share(unsigned seed, std::string_view words, uint32_t salt = 0) { return static_cast<float>(dice(seed, words, salt) >> 8) / 16777216.f; }

// The acts in one station on one seed, in the order the seed drew them. Eight trips in a hundred
// nobody has come, sixty seven one of them has, and the rest two. The draw is a shuffle of the
// station's roster by a number each act gets from the seed, taking acts off the top and passing
// over one whose pitch is taken, so nobody is the usual one and no act is a rarity.
inline std::vector<const Act *> today(std::string_view station, unsigned seed) {
  const float how_many = share(seed, station, 0x5a17u);
  const size_t want = how_many < .08f ? 0 : how_many < .75f ? 1 : 2;
  std::vector<const Act *> acts;
  for (const Act &a : ROSTER)
    if (a.station == station) acts.push_back(&a);
  std::ranges::sort(acts, [&](const Act *a, const Act *b) { return dice(seed, a->name, 0x7e57u) < dice(seed, b->name, 0x7e57u); });
  std::vector<const Act *> out;
  for (const Act *a : acts) {
    if (out.size() >= want) break;
    if (std::ranges::none_of(out, [&](const Act *b) { return b->pitch == a->pitch; })) out.push_back(a);
  }
  return out;
}

inline bool picked(std::string_view name, unsigned seed) {
  const Act *a = known(name);
  return a && std::ranges::any_of(today(a->station, seed), [&](const Act *b) { return b->name == name; });
}
// What a musician's header asks: is this act here, in this station, on this seed.
inline bool there(std::string_view name, std::string_view station, unsigned seed) {
  const Act *a = known(name);
  return a && a->station == station && picked(name, seed);
}
}  // namespace musicians
