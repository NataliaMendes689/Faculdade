#include "lp1_toolkit.h"

#include <limits.h>
#include <stdlib.h>

#define LP1_MAX_LEDGER 64

struct lp1_account {
    int64_t balance_cents;
    int64_t overdraft_limit_cents;
    int64_t ledger[LP1_MAX_LEDGER];
    size_t ledger_count;
};

static void record_ledger(lp1_account *acc, int64_t delta_cents) {
    if (acc->ledger_count < LP1_MAX_LEDGER) {
        acc->ledger[acc->ledger_count++] = delta_cents;
    }
}

lp1_account *lp1_account_create(int64_t initial_cents, int64_t overdraft_limit_cents) {
    if (initial_cents < 0 || overdraft_limit_cents < 0) {
        return NULL;
    }
    lp1_account *acc = calloc(1U, sizeof(*acc));
    if (!acc) {
        return NULL;
    }
    acc->balance_cents = initial_cents;
    acc->overdraft_limit_cents = overdraft_limit_cents;
    if (initial_cents > 0) {
        record_ledger(acc, initial_cents);
    }
    return acc;
}

void lp1_account_destroy(lp1_account *acc) {
    free(acc);
}

lp1_status lp1_account_deposit(lp1_account *acc, int64_t amount_cents) {
    if (!acc) {
        return LP1_ERR_NULL;
    }
    if (amount_cents <= 0) {
        return LP1_ERR_INVALID_ARG;
    }
    if (acc->balance_cents > INT64_MAX - amount_cents) {
        return LP1_ERR_OVERFLOW;
    }
    acc->balance_cents += amount_cents;
    record_ledger(acc, amount_cents);
    return LP1_OK;
}

lp1_status lp1_account_withdraw(lp1_account *acc, int64_t amount_cents) {
    if (!acc) {
        return LP1_ERR_NULL;
    }
    if (amount_cents <= 0) {
        return LP1_ERR_INVALID_ARG;
    }
    if (amount_cents - acc->balance_cents > acc->overdraft_limit_cents) {
        return LP1_ERR_INSUFFICIENT_FUNDS;
    }
    acc->balance_cents -= amount_cents;
    record_ledger(acc, -amount_cents);
    return LP1_OK;
}

lp1_status lp1_account_transfer(lp1_account *from, lp1_account *to, int64_t amount_cents) {
    if (!from || !to) {
        return LP1_ERR_NULL;
    }
    if (from == to || amount_cents <= 0) {
        return LP1_ERR_INVALID_ARG;
    }
    if (to->balance_cents > INT64_MAX - amount_cents) {
        return LP1_ERR_OVERFLOW;
    }
    lp1_status st = lp1_account_withdraw(from, amount_cents);
    if (st != LP1_OK) {
        return st;
    }
    return lp1_account_deposit(to, amount_cents);
}

int64_t lp1_account_balance(const lp1_account *acc) {
    return acc ? acc->balance_cents : 0;
}

size_t lp1_account_ledger_count(const lp1_account *acc) {
    return acc ? acc->ledger_count : 0U;
}
