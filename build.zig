const std = @import("std");
const builtin = @import("builtin");

// zig build            build output/subway
// zig build run        play. Anything after -- goes to the game: zig build run -- --seed 48
// zig build test       check the crowd, whole trips, every sign, and the maps, and then all of zig build e2e
// zig build e2e        play the real game from the scripts in tests/e2e, twice, and see that it is the same game
// zig build test-visual       hold what it looks like against the pictures in tests/baselines
// zig build update-baselines  keep the pictures as they are now, after looking at the ones that changed
// zig build bench      how fast it is as the crowd grows
//
// Works with Zig 0.16 and 0.17. Zig keeps track of what changed. On a Mac the compiling is done by the system clang,
// because the one inside Zig 0.16 cannot read the newest macOS headers.

const Run = std.Build.Step.Run;

const flags = [_][]const u8{
    "-std=c++23",
    "-O3",
    "-ffp-contract=off",
    "-fno-math-errno",
    "-g",
    "-Wall",
    "-Wextra",
    "-Wno-missing-field-initializers",
    "-DAFTER_HOURS_USE_RAYLIB",
    "-DFMT_HEADER_ONLY",
};

const frameworks = [_][]const u8{ "OpenGL", "CoreFoundation", "Cocoa", "IOKit", "CoreGraphics", "CoreVideo", "QuartzCore", "CoreAudio" };

pub fn build(b: *std.Build) void {
    const target = b.standardTargetOptions(.{});
    if (target.result.os.tag == .windows) {
        if (target.result.cpu.arch != .x86_64) say(b.fmt("Windows builds need x86_64, because the raylib in vendor/raylib is x86_64. You asked for {s}-windows.", .{@tagName(target.result.cpu.arch)}));
    } else if (target.result.os.tag != builtin.os.tag or target.result.cpu.arch != builtin.cpu.arch) {
        say(b.fmt("This build cannot make {s}-{s} here. It can build for this computer, or for x86_64-windows.", .{ @tagName(target.result.cpu.arch), @tagName(target.result.os.tag) }));
    }
    const cxx = compiler(b);
    if (!exists(b, "vendor/afterhours/ah.h")) say("The engine is not here yet. Get it with: git submodule update --init");
    const raylib = findRaylib(b);
    if (target.result.os.tag != .windows) if (raylib) |p| {
        if (!exists(b, b.fmt("{s}/include/raylib.h", .{p})) or !exists(b, b.fmt("{s}/lib/libraylib.a", .{p})))
            say(b.fmt("{s} is not a raylib install. The folder needs include/raylib.h and lib/libraylib.a.", .{p}));
    };
    if (raylib == null and builtin.os.tag == .macos and target.result.os.tag != .windows) say("raylib is not installed. Get it with: brew install raylib   (or say where it is: zig build -Draylib=FOLDER)");

    // Every idea in src/more and every look for the menu in src/menus goes into the game, so adding one is only adding a file.
    const ideas = b.addSystemCommand(&.{ "sh", "-c", "{ echo '#pragma once'; ls src/more | grep '[.]h$' | sed 's|.*|#include \"more/&\"|'; ls src/menus | grep '[.]h$' | sed 's|.*|#include \"menus/&\"|'; } > \"$0\"" });
    ideas.setName("list the ideas in src/more");
    const list = ideas.addOutputFileArg("all_more.h");
    ideas.setCwd(b.path("."));
    ideas.has_side_effects = true;

    if (target.result.os.tag == .windows) return windows(b, target, list.dirname());

    const game = program(b, cxx, raylib, "subway", "src/main.cpp", list.dirname(), &.{});
    const saved = b.addUpdateSourceFiles();
    saved.addCopyFileToSource(game, "output/subway");
    b.getInstallStep().dependOn(&saved.step);

    const play = launch(b, game, &.{});
    passArgs(b, play);
    play.step.dependOn(&saved.step);
    b.step("run", "Play. Anything after -- goes to the game").dependOn(&play.step);

    const checks = b.step("test", "Check the crowd, whole trips, every sign, and the maps");
    for ([_][]const u8{ "crowd_test", "daily_test", "floors_test", "glass_test", "trip_test", "controls_test" }) |name|
        checks.dependOn(&launch(b, program(b, cxx, raylib, name, b.fmt("tests/{s}.cpp", .{name}), null, &.{}), &.{}).step);
    checks.dependOn(&script(b, ".", "map/check_map.py").step);
    checks.dependOn(&script(b, ".", "tools/check_stairs.py").step);
    checks.dependOn(&script(b, "map/nyc", "check.py").step);

    // The second game has one core and draws at another rate, and it has to end up with every person in the same place as the first.
    const scripts = [_][]const u8{ "--headless", "--test-script-dir", "tests/e2e", "--timeout", "0", "--size", "640", "360", "--notes", "output/e2e" };
    const once = launch(b, game, &scripts);
    const twice = launch(b, game, &(scripts ++ [_][]const u8{ "--check", "--cores", "1", "--fps", "144" }));
    twice.step.dependOn(&once.step);
    b.step("e2e", "Play the real game from the scripts in tests/e2e, twice").dependOn(&twice.step);
    checks.dependOn(&twice.step);
    // The sound sliders on a whole trip, once: the scripts above already run twice.
    checks.dependOn(&launch(b, game, &.{ "--headless", "--test-script", "tests/volumes.e2e", "--timeout", "0", "--size", "640", "360" }).step);

    // What it looks like, against the pictures in tests/baselines.
    const looks = [_][]const u8{ "--headless", "--test-script-dir", "tests/visual", "--timeout", "0", "--size", "1280", "720" };
    // Both write tests/screenshots, and one rewrites the baselines the other reads, so a combined
    // command takes a lock instead of racing. A dependency would make either step drag in the other.
    const same = launchLocked(b, game, &looks);
    b.step("test-visual", "Hold what it looks like against the pictures in tests/baselines").dependOn(&same.step);
    b.step("update-baselines", "Keep the pictures as they are now").dependOn(&launchLocked(b, game, &(looks ++ [_][]const u8{"--update-baselines"})).step);

    const hall = launch(b, game, &.{ "--bench", "--room", "hall" });
    const station = launch(b, game, &.{"--bench"});
    station.step.dependOn(&hall.step);
    b.step("bench", "How fast it is as the crowd grows").dependOn(&station.step);

    // The demo is universal from macOS 13.3, against the raylib in vendor, because a Homebrew raylib is
    // one chip and its minimum follows the Mac that brewed it.
    const lipo = b.addSystemCommand(&.{ "lipo", "-create" });
    lipo.setName("join the Mac demo");
    for ([_][]const u8{ "arm64", "x86_64" }) |arch|
        lipo.addFileArg(program(b, cxx, "vendor/raylib/macos_install", b.fmt("subway-demo-{s}", .{arch}), "src/main.cpp", list.dirname(), &.{ "-DSUBWAY_DEMO", "-mmacosx-version-min=13.3", "-arch", arch }));
    lipo.addArg("-output");
    const demo_game = lipo.addOutputFileArg("subway-demo");
    const demo_bin = b.addUpdateSourceFiles();
    demo_bin.addCopyFileToSource(demo_game, "output/demo/subway-demo");
    b.step("demo-mac-bin", "The Mac demo program").dependOn(&demo_bin.step);
}

