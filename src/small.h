#pragma once
// Makes what the game keeps on your computer small. A bit takes as much room as it is a surprise, and what usually
// comes next is learned on the way, the same by whoever writes it and whoever reads it.
#include <cstdint>
#include <string>
#include <string_view>

struct Odds { uint16_t of_none = 1 << 15; };  // that the next one is a 0, out of 65536

class Packer {
  std::string out;
  uint64_t low = 0;
  uint32_t range = ~0u, held = 1;
  uint8_t last = 0;

  void push() {
    if (low < 0xff000000u || low >> 32) {
      for (uint8_t b = last; held; held--, b = 0xff) out += static_cast<char>(b + (low >> 32));
      last = static_cast<uint8_t>(low >> 24);
    }
    held++, low = (low & 0x00ffffffu) << 8;
  }

public:
  void bit(Odds &o, bool one) {
    const uint32_t cut = (range >> 16) * o.of_none;
    if (one) low += cut, range -= cut, o.of_none = static_cast<uint16_t>(o.of_none - (o.of_none >> 5));
    else range = cut, o.of_none = static_cast<uint16_t>(o.of_none + ((65535 - o.of_none) >> 5));
    while (range < 1u << 24) range <<= 8, push();
  }
  // A number of this many bits, the big ones first. It needs 1 << bits odds.
  void number(Odds *o, int bits, uint32_t v) {
    for (uint32_t at = 1; bits--; at = at * 2 + (v >> bits & 1)) bit(o[at], v >> bits & 1);
  }
  std::string done() {
    for (int i = 0; i < 5; i++) push();
    return std::move(out);
  }
};

class Unpacker {
  std::string_view in;
  size_t at = 1;
  uint32_t range = ~0u, code = 0;

  uint8_t next() { return at < in.size() ? static_cast<uint8_t>(in[at++]) : (at++, uint8_t{0}); }

public:
  explicit Unpacker(std::string_view what) : in(what) {
    for (int i = 0; i < 4; i++) code = code << 8 | next();
  }
  bool bit(Odds &o) {
    const uint32_t cut = (range >> 16) * o.of_none;
    const bool one = code >= cut;
    if (one) code -= cut, range -= cut, o.of_none = static_cast<uint16_t>(o.of_none - (o.of_none >> 5));
    else range = cut, o.of_none = static_cast<uint16_t>(o.of_none + ((65535 - o.of_none) >> 5));
    while (range < 1u << 24) range <<= 8, code = code << 8 | next();
    return one;
  }
  uint32_t number(Odds *o, int bits) {
    uint32_t v = 1;
    for (int i = 0; i < bits; i++) v = v * 2 + bit(o[v]);
    return v - (1u << bits);
  }
  bool whole() const { return at <= in.size(); }  // false once it has read past the end
};
