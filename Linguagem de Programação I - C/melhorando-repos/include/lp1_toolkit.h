#ifndef LP1_TOOLKIT_H
#define LP1_TOOLKIT_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef enum {
    LP1_OK = 0,
    LP1_ERR_NULL,
    LP1_ERR_INVALID_ARG,
    LP1_ERR_INSUFFICIENT_FUNDS,
    LP1_ERR_OVERFLOW,
    LP1_ERR_DIMENSION,
    LP1_ERR_ALLOC
} lp1_status;

/* --- Bank account (integer cents, opaque state, bounded ledger) --- */

typedef struct lp1_account lp1_account;

lp1_account *lp1_account_create(int64_t initial_cents, int64_t overdraft_limit_cents);
void lp1_account_destroy(lp1_account *acc);

lp1_status lp1_account_deposit(lp1_account *acc, int64_t amount_cents);
lp1_status lp1_account_withdraw(lp1_account *acc, int64_t amount_cents);
lp1_status lp1_account_transfer(lp1_account *from, lp1_account *to, int64_t amount_cents);
int64_t lp1_account_balance(const lp1_account *acc);
size_t lp1_account_ledger_count(const lp1_account *acc);

/* --- Strings & Ciphers (ASCII safe, zero buffer overflows) --- */

lp1_status lp1_caesar_cipher(const char *src, char *dst, size_t dst_cap, int shift);
lp1_status lp1_filter_failed_digit(char failed_digit, const char *contract, char *dst, size_t dst_cap);
lp1_status lp1_reverse_inplace(char *buf);
size_t lp1_count_words(const char *text);

/* --- Matrices & Chessboard moves (opaque dynamic arrays) --- */

typedef struct lp1_matrix lp1_matrix;

lp1_matrix *lp1_matrix_create(size_t rows, size_t cols);
void lp1_matrix_destroy(lp1_matrix *m);
lp1_status lp1_matrix_set(lp1_matrix *m, size_t row, size_t col, int64_t value);
lp1_status lp1_matrix_get(const lp1_matrix *m, size_t row, size_t col, int64_t *out);
lp1_matrix *lp1_matrix_transpose(const lp1_matrix *m);
lp1_matrix *lp1_matrix_multiply(const lp1_matrix *a, const lp1_matrix *b);
size_t lp1_knight_legal_moves(int row, int col);

/* --- Generic O(n log n) MergeSort & Binary Search --- */

typedef int (*lp1_cmp_fn)(const void *a, const void *b);

lp1_status lp1_mergesort(void *base, size_t count, size_t elem_size, lp1_cmp_fn cmp);
bool lp1_binary_search(
    const void *base,
    size_t count,
    size_t elem_size,
    const void *key,
    lp1_cmp_fn cmp,
    size_t *out_index
);

#endif
