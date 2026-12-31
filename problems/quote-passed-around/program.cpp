#include <iostream>
#include <utility>
#include <vector>

int copies = 0, moves = 0;

struct Quote {
    Quote() {}
    Quote(const Quote&) { ++copies; }
    Quote(Quote&&) noexcept { ++moves; }
};

Quote latest() { return Quote(); }
Quote checked(Quote quote) { return quote; }

void show(char step) {
    std::cout << step << ' ' << copies << ' ' << moves << '\n';
    copies = moves = 0;
}

int main() {
    Quote a = latest();
    show('A');
    Quote b = checked(a);
    show('B');
    Quote c = checked(latest());
    show('C');
    const Quote fixed;
    Quote d = std::move(fixed);
    show('D');
    std::vector<Quote> quotes{a, b, c};
    show('E');
    for (auto quote : quotes) Quote e = checked(std::move(quote));
    show('F');
}
