package fatec.poo.advanced;

import java.time.Clock;
import java.util.Objects;

public final class CheckingAccount extends BankAccount {

    private final Money overdraftLimit;

    public CheckingAccount(int accountNumber, String holder, Money initialBalance, Money overdraftLimit, Clock clock) {
        super(accountNumber, holder, initialBalance, clock);
        Objects.requireNonNull(overdraftLimit, "Overdraft limit required");
        if (overdraftLimit.isLessThan(Money.ZERO)) {
            throw new IllegalArgumentException("Overdraft limit cannot be negative");
        }
        this.overdraftLimit = overdraftLimit;
    }

    public Money overdraftLimit() {
        return overdraftLimit;
    }

    @Override
    protected Money minimumAllowedBalance() {
        return Money.ZERO.minus(overdraftLimit);
    }
}
