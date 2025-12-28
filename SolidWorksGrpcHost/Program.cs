using Microsoft.AspNetCore.Server.Kestrel.Core;
using SolidWorksWrapper.Services;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddGrpc();

builder.WebHost.ConfigureKestrel(options =>
{
    options.ListenLocalhost(50052, listenOptions =>
    {
        listenOptions.Protocols = HttpProtocols.Http2;
    });
});

var app = builder.Build();

app.MapGrpcService<SolidWorksGrpcService>();

Console.WriteLine("gRPC Server started on localhost:50052 (HTTP/2)");

await app.RunAsync();
