// stage: 1
#include <cstdlib>
#include <vector>

struct Place {
    int level;
    int above;  // how far the price is above the lowest price of its level
};

Place placeOf(int price, int width) {
    const int above = price % width;
    return {above < 0 ? price / width - 1 : price / width, std::abs(above)};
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
