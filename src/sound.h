#pragma once
// What a phone hears in the station. The crowd, the vents, the car and the train run all the
// time and only their levels move, because a loop you start and stop is a loop you can hear
// being started and stopped. Steps and the rest fire the frame they happen.
// The afterhours sound plugin is built around entities and buses, which is more than this
// needs, so this uses its raylib audio helpers directly. tools/sounds.py makes the files.
// For a film nothing is played. The same sounds are mixed sample by sample, the way raylib does it.
#include "ah.h"
#include "src/plugins/audio_helpers.h"

#include <cmath>
#include <filesystem>
#include <format>
#include <map>
#include <random>
#include <string>
#include <atomic>
#include <thread>
#include <vector>

class Sounds {
public:
  static constexpr int RATE = 48000;
  struct Moment {
    float dt = 0;
    float steps = 0;        // counts up by 1 for each footfall; play a step when it passes a whole number
    float speed = 0;        // metres a second, changes how hard the step is
    float crowd = 0;        // 0 to 1, how many people are close by
    float inside_train = 0; // 0 on the platform, 1 inside a car: muffle the station, bring up the car's hum
    float train = 0;        // 0 to 1, how close and fast the nearest moving train is
    bool braking = false, chime = false, doors_open = false, doors_shut = false;  // true for the one frame it starts
    bool hit = false, beep = false, refused = false, clunk = false, made_it = false, count = false, go = false;
    float crowds = 1, trains = 1, mine = 1;  // how loud other people are, the trains, and you
    float shaken = 0;       // 1 just after being hit, fading to 0: duck everything a little and add a dull ring at first
    float outside = 0;      // 1 on the street, where there are no station vents
    float braking_how = 1, chime_how = 1, doors_how = 1;  // how much of that train reaches you
  };

  // Silent and harmless when there is no audio device or a file is missing. Every later call
  // checks what actually loaded, so the game never has to care.
  explicit Sounds(bool on_film = false) : film(on_film) {
    if (!film && !afterhours::IsAudioDeviceReady()) afterhours::InitAudioDevice();
    ready = film || afterhours::IsAudioDeviceReady();
    if (!ready) return;
    if (!film) afterhours::AttachAudioMixedProcessor(squash);
    const char *names[] = {"crowd", "crowd_inside", "air", "car", "train"};
    for (int i = 0; i < 5; i++) {
      std::string path = std::format("resources/sounds/{}.ogg", names[i]);
      if (!std::filesystem::exists(path)) continue;
      if (film) {
        loops[i].wave = samples(path), loops[i].ok = !loops[i].wave.empty();
        continue;
      }
      loops[i].music = afterhours::LoadMusicStream(path.c_str());
      loops[i].ok = raylib::IsMusicValid(loops[i].music);
      if (!loops[i].ok) continue;
      loops[i].music.looping = true;
      afterhours::SetMusicVolume(loops[i].music, 0);
      afterhours::PlayMusicStream(loops[i].music);  // together, so the muffled crowd stays in step
    }
    for (int i = 0; i < 12; i++) steps[i] = one(std::format("step{}", i));
    for (int i = 0; i < 3; i++) bumps[i] = one(std::format("bump{}", i));
    brake = one("brake"), chime = one("chime"), open_doors = one("doors_open"), shut_doors = one("doors_shut");
    breath = one("breath"), ring = one("ring"), beep = one("beep"), refused = one("refused");
    clunk = one("clunk"), made_it = one("made_it");
    // Everything else in the folder too, before the first picture. A busker or a breath used to be decoded on the
    // frame somebody first heard it, which cost ten to a hundred milliseconds in the middle of a trip.
    std::vector<std::filesystem::path> files;
    for (const auto &f : std::filesystem::directory_iterator("resources/sounds")) files.push_back(f.path());
    std::ranges::sort(files);
    std::vector<std::pair<std::string, std::vector<float>>> waves(files.size());
    if (film) {  // decoding is the slow part, and it does not depend on order
      std::atomic<size_t> next{0};
      std::vector<std::jthread> helpers;
      for (unsigned i = 0; i < std::max(1u, std::thread::hardware_concurrency() / 2); i++)
        helpers.emplace_back([&] { for (size_t k = next++; k < files.size(); k = next++) waves[k] = {files[k].stem().string(), samples(files[k].string())}; });
      helpers.clear();
    }
    for (size_t k = 0; k < files.size(); k++) {
      const std::string name = files[k].stem().string();
      if (std::ranges::contains(names, name)) continue;
      if (files[k].extension() == ".wav") clips[name] = film ? Clip{{}, std::move(waves[k].second)} : one(name);
      else if (files[k].extension() == ".ogg") {
        Other &e = others[name];
        if (film) e.wave = std::move(waves[k].second), e.ok = !e.wave.empty();
        else if (e.music = afterhours::LoadMusicStream(files[k].c_str()), e.ok = raylib::IsMusicValid(e.music); e.ok) e.music.looping = true, afterhours::SetMusicVolume(e.music, 0);
      }
    }
  }

