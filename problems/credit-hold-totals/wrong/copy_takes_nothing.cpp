// stage: 1
#include <utility>
#include <vector>

// Given: the credit of one client. Leave this part as it is.
class Credit {
public:
    void take(int amount) {
        used_ += amount;
        ++takes_;
    }
    void giveBack(int amount) { used_ -= amount; }
    int used() const { return used_; }
    int takes() const { return takes_; }

private:
    int used_ = 0;
    int takes_ = 0;
};

class CreditHold {
public:
    CreditHold(Credit& credit, int amount) : credit_(&credit), amount_(amount) { credit_->take(amount_); }
    CreditHold(const CreditHold& other) : credit_(other.credit_), amount_(other.amount_) { credit_->take(amount_); }
    CreditHold(CreditHold&& other) noexcept : credit_(other.credit_), amount_(std::exchange(other.amount_, 0)) {}

    CreditHold& operator=(const CreditHold& other) {
        credit_->giveBack(amount_);
        credit_ = other.credit_;
        amount_ = other.amount_;
        return *this;
    }
    CreditHold& operator=(CreditHold&& other) noexcept {
        if (this != &other) {
            credit_->giveBack(amount_);
            credit_ = other.credit_;
            amount_ = std::exchange(other.amount_, 0);
        }
        return *this;
    }

    ~CreditHold() { credit_->giveBack(amount_); }

    int amount() const { return amount_; }

private:
    Credit* credit_;
    int amount_;
};

// Given: the tests call this class. It starts with one hold for each amount.
class HoldTest {
public:
    explicit HoldTest(const std::vector<int>& amounts) {
        holds_.reserve(amounts.size());
        for (int amount : amounts) holds_.emplace_back(credit_, amount);
    }
    int copyOver(int from, int to) { holds_.at(to) = holds_.at(from); return credit_.used(); }
    int moveOver(int from, int to) {
        const int before = credit_.takes();
        holds_.at(to) = std::move(holds_.at(from));
        takesInMoves_ += credit_.takes() - before;
        return credit_.used();
    }
    int copyOut(int from) { const CreditHold copy(holds_.at(from)); return credit_.used(); }
    std::vector<int> moveNew(int from) {
        const int before = credit_.takes();
        const CreditHold hold(std::move(holds_.at(from)));
        takesInMoves_ += credit_.takes() - before;
        return {hold.amount(), holds_.at(from).amount(), credit_.used()};
    }
    int moveOut(int from) {
        const int before = credit_.takes();
        { const CreditHold last(std::move(holds_.at(from))); }
        takesInMoves_ += credit_.takes() - before;
        return credit_.used();
    }
    std::vector<int> amounts() const {
        std::vector<int> all;
        for (const CreditHold& hold : holds_) all.push_back(hold.amount());
        return all;
    }
    int used() const { return credit_.used(); }
    int takesInMoves() const { return takesInMoves_; }

private:
    Credit credit_;
    std::vector<CreditHold> holds_;
    int takesInMoves_ = 0;
};
