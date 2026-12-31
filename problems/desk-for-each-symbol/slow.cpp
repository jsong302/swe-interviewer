// stage: 1
// Tries every live rule for every question.
#include <algorithm>
#include <sstream>
#include <string>
#include <vector>

std::vector<std::string> desks(const std::vector<std::string>& lines) {
    struct Rule {
        std::string id, start, desk;
        bool star;
    };
    std::vector<Rule> live;
    std::vector<std::string> answers;
    for (const std::string& line : lines) {
        std::istringstream words(line);
        std::string action, name, pattern, desk;
        words >> action >> name >> pattern >> desk;
        if (action == "ADD") {
            const bool star = pattern.back() == '*';
            if (star) pattern.pop_back();
            live.push_back({name, pattern, desk, star});
        } else if (action == "REMOVE") {
            live.erase(std::find_if(live.begin(), live.end(), [&](const Rule& rule) { return rule.id == name; }));
        } else {
            int best = -1;
            std::string answer = "-";
            for (const Rule& rule : live) {
                if (rule.star ? !name.starts_with(rule.start) : name != rule.start) continue;
                const int rank = rule.star ? static_cast<int>(rule.start.size()) : 1000;
                if (rank >= best) {
                    best = rank;
                    answer = rule.desk;
                }
            }
            answers.push_back(answer);
        }
    }
    return answers;
}