  ~Sounds() {
    if (!ready || film || !afterhours::IsAudioDeviceReady()) return;
    afterhours::DetachAudioMixedProcessor(squash);
    for (auto &l : loops) if (l.ok) afterhours::UnloadMusicStream(l.music);
    for (auto &[name, e] : others) if (e.ok) afterhours::UnloadMusicStream(e.music);
    for (const raylib::Sound &s : made) afterhours::UnloadSound(s);
  }
  Sounds(const Sounds &) = delete;
  Sounds &operator=(const Sounds &) = delete;

  float all = 1;  // how loud everything is together

  void play(const Moment &m) {
    if (!ready) return;
    if (!film) raylib::SetMasterVolume(all);
    float dt = std::clamp(m.dt, 0.f, .1f), crowd = std::clamp(m.crowd, 0.f, 1.f), in = std::clamp(m.inside_train, 0.f, 1.f);
    float train = std::clamp(m.train, 0.f, 1.f), shaken = std::clamp(m.shaken, 0.f, 1.f);
    // A phone rides its own level, and so do your ears after a hit. Both pull the room down.
    float duck = 1 - .35f * shaken * shaken, under_train = 1 - .28f * train * (1 - in);
    float want[5] = {
        (.07f + .38f * std::pow(crowd, 1.3f)) * (1 - in) * under_train * duck * m.crowds,
        (.05f + .26f * crowd) * in * duck * m.crowds,
        .26f * (1 - .88f * in) * (1 - .85f * std::clamp(m.outside, 0.f, 1.f)) * under_train * duck,
        .52f * in * duck * m.trains,
        .88f * std::pow(train, 1.5f) * (1 - .25f * in) * duck * m.trains,
    };
    const float pace[5] = {.40f, .40f, .60f, .45f, .55f};  // seconds to get most of the way there
    for (int i = 0; i < 5; i++) {
      if (!loops[i].ok) continue;
      loops[i].volume += (want[i] - loops[i].volume) * (1 - std::exp(-dt / pace[i]));
      if (film) continue;
      afterhours::SetMusicVolume(loops[i].music, loops[i].volume);
      afterhours::UpdateMusicStream(loops[i].music);
    }
    // A train that's closer is usually going faster, so the rolling rises with it.
    if (loops[4].ok) {
      pitch += ((.84f + .26f * train) - pitch) * (1 - std::exp(-dt / .7f));
      if (film) loops[4].pitch = pitch;
      else afterhours::SetMusicPitch(loops[4].music, pitch);
    }

    if (steps_seen < 0) steps_seen = m.steps;
    if (std::floor(m.steps) > std::floor(steps_seen)) {
      int pick;
      do pick = int(rng() % 12); while (pick == last_step);
      last_step = pick;
      float hard = std::clamp(.13f + .15f * std::max(0.f, m.speed), 0.f, .52f);
      fire(steps[pick], hard * duck * m.mine * rnd(.92f, 1.08f), rnd(.96f, 1.05f), int(std::floor(m.steps)) % 2 ? .56f : .44f);
    }
    steps_seen = m.steps;

    if (m.hit) {
      int pick;
      do pick = int(rng() % 3); while (pick == last_bump);
      last_bump = pick;
      fire(bumps[pick], .75f * m.mine * rnd(.9f, 1.05f), rnd(.94f, 1.06f));
      fire(ring, .04f + .07f * shaken);
      breath_in = .14f;  // the breath comes after the thud, not with it
    }
    if (breath_in > 0 && (breath_in -= dt) <= 0) fire(breath, .6f * m.mine * rnd(.9f, 1.1f), rnd(.95f, 1.05f));
    if (m.braking) fire(brake, .32f * m.braking_how * (1 - .45f * in) * duck * m.trains);
    if (m.chime) fire(chime, .72f * m.chime_how * duck * m.trains);
    if (m.doors_open) fire(open_doors, .70f * m.doors_how * duck * m.trains);
    if (m.doors_shut) fire(shut_doors, .70f * m.doors_how * duck * m.trains);
    if (m.beep) fire(beep, .62f * duck);
    if (m.count) fire(beep, .5f, .67f);
    if (m.go) fire(beep, .62f, 1.34f);
    if (m.refused) fire(refused, .40f * duck);
    if (m.clunk) fire(clunk, .82f * duck, rnd(.97f, 1.03f));
    if (m.made_it) fire(made_it, .72f);
    for (auto &[name, e] : others) {
      e.volume += (e.want - e.volume) * (1 - std::exp(-dt / .25f)), e.want = 0;
      if (film || !e.ok || !e.started) continue;
      afterhours::SetMusicVolume(e.music, e.volume), raylib::SetMusicPan(e.music, e.pan), afterhours::SetMusicPitch(e.music, e.pitch);
      afterhours::UpdateMusicStream(e.music);
    }
  }

