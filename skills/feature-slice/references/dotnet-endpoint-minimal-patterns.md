# Endpoint Patterns Reference

## Contents

- Project Setup
- Program.cs Setup
- Basic Endpoint Group
- Request Models
- Validators
- OpenAPI Rich Documentation
- Standard Response Types
- Error Handling

> Extracted from the .NET Minimal API entry file (`dotnet-endpoint-minimal.md`) for detailed endpoint group templates, request models, validators, and OpenAPI documentation patterns.

## Project Setup

```xml
<Project Sdk="Microsoft.NET.Sdk.Web">

  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
  </PropertyGroup>

  <ItemGroup>
    <!-- OpenAPI: built in since .NET 9; Swashbuckle is no longer in the template -->
    <PackageReference Include="Microsoft.AspNetCore.OpenApi" Version="10.*" />

    <!-- Versioning (ApiExplorer sets each endpoint's GroupName to v1, v2, ...) -->
    <PackageReference Include="Asp.Versioning.Http" Version="10.*" />
    <PackageReference Include="Asp.Versioning.Mvc.ApiExplorer" Version="10.*" />

    <!-- Validation -->
    <PackageReference Include="FluentValidation" Version="12.*" />
    <PackageReference Include="FluentValidation.DependencyInjectionExtensions" Version="12.*" />

    <!-- CQRS -->
    <PackageReference Include="FreeMediator" Version="1.*" />
  </ItemGroup>

</Project>
```

## Program.cs Setup

```csharp
using Asp.Versioning;
using MyApp.Features;

var builder = WebApplication.CreateBuilder(args);

// Add services
// One OpenAPI document per API version; each includes endpoints whose GroupName matches
builder.Services.AddOpenApi("v1");
builder.Services.AddOpenApi("v2");

// API Versioning
builder.Services.AddApiVersioning(options =>
{
    options.DefaultApiVersion = new ApiVersion(1, 0);
    options.AssumeDefaultVersionWhenUnspecified = true;
    options.ReportApiVersions = true;
    options.ApiVersionReader = ApiVersionReader.Combine(
        new UrlSegmentApiVersionReader(),
        new HeaderApiVersionReader("X-Api-Version"));
})
.AddApiExplorer(options => options.GroupNameFormat = "'v'VVV"); // GroupName "v1"/"v2" matches the document names

// FreeMediator
builder.Services.AddFreeMediator(typeof(Program).Assembly);

// FluentValidation
builder.Services.AddValidatorsFromAssemblyContaining<Program>();

// DbContext
builder.Services.AddDbContext<AppDbContext>(options =>
    options.UseSqlServer(builder.Configuration.GetConnectionString("Default")));

// Authentication
builder.Services.AddAuthentication().AddJwtBearer();
builder.Services.AddAuthorization();

var app = builder.Build();

// Configure pipeline
if (app.Environment.IsDevelopment())
{
    app.MapOpenApi(); // serves /openapi/v1.json and /openapi/v2.json; add a UI (e.g. Scalar) separately if wanted
}

app.UseHttpsRedirection();
app.UseAuthentication();
app.UseAuthorization();

// Map endpoints
var api = app.NewVersionedApi();

api.MapUsersEndpoints();
api.MapOrdersEndpoints();
// Add more endpoint groups...

app.Run();
```

## Basic Endpoint Group

