#pragma once

#include <deque>
#include <vector>

#include "order.h"
#include "venue.h"

/// The venues within the order's limit, best price after fees first. Equal ones keep the order given.
std::vector<Venue*> bestFirst(const Order& order, std::deque<Venue>& venues);
