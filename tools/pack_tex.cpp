// pack_tex IN.png OUT.tex [color|cutout|alpha|normal] [width]
#include "tex_pack.h"
int main(int argc, char **argv) {
  if (argc < 4) return 1;
  std::string k = argv[3];
  TexKind kind = k == "normal" ? TexKind::Normal : k == "alpha" ? TexKind::ColorAlpha : k == "cutout" ? TexKind::Cutout : TexKind::Color;
  Picture p = load_picture(argv[1]);
  int w = argc > 4 ? std::atoi(argv[4]) : p.w;
  if (w < p.w) p = p.resized(w, std::max(4, p.h * w / p.w / 4 * 4), kind == TexKind::Normal);
  std::printf("%s %dx%d %.2f MB\n", argv[2], p.w, p.h, static_cast<double>(write_tex(p, argv[2], kind)) / 1e6);
}
