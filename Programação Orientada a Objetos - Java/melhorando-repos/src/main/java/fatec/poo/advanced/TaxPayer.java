package fatec.poo.advanced;

import java.math.BigDecimal;

public sealed interface TaxPayer permits Individual, Company {

    String name();

    DocumentId document();

    Money annualIncome();

    default Money computeAnnualTax() {
        return switch (this) {
            case Individual ind -> {
                BigDecimal rate = ind.annualIncome().amount().compareTo(new BigDecimal("50000.00")) > 0
                        ? new BigDecimal("0.20")
                        : new BigDecimal("0.10");
                Money gross = ind.annualIncome().multipliedBy(rate);
                Money deduction = ind.healthExpenses().multipliedBy(new BigDecimal("0.50"));
                Money net = gross.minus(deduction);
                yield net.isLessThan(Money.ZERO) ? Money.ZERO : net;
            }
            case Company comp -> {
                BigDecimal rate = comp.employeeCount() > 10
                        ? new BigDecimal("0.14")
                        : new BigDecimal("0.16");
                yield comp.annualIncome().multipliedBy(rate);
            }
        };
    }
}
