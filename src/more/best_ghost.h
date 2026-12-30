#pragma once
// Your best run on this trip, walking it again beside you, if you ask for it: G, the settings, or
// set best_ghost on in the terminal. The run is written down whether the ghost is on or not, so the
// first time you turn it on there is one waiting. It is a ghost and not a person: see-through, pale,
// a little light of its own, no shadow, and nobody in the station ever knows it is there.

namespace best_ghost {

ghosts::Trail ghost;
std::future<ghosts::Trail> soon;
bool spoiled = false, put_away = false, gone = false;
std::string seed, whose;  // whose also carries the mode and crowd, because each keeps its own best

inline Idea idea{{
    .name = "best_ghost",
    .about = "G turns it on and off",
    .settle = [](Game &) { if (soon.valid()) soon.wait(); },
    .start =
        [](Game &g) {
          const std::string trip = std::format("{}:{}:{}", g.options.seed.name, g.mode().id, g.options.people);
          if (trip != whose) whose = trip, ghost = {}, soon = {}, gone = false;
          seed = g.options.seed.name, spoiled = put_away = false;
          if (!g.riding() || g.mode().chains || g.station->name != g.options.seed.station()) return;
          // The way it went is in the run, so the ghost is simply there. Only a run from before
          // that was kept has to be played again from its keys, in the background.
          if (!ghost.there() && g.best.went.size() > 20) ghost = ghosts::kept(g.best, your_name(), seed);
          else if (!ghost.there() && !soon.valid() && !gone && g.best.time > 0)
            soon = std::async(std::launch::async, [run = g.opening, tape = g.best, seed = seed, plan = *g.floor]() mutable {
              run.floor = &plan, run.crowd.plan = &plan;
              return ghosts::played(run, tape, your_name(), seed);
            });
        },
    .step =
        [](Game &g) {
          if (!g.riding() || g.watching || !g.script.steps.empty()) return;
          if (g.trip.state == Trip::WALKING) {
            spoiled |= !g.by_hand && !g.options.scripted;  // a test lets it walk by itself, and that still has to show something
            return;
          }
          if (g.trip.state != Trip::MADE_IT || spoiled || !g.counts()) return;
          modes::note_finished(g.mode(), seed);  // from here on, this trip can have ghosts on it
          if (put_away || g.tape.went.size() < 30) return;
          put_away = true;
          if (ghost.there() && ghost.time <= g.trip.time) return;
          ghost = {your_name(), seed, g.trip.time, g.tape.went, true}, gone = false;
        },
    .keys = [](Game &g) { ghosts::keys(g); },
    .things =
        [](Game &g, const View &v, const Zones &seen) {
          g.view.ghosts.clear(), ghosts::begin(v, seen);
          g.hud.under = [&g](float w, float tall) { ghosts::draw_tags(g, g.hud, w, tall); };  // the first ghost there is, so it clears the picture for the rest
          if (soon.valid() && soon.wait_for(std::chrono::seconds(0)) == std::future_status::ready) {
            ghosts::Trail found = soon.get();
            if (found.there() && found.seed == seed && !ghost.there()) ghost = std::move(found);
            else if (!ghost.there()) gone = true;  // the time is still yours, the ghost was another game's
          }
          if (ghosts::on(g, "best_ghost")) ghosts::show(g, ghost, your_name(), ghosts::ICE, v, seen);
        },
    .hud =
        [](Game &g, Hud &h, float w, float tall) {
          (void)w, (void)tall;
          if (gone && ghosts::on(g, "best_ghost") && g.trip.state == Trip::RIDING)
            if (const auto at = h.board(72)) h.write(h.plain, "That run has no ghost", at->x + 22, at->y + 23, 28, Hud::CHALK);
        },
    .usual = 0,
    .always = true,
}};

}  // namespace best_ghost
