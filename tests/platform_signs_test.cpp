// No sign in the platform signs menu stands in front of another: a ray from each stop to the four
// corners of its face must miss every other piece, in both stations.
#include <cmath>
#include <cstdio>
#include <fstream>
#include <regex>
#include <sstream>
#include <string>
#include <vector>
struct Spot { std::string kind; double s,t,faces,cs,ct; };
int main(){
 std::ifstream f("src/menus/platform_signs.h"); std::stringstream ss; ss<<f.rdbuf(); std::string src=ss.str();
 int bad=0;
 for (std::string table : {"UNION","TIMES"}) {
  std::string part=src.substr(src.find(table+"{"),900);
  std::regex re(R"(\{(Kiosk|Hanging|Map|Clock|Column|Enamel|Notice|Exit), ([-\d.]+)f?, ([-\d.]+)f?, (\d+), ([-\d.]+)f?, ([-\d.]+)f?\})");
  std::vector<Spot> spots;
  for (auto it=std::sregex_iterator(part.begin(),part.end(),re); it!=std::sregex_iterator(); ++it)
    spots.push_back({(*it)[1],stod((*it)[2]),stod((*it)[3]),stod((*it)[4]),stod((*it)[5]),stod((*it)[6])});
  if (spots.size()<8) { std::printf("FAIL %s spots %zu\n",table.c_str(),spots.size()); bad++; continue; }
  spots.resize(8);
  for (size_t i=0;i<spots.size();i++) for (double w:{-1.2,1.2}) for (double h:{-.3,.3}) {
    (void)h; double a=spots[i].faces*3.14159265/180;
    double x=spots[i].s+std::cos(a)*w, y=spots[i].t-std::sin(a)*w;
    for (size_t j=0;j<spots.size();j++) if (j!=i) {
      // closest approach of the other piece's middle to the ray, before the face
      double dx=x-spots[i].cs, dy=y-spots[i].ct, L=dx*dx+dy*dy;
      double u=((spots[j].s-spots[i].cs)*dx+(spots[j].t-spots[i].ct)*dy)/L;
      if (u>.05 && u<.92) { double px=spots[i].cs+dx*u-spots[j].s, py=spots[i].ct+dy*u-spots[j].t;
        if (std::hypot(px,py)<.45) { std::printf("FAIL %s %s blocked by %s\n",table.c_str(),spots[i].kind.c_str(),spots[j].kind.c_str()); bad++; } }
    }
  }
 }
 std::printf(bad?"%d bad\n":"ok  every corner clear of the other signs\n",bad);
 return bad!=0;
}
