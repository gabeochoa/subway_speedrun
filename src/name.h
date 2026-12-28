#pragma once
// Who you are, in one place: your Steam name, and if there is no Steam, the name of the computer's
// user. Nobody is ever asked. The game is not on Steam yet, so the name is read from what Steam
// keeps on the computer; when it is, read_your_name is the one function that asks Steam itself.
#include "seed.h"
#include "tape.h"
#include <sstream>

// Letters as they really are, as far as the game's type can draw them. Emoji and the rest of what a
// name can carry go, spaces settle down to one, and very long ones end where a name over a head can.
inline std::vector<uint32_t> letters_of(std::string_view s) {
  std::vector<uint32_t> out;
  for (size_t i = 0; i < s.size();) {
    const auto c = static_cast<unsigned char>(s[i]);
    if (c < 0x80) { out.push_back(c), i++; continue; }
    const size_t n = c >= 0xf0 ? 4 : c >= 0xe0 ? 3 : c >= 0xc0 ? 2 : 1;
    if (n == 1 || i + n > s.size()) { i++; continue; }
    uint32_t at = c & (0x7f >> n);
    bool good = true;
    for (size_t k = 1; k < n; k++) {
      const auto more = static_cast<unsigned char>(s[i + k]);
      good &= (more & 0xc0) == 0x80;
      at = at << 6 | (more & 0x3f);
    }
    if (good) out.push_back(at);
    i += n;
  }
  return out;
}
inline void put_letter(std::string &out, uint32_t c) {
  if (c < 0x80) out += static_cast<char>(c);
  else if (c < 0x800) out += static_cast<char>(0xc0 | c >> 6), out += static_cast<char>(0x80 | (c & 0x3f));
  else out += static_cast<char>(0xe0 | c >> 12), out += static_cast<char>(0x80 | (c >> 6 & 0x3f)), out += static_cast<char>(0x80 | (c & 0x3f));
}
inline std::string shown_name(std::string_view s) {
  std::string out;
  size_t many = 0;
  for (uint32_t c : letters_of(s)) {
    if (c == 0xa0 || (c >= 0x2000 && c <= 0x200a)) c = ' ';
    const bool drawn = (c >= 0x20 && c <= 0x7e) || (c >= 0xa1 && c <= 0x24f) || (c >= 0x370 && c <= 0x4ff) || (c >= 0x1e00 && c <= 0x1eff) || (c >= 0x2010 && c <= 0x205f);
    if (!drawn || (c == ' ' && (out.empty() || out.back() == ' '))) continue;
    if (many++ >= 24) break;
    put_letter(out, c);
  }
  while (!out.empty() && out.back() == ' ') out.pop_back();
  return out;
}

// The same name where a file has to carry it: plain letters, no spaces.
inline std::string clean_name(std::string_view s) {
  std::string out;
  auto between = [](uint32_t c, uint32_t a, uint32_t b) { return c >= a && c <= b; };
  for (uint32_t c : letters_of(s)) {
    if (between(c, 0xc0, 0xc5) || between(c, 0xe0, 0xe5)) c = c < 0xe0 ? 'A' : 'a';
    else if (c == 0xc7 || c == 0xe7) c = c < 0xe0 ? 'C' : 'c';
    else if (between(c, 0xc8, 0xcb) || between(c, 0xe8, 0xeb)) c = c < 0xe0 ? 'E' : 'e';
    else if (between(c, 0xcc, 0xcf) || between(c, 0xec, 0xef)) c = c < 0xe0 ? 'I' : 'i';
    else if (c == 0xd1 || c == 0xf1) c = c < 0xe0 ? 'N' : 'n';
    else if (between(c, 0xd2, 0xd6) || c == 0xd8 || between(c, 0xf2, 0xf6) || c == 0xf8) c = c < 0xe0 ? 'O' : 'o';
    else if (between(c, 0xd9, 0xdc) || between(c, 0xf9, 0xfc)) c = c < 0xe0 ? 'U' : 'u';
    else if (c == 0xdd || c == 0xfd || c == 0xff) c = c < 0xe0 ? 'Y' : 'y';
    else if (c == 0xdf) { out += "ss"; continue; }
    if (c < 0x80 && (std::isalnum(static_cast<unsigned char>(c)) || c == '_' || c == '-' || c == '.')) out += static_cast<char>(c);
  }
  while (!out.empty() && (out.front() == '.' || out.front() == '-')) out.erase(out.begin());
  if (out.size() > 16) out.resize(16);
  return out;
}

