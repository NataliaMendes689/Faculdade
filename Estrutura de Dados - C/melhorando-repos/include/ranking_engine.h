#ifndef RANKING_ENGINE_H
#define RANKING_ENGINE_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define RE_NAME_MAX 64U

typedef struct {
    int year;
    int month;
    int day;
} re_date;

typedef struct {
    char name[RE_NAME_MAX];
    int64_t score;
    re_date achieved_at;
} re_entry;

typedef enum {
    RE_OK_INSERTED = 0,
    RE_OK_UPDATED,
    RE_OK_REPLACED_WORST,
    RE_OK_REMOVED,
    RE_REJECTED_BELOW_THRESHOLD,
    RE_NOT_FOUND,
    RE_ERR_NULL,
    RE_ERR_INVALID_NAME,
    RE_ERR_INVALID_DATE,
    RE_ERR_ALLOC
} re_status;

typedef struct ranking_engine ranking_engine;

bool re_date_is_valid(re_date d);

ranking_engine *re_create(size_t capacity);
void re_destroy(ranking_engine *re);

size_t re_size(const ranking_engine *re);
size_t re_capacity(const ranking_engine *re);
size_t re_hash_table_capacity(const ranking_engine *re);

re_status re_upsert(ranking_engine *re, const char *name, int64_t score, re_date date);
re_status re_find(const ranking_engine *re, const char *name, re_entry *out_entry);
re_status re_remove(ranking_engine *re, const char *name);
bool re_peek_worst(const ranking_engine *re, re_entry *out_entry);
size_t re_snapshot_desc(const ranking_engine *re, re_entry *out_entries, size_t max_entries);

#endif
