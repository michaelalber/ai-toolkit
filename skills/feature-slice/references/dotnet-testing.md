# Vertical Slice Testing Patterns

## Contents

- Overview
- Test Project Structure
- Test Database (SQL Server)
- Unit Testing Handlers
- Testing Validators
- Integration Testing With WebApplicationFactory
- Testing Pipeline Behaviors
- Test Helpers and Utilities
- Test Execution Patterns
- Test Design Rules

## Overview

Testing vertical slices follows the same isolation principle as the architecture itself: each feature's tests are self-contained and independent. Tests are organized to mirror the feature folder structure, making it easy to find, run, and maintain tests for any given feature.

## Test Project Structure

```
tests/MyApp.Tests/
  Features/
    Orders/
      CreateOrder/
        CreateOrderHandlerTests.cs
        CreateOrderValidatorTests.cs
        CreateOrderEndpointTests.cs
      GetOrderById/
        GetOrderByIdHandlerTests.cs
        GetOrderByIdEndpointTests.cs
      GetOrdersList/
        GetOrdersListHandlerTests.cs
      CancelOrder/
        CancelOrderHandlerTests.cs
        CancelOrderValidatorTests.cs
      OrderPlaced/
        SendOrderConfirmationHandlerTests.cs
        UpdateInventoryHandlerTests.cs
  Common/
    Behaviors/
      ValidationBehaviorTests.cs
      LoggingBehaviorTests.cs
      TransactionBehaviorTests.cs
  Infrastructure/
    SqlServerFixture.cs
    WebAppFactory.cs
```

### Naming Conventions

| Test Type | Naming Pattern | Example |
|-----------|---------------|---------|
| Handler unit test | `[Feature]HandlerTests` | `CreateOrderHandlerTests` |
| Validator test | `[Feature]ValidatorTests` | `CreateOrderValidatorTests` |
| Endpoint integration test | `[Feature]EndpointTests` | `CreateOrderEndpointTests` |
| Notification handler test | `[HandlerName]Tests` | `SendOrderConfirmationHandlerTests` |

## Test Database (SQL Server)

Test against SQL Server, the production database. Do not use the EF Core InMemory provider:
Microsoft discourages it (no transactions, no raw SQL, no relational constraints, different query
behavior — learn.microsoft.com/ef/core/testing). Point `TEST_SQL_CONNECTION` at SQL Server
Developer edition or a container; without it the fixture uses LocalDB, which runs only on Windows.

Isolation follows Microsoft's "testing against your production database system" guidance:

- **Handler tests** share one database, migrated once per run. Each test class starts a
  transaction and never commits it, so its writes roll back when the context is disposed.
