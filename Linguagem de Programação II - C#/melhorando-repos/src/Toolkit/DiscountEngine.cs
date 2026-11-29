namespace Toolkit;

public enum LoyaltyTier
{
    Standard,
    Silver,
    Gold
}

public sealed record OrderContext(decimal GrossAmount, LoyaltyTier Tier);

public interface IDiscountPolicy
{
    decimal ComputeDiscount(OrderContext context);
}

public sealed class PercentageDiscountPolicy(decimal rate) : IDiscountPolicy
{
    public decimal Rate { get; } = rate is >= 0m and <= 1m
        ? rate
        : throw new ArgumentOutOfRangeException(nameof(rate), "Rate must be between 0 and 1.");

    public decimal ComputeDiscount(OrderContext context) =>
        decimal.Round(context.GrossAmount * Rate, 2, MidpointRounding.ToEven);
}

public sealed class LoyaltyTierDiscountPolicy : IDiscountPolicy
{
    public decimal ComputeDiscount(OrderContext context)
    {
        decimal rate = context.Tier switch
        {
            LoyaltyTier.Standard => 0.00m,
            LoyaltyTier.Silver => 0.05m,
            LoyaltyTier.Gold => 0.12m,
            _ => 0.00m
        };
        return decimal.Round(context.GrossAmount * rate, 2, MidpointRounding.ToEven);
    }
}

public sealed class MinimumOrderDiscountPolicy(decimal threshold, decimal flatDiscount) : IDiscountPolicy
{
    public decimal Threshold { get; } = threshold >= 0m
        ? threshold
        : throw new ArgumentOutOfRangeException(nameof(threshold));

    public decimal FlatDiscount { get; } = flatDiscount >= 0m
        ? flatDiscount
        : throw new ArgumentOutOfRangeException(nameof(flatDiscount));

    public decimal ComputeDiscount(OrderContext context) =>
        context.GrossAmount >= Threshold ? FlatDiscount : 0m;
}

public sealed class CompositeDiscountEngine(IEnumerable<IDiscountPolicy> policies)
{
    private readonly IReadOnlyList<IDiscountPolicy> _policies = policies.ToList();

    public Result<(decimal Discount, decimal FinalAmount)> Apply(OrderContext context)
    {
        if (context.GrossAmount < 0m)
        {
            return Result<(decimal, decimal)>.Failure("INVALID_AMOUNT", "Order amount cannot be negative.");
        }

        decimal totalDiscount = _policies.Sum(p => p.ComputeDiscount(context));
        decimal capped = Math.Min(totalDiscount, context.GrossAmount);
        decimal finalAmount = decimal.Round(context.GrossAmount - capped, 2, MidpointRounding.ToEven);
        return Result<(decimal, decimal)>.Success((capped, finalAmount));
    }
}
