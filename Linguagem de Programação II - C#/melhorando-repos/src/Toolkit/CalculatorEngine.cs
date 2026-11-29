namespace Toolkit;

public enum Operation
{
    Add,
    Subtract,
    Multiply,
    Divide
}

public sealed record CalculationEntry(decimal Left, Operation Operation, decimal Right, decimal Result);

public sealed class CalculatorEngine
{
    private readonly List<CalculationEntry> _history = [];

    public IReadOnlyList<CalculationEntry> History => _history.AsReadOnly();

    public Result<decimal> Evaluate(decimal left, Operation operation, decimal right)
    {
        if (operation == Operation.Divide && right == 0m)
        {
            return Result<decimal>.Failure("DIVIDE_BY_ZERO", "Cannot divide by zero.");
        }

        decimal value = operation switch
        {
            Operation.Add => left + right,
            Operation.Subtract => left - right,
            Operation.Multiply => left * right,
            Operation.Divide => decimal.Round(left / right, 6, MidpointRounding.ToEven),
            _ => throw new ArgumentOutOfRangeException(nameof(operation))
        };

        _history.Add(new CalculationEntry(left, operation, right, value));
        return Result<decimal>.Success(value);
    }
}
