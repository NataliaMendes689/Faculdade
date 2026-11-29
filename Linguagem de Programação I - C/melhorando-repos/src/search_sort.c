#include "lp1_toolkit.h"

#include <stdlib.h>
#include <string.h>

static void merge_ranges(
    unsigned char *arr,
    unsigned char *scratch,
    size_t left,
    size_t mid,
    size_t right,
    size_t elem_size,
    lp1_cmp_fn cmp
) {
    size_t i = left;
    size_t j = mid;
    size_t k = 0U;

    while (i < mid && j < right) {
        const void *pa = arr + i * elem_size;
        const void *pb = arr + j * elem_size;
        if (cmp(pa, pb) <= 0) {
            memcpy(scratch + k * elem_size, pa, elem_size);
            i++;
        } else {
            memcpy(scratch + k * elem_size, pb, elem_size);
            j++;
        }
        k++;
    }
    while (i < mid) {
        memcpy(scratch + k * elem_size, arr + i * elem_size, elem_size);
        i++;
        k++;
    }
    while (j < right) {
        memcpy(scratch + k * elem_size, arr + j * elem_size, elem_size);
        j++;
        k++;
    }
    memcpy(arr + left * elem_size, scratch, k * elem_size);
}

static void mergesort_rec(
    unsigned char *arr,
    unsigned char *scratch,
    size_t left,
    size_t right,
    size_t elem_size,
    lp1_cmp_fn cmp
) {
    if (right - left <= 1U) {
        return;
    }
    size_t mid = left + (right - left) / 2U;
    mergesort_rec(arr, scratch, left, mid, elem_size, cmp);
    mergesort_rec(arr, scratch, mid, right, elem_size, cmp);
    merge_ranges(arr, scratch, left, mid, right, elem_size, cmp);
}

lp1_status lp1_mergesort(void *base, size_t count, size_t elem_size, lp1_cmp_fn cmp) {
    if (!base || !cmp) {
        return LP1_ERR_NULL;
    }
    if (elem_size == 0U) {
        return LP1_ERR_INVALID_ARG;
    }
    if (count < 2U) {
        return LP1_OK;
    }
    if (count > SIZE_MAX / elem_size) {
        return LP1_ERR_OVERFLOW;
    }
    unsigned char *scratch = malloc(count * elem_size);
    if (!scratch) {
        return LP1_ERR_ALLOC;
    }
    mergesort_rec((unsigned char *)base, scratch, 0U, count, elem_size, cmp);
    free(scratch);
    return LP1_OK;
}

bool lp1_binary_search(
    const void *base,
    size_t count,
    size_t elem_size,
    const void *key,
    lp1_cmp_fn cmp,
    size_t *out_index
) {
    if (!base || !key || !cmp || elem_size == 0U) {
        if (out_index) {
            *out_index = 0U;
        }
        return false;
    }

    const unsigned char *bytes = (const unsigned char *)base;
    size_t lo = 0U;
    size_t hi = count;

    while (lo < hi) {
        size_t mid = lo + (hi - lo) / 2U;
        int order = cmp(bytes + mid * elem_size, key);
        if (order < 0) {
            lo = mid + 1U;
        } else if (order > 0) {
            hi = mid;
        } else {
            if (out_index) {
                *out_index = mid;
            }
            return true;
        }
    }
    if (out_index) {
        *out_index = lo;
    }
    return false;
}
