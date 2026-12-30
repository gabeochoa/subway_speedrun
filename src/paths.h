#pragma once
// Where the game writes, on every system.
#include <cstdlib>
#include <filesystem>
#include <format>
#include <fstream>
#include <optional>
#ifdef _WIN32
#include <process.h>
#else
#include <unistd.h>
#endif
namespace paths {
// An empty variable is a missing one: getenv hands back a pointer either way, and an empty
// home would quietly put every record in the working folder.
inline const char *set_in_environment(const char *name) {
  const char *there = std::getenv(name);
  return there && *there ? there : nullptr;
}
inline std::filesystem::path home() {
  const char *there = set_in_environment(
#ifdef _WIN32
      "APPDATA"
#else
      "HOME"
#endif
  );
  return there ? there : ".";
}
inline std::filesystem::path support() {
#ifdef _WIN32
  return home() / "Subway Speedrun";
#elif defined(__APPLE__)
  return home() / "Library/Application Support/Subway Speedrun";
#else
  return home() / ".local/share/subway_speedrun";
#endif
}
inline std::filesystem::path cache() {
#ifdef _WIN32
  return support() / "cache";
#elif defined(__APPLE__)
  return home() / "Library/Caches/Subway Speedrun";
#else
  return home() / ".cache/subway_speedrun";
#endif
}
inline std::filesystem::path pictures() {
#ifdef _WIN32
  const char *user = set_in_environment("USERPROFILE");
  return std::filesystem::path(user ? user : ".") / "Pictures/Subway Speedrun";
#else
  return home() / "Pictures/Subway Speedrun";
#endif
}
// A save goes beside the old file first. The old one is replaced only after the new one opened,
// took every byte and closed cleanly, so a crash or a full disk cannot leave a stub.
template <class Write>
inline bool replace_file(const std::filesystem::path &file, Write &&write, bool binary = false) {
  std::error_code failed;
  if (!file.parent_path().empty()) std::filesystem::create_directories(file.parent_path(), failed);
  const std::filesystem::path part = file.string() + ".part";
  std::ofstream f(part, binary ? std::ios::binary : std::ios::out);
  if (!f) return false;
  write(f);
  f.flush();
  if (!f) return std::filesystem::remove(part, failed), false;
  f.close();
  if (!f) return std::filesystem::remove(part, failed), false;
  std::filesystem::rename(part, file, failed);
  if (failed) return std::filesystem::remove(part, failed), false;
  return true;
}
// A picture the player asked to keep is never the one that gets replaced: a taken name gains
// -2, -3 and so on. Nothing comes back when the writer says it failed.
template <class Write>
inline std::optional<std::filesystem::path> write_new_file(const std::filesystem::path &file, Write &&write) {
  std::error_code failed;
  if (!file.parent_path().empty()) std::filesystem::create_directories(file.parent_path(), failed);
  std::filesystem::path chosen = file;
  for (int n = 2; std::filesystem::exists(chosen, failed); n++)
    chosen = file.parent_path() / std::format("{}-{}{}", file.stem().string(), n, file.extension().string());
  if (!write(chosen)) return std::filesystem::remove(chosen, failed), std::nullopt;
  return chosen;
}
// A test script gets a throwaway profile of its own on every system, before anything asks where
// the game writes. On Windows that means APPDATA for records and USERPROFILE for pictures, not
// just HOME, or a script could delete a player's real runs.
inline std::filesystem::path a_home_for_tests() {
#ifdef _WIN32
  const int pid = _getpid();
#else
  const int pid = getpid();
#endif
  const std::filesystem::path own = std::filesystem::temp_directory_path() / std::format("subway_speedrun_test_{}", pid);
  std::error_code stale;
  std::filesystem::remove_all(own, stale);
  std::filesystem::create_directories(own);
  for (const char *name : {"HOME", "APPDATA", "USERPROFILE"})
#ifdef _WIN32
    _putenv_s(name, own.string().c_str());
#else
    setenv(name, own.c_str(), 1);
#endif
  return own;
}
}  // namespace paths
