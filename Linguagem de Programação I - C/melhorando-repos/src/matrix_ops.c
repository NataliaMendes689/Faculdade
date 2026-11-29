#include "lp1_toolkit.h"

#include <stdlib.h>

struct lp1_matrix {
    size_t rows;
    size_t cols;
    int64_t *data;
};

lp1_matrix *lp1_matrix_create(size_t rows, size_t cols) {
    if (rows == 0U || cols == 0U || rows > SIZE_MAX / cols) {
        return NULL;
    }
    lp1_matrix *m = malloc(sizeof(*m));
    if (!m) {
        return NULL;
    }
    m->data = calloc(rows * cols, sizeof(*m->data));
    if (!m->data) {
        free(m);
        return NULL;
    }
    m->rows = rows;
    m->cols = cols;
    return m;
}

void lp1_matrix_destroy(lp1_matrix *m) {
    if (!m) {
        return;
    }
    free(m->data);
    free(m);
}

lp1_status lp1_matrix_set(lp1_matrix *m, size_t row, size_t col, int64_t value) {
    if (!m) {
        return LP1_ERR_NULL;
    }
    if (row >= m->rows || col >= m->cols) {
        return LP1_ERR_DIMENSION;
    }
    m->data[row * m->cols + col] = value;
    return LP1_OK;
}

lp1_status lp1_matrix_get(const lp1_matrix *m, size_t row, size_t col, int64_t *out) {
    if (!m || !out) {
        return LP1_ERR_NULL;
    }
    if (row >= m->rows || col >= m->cols) {
        return LP1_ERR_DIMENSION;
    }
    *out = m->data[row * m->cols + col];
    return LP1_OK;
}

lp1_matrix *lp1_matrix_transpose(const lp1_matrix *m) {
    if (!m) {
        return NULL;
    }
    lp1_matrix *t = lp1_matrix_create(m->cols, m->rows);
    if (!t) {
        return NULL;
    }
    for (size_t r = 0U; r < m->rows; r++) {
        for (size_t c = 0U; c < m->cols; c++) {
            t->data[c * t->cols + r] = m->data[r * m->cols + c];
        }
    }
    return t;
}

lp1_matrix *lp1_matrix_multiply(const lp1_matrix *a, const lp1_matrix *b) {
    if (!a || !b || a->cols != b->rows) {
        return NULL;
    }
    lp1_matrix *prod = lp1_matrix_create(a->rows, b->cols);
    if (!prod) {
        return NULL;
    }
    for (size_t i = 0U; i < a->rows; i++) {
        for (size_t k = 0U; k < a->cols; k++) {
            int64_t aik = a->data[i * a->cols + k];
            for (size_t j = 0U; j < b->cols; j++) {
                prod->data[i * prod->cols + j] += aik * b->data[k * b->cols + j];
            }
        }
    }
    return prod;
}

size_t lp1_knight_legal_moves(int row, int col) {
    static const int dr[8] = {-2, -2, -1, -1, 1, 1, 2, 2};
    static const int dc[8] = {-1, 1, -2, 2, -2, 2, -1, 1};
    size_t valid = 0U;
    if (row < 0 || row >= 8 || col < 0 || col >= 8) {
        return 0U;
    }
    for (size_t i = 0U; i < 8U; i++) {
        int nr = row + dr[i];
        int nc = col + dc[i];
        if (nr >= 0 && nr < 8 && nc >= 0 && nc < 8) {
            valid++;
        }
    }
    return valid;
}
