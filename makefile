# The same as zig build, zig build run, zig build test and zig build bench.
ZIG ?= zig
ARGS ?=
DEMO_DIR := output/demo
NO_ZIP ?= 0
PACKAGE_ZIP_FLAG := $(if $(filter 1,$(NO_ZIP)),--no-zip,)

all:
	$(ZIG) build $(ZIG_FLAGS)

run:
	$(ZIG) build run $(ZIG_FLAGS) -- $(ARGS)

test test-visual update-baselines bench:
	$(ZIG) build $@ $(ZIG_FLAGS)

demo-mac-bin:
	$(ZIG) build demo-mac-bin $(ZIG_FLAGS)

demo-win-bin:
	$(ZIG) build -Dtarget=x86_64-windows-gnu --release -Ddebug_info=true --prefix $(DEMO_DIR)/windows

demo-mac: demo-mac-bin
	python3 tools/package_demo.py --exe $(DEMO_DIR)/subway-demo --out $(DEMO_DIR) $(PACKAGE_ZIP_FLAG)

run-demo: demo-mac-bin
	python3 tools/package_demo.py --exe $(DEMO_DIR)/subway-demo --out $(DEMO_DIR) --no-zip --run

run-demo-win: demo-win-bin
	python3 tools/package_demo.py --windows-exe $(DEMO_DIR)/windows/bin/Subway.exe --out $(DEMO_DIR) --no-zip
	@EXE=$$(ls -dt $(DEMO_DIR)/Subway-Speedrun-*-windows/"Subway Speedrun.exe" | head -n1); echo "Launching $$EXE"; "$$EXE" $(ARGS)

demo:
	$(MAKE) -j2 demo-mac-bin demo-win-bin
	python3 tools/package_demo.py --exe $(DEMO_DIR)/subway-demo --windows-exe $(DEMO_DIR)/windows/bin/Subway.exe --out $(DEMO_DIR) $(PACKAGE_ZIP_FLAG)

demo-windows: demo-win-bin
	python3 tools/package_demo.py --windows-exe $(DEMO_DIR)/windows/bin/Subway.exe --out $(DEMO_DIR) $(PACKAGE_ZIP_FLAG)

clean:
	rm -rf output .zig-cache zig-out zig-pkg

.PHONY: all run test test-visual update-baselines bench demo demo-mac demo-windows demo-mac-bin demo-win-bin run-demo run-demo-win clean
