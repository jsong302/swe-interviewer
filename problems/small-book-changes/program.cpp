#include <iostream>
#include <vector>

struct Quote { int bid, ask; };

struct Book {
    std::vector<int> sizes{10, 20, 30};
    int& best() { return sizes[0]; }
};

void show(char step, const Book& book) {
    std::cout << step;
    for (int size : book.sizes) std::cout << ' ' << size;
    std::cout << '\n';
}

template <class T> void cut(T size) { size -= 5; }

int main() {
    Book book;
    auto a = book.best(); a += 1;
    auto& b = book.best(); b += 2;
    show('A', book);
    for (auto size : book.sizes) size += 3;
    for (auto&& size : book.sizes) size += 4;
    show('B', book);
    cut(b);
    cut<int&>(b);
    auto p = &book.sizes[1];
    auto q = p; *q += 6;
    show('C', book);
    const int& last = book.sizes[2];
    auto left = last; left -= 7;
    book.sizes[2] += 1;
    std::cout << "D " << left << ' ' << last << '\n';
    Quote quote{100, 102};
    auto [bid, ask] = quote; bid += 1;
    auto& [low, high] = quote; high += 2;
    std::cout << "E " << quote.bid << ' ' << quote.ask << ' ' << bid << '\n';
}