  // Any other sound in resources/sounds. A loop goes on for as long as you keep asking for it. pan: 1 is left and 0 is right.
  void loop(const std::string &name, float volume, float pan = .5f, float at_pitch = 1) {
    if (!ready) return;
    auto [it, fresh] = others.try_emplace(name);
    Other &e = it->second;
    if (fresh) {
      const std::string path = std::format("resources/sounds/{}.ogg", name);
      if (!std::filesystem::exists(path)) return log_warn("no sound called {}", path);
      if (film) e.wave = samples(path), e.ok = !e.wave.empty();
      else if (e.music = afterhours::LoadMusicStream(path.c_str()), e.ok = raylib::IsMusicValid(e.music); e.ok) e.music.looping = true, afterhours::SetMusicVolume(e.music, 0);
    }
    if (!e.started && e.ok) { e.started = true; if (!film) afterhours::PlayMusicStream(e.music); }
    if (volume > e.want) e.want = volume, e.pan = pan, e.pitch = at_pitch;
  }
  void once(const std::string &name, float volume, float at_pitch = 1, float pan = .5f) {
    if (!ready) return;
    auto [it, fresh] = clips.try_emplace(name);
    if (fresh) it->second = one(name);
    fire(it->second, volume, at_pitch, pan);
  }

  // Nobody heard whatever was still sounding.
  void hush() { voices.clear(); }

