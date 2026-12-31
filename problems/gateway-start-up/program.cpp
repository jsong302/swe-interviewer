#include <initializer_list>
#include <iostream>

struct Part {
    char name;
    explicit Part(char n) : name(n) { std::cout << '+' << name; }
    ~Part() { std::cout << '-' << name; }
};

char allowed(char name, int limit) {
    if (limit < 0) throw limit;
    return name;
}

struct Link {
    Part line{'L'};
    ~Link() { std::cout << "-K"; }
};

struct Gateway : Link {
    Part feed;
    Part orders;
    explicit Gateway(int limit) : orders(allowed('O', limit)), feed('F') {
        std::cout << "+G";
        if (limit == 0) throw limit;
    }
    ~Gateway() { std::cout << "-G"; }
};

int main() {
    for (int limit : {5, 0, -1}) {
        try {
            Gateway gateway(limit);
            std::cout << " run ";
        } catch (int) {
            std::cout << " stop";
        }
        std::cout << '\n';
    }
}
