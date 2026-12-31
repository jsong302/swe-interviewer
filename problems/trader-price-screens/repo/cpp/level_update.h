#pragma once

enum class Side { bid, ask };

/// The message that an exchange sends when the size at one price has changed.
struct LevelUpdate {
    long long number;
    Side side;
    long long price;
    long long size;  // the new total at this price, 0 when nothing is left
};
