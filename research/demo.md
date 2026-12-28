# Demo

`make demo` makes an ad-hoc signed Mac app and zip in `output/demo`.
Checked from a read-only copy in /tmp with the repo renamed away: it starts,
resources come from inside the app, and runs, settings, feedback and logs go
to Application Support. The app is about 650 MB and the zip 304 MB.

Resources were 570 MB when this was measured, and grow. Dynamic names open nearly all of it, including normal
maps and numbered rooms and sounds. Three textures are named nowhere and are
left out: poster_2, shiny_leak and soft_hand_truck, 0.7 MB together.

Windows is a second change. It needs the mingw raylib, the 57 direct OpenGL 3
calls in gpu.h and friends through raylib's loader without windows.h macros
(near, far, BOARD and the rest), APPDATA paths, and a Windows run to believe.
