namespace Toolkit;

public enum TriangleKind
{
    Equilateral,
    Isosceles,
    Scalene
}

public static class Geometry
{
    public static Result<double> CylinderVolume(double radius, double height)
    {
        if (double.IsNaN(radius) || double.IsInfinity(radius) || radius <= 0)
        {
            return Result<double>.Failure("INVALID_RADIUS", "Radius must be a finite positive number.");
        }
        if (double.IsNaN(height) || double.IsInfinity(height) || height <= 0)
        {
            return Result<double>.Failure("INVALID_HEIGHT", "Height must be a finite positive number.");
        }

        double volume = Math.Round(Math.PI * radius * radius * height, 4, MidpointRounding.ToEven);
        return Result<double>.Success(volume);
    }

    public static Result<TriangleKind> ClassifyTriangle(double a, double b, double c)
    {
        if (a <= 0 || b <= 0 || c <= 0 ||
            double.IsNaN(a) || double.IsNaN(b) || double.IsNaN(c))
        {
            return Result<TriangleKind>.Failure("INVALID_SIDES", "All triangle sides must be positive.");
        }
        if (a + b <= c || a + c <= b || b + c <= a)
        {
            return Result<TriangleKind>.Failure("NOT_A_TRIANGLE", "Triangle inequality violated.");
        }

        const double eps = 1e-9;
        bool ab = Math.Abs(a - b) < eps;
        bool bc = Math.Abs(b - c) < eps;
        bool ac = Math.Abs(a - c) < eps;

        TriangleKind kind = (ab && bc) ? TriangleKind.Equilateral
            : (ab || bc || ac) ? TriangleKind.Isosceles
            : TriangleKind.Scalene;
        return Result<TriangleKind>.Success(kind);
    }
}