// What Steam keeps on the computer, loginusers.vdf: one block for everybody who has signed in,
// and the one marked MostRecent is you.
inline std::string steam_persona(std::string_view vdf) {
  struct Token { std::string text; char brace = 0; };
  std::vector<Token> tokens;
  for (size_t i = 0; i < vdf.size(); i++) {
    if (vdf[i] == '{' || vdf[i] == '}') tokens.push_back({{}, vdf[i]});
    else if (vdf[i] == '"') {
      std::string text;
      for (i++; i < vdf.size() && vdf[i] != '"'; i++) {
        if (vdf[i] == '\\' && i + 1 < vdf.size()) i++, text += vdf[i] == 'n' ? '\n' : vdf[i] == 't' ? '\t' : vdf[i];
        else text += vdf[i];
      }
      tokens.push_back({text});
    }
  }
  std::string persona;
  bool recent = false;
  int deep = 0;
  for (size_t i = 0; i < tokens.size(); i++) {
    if (tokens[i].brace == '{') {
      if (++deep == 2) persona.clear(), recent = false;
    } else if (tokens[i].brace == '}') {
      if (deep-- == 2 && recent && !shown_name(persona).empty()) return shown_name(persona);
    } else if (deep == 2 && i + 1 < tokens.size() && !tokens[i + 1].brace) {
      if (tokens[i].text == "PersonaName") persona = tokens[i + 1].text;
      if (tokens[i].text == "MostRecent") recent = tokens[i + 1].text == "1";
      i++;
    }
  }
  return "";
}

inline std::vector<std::filesystem::path> steam_configs() {
  std::vector<std::filesystem::path> out;
  const char *home = std::getenv("HOME");
  const std::filesystem::path there = home ? home : ".";
#ifdef __APPLE__
  out.push_back(there / "Library/Application Support/Steam/config");
#elif defined(_WIN32)
  for (const char *what : {"ProgramFiles(x86)", "ProgramFiles"})
    if (const char *at = std::getenv(what)) out.push_back(std::filesystem::path(at) / "Steam/config");
#else
  out.push_back(there / ".steam/steam/config"), out.push_back(there / ".local/share/Steam/config");
#endif
  return out;
}
inline std::string steam_name(const std::filesystem::path &config) {
  std::ifstream f(config / "loginusers.vdf");
  std::stringstream all;
  all << f.rdbuf();
  return steam_persona(all.str());
}

inline std::string read_your_name() {
  for (const std::filesystem::path &config : steam_configs())
    if (const std::string name = steam_name(config); !name.empty()) return name;
  for (const char *what : {"USER", "LOGNAME", "USERNAME"})
    if (const char *who = std::getenv(what); who && !shown_name(who).empty()) return shown_name(who);
  return "You";
}
inline std::string &your_name() {
  static std::string name = read_your_name();
  return name;
}
// A run somebody shared with you. It carries its name, seed and mode inside it; the file is
// called for whoever ran it and the seed, Mara-seed-48.run, and that is the fallback for older ones.
inline std::string run_file_name(const std::string &name, const std::string &seed) { return std::format("{}-seed-{}.run", clean_name(name), seed); }
struct GivenRun { std::string name, seed; };
inline GivenRun given_run(const std::filesystem::path &file) {
  const std::string stem = file.stem().string();
  if (const size_t at = stem.rfind("-seed-"); at != std::string::npos) return {clean_name(stem.substr(0, at)), Seed::clean(stem.substr(at + 6))};
  return {clean_name(stem), ""};
}