package fatec.poo.advanced;

public sealed interface Shape permits Shape.Circle, Shape.Rectangle, Shape.Triangle {

    default double area() {
        return switch (this) {
            case Circle c -> Math.PI * c.radius() * c.radius();
            case Rectangle r -> r.width() * r.height();
            case Triangle t -> {
                double s = (t.a() + t.b() + t.c()) / 2.0;
                yield Math.sqrt(s * (s - t.a()) * (s - t.b()) * (s - t.c()));
            }
        };
    }

    default double perimeter() {
        return switch (this) {
            case Circle c -> 2.0 * Math.PI * c.radius();
            case Rectangle r -> 2.0 * (r.width() + r.height());
            case Triangle t -> t.a() + t.b() + t.c();
        };
    }

    record Circle(double radius) implements Shape {
        public Circle {
            if (!Double.isFinite(radius) || radius <= 0.0) {
                throw new IllegalArgumentException("Radius must be positive");
            }
        }
    }

    record Rectangle(double width, double height) implements Shape {
        public Rectangle {
            if (!Double.isFinite(width) || width <= 0.0 || !Double.isFinite(height) || height <= 0.0) {
                throw new IllegalArgumentException("Width and height must be positive");
            }
        }
    }

    record Triangle(double a, double b, double c) implements Shape {
        public Triangle {
            if (!Double.isFinite(a) || a <= 0.0 || !Double.isFinite(b) || b <= 0.0 || !Double.isFinite(c) || c <= 0.0) {
                throw new IllegalArgumentException("Triangle sides must be positive");
            }
            if (a + b <= c || a + c <= b || b + c <= a) {
                throw new IllegalArgumentException("Triangle inequality violated");
            }
        }
    }
}
