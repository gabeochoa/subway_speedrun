#pragma once
// Two acrobats and a ladder: one climbs, poses at the top, and comes down while the other tumbles on the mat.
static Idea ladder_acrobats({.name="ladder_acrobats",.about="Acrobats and a ladder in the hall",
 .people=[](Game &g,std::vector<CrowdView::Seat> &out){
   if(!g.riding()||g.station->name!="times_sq") return;
   const float t=g.crowd.time(), pi=3.14159265f, cycle=std::fmod(t,20.f);
   const float climb=cycle<6?cycle/6:cycle<13?1:cycle<18?1-(cycle-13)/5:0;
   const float ease=climb*climb*(3-2*climb);
   CrowdView::Seat s=g.somebody(g.place("hall42",64.f,62.2f-.15f*ease),180,25.304795f,climb>0&&climb<1?0.f:1.f,t*1.2f); s.y+=1.05f*ease; if(climb>=1) s.idle=8; out.push_back(s);
   const float leap=std::fmod(t,4.f); CrowdView::Seat q=g.somebody(g.place("hall42",62.6f+1.1f*std::sin(pi*t/4),60.7f),std::cos(pi*t/4)>0?90:270,15.304795f,0,t*3.4f); if(leap<.8f) q.y+=.55f*std::sin(pi*leap/.8f), q.yaw+=leap*4; out.push_back(q);
   const float who[]={13.56f,31.34f,8.41f,27.81f,18.67f,21.18f};
   for(int i=0;i<6;i++){ const float a=pi*(.15f+i*.15f); out.push_back(g.somebody(g.place("hall42",64.f+3.2f*std::cos(a),61.5f-2.6f*std::sin(a)),std::atan2(-std::cos(a),std::sin(a))*180/pi,who[i])); }
 }});
