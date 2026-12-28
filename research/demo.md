# Demo

`make demo` makes an ad-hoc signed Mac app and zip in `output/demo`.
Checked from a read-only copy in /tmp with the repo renamed away: it starts,
resources come from inside the app, and runs, settings, feedback and logs go
to Application Support. The app is about 650 MB and the zip 304 MB.

Resources were 570 MB when this was measured, and grow. Dynamic names open nearly all of it, including normal
maps and numbered rooms and sounds. Three textures are named nowhere and are
left out: poster_2, shiny_leak and soft_hand_truck, 0.7 MB together.

Windows cross-builds inside build.zig with zig from the Mac, as Cartographer's does: the mingw
raylib 5.5 in vendor/raylib with its license, our 58 direct OpenGL calls
through the loader raylib carries, and no windows.h in the game's own file.
near and far are close_by and distance in our code. Paths are one function in
paths.h and come from APPDATA there.

There is no Windows run test here, Cartographer's notes say the same, so Gabe
is the first to try it. Verified: it compiles with warnings on and links as a
Windows GUI program; every import is a Windows 10 system library (OPENGL32,
GDI32, KERNEL32, USER32, WINMM, SHELL32 and the api-ms-win-crt set); the zip
has the exe, README, build id and all 1,808 resource files; paths are built
with std::filesystem from APPDATA, so their separators are the system's; and
no Mac path is in the binary.

Taken from Cartographer, one line each:
- zig build -Dtarget=x86_64-windows-gnu --release -Ddebug_info=true, in build.zig.
- The mingw raylib, its license, the same system libraries, Windows subsystem.
- Per-monitor DPI and the real executable path, in their own file.
- platform/windows/execinfo.h.
- Crash and log files next to the runs, debug line tables, frame pointers.
- The make targets: demo, demo-mac, demo-windows, demo-mac-bin, demo-win-bin, run-demo, run-demo-win.
Does not apply:
- Its packed assets merged into one exe: this game opens loose resources, so the zip carries them.
- An icon or resource file: Cartographer has none either.
- Telemetry, files.cpp and yyjson: this game does not use them.
