#include "ranking_engine.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

static void test_dates_and_validation(void) {
    assert(re_date_is_valid((re_date){2024, 2, 29}));
    assert(!re_date_is_valid((re_date){2023, 2, 29}));
    assert(re_date_is_valid((re_date){2000, 2, 29}));
    assert(!re_date_is_valid((re_date){1900, 2, 29}));
    assert(!re_date_is_valid((re_date){2026, 13, 1}));

    ranking_engine *re = re_create(3U);
    assert(re != NULL);
    assert(re_upsert(re, "   ", 100, (re_date){2026, 1, 1}) == RE_ERR_INVALID_NAME);
    assert(re_upsert(re, "Alucard", 100, (re_date){2023, 2, 29}) == RE_ERR_INVALID_DATE);
    re_destroy(re);
}

static void test_indexed_upsert_lookup_remove(void) {
    ranking_engine *re = re_create(3U);
    assert(re != NULL);

    re_date d1 = {2026, 5, 10};
    re_date d2 = {2026, 5, 11};
    assert(re_upsert(re, "Alucard", 1000, d1) == RE_OK_INSERTED);
    assert(re_upsert(re, "Richter", 900, d1) == RE_OK_INSERTED);
    assert(re_upsert(re, "Shanoa", 1200, d1) == RE_OK_INSERTED);

    /* Reject below current worst (900) */
    assert(re_upsert(re, "Maria", 850, d1) == RE_REJECTED_BELOW_THRESHOLD);

    /* Evict worst (Richter 900) */
    assert(re_upsert(re, "Soma", 1500, d2) == RE_OK_REPLACED_WORST);
    re_entry found;
    assert(re_find(re, "Richter", &found) == RE_NOT_FOUND);

    /* O(1) score update in place */
    assert(re_upsert(re, "Alucard", 2000, d2) == RE_OK_UPDATED);
    assert(re_find(re, "Alucard", &found) == RE_OK_UPDATED);
    assert(found.score == 2000);

    re_entry worst;
    assert(re_peek_worst(re, &worst));
    assert(strcmp(worst.name, "Shanoa") == 0);

    /* Remove middle/root and verify index sync */
    assert(re_remove(re, "Shanoa") == RE_OK_REMOVED);
    assert(re_size(re) == 2U);
    assert(re_remove(re, "Shanoa") == RE_NOT_FOUND);

    re_entry snap[3];
    size_t count = re_snapshot_desc(re, snap, 3U);
    assert(count == 2U);
    assert(strcmp(snap[0].name, "Alucard") == 0);
    assert(strcmp(snap[1].name, "Soma") == 0);

    re_destroy(re);
}

static void test_tiebreak_and_stress_rehash(void) {
    ranking_engine *re = re_create(20U);
    assert(re != NULL);

    for (int i = 1; i <= 1000; i++) {
        char name[32];
        snprintf(name, sizeof(name), "Player_%04d", i);
        re_date d = {2026, (i % 12) + 1, (i % 28) + 1};
        re_status st = re_upsert(re, name, (int64_t)i * 10, d);
        if (i <= 20) {
            assert(st == RE_OK_INSERTED);
        } else {
            assert(st == RE_OK_REPLACED_WORST);
        }
    }

    assert(re_size(re) == 20U);
    re_entry top[20];
    size_t n = re_snapshot_desc(re, top, 20U);
    assert(n == 20U);
    assert(top[0].score == 10000);
    assert(strcmp(top[0].name, "Player_1000") == 0);
    assert(top[19].score == 9810);
    assert(strcmp(top[19].name, "Player_0981") == 0);

    for (int i = 981; i <= 990; i++) {
        char name[32];
        snprintf(name, sizeof(name), "Player_%04d", i);
        assert(re_remove(re, name) == RE_OK_REMOVED);
    }
    assert(re_size(re) == 10U);
    re_destroy(re);
}

int main(void) {
    test_dates_and_validation();
    test_indexed_upsert_lookup_remove();
    test_tiebreak_and_stress_rehash();
    printf("All Ranking Engine Top-K tests passed.\n");
    return 0;
}
