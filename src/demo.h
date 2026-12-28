#pragma once
// A demo starts wherever it is put: resources beside the program, and everything written in
// Application Support, with a log and a crash file next to the runs.
#ifdef SUBWAY_DEMO
#include <csignal>
#include <cstdio>
#include <exception>

#ifdef _WIN32
void platform_early_init();
std::string platform_executable_path();
#endif
namespace demo {
inline std::filesystem::path support;
inline void crash(int signal) {
  if (FILE *f = std::fopen((support / "crash.log").string().c_str(), "a")) std::fprintf(f, "signal %d\n", signal), std::fclose(f);
  std::_Exit(128 + signal);
}
inline void setup(const char *argv0) {
  std::error_code failed;
#ifdef _WIN32
  platform_early_init();
  const std::string mine = platform_executable_path();
  const std::filesystem::path exe = mine.empty() ? std::filesystem::weakly_canonical(std::filesystem::absolute(argv0, failed), failed) : std::filesystem::path(mine);
#else
  const std::filesystem::path exe = std::filesystem::weakly_canonical(std::filesystem::absolute(argv0, failed), failed);
#endif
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
  for (int s : {SIGSEGV, SIGABRT, SIGILL, SIGFPE}) std::signal(s, crash);
#ifndef _WIN32
  std::signal(SIGBUS, crash);
#endif
  std::set_terminate([] { crash(SIGABRT); });
}
}  // namespace demo
#endif
