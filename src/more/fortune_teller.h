#pragma once
// Fortunes in the hall, with a crystal ball and a customer hearing something interesting.
static Idea fortune_teller({.name="fortune_teller",.about="Fortunes, palms, cards",.people=[](Game &g,std::vector<CrowdView::Seat> &out){
 if(!g.riding()||g.station->name!="times_sq") return;
 out.push_back(g.somebody(g.place("hall42",12.f,72.2f),180,24.38f,CrowdView::SITTING));
 out.push_back(g.somebody(g.place("hall42",12.f,70.8f),0,12.30f,CrowdView::SITTING)); }});