fn windows(b: *std.Build, target: std.Build.ResolvedTarget, more: std.Build.LazyPath) void {
    const optimize = b.standardOptimizeOption(.{ .preferred_optimize_mode = .ReleaseFast });
    const debug_info = b.option(bool, "debug_info", "Keep debug info and enable demo logging") orelse false;
    const mod = b.createModule(.{ .target = target, .optimize = optimize, .link_libcpp = true, .strip = !debug_info });
    var cpp_flags: std.ArrayList([]const u8) = .empty;
    cpp_flags.appendSlice(b.allocator, &flags) catch @panic("OOM");
    cpp_flags.appendSlice(b.allocator, &.{
        "-fno-sanitize=undefined", "-Wno-nullability-completeness", "-DWIN32_LEAN_AND_MEAN", "-DNOMINMAX", "-DSUBWAY_DEMO",
        "-Isrc", "-isystem", "vendor/afterhours", "-isystem", "vendor/afterhours/vendor", "-Ivendor/raylib", "-Iplatform/windows",
    }) catch @panic("OOM");
    if (debug_info) cpp_flags.appendSlice(b.allocator, &.{ "-gline-tables-only", "-fno-omit-frame-pointer" }) catch @panic("OOM");
    mod.addIncludePath(more);
    mod.addCSourceFiles(.{ .files = &.{"src/main.cpp"}, .flags = cpp_flags.items, .language = .cpp });
    // Compiled on their own: they include windows.h, which collides with raylib.
    mod.addCSourceFiles(.{ .files = &.{ "src/windows_dpi.cpp", "vendor/afterhours/src/graphics/platform/headless_gl_windows.cpp" }, .flags = &.{ "-std=c++23", "-DWIN32_LEAN_AND_MEAN", "-DNOMINMAX", "-Iplatform/windows", "-fno-sanitize=undefined" }, .language = .cpp });
    mod.addObjectFile(b.path("vendor/raylib/libraylib.a"));
    for ([_][]const u8{ "opengl32", "gdi32", "winmm", "ole32", "shell32", "psapi", "winhttp" }) |lib| mod.linkSystemLibrary(lib, .{});
    const exe = b.addExecutable(.{ .name = "Subway", .root_module = mod });
    exe.subsystem = .windows;
    b.installArtifact(exe);
}
fn exists(b: *std.Build, path: []const u8) bool {
    const there = if (@hasDecl(std.Build, "pathFromRoot")) b.pathFromRoot(path) else path; // 0.17 runs this where build.zig is
    std.Io.Dir.cwd().access(b.graph.io, there, .{}) catch return false;
    return true;
}

