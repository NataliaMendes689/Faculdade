# Linguagem de Programação II (C#) — `melhorando-repos`

![Payroll & Toolkit](../../docs/capas/12-dotnet10-payroll-toolkit.png)

Clean, testable **.NET 10** library (`Nullable=enable`, `WarningsAsErrors=nullable`) modernizing all the non-payroll WinForms exercises (`Atividade 1`–`9` & `Prova`) alongside [`../revisitado/`](../revisitado/).

```bash
dotnet test Toolkit.slnx -c Release
```

## Architecture & Improvements

- **Railway-oriented `Result<T>` (`src/Toolkit/Result.cs`):** replaces `MessageBox` UI popups and silent exception swallows with explicit, typed success/failure return values (`Map`, `Match`).
- **Validated Geometry (`src/Toolkit/Geometry.cs`):** cylinder volume and strict triangle inequality classification (`Equilateral`, `Isosceles`, `Scalene`).
- **Calculator Engine (`src/Toolkit/CalculatorEngine.cs`):** `Operation` switch expressions, `decimal` precision, zero-division guards, and immutable audit history.
- **BMI & Discount Strategy (`src/Toolkit/BmiCalculator.cs`, `src/Toolkit/DiscountEngine.cs`):** exact `decimal` calculations (`MidpointRounding.ToEven`) and composable `IDiscountPolicy` rules capped cleanly at order gross total.
- **Span Text & Descriptive Stats (`src/Toolkit/TextAndStats.cs`):** allocation-free `ReadOnlySpan<char>` palindrome checker, word-frequency counter, median, mean, and sample standard deviation.
