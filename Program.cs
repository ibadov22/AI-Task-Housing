using System.Net;
using System.Text.Json;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddHttpClient("ml", client =>
{
    var endpoint = builder.Configuration["FastApi:BaseUrl"] ?? "http://127.0.0.1:8000";
    client.BaseAddress = new Uri(endpoint.TrimEnd('/') + "/");
    client.Timeout = TimeSpan.FromSeconds(10);
});

var app = builder.Build();

app.MapGet("/api/cities", (IHttpClientFactory factory, CancellationToken token) =>
    ForwardAsync(() => factory.CreateClient("ml").GetAsync("cities", token), token));

app.MapPost("/api/predict", (Apartment apartment, IHttpClientFactory factory, CancellationToken token) =>
    ForwardAsync(() => factory.CreateClient("ml").PostAsJsonAsync("predict", apartment, token), token));

app.Run();

static async Task<IResult> ForwardAsync(
    Func<Task<HttpResponseMessage>> send, CancellationToken token)
{
    try
    {
        using var response = await send();
        if (!response.IsSuccessStatusCode && response.StatusCode != HttpStatusCode.UnprocessableEntity)
        {
            return Results.Json(new { detail = "Qiymət xidməti sorğunu emal edə bilmədi." },
                statusCode: StatusCodes.Status502BadGateway);
        }

        var content = await response.Content.ReadAsStringAsync(token);
        using var json = JsonDocument.Parse(content);
        return Results.Json(json.RootElement.Clone(), statusCode: (int)response.StatusCode);
    }
    catch (OperationCanceledException) when (!token.IsCancellationRequested)
    {
        return Results.Json(new { detail = "Qiymət xidməti vaxtında cavab vermədi." },
            statusCode: StatusCodes.Status504GatewayTimeout);
    }
    catch (Exception exception) when (exception is HttpRequestException or JsonException)
    {
        return Results.Json(new { detail = "Qiymət xidmətindən cavab alınmadı." },
            statusCode: StatusCodes.Status502BadGateway);
    }
}

record Apartment(string City, double Sqm, int Bedrooms, int Bathrooms);
