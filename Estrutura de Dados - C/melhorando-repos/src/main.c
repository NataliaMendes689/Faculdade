#include "ranking_engine.h"

#include <stdio.h>

int main(void) {
    ranking_engine *re = re_create(3U);
    if (!re) {
        return 1;
    }

    (void)re_upsert(re, "Alucard", 1800, (re_date){2026, 10, 12});
    (void)re_upsert(re, "Richter", 1500, (re_date){2026, 10, 13});
    (void)re_upsert(re, "Shanoa", 2100, (re_date){2026, 10, 14});
    (void)re_upsert(re, "Soma", 2400, (re_date){2026, 11, 1});
    (void)re_upsert(re, "Richter", 2600, (re_date){2026, 11, 2});

    re_entry top[3];
    size_t n = re_snapshot_desc(re, top, 3U);
    printf("Top-%zu Leaderboard (Indexed Hash+Heap):\n", n);
    for (size_t i = 0U; i < n; i++) {
        printf("#%zu %-12s %lld (%04d-%02d-%02d)\n",
               i + 1U,
               top[i].name,
               (long long)top[i].score,
               top[i].achieved_at.year,
               top[i].achieved_at.month,
               top[i].achieved_at.day);
    }

    re_destroy(re);
    return 0;
}