- **Endpoint tests** cannot share that transaction (the request runs in the app's own scope), so
  each `WebAppFactory` gets its own database, deleted when the factory is disposed.

Identity columns are database-generated: never set `Id` when seeding. Read it back after
`SaveChangesAsync`. Foreign keys are enforced, so seed every referenced row (products too).

```csharp
// tests/MyApp.Tests/Infrastructure/SqlServerFixture.cs
using Microsoft.Data.SqlClient;
using Microsoft.EntityFrameworkCore;
using MyApp.Infrastructure.Persistence;

namespace MyApp.Tests.Infrastructure;

public sealed class SqlServerFixture
{
    // LocalDB by default (Windows only); integrated security, so no secret lives in code.
    public static readonly string ServerConnection =
        Environment.GetEnvironmentVariable("TEST_SQL_CONNECTION")
        ?? @"Server=(localdb)\MSSQLLocalDB;Integrated Security=True;TrustServerCertificate=True";

    private static readonly Lock CreateLock = new();
    private static bool _created;

    public SqlServerFixture()
    {
        lock (CreateLock)
        {
            if (_created) return;
            using var db = CreateContext();
            db.Database.EnsureDeleted();
            db.Database.Migrate();   // the real migrations, not EnsureCreated
            _created = true;
        }
    }

    public static string ConnectionFor(string database) =>
        new SqlConnectionStringBuilder(ServerConnection) { InitialCatalog = database }.ConnectionString;

    public static AppDbContext CreateContext(string database = "MyAppTests") =>
        new(new DbContextOptionsBuilder<AppDbContext>()
            .UseSqlServer(ConnectionFor(database))
            .Options);
}
```

## Unit Testing Handlers

Handler tests verify business logic in isolation. The handler is instantiated directly with its dependencies -- no FreeMediator pipeline, no HTTP layer. The database is real (see Test Database above); external services are mocked with Moq.

### Basic Handler Test

```csharp
// tests/MyApp.Tests/Features/Orders/CreateOrder/CreateOrderHandlerTests.cs
using Microsoft.EntityFrameworkCore;
using MyApp.Features.Orders.CreateOrder;
using MyApp.Infrastructure.Persistence;
using MyApp.Tests.Infrastructure;
using Shouldly;
using Xunit;

namespace MyApp.Tests.Features.Orders.CreateOrder;

public class CreateOrderHandlerTests : IClassFixture<SqlServerFixture>, IDisposable
{
    private readonly AppDbContext _db;
    private readonly CreateOrderHandler _handler;

    public CreateOrderHandlerTests(SqlServerFixture _)
    {
        _db = SqlServerFixture.CreateContext();
        _db.Database.BeginTransaction();   // never committed: rolled back on Dispose
        _handler = new CreateOrderHandler(_db);
    }

    private async Task<(Customer Customer, Product[] Products)> SeedAsync(string name, int productCount)
    {
        var customer = new Customer { Name = name, Email = $"{name.ToLowerInvariant()}@example.com" };
        var products = Enumerable.Range(1, productCount)
            .Select(i => new Product { Name = $"Product {i}" })
            .ToArray();
        _db.Customers.Add(customer);
        _db.Products.AddRange(products);
        await _db.SaveChangesAsync();
        return (customer, products);
    }

    [Fact]
    public async Task Handle_WithValidCommand_CreatesOrderAndReturnsResponse()
    {
        // Arrange
        var (customer, products) = await SeedAsync("Alice", 2);

        var command = new CreateOrderCommand(
            CustomerId: customer.Id,
            Items: new List<OrderItemDto>
            {
                new(ProductId: products[0].Id, Quantity: 2, UnitPrice: 25.00m),
                new(ProductId: products[1].Id, Quantity: 1, UnitPrice: 50.00m)
            }
        );

        // Act
        var response = await _handler.Handle(command, CancellationToken.None);

        // Assert
        response.OrderId.ShouldBeGreaterThan(0);
        response.OrderNumber.ShouldStartWith("ORD-");
        response.TotalAmount.ShouldBe(100.00m);
        response.CreatedAt.ShouldBe(DateTime.UtcNow, TimeSpan.FromSeconds(5));
    }

    [Fact]
    public async Task Handle_WithMultipleItems_CalculatesTotalCorrectly()
    {
        // Arrange
        var (customer, products) = await SeedAsync("Bob", 3);

        var command = new CreateOrderCommand(
            CustomerId: customer.Id,
            Items: new List<OrderItemDto>
            {
                new(ProductId: products[0].Id, Quantity: 3, UnitPrice: 10.00m),
                new(ProductId: products[1].Id, Quantity: 2, UnitPrice: 15.00m),
                new(ProductId: products[2].Id, Quantity: 1, UnitPrice: 100.00m)
            }
        );

        // Act
        var response = await _handler.Handle(command, CancellationToken.None);

        // Assert
        response.TotalAmount.ShouldBe(160.00m); // (3*10) + (2*15) + (1*100)
    }

    [Fact]
    public async Task Handle_PersistsOrderToDatabase()
    {
        // Arrange
        var (customer, products) = await SeedAsync("Carol", 1);

        var command = new CreateOrderCommand(
            CustomerId: customer.Id,
            Items: new List<OrderItemDto>
            {
                new(ProductId: products[0].Id, Quantity: 1, UnitPrice: 42.00m)
            }
        );

        // Act
        var response = await _handler.Handle(command, CancellationToken.None);

        // Assert -- clear the change tracker so the read comes from SQL Server, not the context
        _db.ChangeTracker.Clear();
        var savedOrder = await _db.Orders
            .Include(o => o.Items)
            .FirstOrDefaultAsync(o => o.Id == response.OrderId);

        savedOrder.ShouldNotBeNull();
        savedOrder.CustomerId.ShouldBe(customer.Id);
        savedOrder.Items.ShouldHaveSingleItem().Quantity.ShouldBe(1);
        savedOrder.Status.ShouldBe(OrderStatus.Pending);
    }

    public void Dispose()
    {
        _db.Dispose();
    }
}
```

### Testing Handlers With External Dependencies

Use Moq to mock external services the handler depends on (email, HTTP, clock). Never mock the
`DbContext`:

```csharp
// tests/MyApp.Tests/Features/Orders/OrderPlaced/SendOrderConfirmationHandlerTests.cs
using Moq;
using MyApp.Features.Orders.OrderPlaced;
using MyApp.Infrastructure.Persistence;
using MyApp.Tests.Infrastructure;
using Xunit;

namespace MyApp.Tests.Features.Orders.OrderPlaced;

public class SendOrderConfirmationHandlerTests : IClassFixture<SqlServerFixture>, IDisposable
{
    private readonly AppDbContext _db;
    private readonly Mock<IEmailService> _emailService = new();
    private readonly SendOrderConfirmationHandler _handler;

    public SendOrderConfirmationHandlerTests(SqlServerFixture _)
    {
        _db = SqlServerFixture.CreateContext();
        _db.Database.BeginTransaction();   // never committed: rolled back on Dispose
        _handler = new SendOrderConfirmationHandler(_emailService.Object, _db);
    }

    [Fact]
    public async Task Handle_SendsEmailToCustomer()
    {
        // Arrange
        var customer = new Customer { Name = "Alice", Email = "alice@example.com" };
        _db.Customers.Add(customer);
        await _db.SaveChangesAsync();

        var notification = new OrderPlacedNotification(
            OrderId: 42,
            OrderNumber: "ORD-20250115-ABC12345",
            CustomerId: customer.Id,
            TotalAmount: 150.00m,
            PlacedAt: DateTime.UtcNow
        );

        // Act
        await _handler.Handle(notification, CancellationToken.None);

        // Assert
        _emailService.Verify(e => e.SendAsync(
                "alice@example.com",
                It.Is<string>(s => s.Contains("ORD-20250115-ABC12345")),
                It.Is<string>(b => b.Contains("$150.00")),
                It.IsAny<CancellationToken>()),
            Times.Once);
    }

    [Fact]
    public async Task Handle_WhenCustomerNotFound_DoesNotSendEmail()
    {
        // Arrange
        var notification = new OrderPlacedNotification(
            OrderId: 42,
            OrderNumber: "ORD-123",
            CustomerId: -1, // never a generated identity value
            TotalAmount: 50.00m,
            PlacedAt: DateTime.UtcNow
        );

        // Act
        await _handler.Handle(notification, CancellationToken.None);

        // Assert
        _emailService.Verify(e => e.SendAsync(
                It.IsAny<string>(), It.IsAny<string>(), It.IsAny<string>(),
                It.IsAny<CancellationToken>()),
            Times.Never);
    }

    public void Dispose()
    {
        _db.Dispose();
    }
}
```

### Testing Query Handlers

Query handlers project data into response types. Verify the projection is correct:

```csharp
// tests/MyApp.Tests/Features/Orders/GetOrderById/GetOrderByIdHandlerTests.cs
using MyApp.Features.Orders.GetOrderById;
using MyApp.Infrastructure.Persistence;
using MyApp.Tests.Infrastructure;
using Shouldly;
using Xunit;

namespace MyApp.Tests.Features.Orders.GetOrderById;

public class GetOrderByIdHandlerTests : IClassFixture<SqlServerFixture>, IDisposable
{
    private readonly AppDbContext _db;
    private readonly GetOrderByIdHandler _handler;

    public GetOrderByIdHandlerTests(SqlServerFixture _)
    {
        _db = SqlServerFixture.CreateContext();
        _db.Database.BeginTransaction();   // never committed: rolled back on Dispose
        _handler = new GetOrderByIdHandler(_db);
    }

    [Fact]
    public async Task Handle_WhenOrderExists_ReturnsOrderWithItems()
    {
        // Arrange
        var customer = new Customer { Name = "Alice", Email = "alice@example.com" };
        var product = new Product { Name = "Widget" };
        var order = new Order
        {
            OrderNumber = "ORD-TEST-001",
            Customer = customer,
            Status = OrderStatus.Pending,
            CreatedAt = new DateTime(2025, 1, 15, 10, 0, 0, DateTimeKind.Utc),
            Items = new List<OrderItem>
            {
                new() { Product = product, Quantity = 3, UnitPrice = 25.00m }
            }
        };

        _db.Orders.Add(order);   // adds the customer and product through navigations
        await _db.SaveChangesAsync();
        _db.ChangeTracker.Clear();   // the handler must read from SQL Server

        // Act
        var response = await _handler.Handle(
            new GetOrderByIdQuery(OrderId: order.Id), CancellationToken.None);

        // Assert
        response.ShouldNotBeNull();
        response.OrderId.ShouldBe(order.Id);
        response.OrderNumber.ShouldBe("ORD-TEST-001");
        response.CustomerName.ShouldBe("Alice");
        response.TotalAmount.ShouldBe(75.00m);
        response.Status.ShouldBe("Pending");
        var item = response.Items.ShouldHaveSingleItem();
        item.ProductName.ShouldBe("Widget");
        item.LineTotal.ShouldBe(75.00m);
    }

    [Fact]
    public async Task Handle_WhenOrderDoesNotExist_ReturnsNull()
    {
        // Act
        var response = await _handler.Handle(
            new GetOrderByIdQuery(OrderId: -1), CancellationToken.None);

        // Assert
        response.ShouldBeNull();
    }

    public void Dispose()
    {
        _db.Dispose();
    }
}
```

## Testing Validators

Validator tests verify FluentValidation rules in isolation. No handler, no database, no HTTP.

```csharp
// tests/MyApp.Tests/Features/Orders/CreateOrder/CreateOrderValidatorTests.cs
using FluentValidation.TestHelper;
using MyApp.Features.Orders.CreateOrder;
using Xunit;

namespace MyApp.Tests.Features.Orders.CreateOrder;

public class CreateOrderValidatorTests
{
    private readonly CreateOrderValidator _validator = new();

    [Fact]
    public void Validate_WithValidCommand_HasNoErrors()
    {
        // Arrange
        var command = new CreateOrderCommand(
            CustomerId: 1,
            Items: new List<OrderItemDto>
            {
                new(ProductId: 10, Quantity: 2, UnitPrice: 25.00m)
            }
        );

        // Act
        var result = _validator.TestValidate(command);

        // Assert
        result.ShouldNotHaveAnyValidationErrors();
    }

    [Fact]
    public void Validate_WithZeroCustomerId_HasError()
    {
        // Arrange
        var command = new CreateOrderCommand(
            CustomerId: 0,
            Items: new List<OrderItemDto>
            {
                new(ProductId: 10, Quantity: 1, UnitPrice: 10.00m)
            }
        );

        // Act
        var result = _validator.TestValidate(command);

        // Assert
        result.ShouldHaveValidationErrorFor(x => x.CustomerId)
            .WithErrorMessage("A valid customer is required.");
    }

    [Fact]
    public void Validate_WithEmptyItems_HasError()
    {
        // Arrange
        var command = new CreateOrderCommand(
            CustomerId: 1,
            Items: new List<OrderItemDto>()
        );

        // Act
        var result = _validator.TestValidate(command);

        // Assert
        result.ShouldHaveValidationErrorFor(x => x.Items)
            .WithErrorMessage("At least one item is required.");
    }

    [Fact]
    public void Validate_WithZeroQuantity_HasError()
    {
        // Arrange
        var command = new CreateOrderCommand(
            CustomerId: 1,
            Items: new List<OrderItemDto>
            {
                new(ProductId: 10, Quantity: 0, UnitPrice: 25.00m)
            }
        );

        // Act
        var result = _validator.TestValidate(command);

        // Assert
        result.ShouldHaveValidationErrorFor("Items[0].Quantity")
            .WithErrorMessage("Quantity must be at least 1.");
    }

    [Fact]
    public void Validate_WithNegativeUnitPrice_HasError()
    {
        // Arrange
        var command = new CreateOrderCommand(
            CustomerId: 1,
            Items: new List<OrderItemDto>
            {
                new(ProductId: 10, Quantity: 1, UnitPrice: -5.00m)
            }
        );

        // Act
        var result = _validator.TestValidate(command);

        // Assert
        result.ShouldHaveValidationErrorFor("Items[0].UnitPrice")
            .WithErrorMessage("Unit price must be positive.");
    }

    [Fact]
    public void Validate_WithLongShippingNotes_HasError()
    {
        // Arrange
        var command = new CreateOrderCommand(
            CustomerId: 1,
            Items: new List<OrderItemDto>
            {
                new(ProductId: 10, Quantity: 1, UnitPrice: 10.00m)
            },
            ShippingNotes: new string('A', 501)
        );

        // Act
        var result = _validator.TestValidate(command);

        // Assert
        result.ShouldHaveValidationErrorFor(x => x.ShippingNotes)
            .WithErrorMessage("Shipping notes cannot exceed 500 characters.");
    }

    [Fact]
    public void Validate_WithNullShippingNotes_HasNoError()
    {
        // Arrange
        var command = new CreateOrderCommand(
            CustomerId: 1,
            Items: new List<OrderItemDto>
            {
                new(ProductId: 10, Quantity: 1, UnitPrice: 10.00m)
            },
            ShippingNotes: null
        );

        // Act
        var result = _validator.TestValidate(command);

        // Assert
        result.ShouldNotHaveValidationErrorFor(x => x.ShippingNotes);
    }
}
```

## Integration Testing With WebApplicationFactory

Integration tests verify the full pipeline: HTTP request -> endpoint -> mediator -> pipeline behaviors -> handler -> database -> response.

### Custom WebApplicationFactory

Each factory (one per test class) gets its own SQL Server database, migrated on creation and
deleted on dispose, so test classes run in parallel without seeing each other's rows.

```csharp
// tests/MyApp.Tests/Infrastructure/WebAppFactory.cs
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.AspNetCore.TestHost;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using MyApp.Infrastructure.Persistence;

namespace MyApp.Tests.Infrastructure;

public class WebAppFactory : WebApplicationFactory<Program>
{
    private readonly string _database = $"MyAppTests_{Guid.NewGuid():N}";

    public WebAppFactory()
    {
        using var db = SqlServerFixture.CreateContext(_database);
        db.Database.Migrate();
    }

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        builder.UseEnvironment("Testing");
        builder.ConfigureTestServices(services =>
        {
            // AddDbContext again does not remove the app's registration: drop every
            // descriptor generic over the context first, then point it at this test database.
            var existing = services
                .Where(d => d.ServiceType == typeof(AppDbContext)
                    || d.ServiceType.GenericTypeArguments.Contains(typeof(AppDbContext)))
                .ToList();
            foreach (var descriptor in existing)
            {
                services.Remove(descriptor);
            }

            services.AddDbContext<AppDbContext>(o =>
                o.UseSqlServer(SqlServerFixture.ConnectionFor(_database)));
        });
    }

    protected override void Dispose(bool disposing)
    {
        if (disposing)
        {
            using var db = SqlServerFixture.CreateContext(_database);
            db.Database.EnsureDeleted();   // idempotent, safe if Dispose runs twice
        }
        base.Dispose(disposing);
    }

    /// <summary>
    /// Seed data for a specific test and return what the test needs (usually generated ids).
    /// </summary>
    public async Task<T> SeedDataAsync<T>(Func<AppDbContext, Task<T>> seedAction)
    {
        using var scope = Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        return await seedAction(db);
    }
}
```

### Endpoint Integration Tests

```csharp
// tests/MyApp.Tests/Features/Orders/CreateOrder/CreateOrderEndpointTests.cs
using System.Net;
using System.Net.Http.Json;
using MyApp.Features.Orders.CreateOrder;
using MyApp.Infrastructure.Persistence;
using MyApp.Tests.Infrastructure;
using Shouldly;
using Xunit;

namespace MyApp.Tests.Features.Orders.CreateOrder;

public class CreateOrderEndpointTests : IClassFixture<WebAppFactory>
{
    private readonly HttpClient _client;
    private readonly WebAppFactory _factory;

    public CreateOrderEndpointTests(WebAppFactory factory)
    {
        _factory = factory;
        _client = factory.CreateClient();
    }

    [Fact]
    public async Task Post_WithValidOrder_Returns201Created()
    {
        // Arrange
        var (customerId, productId) = await _factory.SeedDataAsync(async db =>
        {
            var customer = new Customer { Name = "Alice", Email = "alice@example.com" };
            var product = new Product { Name = "Widget" };
            db.Customers.Add(customer);
            db.Products.Add(product);
            await db.SaveChangesAsync();
            return (customer.Id, product.Id);
        });

        var command = new CreateOrderCommand(
            CustomerId: customerId,
            Items: new List<OrderItemDto>
            {
                new(ProductId: productId, Quantity: 2, UnitPrice: 25.00m)
            }
        );

        // Act
        var response = await _client.PostAsJsonAsync("/api/orders", command);

        // Assert
        response.StatusCode.ShouldBe(HttpStatusCode.Created);

        var body = await response.Content.ReadFromJsonAsync<CreateOrderResponse>();
        body.ShouldNotBeNull();
        body.OrderId.ShouldBeGreaterThan(0);
        body.TotalAmount.ShouldBe(50.00m);

        response.Headers.Location.ShouldNotBeNull();
        response.Headers.Location.ToString().ShouldContain($"/api/orders/{body.OrderId}");
    }

    [Fact]
    public async Task Post_WithEmptyItems_Returns400ValidationError()
    {
        // Arrange
        var command = new CreateOrderCommand(
            CustomerId: 1,
            Items: new List<OrderItemDto>()
        );

        // Act
        var response = await _client.PostAsJsonAsync("/api/orders", command);

        // Assert
        response.StatusCode.ShouldBe(HttpStatusCode.BadRequest);

        var body = await response.Content.ReadAsStringAsync();
        body.ShouldContain("At least one item is required");
    }

    [Fact]
    public async Task Post_WithInvalidCustomerId_Returns400ValidationError()
    {
        // Arrange
        var command = new CreateOrderCommand(
            CustomerId: 0,
            Items: new List<OrderItemDto>
            {
                new(ProductId: 10, Quantity: 1, UnitPrice: 10.00m)
            }
        );

        // Act
        var response = await _client.PostAsJsonAsync("/api/orders", command);

        // Assert
        response.StatusCode.ShouldBe(HttpStatusCode.BadRequest);

        var body = await response.Content.ReadAsStringAsync();
        body.ShouldContain("A valid customer is required");
    }
}
```

```csharp
// tests/MyApp.Tests/Features/Orders/GetOrderById/GetOrderByIdEndpointTests.cs
using System.Net;
using System.Net.Http.Json;
using MyApp.Features.Orders.GetOrderById;
using MyApp.Infrastructure.Persistence;
using MyApp.Tests.Infrastructure;
using Shouldly;
using Xunit;

namespace MyApp.Tests.Features.Orders.GetOrderById;

public class GetOrderByIdEndpointTests : IClassFixture<WebAppFactory>
{
    private readonly HttpClient _client;
    private readonly WebAppFactory _factory;

    public GetOrderByIdEndpointTests(WebAppFactory factory)
    {
        _factory = factory;
        _client = factory.CreateClient();
    }

    [Fact]
    public async Task Get_WhenOrderExists_Returns200WithOrder()
    {
        // Arrange
        var orderId = await _factory.SeedDataAsync(async db =>
        {
            var order = new Order
            {
                OrderNumber = "ORD-TEST",
                Customer = new Customer { Name = "Alice", Email = "alice@example.com" },
                Status = OrderStatus.Pending,
                CreatedAt = DateTime.UtcNow,
                Items = new List<OrderItem>
                {
                    new() { Product = new Product { Name = "Widget" }, Quantity = 2, UnitPrice = 25.00m }
                }
            };
            db.Orders.Add(order);
            await db.SaveChangesAsync();
            return order.Id;
        });

        // Act
        var response = await _client.GetAsync($"/api/orders/{orderId}");

        // Assert
        response.StatusCode.ShouldBe(HttpStatusCode.OK);

        var body = await response.Content.ReadFromJsonAsync<GetOrderByIdResponse>();
        body.ShouldNotBeNull();
        body.OrderNumber.ShouldBe("ORD-TEST");
        body.CustomerName.ShouldBe("Alice");
        body.Items.ShouldHaveSingleItem();
    }

    [Fact]
    public async Task Get_WhenOrderDoesNotExist_Returns404()
    {
        // Act
        var response = await _client.GetAsync("/api/orders/-1");

        // Assert
        response.StatusCode.ShouldBe(HttpStatusCode.NotFound);
    }
}
```

## Testing Pipeline Behaviors

Pipeline behaviors are infrastructure. Test them in isolation -- see [Pipeline Behaviors](dotnet-pipeline-behaviors.md) for complete behavior test examples.

Summary of what to test for each behavior:

### Validation Behavior
```
┌──────────────────────────────────────────────────────────┐
│ Validation Behavior Test Checklist                        │
├──────────────────────────────────────────────────────────┤
│ [ ] No validators registered -> calls next()             │
│ [ ] Validation passes -> calls next()                    │
│ [ ] Validation fails -> throws ValidationException       │
│ [ ] Multiple validators -> all are executed              │
│ [ ] Failure contains correct property names and messages │
│ [ ] next() is NOT called when validation fails           │
└──────────────────────────────────────────────────────────┘
```

### Logging Behavior
```
┌──────────────────────────────────────────────────────────┐
│ Logging Behavior Test Checklist                           │
├──────────────────────────────────────────────────────────┤
│ [ ] Logs request name and payload on entry               │
│ [ ] Logs elapsed time on success                         │
│ [ ] Logs error details on exception                      │
│ [ ] Exception is re-thrown (not swallowed)               │
│ [ ] Slow requests trigger warning log                    │
└──────────────────────────────────────────────────────────┘
```

### Transaction Behavior
```
┌──────────────────────────────────────────────────────────┐
│ Transaction Behavior Test Checklist                       │
├──────────────────────────────────────────────────────────┤
│ [ ] Non-transactional request -> no transaction          │
│ [ ] Transactional request -> wraps in transaction        │
│ [ ] Handler success -> transaction committed             │
│ [ ] Handler exception -> transaction rolled back         │
│ [ ] Already in transaction -> does not nest              │
└──────────────────────────────────────────────────────────┘
```

### Caching Behavior
```
┌──────────────────────────────────────────────────────────┐
│ Caching Behavior Test Checklist                           │
├──────────────────────────────────────────────────────────┤
│ [ ] Non-cacheable request -> calls next() directly       │
│ [ ] Cache miss -> calls next(), stores result            │
│ [ ] Cache hit -> returns cached value, skips next()      │
│ [ ] Null response -> not cached                          │
│ [ ] Cache duration is respected                          │
│ [ ] Cache invalidation removes the correct keys          │
└──────────────────────────────────────────────────────────┘
```

## Test Helpers and Utilities

The two helpers are `SqlServerFixture` (Test Database, above) and `WebAppFactory` (Integration
Testing, above). Test packages: `xunit`, `Shouldly`, `Moq` (never 4.20.0, which shipped
SponsorLink), `Microsoft.AspNetCore.Mvc.Testing`; the SQL Server provider comes in through the app
project. Write assertions with Shouldly directly; add no custom assertion layer.

### Running the tests

```bash
# Windows, LocalDB: no setup
dotnet test

# Linux/macOS or CI: SQL Server Developer edition or a container (password from a secret store)
export TEST_SQL_CONNECTION="Server=localhost,1433;User Id=sa;Password=$SA_PASSWORD;TrustServerCertificate=True"
dotnet test
```

## Test Execution Patterns

### Running Tests by Feature

```bash
# Run all tests for a specific feature
dotnet test --filter "FullyQualifiedName~Features.Orders.CreateOrder"

# Run only handler tests for a feature
dotnet test --filter "FullyQualifiedName~CreateOrderHandlerTests"

# Run only validator tests for a feature
dotnet test --filter "FullyQualifiedName~CreateOrderValidatorTests"

# Run only endpoint (integration) tests for a feature
dotnet test --filter "FullyQualifiedName~CreateOrderEndpointTests"

# Run all tests for a domain area
dotnet test --filter "FullyQualifiedName~Features.Orders"
```

### Test Categories With Traits

Use xUnit traits to categorize tests:

```csharp
[Fact]
[Trait("Category", "Unit")]
[Trait("Feature", "CreateOrder")]
public async Task Handle_WithValidCommand_CreatesOrder()
{
    // ...
}

[Fact]
[Trait("Category", "Integration")]
[Trait("Feature", "CreateOrder")]
public async Task Post_WithValidOrder_Returns201()
{
    // ...
}
```

```bash
# Run only unit tests
dotnet test --filter "Category=Unit"

# Run only integration tests
dotnet test --filter "Category=Integration"

# Run all tests for a feature across all categories
dotnet test --filter "Feature=CreateOrder"
```

## Test Design Rules

### Do

- Mirror the feature folder structure in the test project
- Test handlers directly for unit tests (no mediator pipeline)
- Use `WebApplicationFactory` for integration tests that verify the full pipeline
- Test validators using FluentValidation's `TestValidate` extension
- Test each validator rule independently with a dedicated test
- Test against SQL Server: a never-committed transaction per handler test class, a database per `WebAppFactory`
- Use `IDisposable` on test classes to dispose the `DbContext` (which rolls back the transaction)
- Let SQL Server generate ids; read them back after `SaveChangesAsync`
- Assert with Shouldly; mock external services with Moq

### Do Not

- Share test data between test classes (violates test isolation)
- Test handler logic through the HTTP endpoint in unit tests (too much ceremony)
- Mock the mediator in handler tests (the handler IS the unit under test)
- Create shared test base classes for handlers (same anti-pattern as production code)
- Test internal implementation details (test behavior: what goes in, what comes out)
- Use the EF Core InMemory provider or SQLite as a stand-in for SQL Server (they hide constraint, transaction and SQL-translation bugs)
- Mock `DbContext` or `DbSet`
- Use FluentAssertions or NSubstitute (house stack is Shouldly + Moq)
- Skip testing validators ("the validation is simple" -- it always grows)
