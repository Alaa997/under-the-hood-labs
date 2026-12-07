using Npgsql;
using Prometheus;

var builder = WebApplication.CreateBuilder(args);
var connStr = builder.Configuration.GetConnectionString("Postgres")
    ?? "Host=postgres;Port=5432;Database=smartstore_db;Username=smartstore;Password=change_me_in_production_2026";

var app = builder.Build();

app.UseHttpMetrics();
app.MapMetrics("/metrics");

app.MapGet("/health", () => Results.Ok(new { service = "user-api", status = "healthy" }));

app.MapGet("/api/users", async () =>
{
    var users = new List<UserDto>();
    await using var conn = new NpgsqlConnection(connStr);
    await conn.OpenAsync();

    await using var cmd = new NpgsqlCommand(
        "SELECT id, email, display_name, tier FROM users ORDER BY id", conn);
    await using var reader = await cmd.ExecuteReaderAsync();
    while (await reader.ReadAsync())
    {
        users.Add(new UserDto(
            reader.GetInt32(0),
            reader.GetString(1),
            reader.GetString(2),
            reader.GetString(3)));
    }
    return Results.Ok(users);
});

app.Run("http://0.0.0.0:5002");

public record UserDto(int Id, string Email, string DisplayName, string Tier);
