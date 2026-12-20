// SPDX-License-Identifier: GPL-3.0-only
// RE-BRICKED. C++17 math operations used by the native engine.
// Vectors multiply matrices from the left. Translation is in row 3.
#pragma once

#include <cmath>
#include <type_traits>
#include <utility>

namespace island_math {

// A destination can be an array, a borrowed row pointer, or an engine vector.
// Finish every calculation before publishing its result, even for in-place calls.
template <class D, class F>
inline void write3(D&& dst, F component)
{
    using Element = std::remove_reference_t<decltype(dst[0])>;
    Element values[3];
    for (int i = 0; i < 3; ++i) values[i] = static_cast<Element>(component(i));
    for (int i = 0; i < 3; ++i) dst[i] = values[i];
}

template <int N, class D, class F>
inline void square(D&& dst, F entry)
{
    using Element = std::remove_reference_t<decltype(dst[0][0])>;
    Element values[N][N];
    for (int i = 0; i < N; ++i)
        for (int j = 0; j < N; ++j)
            values[i][j] = static_cast<Element>(entry(i, j));
    for (int i = 0; i < N; ++i)
        for (int j = 0; j < N; ++j)
            dst[i][j] = values[i][j];
}

template <int N, class A, class B>
inline auto distance2(const A& a, const B& b)
{
    // Promote integer screen coordinates before subtracting or squaring.
    using Raw = decltype(a[0] - b[0]);
    using T = std::conditional_t<std::is_integral_v<Raw>, double, Raw>;
    T sum = 0;
    for (int i = 0; i < N; ++i) {
        const T delta = T(a[i]) - T(b[i]);
        sum += delta * delta;
    }
    return sum;
}

template <int N, class V>
inline auto norm2(const V& a)
{
    using T = std::remove_cv_t<std::remove_reference_t<decltype(a[0])>>;
    const T origin[N]{};
    return distance2<N>(a, origin);
}

template <class V, class M>
inline auto rotated(const V& point, const M& mat, int column)
{
    return point[0] * mat[0][column] + point[1] * mat[1][column] + point[2] * mat[2][column];
}

} // namespace island_math

// Only the printf call sites require expansion into a variable argument list.
#define EXPAND3(point) (point)[0], (point)[1], (point)[2]
#define EXPAND4(point) EXPAND3(point), (point)[3]

template <class A, class B>
inline auto DISTSQRD2(const A& a, const B& b) { return island_math::distance2<2>(a, b); }
template <class A, class B>
inline auto DISTSQRD3(const A& a, const B& b) { return island_math::distance2<3>(a, b); }
template <class V>
inline auto NORMSQRD2(const V& a) { return island_math::norm2<2>(a); }
template <class V>
inline auto NORMSQRD3(const V& a) { return island_math::norm2<3>(a); }

template <class D, class S>
inline void SET3(D&& dst, const S& src)
{
    island_math::write3(dst, [&](int i) { return src[i]; });
}

template <class D, class S, class W>
inline void SET4from3(D&& dst, const S& src, W w)
{
    SET3(dst, src);
    dst[3] = static_cast<std::remove_reference_t<decltype(dst[3])>>(w);
}

template <class D, class T>
inline void FILLVEC3(D&& dst, T value)
{
    island_math::write3(dst, [value](int) { return value; });
}

template <class D>
inline void ZEROVEC3(D&& dst) { FILLVEC3(dst, 0); }

template <class D, class A, class B>
inline void VPV3(D&& dst, const A& a, const B& b)
{
    island_math::write3(dst, [&](int i) { return a[i] + b[i]; });
}

template <class D, class A, class B>
inline void VMV3(D&& dst, const A& a, const B& b)
{
    island_math::write3(dst, [&](int i) { return a[i] - b[i]; });
}

template <class D, class A, class B, class T>
inline void LERP3(D&& dst, const A& a, const B& b, T fraction)
{
    island_math::write3(dst, [&](int i) { return a[i] + (b[i] - a[i]) * fraction; });
}

template <class D, class V, class T>
inline void VXS3(D&& dst, const V& a, T factor)
{
    island_math::write3(dst, [&](int i) { return a[i] * factor; });
}

template <class D, class V, class T>
inline void VDS3(D&& dst, const V& a, T divisor)
{
    island_math::write3(dst, [&](int i) { return a[i] / divisor; });
}

template <class D, class A, class B>
inline void VXV3(D&& dst, const A& a, const B& b)
{
    island_math::write3(dst, [&](int i) {
        const int j = (i + 1) % 3;
        const int k = (i + 2) % 3;
        return a[j] * b[k] - a[k] * b[j];
    });
}

template <class D>
inline void IDENTMAT3(D&& dst)
{
    island_math::square<3>(dst, [](int i, int j) { return i == j; });
}

template <class D>
inline void IDENTMAT4(D&& dst)
{
    island_math::square<4>(dst, [](int i, int j) { return i == j; });
}

template <class D, class S>
inline void SETMAT4(D&& dst, const S& src)
{
    island_math::square<4>(dst, [&](int i, int j) { return src[i][j]; });
}

template <class D, class V, class M>
inline void VXM3(D&& dst, const V& v, const M& mat)
{
    island_math::write3(dst, [&](int i) { return island_math::rotated(v, mat, i); });
}

template <class D, class V, class M>
inline void V3XM4(D&& dst, const V& point, const M& mat)
{
    island_math::write3(dst, [&](int i) { return island_math::rotated(point, mat, i) + mat[3][i]; });
}

template <class D, class A, class B>
inline void MXM4(D&& dst, const A& a, const B& b)
{
    island_math::square<4>(dst, [&](int i, int j) {
        auto product = a[i][0] * b[0][j];
        for (int k = 1; k < 4; ++k) product += a[i][k] * b[k][j];
        return product;
    });
}

template <class D, class M>
inline void INVERTMAT4d(D&& dst, const M& mat)
{
    // Pivoted Gauss-Jordan elimination on [matrix | identity].
    // Degenerate transforms have no inverse. Fall back to neutral coordinates.
    double work[4][8]{};
    for (int i = 0; i < 4; ++i) {
        for (int j = 0; j < 4; ++j) work[i][j] = mat[i][j];
        work[i][i + 4] = 1;
    }
    for (int col = 0; col < 4; ++col) {
        int pivot = col;
        for (int i = col + 1; i < 4; ++i)
            if (std::abs(work[i][col]) > std::abs(work[pivot][col])) pivot = i;
        if (work[pivot][col] == 0) {
            IDENTMAT4(dst);
            return;
        }
        if (pivot != col) std::swap(work[pivot], work[col]);
        const double scale = work[col][col];
        for (double& v : work[col]) v /= scale;
        for (int i = 0; i < 4; ++i) {
            if (i == col) continue;
            const double factor = work[i][col];
            for (int j = 0; j < 8; ++j) work[i][j] -= factor * work[col][j];
        }
    }
    island_math::square<4>(dst, [&](int i, int j) { return work[i][j + 4]; });
}