```csharp
// Features/Users/UsersEndpoints.cs
using Microsoft.AspNetCore.Http.HttpResults;
using MyApp.Features.Users.Commands;
using MyApp.Features.Users.Queries;
using MyApp.Features.Users.DTOs;

namespace MyApp.Features.Users;

public static class UsersEndpoints
{
    public static IEndpointRouteBuilder MapUsersEndpoints(this IEndpointRouteBuilder app)
    {
        var group = app.MapGroup("/api/v{version:apiVersion}/users")
            .WithTags("Users")
            .RequireAuthorization();

        group.MapGet("/", GetUsers)
            .WithName("GetUsers")
            .WithSummary("Get all users")
            .WithDescription("Returns a paginated list of users")
            .Produces<PagedResult<UserListDto>>(200)
            .Produces(401);

        group.MapGet("/{id:int}", GetUserById)
            .WithName("GetUserById")
            .WithSummary("Get user by ID")
            .Produces<UserDto>(200)
            .Produces(404)
            .Produces(401);

        group.MapPost("/", CreateUser)
            .WithName("CreateUser")
            .WithSummary("Create a new user")
            .Accepts<CreateUserRequest>("application/json")
            .Produces<UserDto>(201)
            .Produces<ValidationProblemDetails>(400)
            .Produces(401);

        group.MapPut("/{id:int}", UpdateUser)
            .WithName("UpdateUser")
            .WithSummary("Update an existing user")
            .Accepts<UpdateUserRequest>("application/json")
            .Produces(204)
            .Produces<ValidationProblemDetails>(400)
            .Produces(404)
            .Produces(401);

        group.MapDelete("/{id:int}", DeleteUser)
            .WithName("DeleteUser")
            .WithSummary("Delete a user")
            .Produces(204)
            .Produces(404)
            .Produces(401);

        return app;
    }

    // Handler methods
    private static async Task<Ok<PagedResult<UserListDto>>> GetUsers(
        [AsParameters] GetUsersRequest request,
        IMediator mediator,
        CancellationToken ct)
    {
        var result = await mediator.Send(new GetUserListQuery(
            request.Page,
            request.PageSize,
            request.Search,
            request.DepartmentId), ct);

        return TypedResults.Ok(result);
    }

    private static async Task<Results<Ok<UserDto>, NotFound>> GetUserById(
        int id,
        IMediator mediator,
        CancellationToken ct)
    {
        var user = await mediator.Send(new GetUserByIdQuery(id), ct);

        return user is not null
            ? TypedResults.Ok(user)
            : TypedResults.NotFound();
    }

    private static async Task<Results<Created<UserDto>, ValidationProblem>> CreateUser(
        CreateUserRequest request,
        IValidator<CreateUserRequest> validator,
        IMediator mediator,
        CancellationToken ct)
    {
        var validation = await validator.ValidateAsync(request, ct);
        if (!validation.IsValid)
        {
            return TypedResults.ValidationProblem(validation.ToDictionary());
        }

        var result = await mediator.Send(new CreateUserCommand(
            request.FirstName,
            request.LastName,
            request.Email,
            request.DepartmentId), ct);

        if (!result.IsSuccess)
        {
            return TypedResults.ValidationProblem(new Dictionary<string, string[]>
            {
                { "Error", new[] { result.Error! } }
            });
        }

        var user = await mediator.Send(new GetUserByIdQuery(result.Value), ct);
        return TypedResults.Created($"/api/v1/users/{result.Value}", user);
    }

    private static async Task<Results<NoContent, NotFound, ValidationProblem>> UpdateUser(
        int id,
        UpdateUserRequest request,
        IValidator<UpdateUserRequest> validator,
        IMediator mediator,
        CancellationToken ct)
    {
        var validation = await validator.ValidateAsync(request, ct);
        if (!validation.IsValid)
        {
            return TypedResults.ValidationProblem(validation.ToDictionary());
        }

        var result = await mediator.Send(new UpdateUserCommand(
            id,
            request.FirstName,
            request.LastName,
            request.Email,
            request.DepartmentId), ct);

        return result.IsSuccess
            ? TypedResults.NoContent()
            : TypedResults.NotFound();
    }

    private static async Task<Results<NoContent, NotFound>> DeleteUser(
        int id,
        IMediator mediator,
        CancellationToken ct)
    {
        var result = await mediator.Send(new DeleteUserCommand(id), ct);

        return result.IsSuccess
            ? TypedResults.NoContent()
            : TypedResults.NotFound();
    }
}
```

## Request Models

