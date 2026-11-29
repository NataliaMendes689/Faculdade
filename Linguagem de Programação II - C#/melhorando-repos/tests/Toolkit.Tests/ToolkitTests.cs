using Toolkit;

namespace Toolkit.Tests;

public class ToolkitTests
{
    [Fact]
    public void CylinderVolume_ValidatesPositiveDimensions()
    {
        Result<double> ok = Geometry.CylinderVolume(2.0, 5.0);
        Assert.True(ok.IsSuccess);
        Assert.Equal(Math.Round(Math.PI * 20.0, 4, MidpointRounding.ToEven), ok.Value);

        Assert.False(Geometry.CylinderVolume(0, 5).IsSuccess);
        Assert.False(Geometry.CylinderVolume(2, -1).IsSuccess);
    }

    [Theory]
    [InlineData(5, 5, 5, TriangleKind.Equilateral)]
    [InlineData(5, 5, 8, TriangleKind.Isosceles)]
    [InlineData(3, 4, 5, TriangleKind.Scalene)]
    public void TriangleClassification_CoversAllValidTypes(double a, double b, double c, TriangleKind expected)
    {
        Result<TriangleKind> res = Geometry.ClassifyTriangle(a, b, c);
        Assert.True(res.IsSuccess);
        Assert.Equal(expected, res.Value);
    }

    [Fact]
    public void TriangleClassification_RejectsInequalityViolation()
    {
        Result<TriangleKind> res = Geometry.ClassifyTriangle(1, 2, 10);
        Assert.False(res.IsSuccess);
        Assert.Equal("NOT_A_TRIANGLE", res.Error?.Code);
    }

    [Fact]
    public void CalculatorEngine_TracksHistoryAndGuardsZeroDivision()
    {
        var calc = new CalculatorEngine();
        Assert.Equal(15m, calc.Evaluate(10m, Operation.Add, 5m).Value);
        Assert.Equal(2.5m, calc.Evaluate(5m, Operation.Divide, 2m).Value);
        Assert.Equal("DIVIDE_BY_ZERO", calc.Evaluate(10m, Operation.Divide, 0m).Error?.Code);
        Assert.Equal(2, calc.History.Count);
    }

    [Theory]
    [InlineData(50, 1.75, BmiCategory.Underweight)]
    [InlineData(70, 1.75, BmiCategory.NormalWeight)]
    [InlineData(82, 1.75, BmiCategory.Overweight)]
    [InlineData(100, 1.75, BmiCategory.ObesityClassI)]
    [InlineData(130, 1.75, BmiCategory.ObesityClassIII)]
    public void BmiCalculator_ClassifiesWhoBandsAccurately(decimal weight, decimal height, BmiCategory expected)
    {
        Result<BmiAssessment> res = BmiCalculator.Assess(weight, height);
        Assert.True(res.IsSuccess);
        Assert.Equal(expected, res.Value!.Category);
    }

    [Fact]
    public void DiscountEngine_ComposesPoliciesAndCapsAtGrossTotal()
    {
        var engine = new CompositeDiscountEngine([
            new PercentageDiscountPolicy(0.10m),
            new LoyaltyTierDiscountPolicy(),
            new MinimumOrderDiscountPolicy(100m, 20m)
        ]);

        Result<(decimal Discount, decimal FinalAmount)> goldOrder = engine.Apply(new OrderContext(200m, LoyaltyTier.Gold));
        Assert.True(goldOrder.IsSuccess);
        Assert.Equal(64m, goldOrder.Value.Discount);
        Assert.Equal(136m, goldOrder.Value.FinalAmount);

        CompositeDiscountEngine tinyEngine = new([new MinimumOrderDiscountPolicy(10m, 50m)]);
        Result<(decimal Discount, decimal FinalAmount)> maxed = tinyEngine.Apply(new OrderContext(25m, LoyaltyTier.Standard));
        Assert.Equal(25m, maxed.Value.Discount);
        Assert.Equal(0m, maxed.Value.FinalAmount);
    }

    [Fact]
    public void TextAndStats_HandlesPalindromesFrequenciesAndSummary()
    {
        Assert.True(TextAndStats.IsAlphanumericPalindrome("Socorram-me, subi no onibus em Marrocos!"));
        Assert.False(TextAndStats.IsAlphanumericPalindrome("Fatec Sorocaba"));

        IReadOnlyDictionary<string, int> freq = TextAndStats.WordFrequencies("C# e Java; java, Java!");
        Assert.Equal(3, freq["java"]);
        Assert.Equal(1, freq["C#"]);

        Result<NumericSummary> stats = TextAndStats.Summarize([10m, 2m, 4m, 6m]);
        Assert.True(stats.IsSuccess);
        Assert.Equal(2m, stats.Value!.Min);
        Assert.Equal(10m, stats.Value.Max);
        Assert.Equal(5.5m, stats.Value.Mean);
        Assert.Equal(5m, stats.Value.Median);
        Assert.False(TextAndStats.Summarize([]).IsSuccess);
    }
}
