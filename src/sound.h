#pragma once
// What a phone hears in the station. The crowd, the vents, the car and the train run all the
// time and only their levels move, because a loop you start and stop is a loop you can hear
// being started and stopped. Steps and the rest fire the frame they happen.
// The afterhours sound plugin is built around entities and buses, which is more than this
// needs, so this uses its raylib audio helpers directly. tools/sounds.py makes the files.
// For a film nothing is played. The same sounds are mixed sample by sample, the way raylib does it.
#include "loading_times.h"
#include "ah.h"
#include "src/plugins/audio_helpers.h"

#include <cmath>
#include <filesystem>
#include <format>
#include <map>
#include <set>
#include <random>
#include <string>
#include <atomic>
#include <thread>
#include <vector>
#include <deque>
#include <mutex>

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
  explicit Sounds(bool on_film = false, bool later = false) : film(on_film), deferring(later && !on_film) {
    loading_times::Span timed_all(on_film ? "sounds film" : "sounds live");
    if (!film && !afterhours::IsAudioDeviceReady()) afterhours::InitAudioDevice();
    ready = film || afterhours::IsAudioDeviceReady();
    if (!ready) return;
    if (!film) afterhours::AttachAudioMixedProcessor(squash);
    const char *names[] = {"crowd", "crowd_inside", "air", "car", "train"};
    if (deferring) { queue_everything(names); return; }
    for (int i = 0; i < 5; i++) {
      std::string path = std::format("resources/sounds/{}.ogg", names[i]);
      loops[i].kind = kind_of(names[i]);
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
    loading_times::mark("sounds core done");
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
      const Kind kind = kind_of(name);  // a file nobody put in the table stops the game here, before the first picture
      if (files[k].extension() == ".wav") clips[name] = film ? Clip{{}, std::move(waves[k].second), kind} : one(name);
      else if (files[k].extension() == ".ogg") {
        Other &e = others[name];
        e.kind = kind;
        if (film) e.wave = std::move(waves[k].second), e.ok = !e.wave.empty();
        else if (e.music = afterhours::LoadMusicStream(files[k].c_str()), e.ok = raylib::IsMusicValid(e.music); e.ok) e.music.looping = true, afterhours::SetMusicVolume(e.music, 0);
      }
    }
  }

  ~Sounds() {
    if (decoder.joinable()) decoder.join();
    if (!ready || film || !afterhours::IsAudioDeviceReady()) return;
    afterhours::DetachAudioMixedProcessor(squash);
    for (auto &l : loops) if (l.ok) afterhours::UnloadMusicStream(l.music);
    for (auto &[name, e] : others) if (e.ok) afterhours::UnloadMusicStream(e.music);
    for (const raylib::Sound &s : made) afterhours::UnloadSound(s);
  }
  Sounds(const Sounds &) = delete;
  Sounds &operator=(const Sounds &) = delete;

  float all = 1;  // how loud everything is together

  // Which slider a sound answers to. Everything is not a kind here: it is the master level, and
  // it reaches every sound in the game.
  enum class Kind { Crowd, Trains, You, EverythingOnly };
  float crowds = 1, trains = 1, mine = 1;  // the three sliders, as the player left them
  float gain(Kind k) const { return k == Kind::Crowd ? crowds : k == Kind::Trains ? trains : k == Kind::You ? mine : 1.f; }
  // Every sound by name, in one place. Sounds asks this about every file in the folder and every
  // name anybody asks to hear, and it stops the game rather than play one that is not here, so a
  // new sound cannot be forgotten by the sliders. The suitcase wheels are somebody else's case;
  // there is no sound for your own. The reader, its refusal and the bar follow Everything alone,
  // the way the countdown that shares the beep does.
  static Kind kind_of(const std::string &name) {
    // other people: their voices and steps, coughs, brushing past, the musicians, the preacher, the sellers, and other people at the gates
    static constexpr const char *CROWD[] = {
        "bucket_drums", "cello_player_close", "cello_player_far", "churro_cart_tongs", "clothes_brush0", "clothes_brush1", "clothes_brush2", "crowd",
        "crowd_cough0", "crowd_cough0_far", "crowd_cough1", "crowd_cough1_far", "crowd_cough2", "crowd_cough2_far", "crowd_cough3",
        "crowd_cough3_far", "crowd_cough4", "crowd_cough4_far", "crowd_cough5", "crowd_cough5_far", "crowd_inside", "crowd_near_voices",
        "crowd_packed", "guitar_and_harmonica_close", "guitar_and_harmonica_far", "hare_krishna_close", "hare_krishna_far", "harmony_close",
        "harmony_far", "lip_sync_singer_close", "lip_sync_singer_far", "musical_saw_close", "musical_saw_far", "nearby_boots0", "nearby_boots1",
        "nearby_heels0", "nearby_heels1", "nearby_sneakers0", "nearby_sneakers1", "pan_flute_close", "pan_flute_far", "people_pass0", "people_pass1",
        "people_pass2", "people_pass3", "people_pass4", "people_pass5", "preacher_close", "preacher_far", "sax_tune", "steel_pan_close",
        "steel_pan_far", "suitcase_wheels", "turnstile_others0", "turnstile_others1", "turnstile_others2",
    };
    // all rolling and braking, chimes, doors, squeal, the wind ahead of a train, trains on other levels, the shuttle and the 7
    static constexpr const char *TRAINS[] = {
        "brake", "brake_air", "brake_release", "car", "car_body", "car_lights_blink", "chime", "curve_squeal", "doors_open", "doors_shut",
        "gap_plates", "joints_in_car", "joints_squeal", "lex_roll", "night_train_joint", "night_train_rolling", "older_chime", "r62_chime",
        "rolling_cup", "seven_rumble", "shuttle_brake", "shuttle_bump", "shuttle_chime", "shuttle_roll", "traction_whine", "train", "trains_below",
        "tunnel_wind",
    };
    // your steps, breath and bumps, and the corridor echo of your steps
    static constexpr const char *YOU[] = {
        "breath", "breath_cycle0", "breath_cycle1", "breath_cycle2", "breath_cycle3", "breath_cycle4", "breath_cycle5", "breath_cycle6",
        "breath_cycle7", "breath_deep", "bump0", "bump1", "bump2", "corridor_echo0", "corridor_echo1", "corridor_echo2", "ring", "step0", "step1",
        "step10", "step11", "step2", "step3", "step4", "step5", "step6", "step7", "step8", "step9",
    };
    // the station itself, and what the game says: vents, the station roar, escalators, drips, rats, street traffic, rain, the menu and the end card
    static constexpr const char *EVERYTHING_ONLY[] = {
        "air", "beep", "card_swoosh", "city_bus", "clunk", "escalator_sound", "lamp_buzz", "leak_drop", "made_it", "menu_back_card", "menu_denied",
        "menu_move", "night_rain", "rat_scrabble0", "rat_scrabble1", "rat_squeak", "refused", "seven_escalator",
        "station_roar_a", "station_roar_b", "traffic_pass", "tunnel_drip_c0", "tunnel_drip_c0_far", "tunnel_drip_c1", "tunnel_drip_c1_far",
        "tunnel_drip_c2", "tunnel_drip_c2_far", "tunnel_drip_t0", "tunnel_drip_t0_far", "tunnel_drip_t1", "tunnel_drip_t1_far", "tunnel_drip_t2",
        "tunnel_drip_t2_far", "tunnel_drip_w0", "tunnel_drip_w0_far", "tunnel_drip_w1", "tunnel_drip_w1_far", "tunnel_drip_w2", "tunnel_drip_w2_far",
    };
    for (auto [names, many, k] : {std::tuple{CROWD, std::size(CROWD), Kind::Crowd}, {TRAINS, std::size(TRAINS), Kind::Trains},
                                  {YOU, std::size(YOU), Kind::You}, {EVERYTHING_ONLY, std::size(EVERYTHING_ONLY), Kind::EverythingOnly}})
      if (std::ranges::contains(names, names + many, name)) return k;
    std::fprintf(stderr, "resources/sounds/%s is not in the table in src/sound.h, so no slider knows about it\n", name.c_str()), std::abort();
  }

  // A little of the deferred loading, between pictures. The car's own sound is first in
  // line, then the menu and the doors; wavs were decoded on another thread, so what happens
  // here is opening a stream or handing samples to the audio device.
  bool loaded() const { return !deferring || remaining.load() == 0; }
  void pump(double budget_ms) {
    if (!deferring || !ready) return;
    const double began = loading_times::now();
    while (loading_times::now() - began < budget_ms) {
      Job job;
      raylib::Wave wave{};
      afterhours::MusicType music{};
      bool have_wave = false;
      {
        std::lock_guard held(lock);
        if (!opened.empty()) job = opened.front().first, music = opened.front().second, opened.pop_front();
        else if (!decoded.empty()) job = decoded.front().first, wave = decoded.front().second, decoded.pop_front(), have_wave = true;
        else return;
      }
      if (have_wave) install(job, wave);
      else install_stream(job, music);
      remaining--;
    }
  }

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
      afterhours::SetMusicVolume(loops[i].music, loops[i].volume * gain(loops[i].kind));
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
      afterhours::SetMusicVolume(e.music, e.volume * gain(e.kind)), raylib::SetMusicPan(e.music, e.pan), afterhours::SetMusicPitch(e.music, e.pitch);
      afterhours::UpdateMusicStream(e.music);
    }
  }

  // Any other sound in resources/sounds. A loop goes on for as long as you keep asking for it. pan: 1 is left and 0 is right.
  void loop(const std::string &name, float volume, float pan = .5f, float at_pitch = 1) {
    if (!ready) return;
    auto [it, fresh] = others.try_emplace(name);
    Other &e = it->second;
    if (fresh && deferring) return;  // not in the folder when the game started, so it stays silent rather than stopping a picture
    if (fresh) {
      e.kind = kind_of(name);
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
    if (fresh && !deferring) it->second = one(name);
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
      if (l.ok) add(l.wave, l.at, std::exchange(l.was, l.volume) * gain(l.kind), l.volume * gain(l.kind), l.pitch, .5f, true);
    for (auto &[name, e] : others)
      if (e.ok && e.started) add(e.wave, e.at, std::exchange(e.was, e.volume) * gain(e.kind), e.volume * gain(e.kind), e.pitch, e.pan, true);
    for (Voice &v : voices) add(*v.wave, v.at, v.volume, v.volume, v.pitch, v.pan, false);
    std::erase_if(voices, [](const Voice &v) { return v.at >= static_cast<double>(v.wave->size() / 2 - 1); });
    squash(out.data(), static_cast<unsigned>(n));
    for (float &v : out) v *= all;
    return out;
  }

private:
  struct Loop { afterhours::MusicType music{}; float volume = 0; bool ok = false; std::vector<float> wave{}; double at = 0; float was = 0, pitch = 1; Kind kind = Kind::EverythingOnly; };
  struct Clip { raylib::Sound live{}; std::vector<float> wave{}; Kind kind = Kind::EverythingOnly; std::vector<raylib::Sound> copies{}; size_t next = 0; };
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

  struct Job { std::string name, path; int loop = -1; };
  bool deferring = false;
  std::mutex lock;
  std::deque<Job> streams, to_decode;
  std::deque<std::pair<Job, raylib::Wave>> decoded;
  std::deque<std::pair<Job, afterhours::MusicType>> opened;
  std::atomic<int> remaining{0};
  std::jthread decoder;

  Clip *core_clip(const std::string &name) {
    for (int i = 0; i < 12; i++) if (name == std::format("step{}", i)) return &steps[i];
    for (int i = 0; i < 3; i++) if (name == std::format("bump{}", i)) return &bumps[i];
    for (auto [called, clip] : {std::pair{"brake", &brake}, {"chime", &chime}, {"doors_open", &open_doors}, {"doors_shut", &shut_doors}, {"breath", &breath}, {"ring", &ring}, {"beep", &beep}, {"refused", &refused}, {"clunk", &clunk}, {"made_it", &made_it}})
      if (name == called) return clip;
    return nullptr;
  }
  void queue_everything(const char *names[5]) {
    std::vector<std::filesystem::path> files;
    for (const auto &f : std::filesystem::directory_iterator("resources/sounds")) files.push_back(f.path());
    std::ranges::sort(files);
    // Every name anybody can ask for exists from the start, silent until its turn comes.
    for (const auto &file : files) {
      const std::string name = file.stem().string();
      if (file.extension() == ".wav") clips[name].kind = kind_of(name);
      else if (file.extension() == ".ogg" && !std::ranges::contains(names, names + 5, name)) others[name].kind = kind_of(name);
    }
    others["train"].kind = kind_of("train");  // the menu asks for this one by name as well
    std::set<std::string> queued;
    auto stream = [&](const std::string &name, int loop = -1) {
      if (!queued.insert(name + (loop >= 0 ? " loop" : "")).second) return;
      const std::string path = std::format("resources/sounds/{}.ogg", name);
      if (std::filesystem::exists(path)) streams.push_back({name, path, loop}), remaining++;
    };
    auto wav = [&](const std::string &name) {
      if (!queued.insert(name).second) return;
      const std::string path = std::format("resources/sounds/{}.wav", name);
      if (std::filesystem::exists(path)) to_decode.push_back({name, path}), remaining++;
    };
    for (int i : {3, 4, 0, 1, 2}) loops[i].kind = kind_of(names[i]), stream(names[i], i);
    for (const char *name : {"menu_move", "menu_back", "menu_denied", "card_swoosh", "chime", "doors_open", "doors_shut", "brake", "joints_in_car", "night_train_joint", "car_lights_blink", "beep", "clunk", "made_it"}) wav(name);
    for (int i = 0; i < 12; i++) wav(std::format("step{}", i));
    for (const char *name : {"car_body", "traction_whine", "curve_squeal", "joints_squeal", "tunnel_wind", "night_train_rolling", "crowd_near_voices", "traffic_pass"}) stream(name);
    for (const auto &file : files)
      if (file.extension() == ".wav") wav(file.stem().string());
      else if (file.extension() == ".ogg" && !std::ranges::contains(names, names + 5, file.stem().string())) stream(file.stem().string());
    stream("train");
    decoder = std::jthread([this] {
      // Streams first in the order they were asked for, with wavs between them. Opening an
      // ogg can take a hundred milliseconds on a busy machine, which is exactly the hitch
      // this is here to avoid, so it doesn't happen between pictures either.
      for (;;) {
        Job job;
        bool stream = false;
        {
          std::lock_guard held(lock);
          if (!streams.empty()) job = streams.front(), streams.pop_front(), stream = true;
          else if (!to_decode.empty()) job = to_decode.front(), to_decode.pop_front();
          else return;
        }
        if (stream) {
          loading_times::Span timed("sound stream " + job.name);
          auto music = afterhours::LoadMusicStream(job.path.c_str());
          std::lock_guard held(lock);
          opened.push_back({job, music});
        } else {
          raylib::Wave wave = raylib::LoadWave(job.path.c_str());
          std::lock_guard held(lock);
          decoded.push_back({job, wave});
        }
      }
    });
  }
  void install_stream(const Job &job, afterhours::MusicType music) {
    Loop &e = job.loop >= 0 ? loops[job.loop] : others[job.name];
    if (e.music = music, e.ok = raylib::IsMusicValid(e.music); !e.ok) return;
    e.music.looping = true, afterhours::SetMusicVolume(e.music, 0);
    if (job.loop < 0) return;
    // The muffled crowd stays in step with the plain one, so that pair starts together.
    if ((job.loop == 0 || job.loop == 1) && !(loops[0].ok && loops[1].ok)) return;
    if (job.loop <= 1) afterhours::PlayMusicStream(loops[0].music), afterhours::PlayMusicStream(loops[1].music);
    else afterhours::PlayMusicStream(e.music);
  }
  void install(const Job &job, raylib::Wave wave) {
    loading_times::Span timed("sound install " + job.name);
    Clip clip{{}, {}, kind_of(job.name)};
    if (wave.frameCount) {
      clip.live = raylib::LoadSoundFromWave(wave);
      raylib::UnloadWave(wave);
      if (raylib::IsSoundValid(clip.live)) made.push_back(clip.live);
    }
    clips[job.name] = clip;
    if (Clip *core = core_clip(job.name)) *core = clip;
  }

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
    const Kind kind = kind_of(name);
    const std::string path = std::format("resources/sounds/{}.wav", name);
    if (!std::filesystem::exists(path)) return {{}, {}, kind};
    if (film) return {{}, samples(path), kind};
    const raylib::Sound s = afterhours::LoadSound(path.c_str());
    if (raylib::IsSoundValid(s)) made.push_back(s);
    return {s, {}, kind};
  }
  void fire(Clip &c, float volume, float at_pitch = 1, float pan = .5f) {
    volume *= gain(c.kind);
    if (volume <= 0) return;
    if (film && !c.wave.empty()) voices.push_back({&c.wave, 0, volume, at_pitch, pan});
    if (film || !raylib::IsSoundValid(c.live)) return;
    if (c.copies.empty()) { c.copies.push_back(c.live); for (int i = 0; i < 7; i++) c.copies.push_back(raylib::LoadSoundAlias(c.live)); }
    raylib::Sound &voice = c.copies[c.next++ % c.copies.size()];  // a fast run of rows ticks for each one instead of restarting one clip
    afterhours::SetSoundVolume(voice, volume), afterhours::SetSoundPitch(voice, at_pitch), afterhours::SetSoundPan(voice, pan);
    afterhours::PlaySound(voice);
  }
};
