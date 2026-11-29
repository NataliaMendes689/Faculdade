#include "ranking_engine.h"

#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum {
    SLOT_EMPTY = 0,
    SLOT_OCCUPIED = 1,
    SLOT_TOMBSTONE = 2
};

typedef struct {
    char key[RE_NAME_MAX];
    size_t heap_index;
    uint8_t state;
} ht_slot;

struct ranking_engine {
    re_entry *heap;
    size_t size;
    size_t capacity;
    ht_slot *table;
    size_t ht_cap;
    size_t ht_count;
    size_t ht_tombstones;
};

static bool is_leap_year(int year) {
    return (year % 4 == 0 && year % 100 != 0) || (year % 400 == 0);
}

bool re_date_is_valid(re_date d) {
    static const int days_in_month[12] = {
        31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31
    };
    if (d.year < 1970 || d.year > 9999 || d.month < 1 || d.month > 12) {
        return false;
    }
    int max_day = days_in_month[d.month - 1];
    if (d.month == 2 && is_leap_year(d.year)) {
        max_day = 29;
    }
    return d.day >= 1 && d.day <= max_day;
}

static bool has_non_space(const char *s) {
    for (size_t i = 0U; s[i] != '\0'; i++) {
        if (!isspace((unsigned char)s[i])) {
            return true;
        }
    }
    return false;
}

static int compare_dates(re_date a, re_date b) {
    if (a.year != b.year) {
        return (a.year > b.year) - (a.year < b.year);
    }
    if (a.month != b.month) {
        return (a.month > b.month) - (a.month < b.month);
    }
    return (a.day > b.day) - (a.day < b.day);
}

/* Returns < 0 if a is strictly worse than b (min-heap root is worst). */
static int entry_cmp(const re_entry *a, const re_entry *b) {
    if (a->score != b->score) {
        return (a->score > b->score) - (a->score < b->score);
    }
    int date_order = compare_dates(a->achieved_at, b->achieved_at);
    if (date_order != 0) {
        /* Earlier date wins ties */
        return -date_order;
    }
    int name_order = strcmp(a->name, b->name);
    /* Lexicographically smaller name wins final tie */
    return -((name_order > 0) - (name_order < 0));
}

static int snapshot_desc_cmp(const void *pa, const void *pb) {
    const re_entry *a = (const re_entry *)pa;
    const re_entry *b = (const re_entry *)pb;
    return -entry_cmp(a, b);
}

static uint64_t fnv1a_hash(const char *s) {
    uint64_t h = 14695981039346656037ULL;
    for (size_t i = 0U; s[i] != '\0'; i++) {
        h ^= (uint64_t)(unsigned char)s[i];
        h *= 1099511628211ULL;
    }
    return h;
}

static bool ht_find_slot(const ranking_engine *re, const char *key, size_t *out_slot) {
    size_t mask = re->ht_cap - 1U;
    size_t idx = (size_t)(fnv1a_hash(key) & mask);

    for (size_t step = 0U; step < re->ht_cap; step++) {
        const ht_slot *slot = &re->table[idx];
        if (slot->state == SLOT_EMPTY) {
            return false;
        }
        if (slot->state == SLOT_OCCUPIED && strcmp(slot->key, key) == 0) {
            *out_slot = idx;
            return true;
        }
        idx = (idx + 1U) & mask;
    }
    return false;
}

static bool ht_rehash(ranking_engine *re, size_t new_cap) {
    ht_slot *new_table = calloc(new_cap, sizeof(*new_table));
    if (!new_table) {
        return false;
    }
    size_t mask = new_cap - 1U;
    for (size_t i = 0U; i < re->ht_cap; i++) {
        if (re->table[i].state == SLOT_OCCUPIED) {
            size_t idx = (size_t)(fnv1a_hash(re->table[i].key) & mask);
            while (new_table[idx].state == SLOT_OCCUPIED) {
                idx = (idx + 1U) & mask;
            }
            new_table[idx] = re->table[i];
        }
    }
    free(re->table);
    re->table = new_table;
    re->ht_cap = new_cap;
    re->ht_tombstones = 0U;
    return true;
}