  // What there was to hear in the last dt seconds, left and right in turns.
  std::vector<float> mixed(float dt) {
    owed += dt * RATE;
    const size_t n = static_cast<size_t>(owed);
    owed -= static_cast<float>(n);
    std::vector<float> out(n * 2);
    auto add = [&](const std::vector<float> &wave, double &at, float from, float to, float speed, float pan, bool again) {
      const size_t frames = wave.size() / 2;
      const float left = pan, right = 1 - pan, gain[2] = {.5f * left * (3 - left * left), .5f * right * (3 - right * right)};  // how raylib pans
      for (size_t i = 0; i < n; i++, at += speed) {
        if (at >= static_cast<double>(frames - 1)) {
          if (!again) return;
          at = std::fmod(at, static_cast<double>(frames - 1));
        }
        const size_t k = static_cast<size_t>(at);
        const float part = static_cast<float>(at - static_cast<double>(k)), loud = from + (to - from) * static_cast<float>(i) / static_cast<float>(n);
        for (size_t c = 0; c < 2; c++) out[i * 2 + c] += (wave[k * 2 + c] * (1 - part) + wave[k * 2 + 2 + c] * part) * loud * gain[c];
      }
    };
    for (Loop &l : loops)
      if (l.ok) add(l.wave, l.at, std::exchange(l.was, l.volume), l.volume, l.pitch, .5f, true);
    for (auto &[name, e] : others)
      if (e.ok && e.started) add(e.wave, e.at, std::exchange(e.was, e.volume), e.volume, e.pitch, e.pan, true);
    for (Voice &v : voices) add(*v.wave, v.at, v.volume, v.volume, v.pitch, v.pan, false);
    std::erase_if(voices, [](const Voice &v) { return v.at >= static_cast<double>(v.wave->size() / 2 - 1); });
    squash(out.data(), static_cast<unsigned>(n));
    for (float &v : out) v *= all;
    return out;
  }

private:
  struct Loop { afterhours::MusicType music{}; float volume = 0; bool ok = false; std::vector<float> wave{}; double at = 0; float was = 0, pitch = 1; };
  struct Clip { raylib::Sound live{}; std::vector<float> wave{}; std::vector<raylib::Sound> copies{}; size_t next = 0; };
  struct Voice { const std::vector<float> *wave; double at; float volume, pitch, pan; };
  struct Other : Loop { float want = 0, pan = .5f; bool started = false; };
  Loop loops[5];
  std::map<std::string, Other> others;
  std::map<std::string, Clip> clips;
  Clip steps[12], bumps[3], brake, chime, open_doors, shut_doors, breath, ring, beep, refused, clunk, made_it;
  std::vector<raylib::Sound> made;
  std::vector<Voice> voices;  // on film, what is still sounding
  bool film;
  float owed = 0;
  std::mt19937 rng{7};
  bool ready = false;
  float pitch = .84f, steps_seen = -1, breath_in = 0;
  int last_step = -1, last_bump = -1;

  // A phone microphone squashes anything loud rather than clipping it. So does this.
  static void squash(void *buffer, unsigned frames) {
    float *x = static_cast<float *>(buffer);
    for (unsigned i = 0; i < frames * 2; i++)
      if (std::fabs(x[i]) > .75f) x[i] = std::copysign(.75f + .13f * std::tanh((std::fabs(x[i]) - .75f) / .13f), x[i]);
  }
  float rnd(float a, float b) { return std::uniform_real_distribution<float>(a, b)(rng); }
  static std::vector<float> samples(const std::string &path) {
    raylib::Wave w = raylib::LoadWave(path.c_str());
    if (!w.frameCount) return {};
    raylib::WaveFormat(&w, RATE, 32, 2);
    const float *x = static_cast<const float *>(w.data);
    std::vector<float> all(x, x + static_cast<size_t>(w.frameCount) * 2);
    raylib::UnloadWave(w);
    return all;
  }
  Clip one(const std::string &name) {
    const std::string path = std::format("resources/sounds/{}.wav", name);
    if (!std::filesystem::exists(path)) return {};
    if (film) return {{}, samples(path)};
    const raylib::Sound s = afterhours::LoadSound(path.c_str());
    if (raylib::IsSoundValid(s)) made.push_back(s);
    return {s, {}};
  }
  void fire(Clip &c, float volume, float at_pitch = 1, float pan = .5f) {
    if (volume <= 0) return;
    if (film && !c.wave.empty()) voices.push_back({&c.wave, 0, volume, at_pitch, pan});
    if (film || !raylib::IsSoundValid(c.live)) return;
    if (c.copies.empty()) { c.copies.push_back(c.live); for (int i = 0; i < 7; i++) c.copies.push_back(raylib::LoadSoundAlias(c.live)); }
    raylib::Sound &voice = c.copies[c.next++ % c.copies.size()];  // a fast run of rows ticks for each one instead of restarting one clip
    afterhours::SetSoundVolume(voice, volume), afterhours::SetSoundPitch(voice, at_pitch), afterhours::SetSoundPan(voice, pan);
    afterhours::PlaySound(voice);
  }
};
