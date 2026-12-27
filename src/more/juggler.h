#pragma once
// Five clubs in the air in the hall, and the juggler has not looked at any of them directly.
static Idea juggler({.name="juggler",.about="Five clubs in the air",
 .people=[](Game &g,std::vector<CrowdView::Seat> &out){ if(!g.riding()||g.station->name!="times_sq") return;
   CrowdView::Seat s=g.somebody(g.place("hall42",48.f,57.f),180,20.302192f,CrowdView::BUSY+1); s.idle=CrowdView::eyes_down(g.crowd.time()/3); out.push_back(s);
   out.push_back(g.somebody(g.place("hall42",46.f,54.5f),35,13.56f)); out.push_back(g.somebody(g.place("hall42",50.f,54.8f),330,31.34f)); },
 .things=[](Game &g,const View&,const Zones&){ Piece &c=g.station->rooms.piece("juggler"); c.placed.clear(); if(!g.riding()||g.station->name!="times_sq") return;
   const float t=g.crowd.time(),pi=3.14159265f;
   for(int i=0;i<5;i++){ const float u=std::fmod(t/1.5f+i/5.f,1.f), x=48.f+(u<.5f?-.45f+u*1.8f:.45f-(u-.5f)*1.8f), h=1.05f+1.25f*std::sin(pi*std::fmod(u*2,1.f));
     Placed p=Game::stands(g.place("hall42",x,56.6f),u*720,h); c.placed.push_back(p); } }});