static bool ht_upsert_index(ranking_engine *re, const char *key, size_t heap_index) {
    if ((re->ht_count + re->ht_tombstones + 1U) * 10U >= re->ht_cap * 7U) {
        size_t target_cap = (re->ht_count * 2U >= re->ht_cap) ? re->ht_cap * 2U : re->ht_cap;
        if (!ht_rehash(re, target_cap)) {
            return false;
        }
    }

    size_t mask = re->ht_cap - 1U;
    size_t idx = (size_t)(fnv1a_hash(key) & mask);
    size_t first_tombstone = SIZE_MAX;

    for (size_t step = 0U; step < re->ht_cap; step++) {
        ht_slot *slot = &re->table[idx];
        if (slot->state == SLOT_EMPTY) {
            size_t dest = (first_tombstone != SIZE_MAX) ? first_tombstone : idx;
            if (re->table[dest].state == SLOT_TOMBSTONE) {
                re->ht_tombstones--;
            }
            snprintf(re->table[dest].key, RE_NAME_MAX, "%s", key);
            re->table[dest].heap_index = heap_index;
            re->table[dest].state = SLOT_OCCUPIED;
            re->ht_count++;
            return true;
        }
        if (slot->state == SLOT_TOMBSTONE) {
            if (first_tombstone == SIZE_MAX) {
                first_tombstone = idx;
            }
        } else if (strcmp(slot->key, key) == 0) {
            slot->heap_index = heap_index;
            return true;
        }
        idx = (idx + 1U) & mask;
    }
    return false;
}

static void ht_remove_key(ranking_engine *re, const char *key) {
    size_t slot_idx = 0U;
    if (ht_find_slot(re, key, &slot_idx)) {
        re->table[slot_idx].state = SLOT_TOMBSTONE;
        re->table[slot_idx].heap_index = 0U;
        re->ht_count--;
        re->ht_tombstones++;
    }
}

static void swap_heap_nodes(ranking_engine *re, size_t i, size_t j) {
    if (i == j) {
        return;
    }
    re_entry tmp = re->heap[i];
    re->heap[i] = re->heap[j];
    re->heap[j] = tmp;

    (void)ht_upsert_index(re, re->heap[i].name, i);
    (void)ht_upsert_index(re, re->heap[j].name, j);
}

static void sift_up(ranking_engine *re, size_t idx) {
    while (idx > 0U) {
        size_t parent = (idx - 1U) / 2U;
        if (entry_cmp(&re->heap[idx], &re->heap[parent]) < 0) {
            swap_heap_nodes(re, idx, parent);
            idx = parent;
        } else {
            break;
        }
    }
}

static void sift_down(ranking_engine *re, size_t idx) {
    for (;;) {
        size_t left = idx * 2U + 1U;
        size_t right = left + 1U;
        size_t smallest = idx;

        if (left < re->size && entry_cmp(&re->heap[left], &re->heap[smallest]) < 0) {
            smallest = left;
        }
        if (right < re->size && entry_cmp(&re->heap[right], &re->heap[smallest]) < 0) {
            smallest = right;
        }
        if (smallest == idx) {
            break;
        }
        swap_heap_nodes(re, idx, smallest);
        idx = smallest;
    }
}

static size_t next_pow2_min32(size_t n) {
    size_t p = 32U;
    while (p < n && p <= SIZE_MAX / 2U) {
        p *= 2U;
    }
    return p;
}

ranking_engine *re_create(size_t capacity) {
    if (capacity == 0U || capacity > SIZE_MAX / 4U) {
        return NULL;
    }
    ranking_engine *re = calloc(1U, sizeof(*re));
    if (!re) {
        return NULL;
    }
    re->heap = calloc(capacity, sizeof(*re->heap));
    size_t ht_cap = next_pow2_min32(capacity * 2U);
    re->table = calloc(ht_cap, sizeof(*re->table));
    if (!re->heap || !re->table) {
        free(re->heap);
        free(re->table);
        free(re);
        return NULL;
    }
    re->capacity = capacity;
    re->ht_cap = ht_cap;
    return re;
}

void re_destroy(ranking_engine *re) {
    if (!re) {
        return;
    }
    free(re->heap);
    free(re->table);
    free(re);
}

size_t re_size(const ranking_engine *re) {
    return re ? re->size : 0U;
}

size_t re_capacity(const ranking_engine *re) {
    return re ? re->capacity : 0U;
}

