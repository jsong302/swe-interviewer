#include "position.h"

void Position::trade(const Contract& contract, long long lots, long long price) {
    long long& held = lots_[&contract];
    held += lots;
    if (held == 0) {
        lots_.erase(&contract);
    }
    paid_ += lots * price;
}

long long Position::result() const {
    long long value = 0;
    for (const auto& [contract, held] : lots_) {
        value += held * contract->price;
    }
    return value - paid_;
}

long long Position::need(const Product& product) const {
    long long bought = 0;
    long long sold = 0;
    for (const auto& [contract, held] : lots_) {
        if (held > 0) {
            bought += held;
        } else {
            sold -= held;
        }
    }
    return product.need(bought, sold);
}
