#include <cmath>
#include <vector>

struct Place {
    int level;
    int above;  // how far the price is above the lowest price of its level
};

Place placeOf(int price, int width) {
    // Precise enough for prices and widths up to 1,000,000,000.
    const int level = static_cast<int>(std::floor(static_cast<double>(price) / width));
    return {level, static_cast<int>(price - static_cast<long long>(level) * width)};
}

// The tests call this function. It gives the level and the distance for each price.
std::vector<std::vector<int>> places(const std::vector<int>& prices, int width) {
    std::vector<std::vector<int>> all;
    for (int price : prices) {
        const Place place = placeOf(price, width);
        all.push_back({place.level, place.above});
    }
    return all;
}
