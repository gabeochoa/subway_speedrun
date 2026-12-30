#pragma once
// Fingerprints you only see when a lamp shines into the glass.
static Idea lens_smudges_idea{{.name = "lens_smudges", .about = "Smudges on the lens", .terminal = true, .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("lens_smudges"); }, .usual = 0}};
