package fatec.poo.advanced;

import java.time.Clock;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

public sealed abstract class BankAccount permits CheckingAccount, SavingsAccount {

    private final int accountNumber;
    private final String holder;
    private final Clock clock;
    private final List<Transaction> statement = new ArrayList<>();
    private Money balance;

    protected BankAccount(int accountNumber, String holder, Money initialBalance, Clock clock) {
        if (accountNumber <= 0) {
            throw new IllegalArgumentException("Account number must be positive");
        }
        if (holder == null || holder.isBlank()) {
            throw new IllegalArgumentException("Holder cannot be blank");
        }
        Objects.requireNonNull(initialBalance, "Initial balance required");
        if (initialBalance.isLessThan(Money.ZERO)) {
            throw new IllegalArgumentException("Initial balance cannot be negative");
        }
        this.accountNumber = accountNumber;
        this.holder = holder;
        this.balance = initialBalance;
        this.clock = Objects.requireNonNull(clock, "Clock required");
        if (initialBalance.isGreaterThan(Money.ZERO)) {
            statement.add(new Transaction(Transaction.Type.OPENING, initialBalance, initialBalance, clock.instant()));
        }
    }

    public int accountNumber() {
        return accountNumber;
    }

    public String holder() {
        return holder;
    }

    public Money balance() {
        return balance;
    }

    public List<Transaction> statement() {
        return List.copyOf(statement);
    }

    protected void record(Transaction.Type type, Money amount, Money newBalance) {
        this.balance = newBalance;
        this.statement.add(new Transaction(type, amount, newBalance, clock.instant()));
    }

    public void deposit(Money amount) {
        Money positive = Money.positive(Objects.requireNonNull(amount, "Amount required").amount());
        record(Transaction.Type.DEPOSIT, positive, balance.plus(positive));
    }

    public void withdraw(Money amount) {
        Money positive = Money.positive(Objects.requireNonNull(amount, "Amount required").amount());
        Money next = balance.minus(positive);
        if (next.isLessThan(minimumAllowedBalance())) {
            throw new IllegalStateException("Insufficient funds for withdrawal of " + positive.amount());
        }
        record(Transaction.Type.WITHDRAWAL, positive, next);
    }

    protected abstract Money minimumAllowedBalance();
}
