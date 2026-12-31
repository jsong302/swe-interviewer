#include <cstdint>
#include <iostream>

template <class Size>
void compare(Size wanted, Size filled) {
    const int position = -20;
    const Size left = wanted - filled;
    std::cout << (wanted - filled < 0) << ' ' << (left < 0) << ' ' << (position < wanted) << '\n';
}

int main() {
    compare<std::int32_t>(30, 50);
    compare<std::uint32_t>(30, 50);
    compare<std::uint8_t>(30, 50);

    const std::uint8_t lots = 200;
    const std::uint8_t both = lots + lots;
    std::cout << lots + lots << ' ' << both + 0 << '\n';

    const int change = -23;
    std::cout << change / 10 << ' ' << change % 10 << '\n';
}
