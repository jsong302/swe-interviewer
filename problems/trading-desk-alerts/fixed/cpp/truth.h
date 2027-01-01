#pragma once

enum class Truth { True, False, Unknown };

inline Truth truthOf(bool value) { return value ? Truth::True : Truth::False; }

inline Truth oppositeOf(Truth value) {
    return value == Truth::Unknown ? Truth::Unknown : truthOf(value == Truth::False);
}
