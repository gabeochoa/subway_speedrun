#pragma once
// A phone video spends its bits where the light is. Tunnels and dark ceilings come apart into blocks with the
// colour slightly wrong, while everything lit stays exactly as it was.

static Idea dark_compression_idea{{
    .name = "dark_compression",
    .about = "Compression in the dark corners",
    .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("dark_compression"); },
}};
