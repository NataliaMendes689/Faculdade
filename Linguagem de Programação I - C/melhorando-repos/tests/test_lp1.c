#include "lp1_toolkit.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

typedef struct {
    int key;
    int order;
} pair_t;

static int cmp_pair_by_key(const void *a, const void *b) {
    const pair_t *pa = (const pair_t *)a;
    const pair_t *pb = (const pair_t *)b;
    return (pa->key > pb->key) - (pa->key < pb->key);
}

static void test_bank_account(void) {
    assert(lp1_account_create(-1, 0) == NULL);
    assert(lp1_account_create(0, -1) == NULL);

    lp1_account *a = lp1_account_create(5000, 2000);
    lp1_account *b = lp1_account_create(1000, 0);
    assert(a != NULL && b != NULL);

    assert(lp1_account_deposit(a, 1500) == LP1_OK);
    assert(lp1_account_balance(a) == 6500);
    assert(lp1_account_deposit(a, 0) == LP1_ERR_INVALID_ARG);

    assert(lp1_account_withdraw(a, 8500) == LP1_OK);
    assert(lp1_account_balance(a) == -2000);
    assert(lp1_account_withdraw(a, 1) == LP1_ERR_INSUFFICIENT_FUNDS);

    assert(lp1_account_deposit(a, 5000) == LP1_OK);
    assert(lp1_account_transfer(a, b, 2500) == LP1_OK);
    assert(lp1_account_balance(a) == 500);
    assert(lp1_account_balance(b) == 3500);
    assert(lp1_account_transfer(a, a, 100) == LP1_ERR_INVALID_ARG);
    assert(lp1_account_ledger_count(a) == 5U);

    lp1_account_destroy(a);
    lp1_account_destroy(b);
}

static void test_crypto_and_strings(void) {
    char out[64];
    assert(lp1_caesar_cipher("Abc Xyz-9!", out, sizeof(out), 3) == LP1_OK);
    assert(strcmp(out, "Def Abc-9!") == 0);
    assert(lp1_caesar_cipher(out, out, sizeof(out), -29) == LP1_OK);
    assert(strcmp(out, "Abc Xyz-9!") == 0);
    assert(lp1_caesar_cipher("Hello", out, 4U, 1) == LP1_ERR_DIMENSION);

    assert(lp1_filter_failed_digit('5', "500500", out, sizeof(out)) == LP1_OK);
    assert(strcmp(out, "0") == 0);
    assert(lp1_filter_failed_digit('7', "712075", out, sizeof(out)) == LP1_OK);
    assert(strcmp(out, "1205") == 0);
    assert(lp1_filter_failed_digit('x', "123", out, sizeof(out)) == LP1_ERR_INVALID_ARG);

    char rev[] = "ponteiros";
    assert(lp1_reverse_inplace(rev) == LP1_OK);
    assert(strcmp(rev, "sorietnop") == 0);

    assert(lp1_count_words("  um   dois\t tres\nquatro ") == 4U);
    assert(lp1_count_words("    ") == 0U);
}

static void test_matrices_and_knight(void) {
    lp1_matrix *m = lp1_matrix_create(2U, 3U);
    assert(m != NULL);
    assert(lp1_matrix_set(m, 0U, 0U, 1) == LP1_OK);
    assert(lp1_matrix_set(m, 0U, 1U, 2) == LP1_OK);
    assert(lp1_matrix_set(m, 0U, 2U, 3) == LP1_OK);
    assert(lp1_matrix_set(m, 1U, 0U, 4) == LP1_OK);
    assert(lp1_matrix_set(m, 1U, 1U, 5) == LP1_OK);
    assert(lp1_matrix_set(m, 1U, 2U, 6) == LP1_OK);
    assert(lp1_matrix_set(m, 2U, 0U, 9) == LP1_ERR_DIMENSION);

    lp1_matrix *t = lp1_matrix_transpose(m);
    assert(t != NULL);
    int64_t val = 0;
    assert(lp1_matrix_get(t, 2U, 1U, &val) == LP1_OK && val == 6);

    lp1_matrix *prod = lp1_matrix_multiply(m, t);
    assert(prod != NULL);
    assert(lp1_matrix_get(prod, 0U, 0U, &val) == LP1_OK && val == 14);
    assert(lp1_matrix_get(prod, 0U, 1U, &val) == LP1_OK && val == 32);
    assert(lp1_matrix_get(prod, 1U, 1U, &val) == LP1_OK && val == 77);
    assert(lp1_matrix_multiply(m, m) == NULL);

    lp1_matrix_destroy(m);
    lp1_matrix_destroy(t);
    lp1_matrix_destroy(prod);

    assert(lp1_knight_legal_moves(0, 0) == 2U);
    assert(lp1_knight_legal_moves(3, 3) == 8U);
    assert(lp1_knight_legal_moves(8, 0) == 0U);
}

static void test_generic_mergesort_and_bsearch(void) {
    pair_t items[] = {
        {30, 1}, {10, 2}, {20, 3}, {10, 4}, {5, 5}, {20, 6}
    };
    size_t count = sizeof(items) / sizeof(items[0]);

    assert(lp1_mergesort(items, count, sizeof(pair_t), cmp_pair_by_key) == LP1_OK);
    assert(items[0].key == 5);
    assert(items[1].key == 10 && items[1].order == 2);
    assert(items[2].key == 10 && items[2].order == 4);
    assert(items[3].key == 20 && items[3].order == 3);
    assert(items[4].key == 20 && items[4].order == 6);
    assert(items[5].key == 30);

    size_t idx = 0U;
    pair_t target = {20, 0};
    assert(lp1_binary_search(items, count, sizeof(pair_t), &target, cmp_pair_by_key, &idx));
    assert(items[idx].key == 20);

    pair_t missing = {15, 0};
    assert(!lp1_binary_search(items, count, sizeof(pair_t), &missing, cmp_pair_by_key, &idx));
    assert(idx == 3U);
}

int main(void) {
    test_bank_account();
    test_crypto_and_strings();
    test_matrices_and_knight();
    test_generic_mergesort_and_bsearch();
    printf("All LP1 C17 tests passed.\n");
    return 0;
}
