package fatec.poo.advanced;

import java.math.BigDecimal;
import java.time.Clock;
import java.util.Objects;

public final class SavingsAccount extends BankAccount {

    private final BigDecimal monthlyRate;

    public SavingsAccount(int accountNumber, String holder, Money initialBalance, BigDecimal monthlyRate, Clock clock) {
        super(accountNumber, holder, initialBalance, clock);
        Objects.requireNonNull(monthlyRate, "Monthly rate required");
        if (monthlyRate.compareTo(BigDecimal.ZERO) < 0) {
            throw new IllegalArgumentException("Monthly rate cannot be negative");
        }
        this.monthlyRate = monthlyRate;
    }

    public void applyMonthlyYield() {
        Money yield = balance().multipliedBy(monthlyRate);
        if (yield.isGreaterThan(Money.ZERO)) {
            record(Transaction.Type.YIELD, yield, balance().plus(yield));
        }
    }

    @Override
    protected Money minimumAllowedBalance() {
        return Money.ZERO;
    }
}
