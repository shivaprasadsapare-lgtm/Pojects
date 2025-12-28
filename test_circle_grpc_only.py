"""
Test circle creation using ONLY gRPC (C#)
Assumes SolidWorks is already running (started manually or via start_solidworks_grpc.bat)
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src', 'grpc_generated'))

import grpc
import solidworks_pb2
import solidworks_pb2_grpc

print("=" * 70)
print("CIRCLE SKETCH CREATION VIA gRPC (C# + SolidWorks)")
print("=" * 70)
print()
print("Prerequisites:")
print("  1. SolidWorks must be running (use start_solidworks_grpc.bat)")
print("  2. gRPC server must be running on localhost:50051")
print()

# Connect to gRPC server
print("Connecting to gRPC server at localhost:50051...")
try:
    channel = grpc.insecure_channel('localhost:50051')
    stub = solidworks_pb2_grpc.SolidWorksServiceStub(channel)
    print("[OK] Connected to gRPC server")
except Exception as e:
    print(f"[ERROR] Failed to connect to gRPC server: {e}")
    print("  Make sure the gRPC server is running!")
    input("Press Enter to exit...")
    sys.exit(1)

# Create circle sketch
print()
print("Creating circle sketch...")
print("  Center: (0.0, 0.0)")
print("  Radius: 0.05m (50mm)")
print()

try:
    request = solidworks_pb2.CreateCircleSketchRequest(
        center_x=0.0,
        center_y=0.0,
        radius=0.05  # 50mm in meters
    )

    response = stub.CreateCircleSketch(request)

    if response.success:
        print("[OK] " + response.message)
        print()
        print("=" * 70)
        print("SUCCESS! Circle sketch created via gRPC + C#")
        print("=" * 70)
        print()
        print("Check SolidWorks to see the circle on the Front Plane.")
    else:
        print("[ERROR] " + response.message)
        print()
        print("Troubleshooting:")
        print("  1. Make sure SolidWorks is running")
        print("  2. Create a new part in SolidWorks (Ctrl+N)")
        print("  3. Run this test again")

except Exception as e:
    print(f"[ERROR] gRPC call failed: {e}")
    print()
    print("Troubleshooting:")
    print("  1. Restart gRPC server: start_solidworks_grpc.bat")
    print("  2. Make sure SolidWorks is fully loaded")
    print("  3. Check server logs for details")

finally:
    channel.close()

print()
input("Press Enter to exit...")
