// Windows only, compiled on its own: windows.h collides with raylib.
#include <filesystem>
#include <string>
#include <vector>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

void platform_early_init() {
  // Per-Monitor V2: physical pixels on every display, instead of Windows
  // bitmap-stretching a 96-dpi surface. Before any window is created.
  (void)SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
}
std::string platform_executable_path() {
  std::vector<wchar_t> buf(512);
  while (buf.size() <= 32768) {
    const DWORD len = GetModuleFileNameW(nullptr, buf.data(), static_cast<DWORD>(buf.size()));
    if (!len) return {};
    if (len < buf.size() - 1) {
      std::error_code ec;
      const std::filesystem::path p(std::wstring(buf.data(), len)), canon = std::filesystem::weakly_canonical(p, ec);
      return (ec ? p : canon).string();
    }
    buf.resize(buf.size() * 2);
  }
  return {};
}
