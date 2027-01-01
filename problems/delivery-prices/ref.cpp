#include <algorithm>
#include <exception>
#include <optional>
#include <utility>
#include <vector>

/** The service was not reached, or did not answer. */
struct Unavailable : std::exception {};

struct Clock {
    long long now = 0;

    void sleep(long long ms) { now += ms; }
};

struct DeliveryService {
    const Clock& clock;
    std::vector<std::pair<long long, long long>> outages;
    std::vector<long long> asked{};

    long long price(long long grams) {
        asked.push_back(clock.now);
        for (const auto& [start, end] : outages) {
            if (start <= clock.now && clock.now < end) throw Unavailable();
        }
        return grams <= 20'000 ? 300 + grams / 10 : -1;
    }
};

struct Settings {
    int attempts;
    long long firstWait;
    int maxFailures;
    long long pause;
};

/** Asks the delivery service for prices. Tries again after a failure, and leaves the service alone while it is down. */
class PriceClient {
public:
    PriceClient(DeliveryService& service, Clock& clock, const Settings& settings)
        : service_(service), clock_(clock), settings_(settings) {}

    /** The price in cents, -1 if the parcel is too heavy, or nothing if there was no answer. */
    std::optional<long long> price(long long grams) {
        long long wait = settings_.firstWait;
        for (int attempt = 0; attempt < settings_.attempts; attempt++) {
            if (attempt > 0) {
                clock_.sleep(wait);
                wait *= 2;
            }
            try {
                return ask(grams);
            } catch (const Unavailable&) {
                // The next attempt may do better.
            }
        }
        return std::nullopt;
    }

private:
    long long ask(long long grams) {
        if (clock_.now < restUntil_) throw Unavailable();
        try {
            const long long answer = service_.price(grams);
            failures_ = 0;
            return answer;
        } catch (const Unavailable&) {
            failed();
            throw;
        }
    }

    void failed() {
        failures_++;
        if (failures_ >= settings_.maxFailures) restUntil_ = clock_.now + settings_.pause;
    }

    DeliveryService& service_;
    Clock& clock_;
    Settings settings_;
    int failures_ = 0;  // in a row
    long long restUntil_ = 0;
};

/** A test bench: the client with a clock and a service that follow a script. */
class Shop {
public:
    Shop(int attempts, long long firstWait, int maxFailures, long long pause, std::vector<std::pair<long long, long long>> outages)
        : service_{clock_, std::move(outages)}, client_(service_, clock_, {attempts, firstWait, maxFailures, pause}) {}

    std::optional<long long> price(long long at, long long grams) {
        clock_.now = std::max(clock_.now, at);
        return client_.price(grams);
    }

    std::vector<long long> asked() const { return service_.asked; }

private:
    Clock clock_;
    DeliveryService service_;
    PriceClient client_;
};
