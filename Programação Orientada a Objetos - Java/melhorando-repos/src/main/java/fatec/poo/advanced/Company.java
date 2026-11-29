package fatec.poo.advanced;

import java.util.Objects;

public record Company(String name, DocumentId document, Money annualIncome, int employeeCount) implements TaxPayer {

    public Company {
        if (name == null || name.isBlank()) {
            throw new IllegalArgumentException("Company name cannot be blank");
        }
        Objects.requireNonNull(document, "CNPJ required");
        if (document.kind() != DocumentId.Kind.CNPJ) {
            throw new IllegalArgumentException("Company requires a CNPJ document");
        }
        Objects.requireNonNull(annualIncome, "Annual income required");
        if (annualIncome.isLessThan(Money.ZERO) || employeeCount < 0) {
            throw new IllegalArgumentException("Invalid income or employee count");
        }
    }
}
