namespace Toolkit;

public sealed record DomainError(string Code, string Message);

public readonly record struct Result<T>
{
    public bool IsSuccess { get; }
    public T? Value { get; }
    public DomainError? Error { get; }

    private Result(bool isSuccess, T? value, DomainError? error)
    {
        IsSuccess = isSuccess;
        Value = value;
        Error = error;
    }

    public static Result<T> Success(T value) => new(true, value, null);

    public static Result<T> Failure(string code, string message) =>
        new(false, default, new DomainError(code, message));

    public Result<TOut> Map<TOut>(Func<T, TOut> mapper) =>
        IsSuccess && Value is not null
            ? Result<TOut>.Success(mapper(Value))
            : new Result<TOut>(false, default, Error);

    public TResult Match<TResult>(Func<T, TResult> onSuccess, Func<DomainError, TResult> onFailure) =>
        IsSuccess && Value is not null
            ? onSuccess(Value)
            : onFailure(Error ?? new DomainError("UNKNOWN", "Unknown failure"));
}