```csharp
// Features/Users/Requests/GetUsersRequest.cs
namespace MyApp.Features.Users.Requests;

public record GetUsersRequest(
    int Page = 1,
    int PageSize = 20,
    string? Search = null,
    int? DepartmentId = null);

// Features/Users/Requests/CreateUserRequest.cs
public record CreateUserRequest(
    string FirstName,
    string LastName,
    string Email,
    int DepartmentId);

// Features/Users/Requests/UpdateUserRequest.cs
public record UpdateUserRequest(
    string FirstName,
    string LastName,
    string Email,
    int DepartmentId);
```

## Validators

```csharp
// Features/Users/Validators/CreateUserRequestValidator.cs
using FluentValidation;

namespace MyApp.Features.Users.Validators;

public class CreateUserRequestValidator : AbstractValidator<CreateUserRequest>
{
    public CreateUserRequestValidator()
    {
        RuleFor(x => x.FirstName)
            .NotEmpty().WithMessage("First name is required")
            .MaximumLength(100);

        RuleFor(x => x.LastName)
            .NotEmpty().WithMessage("Last name is required")
            .MaximumLength(100);

        RuleFor(x => x.Email)
            .NotEmpty().WithMessage("Email is required")
            .EmailAddress().WithMessage("Invalid email format")
            .MaximumLength(255);

        RuleFor(x => x.DepartmentId)
            .GreaterThan(0).WithMessage("Department is required");
    }
}
```

## OpenAPI Rich Documentation

```csharp
group.MapPost("/", CreateUser)
    .WithName("CreateUser")
    .WithSummary("Create a new user")
    .WithDescription("""
        Creates a new user in the system.

        ## Request Body
        - **firstName**: User's first name (required, max 100 chars)
        - **lastName**: User's last name (required, max 100 chars)
        - **email**: User's email address (required, must be unique)
        - **departmentId**: ID of the department (required)

        ## Response
        Returns the created user with its assigned ID.
        """)
    // WithOpenApi is deprecated in .NET 10 (ASPDEPR002); use an operation transformer
    .AddOpenApiOperationTransformer((operation, context, ct) =>
    {
        if (operation.RequestBody is not null)
            operation.RequestBody.Description = "User creation data";
        return Task.CompletedTask;
    })
    .Accepts<CreateUserRequest>("application/json")
    .Produces<UserDto>(201)
    .ProducesValidationProblem();
```

## Standard Response Types

```csharp
// Standard response types
.Produces<UserDto>(200)                    // Success with data
.Produces(201)                             // Created
.Produces(204)                             // No content
.Produces(400)                             // Bad request
.Produces(401)                             // Unauthorized
.Produces(403)                             // Forbidden
.Produces(404)                             // Not found
.Produces(500)                             // Server error

// Problem details
.ProducesValidationProblem()               // 400 with validation errors
.ProducesProblem(500)                      // Problem details response
```

## Error Handling

### Global Error Handler

```csharp
// Middleware
app.UseExceptionHandler(errorApp =>
{
    errorApp.Run(async context =>
    {
        context.Response.ContentType = "application/problem+json";

        var exception = context.Features.Get<IExceptionHandlerFeature>()?.Error;

        var problem = new ProblemDetails
        {
            Status = StatusCodes.Status500InternalServerError,
            Title = "An error occurred",
            Detail = app.Environment.IsDevelopment() ? exception?.Message : null
        };

        context.Response.StatusCode = problem.Status.Value;
        await context.Response.WriteAsJsonAsync(problem);
    });
});
```

### Endpoint-Level Error Handling

```csharp
private static async Task<Results<Ok<UserDto>, NotFound, Problem>> GetUserById(
    int id,
    IMediator mediator,
    CancellationToken ct)
{
    try
    {
        var user = await mediator.Send(new GetUserByIdQuery(id), ct);
        return user is not null
            ? TypedResults.Ok(user)
            : TypedResults.NotFound();
    }
    catch (Exception ex)
    {
        return TypedResults.Problem(
            detail: ex.Message,
            statusCode: 500,
            title: "An error occurred");
    }
}
```
