#include "picker.h"

#include <algorithm>

#include "status.h"

namespace {

bool mayStart(const Job& job) {
    if (job.isRunning || isValid(job)) {
        return false;
    }
    return std::ranges::all_of(job.needs, [](const Job* need) { return need->outcome == Outcome::Success; });
}

}  // namespace

Job* Picker::choose() const {
    const auto found = std::ranges::find_if(jobs_.all(), mayStart);
    return found == jobs_.all().end() ? nullptr : &*found;
}
