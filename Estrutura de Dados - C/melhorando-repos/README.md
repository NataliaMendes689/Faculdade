# Estrutura de Dados (C) — `melhorando-repos`

![Top-K Engine C17](../../docs/capas/10-estrutura-dados-c17-topk.png)

Advanced **C17** Top-K leaderboard engine combining a bounded **Binary Min-Heap** with an **open-addressing FNV-1a Hash Table** (with tombstones and automatic rehashing), zero-leak memory management, and strict `-Wall -Wextra -Wpedantic -Wshadow -Wconversion -Werror` compilation.

```bash
make test       # unit + 1,000-player stress tests
make memcheck   # valgrind full leak check
make && ./build/ranking_demo
```

## Complexity Evolution

| Operation | Original (`Castlevania.c`) | First refactor (`revisitado/`) | `melhorando-repos` (Hash + Min-Heap) |
| --- | --- | --- | --- |
| Lookup / Duplicate check | `O(n)` scan | `O(k)` scan | **`O(1)` avg** (FNV-1a hash map) |
| Update existing player | Not supported cleanly | `O(k)` scan + heapify | **`O(1)` lookup + `O(log k)` sift** |
| Insert when Top-K full | `O(n)` scan + shift | `O(log k)` heap replace | **`O(1)` reject or `O(log k)` replace** |
| Remove by name | `O(n)` + shift | `O(k)` scan + `O(log k)` | **`O(1)` lookup + `O(log k)` heap fix** |
| Sorted descending export | `O(n²)` sort | `O(k log k)` | **`O(k log k)` non-destructive snapshot** |
