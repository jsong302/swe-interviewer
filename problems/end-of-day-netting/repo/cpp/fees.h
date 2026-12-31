#pragma once

/// One cent for every 100 dollars.
inline constexpr long long value_per_cent = 100'00;

/// The fee that each side pays for a trade of this value. A part of 100 dollars costs a full cent.
constexpr long long fee(long long value) {
    return (value + value_per_cent - 1) / value_per_cent;
}
