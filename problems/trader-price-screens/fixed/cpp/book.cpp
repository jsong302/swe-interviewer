#include "book.h"

void Book::on_message(const Message& message) {
    if (sure_) {
        apply(message);
    } else {
        kept_.push_back(message);
    }
}

bool Book::on_snapshot(long long number, const std::vector<PriceAndSize>& bids, const std::vector<PriceAndSize>& asks) {
    if (sure_) return false;
    bids_.replace(bids);
    asks_.replace(asks);
    snapshot_number_ = number;
    sure_ = true;
    for (const Message& message : kept_) apply(message);
    kept_.clear();
    return true;
}

Quote Book::quote() const {
    if (!sure_) return {.symbol = symbol_, .sure = false};
    return {.symbol = symbol_, .sure = true, .bid = bids_.best(), .ask = asks_.best()};
}

void Book::apply(const Message& message) {
    if (number_of(message) <= snapshot_number_) return;  // the snapshot had it
    if (const auto* update = std::get_if<LevelUpdate>(&message)) {
        (update->side == Side::bid ? bids_ : asks_).set(update->price, update->size);
    } else {
        bids_.clear();
        asks_.clear();
    }
}
