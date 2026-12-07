using Npgsql;
using Prometheus;

var builder = WebApplication.CreateBuilder(args);
var connStr = builder.Configuration.GetConnectionString("Postgres")
    ?? "Host=postgres;Port=5432;Database=smartstore_db;Username=smartstore;Password=change_me_in_production_2026";

var app = builder.Build();

app.UseHttpMetrics();
app.MapMetrics("/metrics");

app.MapGet("/health", () => Results.Ok(new { service = "product-api", status = "healthy" }));

app.MapGet("/api/products", async () =>
{
    var items = new List<ProductDto>();
    await using var conn = new NpgsqlConnection(connStr);
    await conn.OpenAsync();

    await using var cmd = new NpgsqlCommand(
        "SELECT id, sku, name, category, price_cents, tags FROM products ORDER BY id", conn);
    await using var reader = await cmd.ExecuteReaderAsync();
    while (await reader.ReadAsync())
    {
        items.Add(new ProductDto(
            reader.GetInt32(0),
            reader.GetString(1),
            reader.GetString(2),
            reader.GetString(3),
            reader.GetInt32(4),
            reader.GetFieldValue<string[]>(5)));
    }
    return Results.Ok(items);
});

app.MapGet("/api/products/{id:int}", async (int id) =>
{
    await using var conn = new NpgsqlConnection(connStr);
    await conn.OpenAsync();
    await using var cmd = new NpgsqlCommand(
        "SELECT id, sku, name, category, price_cents, tags FROM products WHERE id = @id", conn);
    cmd.Parameters.AddWithValue("id", id);

    await using var reader = await cmd.ExecuteReaderAsync();
    if (!await reader.ReadAsync()) return Results.NotFound();

    return Results.Ok(new ProductDto(
        reader.GetInt32(0),
        reader.GetString(1),
        reader.GetString(2),
        reader.GetString(3),
        reader.GetInt32(4),
        reader.GetFieldValue<string[]>(5)));
});

app.Run("http://0.0.0.0:5001");

public record ProductDto(int Id, string Sku, string Name, string Category, int PriceCents, string[] Tags);
