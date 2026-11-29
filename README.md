# Faculdade

Coursework from the Technology Degree in Analysis and Systems Development at
Faculdade de Tecnologia de Sorocaba and Universidade Santo Amaro (UNISA).

Five disciplines across two institutions and four languages, kept alongside modern
engineering rewrites (`revisitado/` and `melhorando-repos/`) with automated tests and CI.

[![ci](https://github.com/NataliaMendes689/Faculdade/actions/workflows/ci.yml/badge.svg)](https://github.com/NataliaMendes689/Faculdade/actions/workflows/ci.yml)
![C](https://img.shields.io/badge/C-A8B9CC?style=flat-square&logo=c&logoColor=black)
![C#](https://img.shields.io/badge/C%23-512BD4?style=flat-square)
![Java](https://img.shields.io/badge/Java-ED8B00?style=flat-square&logo=openjdk&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)

## Featured Highlights

<table>
  <tr>
    <td width="33%" align="center">
      <a href="Unisa/Projeto%20Integrador%20-%20Programação%20WEB/"><img src="docs/capas/09-calc3d-flask-python.png" width="100%" alt="Calc3D Web" /></a><br/>
      <b>Calc3D Web</b> — Python, Flask, SQLite &amp; Pytest
    </td>
    <td width="33%" align="center">
      <a href="Estrutura%20de%20Dados%20-%20C/melhorando-repos/"><img src="docs/capas/10-estrutura-dados-c17-topk.png" width="100%" alt="Top-K Engine C17" /></a><br/>
      <b>Top-K Engine C17</b> — FNV-1a Hash + Min-Heap
    </td>
    <td width="33%" align="center">
      <a href="Linguagem%20de%20Programação%20II%20-%20C%23/melhorando-repos/"><img src="docs/capas/12-dotnet10-payroll-toolkit.png" width="100%" alt="Payroll &amp; Toolkit" /></a><br/>
      <b>Payroll &amp; Toolkit</b> — .NET 10, Clean Domain &amp; xUnit
    </td>
  </tr>
</table>

## Contents

### `Estrutura de Dados - C`

A player-ranking system built on structs: registration, scoring, date handling,
sorting and searching, with the interface split across a header and its implementation.

- [`revisitado/`](Estrutura%20de%20Dados%20-%20C/revisitado/): Opaque C17 `Min-Heap` leaderboard with line-buffered I/O, leap-year date validation, and `valgrind`-verified tests.
- [`melhorando-repos/`](Estrutura%20de%20Dados%20-%20C/melhorando-repos/): Hybrid **FNV-1a Open-Addressing Hash Table + Bounded Binary Min-Heap** Top-K ranking engine enabling `O(1)` lookup, score update, and deletion alongside `O(log K)` eviction, automatic tombstone rehashing, and a 1,000-player stress suite under `gcc -Werror` and `valgrind`.

### `Linguagem de Programação I - C`

Thirty-three programs organised by topic, in the order the subject was taught:

| Folder | Topic |
| --- | --- |
| `1. Ciclo básico` | control flow, loops, I/O |
| `1.1 Beecrowd` | solutions to judge problems |
| `2. Vetor` | one-dimensional arrays |
| `3. Matriz` | matrices |
| `4. String` | string handling |
| `6. Struct` | records |
| `7. Ponteiros` | pointers |
| `8. Ordenação e Pesquisa` | sorting and searching |
| [`melhorando-repos/`](Linguagem%20de%20Programação%20I%20-%20C/melhorando-repos/) | Modular **C17** library unifying integer-cent banking ledgers, safe ciphers/strings, heap matrices + knight moves, and generic `void *` MergeSort (`O(n log n)`) + binary search, verified with unit tests and `valgrind` |

### `Linguagem de Programação II - C#`

Eleven Windows Forms projects on .NET 5 — nine assignments, an extras folder and the
exam. Volume calculator, simple calculator, BMI, triangle classification, discount
calculation, classes and methods, and the later assignments that put them together.

- [`revisitado/`](Linguagem%20de%20Programação%20II%20-%20C%23/revisitado/): Polymorphic `.NET 10` `Payroll` domain (`decimal` precision, read-only invariants, injectable reference date, `PayrollRun`) with 24 xUnit tests.
- [`melhorando-repos/`](Linguagem%20de%20Programação%20II%20-%20C%23/melhorando-repos/): `.NET 10` `Toolkit` library (`Nullable=enable`, `WarningsAsErrors=nullable`) modernizing geometry, calculator history, WHO BMI classification, composable `IDiscountPolicy` strategies, `ReadOnlySpan<char>` text utilities, numeric statistics, and `Result<T>` error handling — backed by 13 xUnit `[Fact]`/`[Theory]` tests.

### `Programação Orientada a Objetos - Java`

Eighteen NetBeans projects working through object orientation step by step:
classes and attributes, constructors, `this`, binary association, generalisation and
specialisation both with and without polymorphism, `ArrayList`, and two graded
assignments.

- [`revisitado/`](Programação%20Orientada%20a%20Objetos%20-%20Java/revisitado/): Java 21 `Enrollment` domain (sealed `Person`, `BigDecimal`, `LocalDate`, `PassingPolicy`, defensive collections) with 19 JUnit 5 tests.
- [`melhorando-repos/`](Programação%20Orientada%20a%20Objetos%20-%20Java/melhorando-repos/): Advanced **Java 21** OOP suite (`-Xlint:all -Werror`, JUnit 5) featuring `Money` (`BigDecimal`), real Mod-11 CPF/CNPJ validation (`DocumentId`), sealed hierarchies with exhaustive pattern-matching `switch` (`TaxPayer`, `Shape`, `BankAccount`), fixed-`Clock` banking statements, and `HotelRoom` reservation lifecycle.

### `Unisa/Projeto Integrador - Programação WEB`

A full-stack web application (**Calc3D**) built with Python (Flask), SQLite,
HTML5, CSS3 and vanilla JavaScript for a 3D-printing microenterprise. It manages
fixed machine and material parameters alongside a normalised product catalogue,
calculates filament, electricity, hourly printer depreciation, packaging and
marketplace fees, persists price-profit simulations, renders a live dashboard and
exports filterable profitability reports to CSV — backed by a `pytest` suite
covering domain logic and REST endpoints.

## Running it

**C (`revisitado` & `melhorando-repos`)** — GCC/Clang C17 + Valgrind:

```bash
make -C "Linguagem de Programação I - C/melhorando-repos" test memcheck
make -C "Estrutura de Dados - C/revisitado" test memcheck
make -C "Estrutura de Dados - C/melhorando-repos" test memcheck
```

**C# (.NET 10)** — build with `-warnaserror` and run xUnit suites:

```bash
dotnet test "Linguagem de Programação II - C#/revisitado/Payroll.slnx" -c Release
dotnet test "Linguagem de Programação II - C#/melhorando-repos/Toolkit.slnx" -c Release
```

**Java (JDK 21 / Maven)** — compiled with `-Xlint:all -Werror`:

```bash
mvn -B -f "Programação Orientada a Objetos - Java/revisitado/pom.xml" test
mvn -B -f "Programação Orientada a Objetos - Java/melhorando-repos/pom.xml" test
```

**Python (Flask)** — create a virtual environment, install dependencies and start the web app or run tests:

```bash
cd "Unisa/Projeto Integrador - Programação WEB"
python -m venv .venv
# Windows (PowerShell): .\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt pytest
python app.py
pytest -v
```

## A note on the C# section

These projects were originally committed as `.rar` archives, which meant none of the
code was readable on GitHub — no syntax highlighting, no diffs, no search. The
archives have been unpacked and the source committed directly; build output
(`bin/`, `obj/`, `.vs/`) is excluded by `.gitignore` instead of being carried around
inside a compressed file.

## Continuous integration

Every discipline now has automated CI validation on push and pull request across
9 jobs: both C17 `revisitado/` and `melhorando-repos/` suites under `gcc -Werror` and
`valgrind`, both C# `.NET 10` solutions (`Payroll` and `Toolkit`) with warnings as
errors, both Java 21 Maven domains (`Enrollment` and `oop-advanced`) with
`-Xlint:all -Werror`, the UNISA Flask `pytest` suite, and the `hygiene` job refusing
committed archives or build artifacts.
