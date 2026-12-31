#include <iostream>
#include <vector>

struct Rule {
    Rule() { print(); }
    virtual ~Rule() = default;
    virtual void print(int limit = 100) const { std::cout << "Rule " << limit << '\n'; }
    void report() const { print(); }
};

struct NightRule : Rule {
    NightRule() { print(); }
    void print(int limit = 10) const override { std::cout << "NightRule " << limit << '\n'; }
};

int main() {
    NightRule night;
    night.print();
    night.report();

    std::vector<Rule> rules{night};
    rules[0].print();

    const Rule& same = night;
    same.print(5);
}
