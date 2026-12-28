# The same as zig build, zig build run, zig build test and zig build bench.
ZIG ?= zig
ARGS ?=

all:
	$(ZIG) build $(ZIG_FLAGS)

run:
	$(ZIG) build run $(ZIG_FLAGS) -- $(ARGS)

test test-visual update-baselines bench demo demo-mac run-demo:
	$(ZIG) build $@ $(ZIG_FLAGS)

clean:
	rm -rf output .zig-cache zig-out zig-pkg

.PHONY: all run test test-visual update-baselines bench demo demo-mac run-demo clean
