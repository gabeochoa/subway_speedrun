#pragma once
// Included by a unit test before main: the test gets the same throwaway home a script gets, so
// playing the game cannot make a test fail and a test cannot evict the player's route cache.
#include "paths.h"

inline const std::filesystem::path test_home = paths::a_home_for_tests();
