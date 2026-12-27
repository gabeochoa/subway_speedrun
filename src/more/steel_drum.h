#pragma once
// A steel pan rings through the lower mezzanine, much too cheerful for December and exactly right anyway.
static Idea steel_drum({.name="steel_drum",.about="A steel drum in the lower mezzanine",
 .people=[](Game &g,std::vector<CrowdView::Seat> &out){ if(!g.riding()||g.station->name!="times_sq") return; out.push_back(g.somebody(g.place("lower",-37.5f,23.7f),310,20.302192f)); },
 .sound=[](Game &g,Sounds &s,float){ if(g.station->name!="times_sq") return; const Game::Place at=g.place("lower",-37.5f,23.7f); const Game::Ear ear=g.ear(at.at.x,at.at.z,at.zone,9); if(ear.volume>.003f) s.loop("steel_drum",.9f*ear.volume,ear.pan); }});
