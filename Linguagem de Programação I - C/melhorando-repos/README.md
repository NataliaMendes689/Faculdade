# Linguagem de Programação I (C) — `melhorando-repos`

Modular **C17** engineering library consolidating the 33 exercises in `..` into cohesive, zero-leak components built with `-Wall -Wextra -Wpedantic -Wshadow -Wconversion -Werror`.

```bash
make test       # unit tests across all modules
make memcheck   # valgrind full leak check
make && ./build/lp1_demo
```

## Improvements over the original exercises

| Original source | Modern module | Key engineering upgrades |
| --- | --- | --- |
| `1. Ciclo básico/Conta_Bancaria.c` | `src/bank_account.c` | Opaque `lp1_account`, `int64_t` integer cents (avoids binary FP money drift), overdraft guard, overflow protection, bounded ledger, `lp1_status` returns |
| `1.1 Beecrowd` & `4. String` & `7. Ponteiros` | `src/crypto_text.c` | Explicit buffer-capacity checks, `(unsigned char)`-safe ASCII cipher (negative/large shifts), Beecrowd 1120 leading-zero filter, O(n) in-place string reverse & word counter |
| `3. Matriz/xadrez.c` & matrix exercises | `src/matrix_ops.c` | Heap-allocated bounds-checked `lp1_matrix`, overflow-safe dimensions, transpose, multiplication, chessboard knight move table |
| `8. Ordenação e Pesquisa` & `pesquisaBinariaStruct.c` | `src/search_sort.c` | Type-generic `void *` stable **MergeSort** `O(n log n)` and generic binary search returning match or insertion index |
