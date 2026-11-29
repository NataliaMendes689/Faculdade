namespace Toolkit;

public enum BmiCategory
{
    Underweight,
    NormalWeight,
    Overweight,
    ObesityClassI,
    ObesityClassII,
    ObesityClassIII
}

public sealed record BmiAssessment(decimal Value, BmiCategory Category);

public static class BmiCalculator
{
    public static Result<BmiAssessment> Assess(decimal weightKg, decimal heightMeters)
    {
        if (weightKg <= 0m)
        {
            return Result<BmiAssessment>.Failure("INVALID_WEIGHT", "Weight must be positive.");
        }
        if (heightMeters <= 0m)
        {
            return Result<BmiAssessment>.Failure("INVALID_HEIGHT", "Height must be positive.");
        }

        decimal bmi = decimal.Round(weightKg / (heightMeters * heightMeters), 2, MidpointRounding.ToEven);
        BmiCategory category = bmi switch
        {
            < 18.5m => BmiCategory.Underweight,
            < 25.0m => BmiCategory.NormalWeight,
            < 30.0m => BmiCategory.Overweight,
            < 35.0m => BmiCategory.ObesityClassI,
            < 40.0m => BmiCategory.ObesityClassII,
            _ => BmiCategory.ObesityClassIII
        };

        return Result<BmiAssessment>.Success(new BmiAssessment(bmi, category));
    }
}
