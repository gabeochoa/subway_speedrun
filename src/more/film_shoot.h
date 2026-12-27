#pragma once
// A tiny film shoot has claimed a piece of hall with lights and cones, and the station flows round it.
static Idea film_shoot({.name="film_shoot",.about="A film shoot in the hall",.people=[](Game &g,std::vector<CrowdView::Seat> &out){
 if(!g.riding()||g.station->name!="times_sq") return;
 out.push_back(g.somebody(g.place("hall42",28.f,57.5f),180,10.301918f));
 out.push_back(g.somebody(g.place("hall42",26.5f,55.8f),35,20.302192f));
 out.push_back(g.somebody(g.place("hall42",29.8f,55.8f),330,27.306987f));
 out.push_back(g.somebody(g.place("hall42",30.8f,57.f),250,15.304795f)); }});
