# Programação Orientada a Objetos (Java 21) — `melhorando-repos`

Modern **Java 21** object-oriented domain package (`-Xlint:all -Werror`, JUnit 5) extending the remaining NetBeans coursework (`prjPessoaFisicaJuridica`, `prjContaCorrente`, `prjCirculo`/`prjExemploRetangulo`, and `Trabalho 1` hotel room) alongside [`../revisitado/`](../revisitado/).

```bash
mvn -B test
```

## Engineering Upgrades

- **Exact Currency (`Money`):** immutable `BigDecimal` (`HALF_EVEN`, scale 2) replacing binary floating-point `double`.
- **Real Mod-11 Document Validation (`DocumentId`):** authenticates CPF & CNPJ check digits and rejects repeated-digit sequences.
- **Sealed Hierarchies & Exhaustive Switch (`TaxPayer`, `Shape`, `BankAccount`):** closed polymorphism compiled cleanly with Java 21 pattern matching.
- **Deterministic Clock & Immutable History (`BankAccount`, `HotelRoom`):** injectable `Clock` for testable timestamps, strict state invariants, and defensive `List.copyOf` views.
