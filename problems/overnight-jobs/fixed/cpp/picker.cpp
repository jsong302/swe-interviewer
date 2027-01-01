#include "picker.h"

Job* Picker::choose() const {
    const auto& ready = status_.in(State::Ready);
    return ready.empty() ? nullptr : *ready.begin();
}
