namespace Toolkit;

public sealed record NumericSummary(int Count, decimal Min, decimal Max, decimal Mean, decimal Median, decimal SampleStdDev);

public static class TextAndStats
{
    public static bool IsAlphanumericPalindrome(ReadOnlySpan<char> input)
    {
        int left = 0;
        int right = input.Length - 1;

        while (left < right)
        {
            while (left < right && !char.IsLetterOrDigit(input[left]))
            {
                left++;
            }
            while (left < right && !char.IsLetterOrDigit(input[right]))
            {
                right--;
            }
            if (char.ToUpperInvariant(input[left]) != char.ToUpperInvariant(input[right]))
            {
                return false;
            }
            left++;
            right--;
        }
        return true;
    }

    public static IReadOnlyDictionary<string, int> WordFrequencies(string? text)
    {
        if (string.IsNullOrWhiteSpace(text))
        {
            return new Dictionary<string, int>();
        }

        Dictionary<string, int> counts = new(StringComparer.OrdinalIgnoreCase);
        char[] separators = [' ', '\t', '\r', '\n', ',', '.', ';', ':', '!', '?'];
        foreach (string token in text.Split(separators, StringSplitOptions.RemoveEmptyEntries))
        {
            counts[token] = counts.TryGetValue(token, out int existing) ? existing + 1 : 1;
        }
        return counts;
    }

    public static Result<NumericSummary> Summarize(IReadOnlyList<decimal> values)
    {
        if (values.Count == 0)
        {
            return Result<NumericSummary>.Failure("EMPTY_SERIES", "At least one value is required.");
        }

        List<decimal> sorted = [.. values];
        sorted.Sort();

        int n = sorted.Count;
        decimal min = sorted[0];
        decimal max = sorted[n - 1];
        decimal mean = decimal.Round(sorted.Average(), 4, MidpointRounding.ToEven);
        decimal median = n % 2 == 1
            ? sorted[n / 2]
            : decimal.Round((sorted[n / 2 - 1] + sorted[n / 2]) / 2m, 4, MidpointRounding.ToEven);

        decimal stdDev = 0m;
        if (n > 1)
        {
            double sumSq = sorted.Sum(x => Math.Pow((double)(x - mean), 2));
            stdDev = decimal.Round((decimal)Math.Sqrt(sumSq / (n - 1)), 4, MidpointRounding.ToEven);
        }

        return Result<NumericSummary>.Success(new NumericSummary(n, min, max, mean, median, stdDev));
    }
}
