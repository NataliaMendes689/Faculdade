#include "lp1_toolkit.h"

#include <ctype.h>
#include <string.h>

lp1_status lp1_caesar_cipher(const char *src, char *dst, size_t dst_cap, int shift) {
    if (!src || !dst) {
        return LP1_ERR_NULL;
    }
    size_t len = strlen(src);
    if (dst_cap < len + 1U) {
        return LP1_ERR_DIMENSION;
    }

    int norm = shift % 26;
    if (norm < 0) {
        norm += 26;
    }

    for (size_t i = 0U; i < len; i++) {
        unsigned char ch = (unsigned char)src[i];
        if (ch >= 'A' && ch <= 'Z') {
            int offset = ((int)(ch - 'A') + norm) % 26;
            dst[i] = (char)('A' + offset);
        } else if (ch >= 'a' && ch <= 'z') {
            int offset = ((int)(ch - 'a') + norm) % 26;
            dst[i] = (char)('a' + offset);
        } else {
            dst[i] = src[i];
        }
    }
    dst[len] = '\0';
    return LP1_OK;
}

lp1_status lp1_filter_failed_digit(char failed_digit, const char *contract, char *dst, size_t dst_cap) {
    if (!contract || !dst) {
        return LP1_ERR_NULL;
    }
    if (!isdigit((unsigned char)failed_digit) || dst_cap < 2U) {
        return LP1_ERR_INVALID_ARG;
    }

    size_t write_idx = 0U;
    bool leading_zero = true;

    for (size_t i = 0U; contract[i] != '\0'; i++) {
        char ch = contract[i];
        if (!isdigit((unsigned char)ch)) {
            return LP1_ERR_INVALID_ARG;
        }
        if (ch == failed_digit) {
            continue;
        }
        if (leading_zero && ch == '0') {
            continue;
        }
        leading_zero = false;
        if (write_idx + 1U >= dst_cap) {
            return LP1_ERR_DIMENSION;
        }
        dst[write_idx++] = ch;
    }

    if (write_idx == 0U) {
        dst[write_idx++] = '0';
    }
    dst[write_idx] = '\0';
    return LP1_OK;
}

lp1_status lp1_reverse_inplace(char *buf) {
    if (!buf) {
        return LP1_ERR_NULL;
    }
    size_t len = strlen(buf);
    if (len < 2U) {
        return LP1_OK;
    }
    size_t left = 0U;
    size_t right = len - 1U;
    while (left < right) {
        char tmp = buf[left];
        buf[left] = buf[right];
        buf[right] = tmp;
        left++;
        right--;
    }
    return LP1_OK;
}

size_t lp1_count_words(const char *text) {
    if (!text) {
        return 0U;
    }
    size_t words = 0U;
    bool in_word = false;
    for (size_t i = 0U; text[i] != '\0'; i++) {
        if (isspace((unsigned char)text[i])) {
            in_word = false;
        } else if (!in_word) {
            in_word = true;
            words++;
        }
    }
    return words;
}