/// One plain line instead of a page of errors from the compiler.
fn say(what: []const u8) noreturn {
    std.debug.print("{s}\n", .{what});
    std.process.exit(1);
}

fn compiler(b: *std.Build) []const []const u8 {
    if (b.option([]const u8, "cxx", "C++ compiler")) |c| return b.dupeStrings(&.{c});
    return if (builtin.os.tag == .macos) &.{ "xcrun", "--sdk", "macosx", "clang++" } else b.dupeStrings(&.{ b.graph.zig_exe, "c++", "-fno-sanitize=undefined" });
}

fn findRaylib(b: *std.Build) ?[]const u8 {
    if (b.option([]const u8, "raylib", "Where raylib 5.5 is installed")) |p| return p;
    const home = b.graph.environ_map.get("HOME") orelse "";
    for ([_][]const u8{ b.fmt("{s}/homebrew/opt/raylib", .{home}), "/opt/homebrew/opt/raylib", "/usr/local/opt/raylib" }) |p|
        if (std.Io.Dir.accessAbsolute(b.graph.io, b.fmt("{s}/lib/libraylib.a", .{p}), .{})) |_| return p else |_| {};
    return null;
}

/// Compiles one file and links it. Every program here is a single file plus headers.
fn program(b: *std.Build, cxx: []const []const u8, raylib: ?[]const u8, name: []const u8, source: []const u8, more: ?std.Build.LazyPath, extra: []const []const u8) std.Build.LazyPath {
    const compile = b.addSystemCommand(cxx);
    compile.setName(b.fmt("compile {s}", .{name}));
    compile.addArgs(&flags);
    compile.addArgs(extra);
    for ([_][]const u8{ "-I", "-isystem", "-isystem" }, [_][]const u8{ "src", "vendor/afterhours", "vendor/afterhours/vendor" }) |how, dir| {
        compile.addArg(how);
        compile.addDirectoryArg(b.path(dir));
    }
    if (more) |dir| {
        compile.addArg("-I");
        compile.addDirectoryArg(dir);
    }
    if (raylib) |p| compile.addArgs(&.{ "-isystem", b.fmt("{s}/include", .{p}) });
    compile.addArg("-c");
    compile.addFileArg(b.path(source));
    compile.addArg("-o");
    const object = compile.addOutputFileArg(b.fmt("{s}.o", .{name}));
    compile.addArgs(&.{ "-MD", "-MF" });
    _ = compile.addDepFileOutputArg(b.fmt("{s}.d", .{name}));

    const link = b.addSystemCommand(cxx);
    link.setName(b.fmt("link {s}", .{name}));
    for (extra, 0..) |flag, i| if (std.mem.startsWith(u8, flag, "-mmacosx-version-min=") or std.mem.eql(u8, flag, "-arch") or (i > 0 and std.mem.eql(u8, extra[i - 1], "-arch"))) link.addArg(flag);
    link.addFileArg(object);
    if (raylib) |p| link.addFileArg(.{ .cwd_relative = b.fmt("{s}/lib/libraylib.a", .{p}) }) else link.addArg("-lraylib");
    if (builtin.os.tag == .macos) {
        for (frameworks) |f| link.addArgs(&.{ "-framework", f });
        link.addArg("-lobjc");
    }
    link.addArg("-o");
    return link.addOutputFileArg(name);
}

/// Runs a program we built, from the top of the repo so it finds its resources.
fn launch(b: *std.Build, exe: std.Build.LazyPath, args: []const []const u8) *Run {
    const r = Run.create(b, "run");
    r.addFileArg(exe);
    r.addArgs(args);
    r.setCwd(b.path("."));
    r.has_side_effects = true;
    r.stdio = .inherit;
    return r;
}

fn launchLocked(b: *std.Build, exe: std.Build.LazyPath, args: []const []const u8) *Run {
    const r = Run.create(b, "run");
    r.addArgs(&.{ "python3", "tools/one_at_a_time.py", "output/visual.lock" });
    r.addFileArg(exe);
    r.addArgs(args);
    r.setCwd(b.path("."));
    r.has_side_effects = true;
    r.stdio = .inherit;
    return r;
}

fn script(b: *std.Build, dir: []const u8, file: []const u8) *Run {
    const r = b.addSystemCommand(&.{ "python3", file });
    r.setCwd(b.path(dir));
    r.has_side_effects = true;
    return r;
}

fn passArgs(b: *std.Build, r: *Run) void {
    if (@hasDecl(Run, "addPassthruArgs")) r.addPassthruArgs() else if (b.args) |args| r.addArgs(args);
}
