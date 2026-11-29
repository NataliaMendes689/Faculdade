package fatec.poo.advanced;

import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import java.math.BigDecimal;
import java.time.Clock;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

class AdvancedDomainTest {

    @Nested
    class DocumentAndTaxTests {

        @Test
        void validatesRealMod11CpfAndCnpjCheckDigits() {
            DocumentId cpf = DocumentId.cpf("529.982.247-25");
            assertEquals("52998224725", cpf.digits());

            DocumentId cnpj = DocumentId.cnpj("11.222.333/0001-81");
            assertEquals("11222333000181", cnpj.digits());

            assertThrows(IllegalArgumentException.class, () -> DocumentId.cpf("111.111.111-11"));
            assertThrows(IllegalArgumentException.class, () -> DocumentId.cpf("529.982.247-00"));
            assertThrows(IllegalArgumentException.class, () -> DocumentId.cnpj("11.222.333/0001-99"));
        }

        @Test
        void computesTaxUsingSealedPatternMatching() {
            TaxPayer highEarner = new Individual(
                    "Maria",
                    DocumentId.cpf("52998224725"),
                    Money.of("100000.00"),
                    Money.of("2000.00")
            );
            assertEquals(Money.of("19000.00"), highEarner.computeAnnualTax());

            TaxPayer smallCompany = new Company(
                    "Tech Ltda",
                    DocumentId.cnpj("11222333000181"),
                    Money.of("400000.00"),
                    25
            );
            assertEquals(Money.of("56000.00"), smallCompany.computeAnnualTax());
        }
    }

    @Nested
    class BankingTests {

        @Test
        void checkingEnforcesOverdraftAndSavingsAppliesYieldWithFixedClock() {
            Clock fixedClock = Clock.fixed(Instant.parse("2026-11-29T12:00:00Z"), ZoneOffset.UTC);

            CheckingAccount checking = new CheckingAccount(
                    1001,
                    "Natalia",
                    Money.of("500.00"),
                    Money.of("200.00"),
                    fixedClock
            );
            checking.withdraw(Money.of("650.00"));
            assertEquals(Money.of("-150.00"), checking.balance());
            assertThrows(IllegalStateException.class, () -> checking.withdraw(Money.of("51.00")));
            assertEquals(2, checking.statement().size());

            SavingsAccount savings = new SavingsAccount(
                    2001,
                    "Natalia",
                    Money.of("1000.00"),
                    new BigDecimal("0.015"),
                    fixedClock
            );
            savings.applyMonthlyYield();
            assertEquals(Money.of("1015.00"), savings.balance());
            assertThrows(IllegalStateException.class, () -> savings.withdraw(Money.of("1016.00")));
        }
    }

    @Nested
    class ShapeAndHotelTests {

        @ParameterizedTest
        @CsvSource({
                "3.0, 4.0, 5.0, 6.0, 12.0"
        })
        void computesAreaAndPerimeterForValidatedShapes(
                double a, double b, double c, double expectedArea, double expectedPerimeter
        ) {
            Shape triangle = new Shape.Triangle(a, b, c);
            assertEquals(expectedArea, triangle.area(), 1e-6);
            assertEquals(expectedPerimeter, triangle.perimeter(), 1e-6);

            Shape circle = new Shape.Circle(2.0);
            assertEquals(Math.PI * 4.0, circle.area(), 1e-6);
            assertThrows(IllegalArgumentException.class, () -> new Shape.Triangle(1.0, 2.0, 10.0));
        }

        @Test
        void hotelRoomEnforcesOccupancyLifecycleAndCalculatesNights() {
            HotelRoom room = new HotelRoom(305, Money.of("220.00"));
            assertFalse(room.isOccupied());
            assertThrows(IllegalStateException.class, () -> room.checkOut(LocalDate.of(2026, 11, 29)));

            room.checkIn("Carlos", LocalDate.of(2026, 11, 25));
            assertTrue(room.isOccupied());
            assertThrows(IllegalStateException.class, () -> room.checkIn("Outro", LocalDate.of(2026, 11, 26)));

            HotelRoom.Reservation res = room.checkOut(LocalDate.of(2026, 11, 28));
            assertFalse(room.isOccupied());
            assertEquals(Money.of("660.00"), res.totalCharged());
            assertEquals(1, room.history().size());
        }
    }
}
