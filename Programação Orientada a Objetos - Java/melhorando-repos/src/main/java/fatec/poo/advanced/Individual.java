package fatec.poo.advanced;

import java.util.Objects;

public record Individual(String name, DocumentId document, Money annualIncome, Money healthExpenses) implements TaxPayer {

    public Individual {
        if (name == null || name.isBlank()) {
            throw new IllegalArgumentException("Name cannot be blank");
        }
        Objects.requireNonNull(document, "CPF required");
        if (document.kind() != DocumentId.Kind.CPF) {
            throw new IllegalArgumentException("Individual requires a CPF document");
        }
        Objects.requireNonNull(annualIncome, "Annual income required");
        Objects.requireNonNull(healthExpenses, "Health expenses required");
        if (annualIncome.isLessThan(Money.ZERO) || healthExpenses.isLessThan(Money.ZERO)) {
            throw new IllegalArgumentException("Income and health expenses cannot be negative");
        }
    }
}
