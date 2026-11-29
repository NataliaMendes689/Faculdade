#include "lp1_toolkit.h"

#include <stdio.h>

static int cmp_int64(const void *a, const void *b) {
    int64_t va = *(const int64_t *)a;
    int64_t vb = *(const int64_t *)b;
    return (va > vb) - (va < vb);
}

int main(void) {
    lp1_account *checking = lp1_account_create(100000, 50000);
    lp1_account *savings = lp1_account_create(25000, 0);
    if (checking && savings) {
        (void)lp1_account_transfer(checking, savings, 35000);
        printf("Balances -> checking: %lld cents, savings: %lld cents\n",
               (long long)lp1_account_balance(checking),
               (long long)lp1_account_balance(savings));
    }
    lp1_account_destroy(checking);
    lp1_account_destroy(savings);

    char cipher[64];
    if (lp1_caesar_cipher("Faculdade 2026!", cipher, sizeof(cipher), 3) == LP1_OK) {
        printf("Caesar(+3): %s (words=%zu)\n", cipher, lp1_count_words(cipher));
    }

    int64_t nums[] = {42, 7, 19, 3, 91, 15};
    size_t n = sizeof(nums) / sizeof(nums[0]);
    if (lp1_mergesort(nums, n, sizeof(nums[0]), cmp_int64) == LP1_OK) {
        int64_t target = 19;
        size_t pos = 0U;
        bool found = lp1_binary_search(nums, n, sizeof(nums[0]), &target, cmp_int64, &pos);
        printf("Binary search %lld -> found=%d, index=%zu\n",
               (long long)target, found ? 1 : 0, pos);
    }

    printf("Knight moves from center (3,3): %zu, corner (0,0): %zu\n",
           lp1_knight_legal_moves(3, 3), lp1_knight_legal_moves(0, 0));
    return 0;
}
