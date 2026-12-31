// Runs one C++ solution against cases: ./main job.json results.jsonl. The generated main.cpp includes this.
// Parameter types are read from the solution's own functions, so one JSON test drives every language.
#pragma once
#include <array>
#include <charconv>
#include <chrono>
#include <cmath>
#include <concepts>
#include <cstdint>
#include <cstdio>
#include <deque>
#include <fstream>
#include <functional>
#include <iostream>
#include <limits>
#include <list>
#include <map>
#include <memory>
#include <optional>
#include <set>
#include <span>
#include <sstream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <tuple>
#include <type_traits>
#include <typeinfo>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <variant>
#include <vector>
#if __has_include(<cxxabi.h>)
#include <cxxabi.h>
#endif

namespace swei {

struct Json {
    enum Kind { Null, Bool, Int, Real, Text, List, Object } kind = Null;
    bool b = false;
    long long i = 0;
    double d = 0;
    std::string s;
    std::vector<Json> a;
    std::vector<std::pair<std::string, Json>> o;
    const Json* get(std::string_view k) const {
        for (auto& [name, v] : o) if (name == k) return &v;
        return nullptr;
    }
};

struct Parser {
    const std::string& s;
    size_t i = 0;
    void ws() { while (i < s.size() && static_cast<unsigned char>(s[i]) <= ' ') i++; }
    Json value() {
        ws();
        Json v;
        char c = s.at(i);
        if (c == '{') {
            v.kind = Json::Object; i++; ws();
            if (s[i] == '}') { i++; return v; }
            while (true) { ws(); auto k = text(); ws(); i++; v.o.emplace_back(std::move(k), value()); ws(); if (s.at(i++) == '}') return v; }
        }
        if (c == '[') {
            v.kind = Json::List; i++; ws();
            if (s[i] == ']') { i++; return v; }
            while (true) { v.a.push_back(value()); ws(); if (s.at(i++) == ']') return v; }
        }
        if (c == '"') { v.kind = Json::Text; v.s = text(); return v; }
        if (c == 't') { v.kind = Json::Bool; v.b = true; i += 4; return v; }
        if (c == 'f') { v.kind = Json::Bool; i += 5; return v; }
        if (c == 'n') { i += 4; return v; }
        size_t j = i;
        while (i < s.size() && std::string_view("+-0123456789.eE").find(s[i]) != std::string_view::npos) i++;
        std::string n = s.substr(j, i - j);
        if (n.find_first_of(".eE") == std::string::npos) { v.kind = Json::Int; v.i = std::stoll(n); v.d = static_cast<double>(v.i); }
        else { v.kind = Json::Real; v.d = std::stod(n); }
        return v;
    }
    unsigned hex() { unsigned u = static_cast<unsigned>(std::stoul(s.substr(i, 4), nullptr, 16)); i += 4; return u; }
    std::string text() {
        std::string out; i++;
        while (true) {
            char c = s.at(i++);
            if (c == '"') return out;
            if (c != '\\') { out += c; continue; }
            c = s.at(i++);
            if (c == 'n') out += '\n'; else if (c == 't') out += '\t'; else if (c == 'r') out += '\r';
            else if (c == 'b') out += '\b'; else if (c == 'f') out += '\f';
            else if (c == 'u') {
                unsigned u = hex();
                if (u >= 0xD800 && u < 0xDC00 && s.compare(i, 2, "\\u") == 0) { i += 2; u = 0x10000 + ((u - 0xD800) << 10) + (hex() - 0xDC00); }
                if (u < 0x80) out += static_cast<char>(u);
                else if (u < 0x800) { out += static_cast<char>(0xC0 | u >> 6); out += static_cast<char>(0x80 | (u & 63)); }
                else if (u < 0x10000) { out += static_cast<char>(0xE0 | u >> 12); out += static_cast<char>(0x80 | (u >> 6 & 63)); out += static_cast<char>(0x80 | (u & 63)); }
                else { out += static_cast<char>(0xF0 | u >> 18); out += static_cast<char>(0x80 | (u >> 12 & 63)); out += static_cast<char>(0x80 | (u >> 6 & 63)); out += static_cast<char>(0x80 | (u & 63)); }
            } else out += c;
        }
    }
};

// Which kind of container a type is, without listing every one ---------------------------------
template <class T, template <class...> class C> inline constexpr bool is = false;
template <template <class...> class C, class... A> inline constexpr bool is<C<A...>, C> = true;
template <class T> concept Mapping = requires { typename T::mapped_type; typename T::key_type; };
template <class T> concept Range = requires(const T& t) { t.begin(); t.end(); typename T::value_type; };
template <class T> inline constexpr bool unsupported = false;

// JSON to a C++ value --------------------------------------------------------------------------
template <class T> T from(const Json& j);
template <class T, size_t... I> T tuple_from(const Json& j, std::index_sequence<I...>) { return T{from<std::tuple_element_t<I, T>>(j.a.at(I))...}; }
template <class T> T from(const Json& j) {
    if constexpr (is<T, std::optional>) { if (j.kind == Json::Null) return std::nullopt; return from<typename T::value_type>(j); }
    else if constexpr (std::same_as<T, bool>) return j.b;
    else if constexpr (std::same_as<T, char>) return j.s.at(0);
    else if constexpr (std::integral<T>) {
        if (j.kind != Json::Int || !std::in_range<T>(j.i)) throw std::invalid_argument("a test value does not fit your parameter type");
        return static_cast<T>(j.i);
    }
    else if constexpr (std::floating_point<T>) return static_cast<T>(j.d);
    else if constexpr (std::same_as<T, std::string>) return j.s;
    else if constexpr (is<T, std::pair> || is<T, std::tuple>) return tuple_from<T>(j, std::make_index_sequence<std::tuple_size_v<T>>{});
    else if constexpr (Mapping<T>) {
        T out;
        for (auto& [k, v] : j.o) {
            if constexpr (std::integral<typename T::key_type>) out.emplace(static_cast<typename T::key_type>(std::stoll(k)), from<typename T::mapped_type>(v));
            else out.emplace(k, from<typename T::mapped_type>(v));
        }
        return out;
    }
    else if constexpr (requires { std::tuple_size<T>::value; }) { T out{}; for (size_t k = 0; k < out.size(); k++) out[k] = from<typename T::value_type>(j.a.at(k)); return out; }
    else if constexpr (Range<T>) { T out; for (auto& x : j.a) out.insert(out.end(), from<typename T::value_type>(x)); return out; }
    else static_assert(unsupported<T>, "This parameter type is not supported. Use the types in the signature.");
}

// A C++ value to JSON --------------------------------------------------------------------------
inline void put(std::string& out, std::string_view s) {
    out += '"';
    for (char ch : s) {
        auto c = static_cast<unsigned char>(ch);
        if (c == '"' || c == '\\') { out += '\\'; out += ch; }
        else if (c < 32) { char b[8]; std::snprintf(b, sizeof b, "\\u%04x", c); out += b; }
        else out += ch;
    }
    out += '"';
}
template <class T> void to(std::string& out, const T& v) {
    if constexpr (std::same_as<T, std::nullopt_t> || std::same_as<T, std::monostate>) out += "null";
    else if constexpr (is<T, std::optional>) { if (v) to(out, *v); else out += "null"; }
    else if constexpr (std::same_as<T, bool>) out += v ? "true" : "false";
    else if constexpr (std::same_as<T, char>) put(out, std::string_view(&v, 1));
    else if constexpr (std::integral<T>) out += std::to_string(v);
    else if constexpr (std::floating_point<T>) {
        if (std::isnan(v)) out += "\"nan\"";
        else if (std::isinf(v)) out += v > 0 ? "\"inf\"" : "\"-inf\"";
        else { char b[40]; std::snprintf(b, sizeof b, "%.17g", static_cast<double>(v)); out += b; if (std::string_view(b).find_first_of(".e") == std::string_view::npos) out += ".0"; }
    }
    else if constexpr (std::convertible_to<T, std::string_view>) put(out, v);
    else if constexpr (is<T, std::variant>) std::visit([&](const auto& x) { to(out, x); }, v);
    else if constexpr (is<T, std::pair> || is<T, std::tuple>) {
        out += '['; bool first = true;
        std::apply([&](const auto&... x) { ((out += first ? "" : ",", first = false, to(out, x)), ...); }, v);
        out += ']';
    }
    else if constexpr (Mapping<T>) {
        out += '{'; bool first = true;
        for (auto& [k, x] : v) { if (!first) out += ','; first = false; if constexpr (std::integral<typename T::key_type>) put(out, std::to_string(k)); else put(out, k); out += ':'; to(out, x); }
        out += '}';
    }
    else if constexpr (Range<T>) { out += '['; bool first = true; for (const auto& x : v) { if (!first) out += ','; first = false; to(out, static_cast<const typename T::value_type&>(x)); } out += ']'; }
    else static_assert(unsupported<T>, "This return type is not supported. Use the types in the signature.");
}

// Calling ----------------------------------------------------------------------------------------
template <class P> struct Kept { using type = std::remove_cvref_t<P>; };  // what holds an argument until the call
template <> struct Kept<std::string_view> { using type = std::string; };
template <> struct Kept<const std::string_view&> { using type = std::string; };
template <class T> struct Kept<std::span<T>> { using type = std::vector<std::remove_const_t<T>>; };

using Call = std::function<void(std::string&)>;

template <class R, class F, class... P> Call ready(F f, const Json& args, std::string_view name) {
    if (args.a.size() != sizeof...(P))
        throw std::invalid_argument(std::string(name) + " must take " + std::to_string(args.a.size()) + (args.a.size() == 1 ? " parameter" : " parameters"));
    auto held = [&]<size_t... I>(std::index_sequence<I...>) {
        return std::make_shared<std::tuple<typename Kept<P>::type...>>(from<typename Kept<P>::type>(args.a[I])...);
    }(std::index_sequence_for<P...>{});
    return [f, held](std::string& out) {
        std::apply([&](auto&... x) {
            if constexpr (std::is_void_v<R>) { f(static_cast<P>(x)...); out += "null"; }
            else to(out, static_cast<const std::remove_cvref_t<R>&>(f(static_cast<P>(x)...)));
        }, *held);
    };
}
template <class R, class... P> Call wire(R (*f)(P...), const Json& args, std::string_view name) { return ready<R, decltype(f), P...>(f, args, name); }
#define SWEI_METHOD(QUAL)                                                                                                         \
    template <class T, class O, class R, class... P> Call wire(O& obj, R (T::*m)(P...) QUAL, const Json& args, std::string_view name) { \
        auto f = [&obj, m](P... x) -> R { return (obj.*m)(static_cast<P&&>(x)...); };                                               \
        return ready<R, decltype(f), P...>(f, args, name);                                                                        \
    }
SWEI_METHOD()
SWEI_METHOD(const)
SWEI_METHOD(noexcept)
SWEI_METHOD(const noexcept)
#undef SWEI_METHOD

using Clock = std::chrono::steady_clock;
inline Clock::duration spent{}, reading{};  // time in the constructor, and the part of it that was reading its arguments

/** Stands for one constructor argument and becomes whatever type the constructor asks for. */
template <class Self> struct Arg {
    const Json* j;
    template <class U> requires(!std::same_as<std::remove_cvref_t<U>, Self>) operator U() const {
        const auto t = Clock::now();
        auto x = from<std::remove_cvref_t<U>>(*j);
        reading += Clock::now() - t;
        return x;
    }
};
template <class T, size_t N> std::unique_ptr<T> make(const Json& init) {
    return [&]<size_t... I>(std::index_sequence<I...>) -> std::unique_ptr<T> {
        if constexpr (requires { new T(Arg<T>{&init.a[I]}...); }) {
            const auto t = Clock::now();
            reading = {};
            std::unique_ptr<T> made(new T(Arg<T>{&init.a[I]}...));
            spent = Clock::now() - t - reading;
            return made;
        }
        else throw std::invalid_argument("your class needs a public constructor with " + std::to_string(N) + (N == 1 ? " parameter" : " parameters"));
    }(std::make_index_sequence<N>{});
}

inline std::string named(const std::type_info& t) {
#if __has_include(<cxxabi.h>)
    int bad = 0;
    std::unique_ptr<char, void (*)(void*)> s(abi::__cxa_demangle(t.name(), nullptr, nullptr, &bad), std::free);
    if (!bad) return s.get();
#endif
    return t.name();
}

/** Prepares every call first, so that only the solution's own work is timed. */
using Prepare = std::function<std::vector<Call>(const Json&)>;

inline int run(int argc, char** argv, const Prepare& prepare) {
    if (argc < 3) return 2;
    std::ifstream in(argv[1], std::ios::binary);
    std::stringstream all;
    all << in.rdbuf();
    const std::string text = all.str();
    const Json job = Parser{text}.value();
    std::ofstream out(argv[2], std::ios::binary);
    const char* log = "stdout.txt";  // printf and std::cout both end up here
    if (!std::freopen(log, "wb", stdout)) return 2;
    std::streamoff seen = 0;
    for (const Json& c : job.get("cases")->a) {
        std::string got, error;
        auto t0 = std::chrono::steady_clock::now(), t1 = t0;
        try {
            const bool many = c.get("calls") != nullptr;
            spent = {};
            auto calls = prepare(c);
            if (many) got += '[';
            t0 = std::chrono::steady_clock::now() - spent;
            for (size_t k = 0; k < calls.size(); k++) { if (k) got += ','; calls[k](got); }
            t1 = std::chrono::steady_clock::now();
            if (many) got += ']';
        }
        catch (const std::exception& e) { t1 = std::chrono::steady_clock::now(); error = named(typeid(e)) + ": " + e.what(); }
        catch (...) { t1 = std::chrono::steady_clock::now(); error = "Your code threw something that is not a std::exception."; }
        std::string rec = "{";
        if (error.empty()) rec += "\"got\":" + got; else { rec += "\"error\":"; put(rec, error); }
        rec += ",\"ms\":" + std::to_string(std::chrono::duration<double, std::milli>(t1 - t0).count()) + ",\"stdout\":";
        std::cout.flush();
        std::fflush(stdout);
        std::ifstream said(log, std::ios::binary);
        said.seekg(0, std::ios::end);
        const std::streamoff size = said.tellg();
        std::string printed(static_cast<size_t>(std::min<std::streamoff>(2000, size - seen)), '\0');
        said.seekg(seen);
        said.read(printed.data(), static_cast<std::streamsize>(printed.size()));
        seen = size;
        put(rec, printed);
        out << rec << "}\n" << std::flush;
    }
    return 0;
}
}  // namespace swei
