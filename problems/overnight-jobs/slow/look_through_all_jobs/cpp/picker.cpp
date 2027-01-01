#include "picker.h"

Job* Picker::choose() const {
    return status_.firstReady();
}
