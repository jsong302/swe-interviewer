#include <algorithm>
#include <deque>
#include <memory>
#include <set>
#include <utility>
#include <vector>

// Given: the memory pool. Leave this part as it is.
class Memory {
public:
    // Room for `count` prices. For a count of 0 it returns a null pointer.
    int* take(int count) {
        if (count == 0) return nullptr;
        int* prices = all_.emplace_back(count).data();
        out_.insert(prices);
        ++takes_;
        return prices;
    }
    // A null pointer is ignored. Giving the same memory back twice is a fault.
    void giveBack(int* prices) {
        if (prices != nullptr && out_.erase(prices) == 0) ++faults_;
    }
    int takes() const { return takes_; }
    int out() const { return static_cast<int>(out_.size()); }
    int faults() const { return faults_; }

private:
    std::deque<std::vector<int>> all_;
    std::set<int*> out_;  // not given back yet
    int takes_ = 0;
    int faults_ = 0;
};

// Only checks the answers: a smart pointer gives the memory back.
struct GiveBack {
    Memory* memory;
    void operator()(int* prices) const { memory->giveBack(prices); }
};

class PriceBlock {
public:
    PriceBlock(Memory& memory, const std::vector<int>& prices) : memory_(&memory), prices_(nullptr, GiveBack{&memory}) {
        if (prices.empty()) return;
        prices_.reset(memory.take(static_cast<int>(prices.size())));
        for (int price : prices) prices_[size_++] = price;
    }
    PriceBlock(const PriceBlock& other) : PriceBlock(*other.memory_, other.list()) {}
    PriceBlock(PriceBlock&& other) noexcept : memory_(other.memory_), prices_(nullptr, GiveBack{memory_}) { swap(other); }
    PriceBlock& operator=(PriceBlock other) noexcept {
        swap(other);
        return *this;
    }

    int size() const { return size_; }
    int at(int place) const { return prices_[place]; }
    void set(int place, int price) { prices_[place] = price; }

private:
    std::vector<int> list() const { return std::vector<int>(prices_.get(), prices_.get() + size_); }
    void swap(PriceBlock& other) noexcept {
        std::swap(memory_, other.memory_);
        std::swap(size_, other.size_);
        std::swap(prices_, other.prices_);
    }

    Memory* memory_;
    int size_ = 0;
    std::unique_ptr<int[], GiveBack> prices_;
};

// Given: the tests call this class. It starts with one block for each list of prices.
class BlockTest {
public:
    explicit BlockTest(const std::vector<std::vector<int>>& lists) {
        blocks_.reserve(32);
        for (const std::vector<int>& prices : lists) blocks_.emplace_back(memory_, prices);
    }
    void set(int block, int place, int price) { blocks_.at(block).set(place, price); }

    void copyNew(int from) { blocks_.push_back(std::as_const(blocks_.at(from))); }
    void copyOver(int from, int to) { blocks_.at(to) = std::as_const(blocks_.at(from)); }

    void moveNew(int from) { moving([&] { blocks_.push_back(std::move(blocks_.at(from))); }); }
    void moveOver(int from, int to) { moving([&] { blocks_.at(to) = std::move(blocks_.at(from)); }); }
    void grow() { moving([&] { blocks_.reserve(blocks_.capacity() + 1); }); }

    std::vector<std::vector<int>> prices() const {
        std::vector<std::vector<int>> all;
        for (const PriceBlock& block : blocks_) {
            std::vector<int>& list = all.emplace_back();
            for (int place = 0; place < block.size(); ++place) list.push_back(block.at(place));
        }
        return all;
    }
    // Destroys all blocks. Then: memory not given back, memory given back twice, memory taken by moves.
    std::vector<int> finish() {
        blocks_.clear();
        return {memory_.out(), memory_.faults(), takenByMoves_};
    }

private:
    template <class Step> void moving(Step step) {
        const int before = memory_.takes();
        step();
        takenByMoves_ += memory_.takes() - before;
    }

    Memory memory_;
    std::vector<PriceBlock> blocks_;
    int takenByMoves_ = 0;
};
