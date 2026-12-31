#include <cstddef>
#include <deque>
#include <vector>

std::vector<long long> pauses(const std::vector<long long>& times, const std::vector<int>& prices, long long window, int limit,
                              long long cooldown) {
    std::deque<std::size_t> highs;  // positions in prices, from the highest price to the lowest
    std::deque<std::size_t> lows;   // positions in prices, from the lowest price to the highest

    // A price is out of reach once the one after it was already in force when the window opened.
    const auto dropExpired = [&times](std::deque<std::size_t>& extremes, long long opened) {
        while (!extremes.empty() && times[extremes.front() + 1] <= opened) extremes.pop_front();
    };

    std::vector<long long> paused;
    long long resumeAt = 0;
    for (std::size_t i = 0; i < times.size(); ++i) {
        const long long now = times[i];
        if (now < resumeAt) continue;

        dropExpired(highs, now - window);
        dropExpired(lows, now - window);
        while (!highs.empty() && prices[highs.back()] <= prices[i]) highs.pop_back();
        while (!lows.empty() && prices[lows.back()] >= prices[i]) lows.pop_back();
        highs.push_back(i);
        lows.push_back(i);

        if (prices[highs.front()] - prices[lows.front()] >= limit) {
            paused.push_back(now);
            highs.clear();
            lows.clear();
            resumeAt = now + cooldown;
        }
    }
    return paused;
}
