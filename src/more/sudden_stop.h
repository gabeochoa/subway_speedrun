#pragma once
// Somebody ahead of you stops dead and looks round, the way somebody does when the signs stop making sense.
// The run does the stopping (modifiers.h), from where you are and which way you look, so a
// computer solving the trip meets the same person in the same place.
static Idea sudden_stop({.name = "sudden_stop",
                         .about = "Somebody ahead stops and looks round",
                         .start = [](Game &g) { g.by_hand = false; },
                         .usual = 0});
