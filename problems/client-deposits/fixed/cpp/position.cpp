#include "position.h"

#include <algorithm>

void Position::change(long long before, long long after) {
    bought_ += std::max(after, 0LL) - std::max(before, 0LL);
    sold_ += std::max(-after, 0LL) - std::max(-before, 0LL);
}
