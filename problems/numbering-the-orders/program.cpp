#include <functional>
#include <iostream>
#include <vector>

int twice(std::function<int()> call) {
    call();
    return call();
}

int main() {
    int price = 100, fee = 1;
    auto cost = [price, &fee] { return price + fee; };
    price = 200;
    fee = 2;
    std::cout << "A " << cost() << '\n';

    int sent = 0;
    auto next = [id = 0, &sent]() mutable { ++sent; return ++id; };
    next(); next();
    std::function<int()> first = next;
    auto second = first;
    first(); first();
    std::cout << "B " << next() << ' ' << second() << ' ' << first() << '\n';

    std::cout << "C " << twice(next);
    std::cout << ' ' << next();
    std::cout << ' ' << twice(std::ref(next));
    std::cout << ' ' << next() << '\n';

    int total = 10;
    std::vector<std::function<int()>> adders;
    for (int size = 1; size <= 2; ++size)
        adders.push_back([size, total]() mutable { return total += size; });
    total = 0;
    for (auto& add : adders) add();
    std::cout << "D " << adders[0]() << ' ' << adders[1]() << ' ' << total << '\n';
    std::cout << "E " << sent << '\n';
}
