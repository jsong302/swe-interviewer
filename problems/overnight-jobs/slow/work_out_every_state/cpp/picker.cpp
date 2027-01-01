#include "picker.h"

#include <algorithm>

#include "status.h"

Job* Picker::choose() const {
    const auto found = std::ranges::find(jobs_.all(), State::Ready, stateOf);
    return found == jobs_.all().end() ? nullptr : &*found;
}
