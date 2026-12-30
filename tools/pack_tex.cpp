// pack_tex IN.png OUT.tex [color|cutout|alpha|normal] [width]
#include "tex_pack.h"
int main(int argc, char **argv) {
  if (argc < 4) return 1;
  std::string k = argv[3];
  TexKind kind = k == "normal" ? TexKind::Normal : k == "alpha" ? TexKind::ColorAlpha : k == "cutout" ? TexKind::Cutout : TexKind::Color;
  if (k != "normal" && k != "alpha" && k != "cutout" && k != "color") return std::fprintf(stderr, "%s is not a texture kind\n", argv[3]), 1;
  Picture p = load_picture(argv[1]);
  if (!p.w || !p.h) return 1;
  int w = argc > 4 ? std::atoi(argv[4]) : p.w;
  if (w <= 0) return std::fprintf(stderr, "%s is not a width\n", argv[4]), 1;
  if (w < p.w) p = p.resized(w, std::max(4, p.h * w / p.w / 4 * 4), kind == TexKind::Normal);
  std::printf("%s %dx%d %.2f MB\n", argv[2], p.w, p.h, static_cast<double>(write_tex(p, argv[2], kind)) / 1e6);
}
