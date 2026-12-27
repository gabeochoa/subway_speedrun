#pragma once
// Double Dutch in the hall: two turners, two ropes, and one jumper who has not missed yet.
static Idea double_dutch({.name="double_dutch",.about="Double Dutch in the hall",
 .people=[](Game &g,std::vector<CrowdView::Seat> &out){ if(!g.riding()||g.station->name!="times_sq") return; const float t=g.crowd.time(),pi=3.14159265f;
   out.push_back(g.somebody(g.place("hall42",33.8f,57.f),90,10.301918f,CrowdView::BUSY+1));
   out.push_back(g.somebody(g.place("hall42",38.2f,57.f),270,27.306987f,CrowdView::BUSY+1));
   CrowdView::Seat s=g.somebody(g.place("hall42",36.f,57.f),180,20.302192f,0,t*4); s.y+=.34f*std::fabs(std::sin(pi*t*2)); out.push_back(s);
   out.push_back(g.somebody(g.place("hall42",36.f,60.5f),180,13.56f)); },
 .things=[](Game &g,const View&,const Zones&){ const char* names[]={"double_dutch","jump_rope_1","jump_rope_2","jump_rope_3","jump_rope_4","jump_rope_5","jump_rope_6","jump_rope_7"};
   for(auto n:names) g.station->rooms.piece(n).placed.clear(); if(!g.riding()||g.station->name!="times_sq") return;
   const int k=int(g.crowd.time()*16)%8; for(int q:{k,(k+4)%8}) g.station->rooms.piece(names[q]).placed.push_back(Game::stands(g.place("hall42",36.f,57.f),90)); },
 .sound=[](Game &g,Sounds &s,float){ if(g.station->name!="times_sq") return; const Game::Place at=g.place("hall42",36.f,57.f); const Game::Ear ear=g.ear(at.at.x,at.at.z,at.zone,7); if(ear.volume>.003f) s.loop("double_dutch",.85f*ear.volume,ear.pan); }});
