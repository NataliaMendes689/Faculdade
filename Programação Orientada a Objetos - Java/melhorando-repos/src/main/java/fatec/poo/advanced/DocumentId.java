package fatec.poo.advanced;

import java.util.Objects;

public record DocumentId(Kind kind, String digits) {

    public enum Kind {
        CPF,
        CNPJ
    }

    public DocumentId {
        Objects.requireNonNull(kind, "Document kind cannot be null");
        Objects.requireNonNull(digits, "Document digits cannot be null");
    }

    public static DocumentId cpf(String raw) {
        String clean = stripNonDigits(raw);
        if (!isValidCpf(clean)) {
            throw new IllegalArgumentException("Invalid CPF check digits: " + raw);
        }
        return new DocumentId(Kind.CPF, clean);
    }

    public static DocumentId cnpj(String raw) {
        String clean = stripNonDigits(raw);
        if (!isValidCnpj(clean)) {
            throw new IllegalArgumentException("Invalid CNPJ check digits: " + raw);
        }
        return new DocumentId(Kind.CNPJ, clean);
    }

    private static String stripNonDigits(String raw) {
        Objects.requireNonNull(raw, "Document string cannot be null");
        return raw.replaceAll("\\D", "");
    }

    private static boolean allDigitsEqual(String digits) {
        char first = digits.charAt(0);
        for (int i = 1; i < digits.length(); i++) {
            if (digits.charAt(i) != first) {
                return false;
            }
        }
        return true;
    }

    private static boolean isValidCpf(String d) {
        if (d.length() != 11 || allDigitsEqual(d)) {
            return false;
        }
        int d1 = mod11Digit(d, 9, new int[]{10, 9, 8, 7, 6, 5, 4, 3, 2});
        int d2 = mod11Digit(d, 10, new int[]{11, 10, 9, 8, 7, 6, 5, 4, 3, 2});
        return (d.charAt(9) - '0') == d1 && (d.charAt(10) - '0') == d2;
    }

    private static boolean isValidCnpj(String d) {
        if (d.length() != 14 || allDigitsEqual(d)) {
            return false;
        }
        int d1 = mod11Digit(d, 12, new int[]{5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2});
        int d2 = mod11Digit(d, 13, new int[]{6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2});
        return (d.charAt(12) - '0') == d1 && (d.charAt(13) - '0') == d2;
    }

    private static int mod11Digit(String digits, int len, int[] weights) {
        int sum = 0;
        for (int i = 0; i < len; i++) {
            sum += (digits.charAt(i) - '0') * weights[i];
        }
        int rem = sum % 11;
        return rem < 2 ? 0 : 11 - rem;
    }
}
