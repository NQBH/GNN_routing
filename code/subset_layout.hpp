#ifndef ROUTE_LAB_SUBSET_LAYOUT_HPP
#define ROUTE_LAB_SUBSET_LAYOUT_HPP

#include <cstddef>
#include <cstdint>
#include <limits>
#include <string_view>

#if __cplusplus <= 202302L || !defined(__cpp_static_assert) || __cpp_static_assert < 202306L
#error "The subset solver needs C++26 mode and P2741R3 static_assert messages."
#endif

namespace routing {
using Mask = std::uint32_t;

// Every bit is a customer, never the depot. count = 2^n must itself fit.
consteval std::string_view layout_error(unsigned n) {
    if (n == 0)
        return "a subset layout needs at least one customer";
    if (n >= std::numeric_limits<Mask>::digits)
        return "subset count is not representable in the mask type";
    if (n >= std::numeric_limits<std::size_t>::digits
        || (std::size_t{1} << n) > std::numeric_limits<std::size_t>::max() / (n+1))
        return "the DP table length is not representable in size_t";
    return {};
}

template<unsigned Limit> struct SubsetLayout {
    static constexpr auto diagnostic = layout_error(Limit);
    static_assert(diagnostic.empty(), diagnostic); // C++26: computed message
    static constexpr unsigned limit = Limit;

    // Pre: 1 <= n <= Limit, 1 <= j <= n; width=n+1, i<=n, S<2^n.
    static constexpr Mask count(unsigned n) { return Mask{1} << n; }
    static constexpr Mask bit(unsigned j) { return Mask{1} << (j-1); }
    static constexpr std::size_t index(Mask S, unsigned i, unsigned width) {
        return static_cast<std::size_t>(S)*width + i;
    }
};
} // namespace routing
#endif
