package fatec.poo.advanced;

import java.time.Instant;

public record Transaction(Type type, Money amount, Money balanceAfter, Instant timestamp) {

    public enum Type {
        OPENING,
        DEPOSIT,
        WITHDRAWAL,
        YIELD
    }
}
