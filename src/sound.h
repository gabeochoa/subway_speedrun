#pragma once
// What a phone hears in the station. The crowd, the vents, the car and the train run all the
// time and only their levels move, because a loop you start and stop is a loop you can hear
// being started and stopped. Steps and the rest fire the frame they happen.
// The afterhours sound plugin is built around entities and buses, which is more than this
// needs, so this uses its raylib audio helpers directly. tools/sounds.py makes the files.
#include "ah.h"
#include "src/plugins/audio_helpers.h"

#include <cmath>
#include <filesystem>
#include <format>
#include <random>
#include <string>

class Sounds {
public:
  struct Moment {
    float dt = 0;
    float steps = 0;        // counts up by 1 for each footfall; play a step when it passes a whole number
    float speed = 0;        // metres a second, changes how hard the step is
    float crowd = 0;        // 0 to 1, how many people are close by
    float inside_train = 0; // 0 on the platform, 1 inside a car: muffle the station, bring up the car's hum
    float train = 0;        // 0 to 1, how close and fast the nearest moving train is
    bool braking = false, chime = false, doors_open = false, doors_shut = false;  // true for the one frame it starts
    bool hit = false, beep = false, refused = false, clunk = false, made_it = false, count = false, go = false;
    float shaken = 0;       // 1 just after being hit, fading to 0: duck everything a little and add a dull ring at first
  };

  // Silent and harmless when there is no audio device or a file is missing. Every later call
  // checks what actually loaded, so the game never has to care.
  Sounds() {
    if (!afterhours::IsAudioDeviceReady()) afterhours::InitAudioDevice();
    ready = afterhours::IsAudioDeviceReady();
    if (!ready) return;
    afterhours::AttachAudioMixedProcessor(squash);
    const char *names[] = {"crowd", "crowd_inside", "air", "car", "train"};
    for (int i = 0; i < 5; i++) {
      std::string path = std::format("resources/sounds/{}.ogg", names[i]);
      if (!std::filesystem::exists(path)) continue;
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
  }

  ~Sounds() {
    if (!ready || !afterhours::IsAudioDeviceReady()) return;
    afterhours::DetachAudioMixedProcessor(squash);
    for (auto &l : loops) if (l.ok) afterhours::UnloadMusicStream(l.music);
    for (auto s : steps) if (raylib::IsSoundValid(s)) afterhours::UnloadSound(s);
    for (auto s : bumps) if (raylib::IsSoundValid(s)) afterhours::UnloadSound(s);
    for (auto s : {brake, chime, open_doors, shut_doors, breath, ring, beep, refused, clunk, made_it})
      if (raylib::IsSoundValid(s)) afterhours::UnloadSound(s);
  }
  Sounds(const Sounds &) = delete;
  Sounds &operator=(const Sounds &) = delete;

  void play(const Moment &m) {
    if (!ready) return;
    float dt = std::clamp(m.dt, 0.f, .1f), crowd = std::clamp(m.crowd, 0.f, 1.f), in = std::clamp(m.inside_train, 0.f, 1.f);
    float train = std::clamp(m.train, 0.f, 1.f), shaken = std::clamp(m.shaken, 0.f, 1.f);
    // A phone rides its own level, and so do your ears after a hit. Both pull the room down.
    float duck = 1 - .35f * shaken * shaken, under_train = 1 - .28f * train * (1 - in);
    float want[5] = {
        (.10f + .52f * std::pow(crowd, 1.3f)) * (1 - in) * under_train * duck,
        (.05f + .26f * crowd) * in * duck,
        .34f * (1 - .88f * in) * under_train * duck,
        .62f * in * duck,
        .88f * std::pow(train, 1.5f) * (1 - .25f * in) * duck,
    };
    const float pace[5] = {.40f, .40f, .60f, .45f, .55f};  // seconds to get most of the way there
    for (int i = 0; i < 5; i++) {
      if (!loops[i].ok) continue;
      loops[i].volume += (want[i] - loops[i].volume) * (1 - std::exp(-dt / pace[i]));
      afterhours::SetMusicVolume(loops[i].music, loops[i].volume);
      afterhours::UpdateMusicStream(loops[i].music);
    }
    // A train that's closer is usually going faster, so the rolling rises with it.
    if (loops[4].ok) {
      pitch += ((.84f + .26f * train) - pitch) * (1 - std::exp(-dt / .7f));
      afterhours::SetMusicPitch(loops[4].music, pitch);
    }

    if (steps_seen < 0) steps_seen = m.steps;
    if (std::floor(m.steps) > std::floor(steps_seen)) {
      int pick;
      do pick = int(rng() % 12); while (pick == last_step);
      last_step = pick;
      float hard = std::clamp(.20f + .23f * std::max(0.f, m.speed), 0.f, .80f);
      fire(steps[pick], hard * duck * rnd(.92f, 1.08f), rnd(.96f, 1.05f), int(std::floor(m.steps)) % 2 ? .56f : .44f);
    }
    steps_seen = m.steps;

    if (m.hit) {
      int pick;
      do pick = int(rng() % 3); while (pick == last_bump);
      last_bump = pick;
      fire(bumps[pick], .92f * rnd(.9f, 1.05f), rnd(.94f, 1.06f));
      fire(ring, .08f + .15f * shaken);
      breath_in = .14f;  // the breath comes after the thud, not with it
    }
    if (breath_in > 0 && (breath_in -= dt) <= 0) fire(breath, .6f * rnd(.9f, 1.1f), rnd(.95f, 1.05f));
    if (m.braking) fire(brake, .5f * (1 - .45f * in) * duck);
    if (m.chime) fire(chime, .72f * duck);
    if (m.doors_open) fire(open_doors, .85f * duck);
    if (m.doors_shut) fire(shut_doors, .85f * duck);
    if (m.beep) fire(beep, .62f * duck);
    if (m.count) fire(beep, .5f, .67f);
    if (m.go) fire(beep, .62f, 1.34f);
    if (m.refused) fire(refused, .68f * duck);
    if (m.clunk) fire(clunk, .82f * duck, rnd(.97f, 1.03f));
    if (m.made_it) fire(made_it, .72f);
  }

private:
  struct Loop { afterhours::MusicType music{}; float volume = 0; bool ok = false; };
  Loop loops[5];
  raylib::Sound steps[12]{}, bumps[3]{};
  raylib::Sound brake{}, chime{}, open_doors{}, shut_doors{}, breath{}, ring{}, beep{}, refused{}, clunk{}, made_it{};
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
  static raylib::Sound one(const std::string &name) {
    std::string path = std::format("resources/sounds/{}.wav", name);
    return std::filesystem::exists(path) ? afterhours::LoadSound(path.c_str()) : raylib::Sound{};
  }
  static void fire(raylib::Sound s, float volume, float pitch = 1, float pan = .5f) {
    if (!raylib::IsSoundValid(s) || volume <= 0) return;
    afterhours::SetSoundVolume(s, volume), afterhours::SetSoundPitch(s, pitch), afterhours::SetSoundPan(s, pan);
    afterhours::PlaySound(s);
  }
};
