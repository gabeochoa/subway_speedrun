#pragma once
// Snow at five past seven at the end of December, only where there is sky. It falls slowly, drifts sideways, and it is brightest where the lamps are.
struct SnowStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr SnowStreet SNOWSTREETS[] = {{"up_pw", -42.13f, 34.08f, -0.345f, 0.939f, -0.938f, -0.346f, 12.20f}, {"up_pk", 13.88f, 65.87f, 1.000f, -0.011f, 0.011f, 1.000f, 12.85f}, {"up_16w", -69.43f, 156.21f, -0.987f, 0.160f, -0.159f, -0.987f, 16.10f}, {"up_16", -66.10f, 185.02f, 0.993f, -0.119f, 0.120f, 0.993f, 16.40f}, {"up_lw", -41.76f, -14.59f, -0.012f, 1.000f, -1.000f, -0.013f, 11.30f}, {"up_sw", -10.45f, -13.30f, 0.025f, -1.000f, 1.000f, 0.025f, 11.30f}, {"up_4w", 50.99f, -8.56f, -0.005f, 1.000f, -1.000f, -0.005f, 11.40f}, {"up_4e", 65.89f, -8.59f, 0.000f, -1.000f, 1.000f, 0.000f, 11.40f}, {"up_se", 111.03f, -10.88f, -0.025f, 1.000f, -1.000f, -0.025f, 11.40f}, {"up_see", 124.27f, -10.60f, 0.000f, -1.000f, 1.000f, 0.001f, 11.40f}, {"up_zk", 118.07f, 18.98f, 0.005f, -1.000f, 1.000f, 0.006f, 12.10f}, {"up_15", 58.32f, 74.48f, 0.830f, 0.558f, -0.558f, 0.830f, 13.70f}};
static Setting street_snow_amount("street_snow_amount", "How hard it snows on the street", 1, 0, 3);
static Idea street_snow({ .name = "street_snow", .about = "Snow falls out on the street",
 .things = [](Game &g, const View &, const Zones &seen) {
   if (!g.riding()) return;
   const int flakes = static_cast<int>(1700 * street_snow_amount);
   for (const SnowStreet &s : SNOWSTREETS) {
     if (!seen[g.place(s.zone, s.x, s.d).zone]) continue;
     for (int i = 0; i < flakes; i++) {
       const uint32_t dice = Crowd::scramble(g.crowd.seed + 0x5eed);
       const float a = Crowd::share(dice, i*4), b = Crowd::share(dice, i*4+1), c = Crowd::share(dice, i*4+2), e = Crowd::share(dice, i*4+3);
       const float tall = 10.0f, down = std::fmod(c*tall + g.crowd.time()*(.55f+e*.75f), tall);
       const float y = 9.5f - down;
       const float sway = std::sin(g.crowd.time()*(.6f+e) + a*40) * (.25f+e*.5f) + down*.16f;  // a light wind down the street
       const float x = -15 + a*30 + sway, l = -7 + b*20 + std::cos(g.crowd.time()*.5f + b*40)*.3f;
       const float near_lamp = std::exp(-std::pow(std::abs(std::fmod(x+16.5f,13.0f)-6.5f),2.0f)/7.0f) * std::exp(-std::pow(l-2.6f,2.0f)/10.0f);
       const float bright = 1.1f + 1.8f*near_lamp;
       g.sprites.add({s.x + x*s.ux + l*s.vx, s.y + y, -(s.d + x*s.ud + l*s.vd)}, .018f+e*.030f, {bright, bright*.98f, bright*1.02f, .92f}, Sprites::FLAKE, 1, a*6.3f+g.crowd.time()*.3f);
     }
   }
 }});
