#pragma once
// A demo starts wherever it is put: resources beside the program, and everything written in
// Application Support, with a log and a crash file next to the runs.
#ifdef SUBWAY_DEMO
#include <csignal>
#include <cstdio>
#include <exception>

namespace demo {
inline std::filesystem::path support;
inline void crash(int signal) {
  if (FILE *f = std::fopen((support / "crash.log").string().c_str(), "a")) std::fprintf(f, "signal %d\n", signal), std::fclose(f);
  std::_Exit(128 + signal);
}
inline void setup(const char *argv0) {
  std::error_code failed;
  const std::filesystem::path exe = std::filesystem::weakly_canonical(std::filesystem::absolute(argv0, failed), failed);
  const std::filesystem::path bundled = exe.parent_path().parent_path() / "Resources";
  std::filesystem::current_path(std::filesystem::exists(bundled / "resources") ? bundled : exe.parent_path(), failed);
  support = Tape::shelf("any").parent_path().parent_path();
  std::filesystem::create_directories(support / "feedback", failed);
  Feedback::folder = support / "feedback";
  std::freopen((support / "subway.log").string().c_str(), "a", stdout);
  std::freopen((support / "subway.log").string().c_str(), "a", stderr);
  std::ifstream id("build_id.txt");
  std::string build;
  std::getline(id, build);
  std::printf("Subway Speedrun %s\n", build.c_str()), std::fflush(stdout);
  for (int s : {SIGSEGV, SIGABRT, SIGBUS, SIGILL, SIGFPE}) std::signal(s, crash);
  std::set_terminate([] { crash(SIGABRT); });
}
}  // namespace demo
#endif
