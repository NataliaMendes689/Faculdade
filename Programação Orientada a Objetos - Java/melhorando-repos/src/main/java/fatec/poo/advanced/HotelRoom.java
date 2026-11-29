package fatec.poo.advanced;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

public final class HotelRoom {

    public record Reservation(String guestName, LocalDate checkIn, LocalDate checkOut, Money totalCharged) {
        public Reservation {
            if (guestName == null || guestName.isBlank()) {
                throw new IllegalArgumentException("Guest name cannot be blank");
            }
            Objects.requireNonNull(checkIn, "Check-in required");
            Objects.requireNonNull(checkOut, "Check-out required");
            Objects.requireNonNull(totalCharged, "Total charged required");
        }
    }

    private final int roomNumber;
    private final Money dailyRate;
    private final List<Reservation> history = new ArrayList<>();
    private String currentGuest;
    private LocalDate checkInDate;

    public HotelRoom(int roomNumber, Money dailyRate) {
        if (roomNumber <= 0) {
            throw new IllegalArgumentException("Room number must be positive");
        }
        this.dailyRate = Money.positive(Objects.requireNonNull(dailyRate, "Daily rate required").amount());
        this.roomNumber = roomNumber;
    }

    public int roomNumber() {
        return roomNumber;
    }

    public Money dailyRate() {
        return dailyRate;
    }

    public boolean isOccupied() {
        return currentGuest != null;
    }

    public List<Reservation> history() {
        return List.copyOf(history);
    }

    public void checkIn(String guestName, LocalDate date) {
        if (isOccupied()) {
            throw new IllegalStateException("Room " + roomNumber + " is already occupied");
        }
        if (guestName == null || guestName.isBlank()) {
            throw new IllegalArgumentException("Guest name cannot be blank");
        }
        this.currentGuest = guestName;
        this.checkInDate = Objects.requireNonNull(date, "Check-in date required");
    }

    public Reservation checkOut(LocalDate date) {
        if (!isOccupied()) {
            throw new IllegalStateException("Room " + roomNumber + " is not occupied");
        }
        Objects.requireNonNull(date, "Check-out date required");
        long nights = ChronoUnit.DAYS.between(checkInDate, date);
        if (nights <= 0) {
            throw new IllegalArgumentException("Check-out must be at least 1 night after check-in");
        }
        Money total = dailyRate.multipliedBy(BigDecimal.valueOf(nights));
        Reservation completed = new Reservation(currentGuest, checkInDate, date, total);
        history.add(completed);
        this.currentGuest = null;
        this.checkInDate = null;
        return completed;
    }
}
