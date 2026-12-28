// Every action on every key in use, one and two changes deep.
#define AFTER_HOURS_ENTITY_HELPER
#define AFTER_HOURS_ENTITY_QUERY
#define AFTER_HOURS_SYSTEM
#define AFTER_HOURS_ENABLE_E2E_TESTING
#include "ah.h"
#include "src/drawing_helpers.h"
#include "src/graphics.h"
#include "src/plugins/e2e_testing/app.h"
#include "controls.h"
#include <cstdio>
#include <set>
#include <unistd.h>
using namespace controls;
int main() {
  file = std::filesystem::temp_directory_path() / std::format("subway_controls_test_{}", getpid()) / "controls.txt";
  const auto was = all();
  std::set<int> keys;
  for (auto &a : was) for (auto &i : a.inputs) if (auto *k = std::get_if<Input::KeyChord>(&i)) keys.insert(k->key);
  int bad = 0, bad2 = 0;
  for (size_t i = 0; i < was.size(); i++) for (int k : keys) { all() = was; assign_binding(i, k); bad += !no_clashes(); }
  for (size_t i = 0; i < was.size(); i++) for (int k : keys) for (size_t j = 0; j < was.size(); j++) for (int l : keys) { all() = was; assign_binding(i, k); if (!no_clashes()) continue; assign_binding(j, l); bad2 += !no_clashes(); }
  all() = was;
  rebind(all()[0], raylib::KEY_I);
  all() = was;
  load(file);
  bad += key_of(all()[0]) != raylib::KEY_I;
  std::printf("%s  one change: %d clashes; two changes: %d\n", bad || bad2 ? "FAIL" : "ok  ", bad, bad2);
  return bad || bad2;
}