size_t re_hash_table_capacity(const ranking_engine *re) {
    return re ? re->ht_cap : 0U;
}

re_status re_upsert(ranking_engine *re, const char *name, int64_t score, re_date date) {
    if (!re || !name) {
        return RE_ERR_NULL;
    }
    if (!has_non_space(name)) {
        return RE_ERR_INVALID_NAME;
    }
    if (!re_date_is_valid(date)) {
        return RE_ERR_INVALID_DATE;
    }

    re_entry candidate;
    memset(&candidate, 0, sizeof(candidate));
    snprintf(candidate.name, RE_NAME_MAX, "%s", name);
    candidate.score = score;
    candidate.achieved_at = date;

    size_t slot_idx = 0U;
    if (ht_find_slot(re, candidate.name, &slot_idx)) {
        size_t heap_idx = re->table[slot_idx].heap_index;
        re->heap[heap_idx] = candidate;
        sift_up(re, heap_idx);
        sift_down(re, heap_idx);
        return RE_OK_UPDATED;
    }

    if (re->size < re->capacity) {
        size_t insert_idx = re->size;
        if (!ht_upsert_index(re, candidate.name, insert_idx)) {
            return RE_ERR_ALLOC;
        }
        re->heap[insert_idx] = candidate;
        re->size++;
        sift_up(re, insert_idx);
        return RE_OK_INSERTED;
    }

    if (entry_cmp(&candidate, &re->heap[0]) <= 0) {
        return RE_REJECTED_BELOW_THRESHOLD;
    }

    char evicted_name[RE_NAME_MAX];
    snprintf(evicted_name, RE_NAME_MAX, "%s", re->heap[0].name);
    ht_remove_key(re, evicted_name);
    if (!ht_upsert_index(re, candidate.name, 0U)) {
        return RE_ERR_ALLOC;
    }
    re->heap[0] = candidate;
    sift_down(re, 0U);
    return RE_OK_REPLACED_WORST;
}

re_status re_find(const ranking_engine *re, const char *name, re_entry *out_entry) {
    if (!re || !name || !out_entry) {
        return RE_ERR_NULL;
    }
    char normalized[RE_NAME_MAX];
    snprintf(normalized, RE_NAME_MAX, "%s", name);
    size_t slot_idx = 0U;
    if (!ht_find_slot(re, normalized, &slot_idx)) {
        return RE_NOT_FOUND;
    }
    *out_entry = re->heap[re->table[slot_idx].heap_index];
    return RE_OK_UPDATED;
}

re_status re_remove(ranking_engine *re, const char *name) {
    if (!re || !name) {
        return RE_ERR_NULL;
    }
    char normalized[RE_NAME_MAX];
    snprintf(normalized, RE_NAME_MAX, "%s", name);
    size_t slot_idx = 0U;
    if (!ht_find_slot(re, normalized, &slot_idx)) {
        return RE_NOT_FOUND;
    }

    size_t target_idx = re->table[slot_idx].heap_index;
    ht_remove_key(re, normalized);

    size_t last_idx = re->size - 1U;
    if (target_idx != last_idx) {
        re->heap[target_idx] = re->heap[last_idx];
        (void)ht_upsert_index(re, re->heap[target_idx].name, target_idx);
        re->size--;
        sift_up(re, target_idx);
        sift_down(re, target_idx);
    } else {
        re->size--;
    }
    return RE_OK_REMOVED;
}

bool re_peek_worst(const ranking_engine *re, re_entry *out_entry) {
    if (!re || !out_entry || re->size == 0U) {
        return false;
    }
    *out_entry = re->heap[0];
    return true;
}

size_t re_snapshot_desc(const ranking_engine *re, re_entry *out_entries, size_t max_entries) {
    if (!re || !out_entries || max_entries == 0U || re->size == 0U) {
        return 0U;
    }
    re_entry *copy = malloc(re->size * sizeof(*copy));
    if (!copy) {
        return 0U;
    }
    memcpy(copy, re->heap, re->size * sizeof(*copy));
    qsort(copy, re->size, sizeof(*copy), snapshot_desc_cmp);

    size_t written = re->size < max_entries ? re->size : max_entries;
    memcpy(out_entries, copy, written * sizeof(*out_entries));
    free(copy);
    return written;
}
