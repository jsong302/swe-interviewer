#include <algorithm>
#include <cstddef>
#include <iterator>
#include <string>
#include <unordered_map>
#include <vector>

struct Advert {
    long long price;
    long long number;  // 1, 2, 3, ... in the order the adverts were added
    std::string id;
};

/** What one request returns: the adverts, and the cursor to send for the page after them. */
struct Page {
    std::vector<Advert> adverts;
    std::string cursor;
};

/** The adverts that are online, cheapest first. Those with the same price are in the order they were added. */
class AdvertList {
public:
    bool add(const std::string& id, long long price) {
        if (byId_.contains(id)) return false;
        const Advert advert{price, ++added_, id};
        adverts_.insert(firstAfter(price, advert.number), advert);
        byId_.emplace(id, advert);
        return true;
    }

    bool remove(const std::string& id) {
        const auto found = byId_.find(id);
        if (found == byId_.end()) return false;
        adverts_.erase(std::prev(firstAfter(found->second.price, found->second.number)));
        byId_.erase(found);
        return true;
    }

    /** Up to `size` adverts after the cursor. */
    Page page(const std::string& cursor, int size) const {
        const auto start = cursor.empty() ? adverts_.begin() : after(cursor);
        const auto count = std::min<std::ptrdiff_t>(size, adverts_.end() - start);
        Page page{{start, start + count}, cursor};
        if (!page.adverts.empty()) {
            const Advert& last = page.adverts.back();
            page.cursor = std::to_string(last.price) + ":" + last.id;
        }
        return page;
    }

private:
    std::vector<Advert>::const_iterator after(const std::string& cursor) const {
        const std::size_t colon = cursor.find(':');
        const long long price = std::stoll(cursor.substr(0, colon));
        const std::string id = cursor.substr(colon + 1);
        auto place = std::ranges::lower_bound(adverts_, price, {}, &Advert::price);
        while (place != adverts_.end() && place->price == price) {
            if ((place++)->id == id) break;
        }
        return place;
    }

    /** The first advert that comes after this place in the order. */
    std::vector<Advert>::const_iterator firstAfter(long long price, long long number) const {
        return std::ranges::partition_point(adverts_, [&](const Advert& advert) {
            return advert.price < price || (advert.price == price && advert.number <= number);
        });
    }

    std::vector<Advert> adverts_;
    std::unordered_map<std::string, Advert> byId_;
    long long added_ = 0;
};

/** A test bench: the list and its readers. Each reader sends back the cursor that came with the page before. */
class Site {
public:
    bool add(const std::string& id, long long price) { return list_.add(id, price); }

    bool remove(const std::string& id) { return list_.remove(id); }

    std::vector<std::string> nextPage(const std::string& reader, int size) {
        std::string& cursor = cursors_[reader];
        const Page page = list_.page(cursor, size);
        cursor = page.cursor;
        std::vector<std::string> ids;
        for (const Advert& advert : page.adverts) ids.push_back(advert.id);
        return ids;
    }

private:
    AdvertList list_;
    std::unordered_map<std::string, std::string> cursors_;  // reader -> cursor
};
