#include "order_desk.h"

void OrderDesk::setLimit(const std::string& client, long long limit) {
    limits_.set(client, limit);
}

void OrderDesk::price(const std::string& symbol, long long price) {
    prices_.update(symbol, price);
}

std::string OrderDesk::submit(const std::string& id, const std::string& client, const std::string& symbol,
                              const std::string& side, long long qty) {
    if (!prices_.known(symbol)) return "NO_PRICE";
    const Order order{id, client, symbol, side == "BUY" ? Side::buy : Side::sell, qty};
    if (!limits_.allows(client, symbol, order.side, qty)) return "OVER_LIMIT";
    orders_.add(order);
    positions_.line(client, symbol).open(order.side, qty);
    journal_.write(client, "SUBMIT " + id + " " + side + " " + std::to_string(qty) + " " + symbol);
    return "ACCEPTED";
}

std::string OrderDesk::replace(const std::string& id, long long newQty) {
    Order* order = orders_.find(id);
    if (!order || order->state != State::working) return "NOT_WORKING";
    if (newQty <= order->filled) return "TOO_SMALL";
    const long long old = order->qty;
    const long long more = newQty - old;
    if (more > 0) {
        orders_.move_to_back(*order);
        if (!limits_.allows(order->client, order->symbol, order->side, more)) return "OVER_LIMIT";
    }
    order->qty = newQty;
    positions_.line(order->client, order->symbol).open(order->side, more);
    journal_.write(order->client, "REPLACE " + id + " " + std::to_string(old) + " " + std::to_string(newQty));
    return "ACCEPTED";
}

bool OrderDesk::cancel(const std::string& id) {
    Order* order = orders_.find(id);
    if (!order || order->state != State::working) return false;
    order->state = State::cancelling;
    orders_.not_working(*order);
    journal_.write(order->client, "CANCEL " + id);
    return true;
}

std::vector<std::string> OrderDesk::cancelAll(const std::string& client) {
    const std::vector<std::string> ids = working(client);
    for (const auto& id : ids) cancel(id);
    return ids;
}

bool OrderDesk::filled(const std::string& id, int number, long long qty) {
    Order* order = orders_.find(id);
    if (!order || order->state == State::done || !fills_.is_new(id, number)) return false;
    order->fill(qty);
    if (order->state == State::done) orders_.not_working(*order);
    positions_.line(order->client, order->symbol).fill(order->side, qty);
    journal_.write(order->client, "FILL " + id + " " + std::to_string(qty));
    return true;
}

bool OrderDesk::cancelled(const std::string& id) {
    Order* order = orders_.find(id);
    if (!order || order->state == State::done) return false;
    order->state = State::done;
    orders_.not_working(*order);
    positions_.line(order->client, order->symbol).open(order->side, -order->open());
    journal_.write(order->client, "CANCELLED " + id);
    return true;
}

std::vector<std::string> OrderDesk::working(const std::string& client) const {
    std::vector<std::string> ids;
    for (const Order* order : orders_.working(client)) ids.push_back(order->id);
    return ids;
}

long long OrderDesk::position(const std::string& client, const std::string& symbol) const {
    return positions_.get(client, symbol).held;
}

long long OrderDesk::exposure(const std::string& client) const {
    return exposure_.of(client);
}

std::vector<std::string> OrderDesk::journal(const std::string& client, int count) const {
    return journal_.latest(client, count);
}
