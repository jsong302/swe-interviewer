#include "book.h"

void Book::on_update(const LevelUpdate& update) {
    if (sure_) {
        apply(update);
    } else {
        kept_.push_back(update);
    }
}

bool Book::on_snapshot(long long number, const std::vector<PriceAndSize>& bids, const std::vector<PriceAndSize>& asks) {
    if (sure_) return false;
    bids_.replace(bids);
    asks_.replace(asks);
    snapshot_number_ = number;
    sure_ = true;
    for (const LevelUpdate& update : kept_) apply(update);
    kept_.clear();
    return true;
}

Quote Book::quote() const {
    if (!sure_) return {.symbol = symbol_, .sure = false};
    return {.symbol = symbol_, .sure = true, .bid = bids_.best(), .ask = asks_.best()};
}

void Book::apply(const LevelUpdate& update) {
    if (update.number <= snapshot_number_) return;  // the snapshot had it
    (update.side == Side::bid ? bids_ : asks_).set(update.price, update.size);
}
