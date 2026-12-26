# make         build
# make run     play
# make test    check the crowd, whole trips, every sign, and the maps
# make bench   how fast it is as the crowd grows
BREW   := $(shell brew --prefix 2>/dev/null || echo /opt/homebrew)
RAYLIB ?= $(shell brew --prefix raylib 2>/dev/null || echo $(BREW))
AH     := vendor/afterhours
UNAME  := $(shell uname)
ifeq ($(UNAME),Darwin)
CXX    := xcrun --sdk macosx clang++
LIBS   := $(RAYLIB)/lib/libraylib.a -framework OpenGL -framework CoreFoundation -framework Cocoa -framework IOKit -framework CoreGraphics -framework CoreVideo -framework QuartzCore -framework CoreAudio -lobjc
endif
FLAGS  := -std=c++23 -O3 -ffast-math -g -Wall -Wextra -Wno-missing-field-initializers -DAFTER_HOURS_USE_RAYLIB -DFMT_HEADER_ONLY \
          -Isrc -isystem $(AH) -isystem $(AH)/vendor -isystem $(BREW)/include -isystem $(RAYLIB)/include
GAME   := output/subway

all: $(GAME)

$(GAME): $(wildcard src/*.cpp src/*.h) makefile | $(AH)/ah.h
	@mkdir -p output
	$(CXX) $(FLAGS) src/main.cpp $(LIBS) -o $@

$(AH)/ah.h:
	git submodule update --init

run: $(GAME)
	./$(GAME)

bench: $(GAME)
	./$(GAME) --bench --room hall
	./$(GAME) --bench

test: output/crowd_test output/floors_test output/trip_test
	./output/crowd_test
	./output/floors_test
	./output/trip_test
	python3 map/check_map.py
	cd map/nyc && python3 check.py | tail -1

output/crowd_test: tests/crowd_test.cpp src/crowd.h src/floor_plan.h src/workers.h makefile
	@mkdir -p output
	$(CXX) $(FLAGS) tests/crowd_test.cpp -o $@

output/trip_test output/floors_test: output/%: tests/%.cpp $(wildcard src/*.h) makefile | $(AH)/ah.h
	@mkdir -p output
	$(CXX) $(FLAGS) $< $(LIBS) -o $@

clean:
	rm -rf output

.PHONY: all run test bench clean
