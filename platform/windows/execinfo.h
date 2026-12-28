#pragma once

// Windows has no execinfo.h. The afterhours crash handler only needs these
// to print a backtrace, so on Windows the trace is empty.

#ifndef SIGBUS
#define SIGBUS 10
#endif

inline int backtrace(void**, int) { return 0; }
inline char** backtrace_symbols(void* const*, int) { return nullptr; }
