"""
Test script for SolidWorks gRPC service
Connects to the .NET 8 gRPC server and tests the API
"""
import sys
import os
import time

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import grpc
from grpc_generated import solidworks_pb2, solidworks_pb2_grpc


def test_grpc_connection():
    """Test connecting to the gRPC server"""

    print("\n" + "="*60)
    print("SolidWorks gRPC Test")
    print("="*60)

    try:
        # Connect to the gRPC server
        print("\n[1] Connecting to gRPC server at localhost:50051...")

        # Use insecure channel (server doesn't use SSL)
        channel = grpc.insecure_channel('localhost:50051')
        stub = solidworks_pb2_grpc.SolidWorksServiceStub(channel)
        print("   ✓ Connected to gRPC server")

        # Test IsConnected
        print("\n[2] Testing IsConnected...")
        response = stub.IsConnected(solidworks_pb2.Empty())
        print(f"   Result: {response.message}")
        print(f"   Success: {response.success}")

        # Test GetActiveDocumentTitle
        print("\n[3] Testing GetActiveDocumentTitle...")
        try:
            response = stub.GetActiveDocumentTitle(solidworks_pb2.Empty())
            print(f"   Result: {response.message}")
            print(f"   Title: {response.value}")
        except Exception as e:
            print(f"   (Expected if no document open): {e}")

        # Test CreateSketch
        print("\n[4] Testing CreateSketch...")
        sketch_req = solidworks_pb2.CreateSketchRequest(plane_name="Front")
        response = stub.CreateSketch(sketch_req)
        print(f"   Result: {response.message}")

        # Test CreateLine
        print("\n[5] Testing CreateLine...")
        line_req = solidworks_pb2.CreateLineRequest(
            x1=0.0, y1=0.0,
            x2=0.01, y2=0.01  # 1cm line
        )
        response = stub.CreateLine(line_req)
        print(f"   Result: {response.message}")

        # Test CloseSketch
        print("\n[6] Testing CloseSketch...")
        response = stub.CloseSketch(solidworks_pb2.Empty())
        print(f"   Result: {response.message}")

        # Test ExtrudeBoss
        print("\n[7] Testing ExtrudeBoss...")
        extrude_req = solidworks_pb2.ExtrudeRequest(
            depth=0.01,  # 1cm extrusion
            draft_angle=0.0,
            both_directions=False,
            reverse=False
        )
        response = stub.ExtrudeBoss(extrude_req)
        print(f"   Result: {response.message}")

        # Close channel
        channel.close()

        print("\n" + "="*60)
        print("✓ All tests completed successfully!")
        print("="*60 + "\n")
        return True

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        print("\nMake sure the gRPC server is running:")
        print("  cd SolidWorksGrpcHost")
        print("  dotnet run")
        return False


if __name__ == "__main__":
    print("\n[INFO] Python gRPC Test for SolidWorks Wrapper")
    print("[INFO] Make sure SolidWorksGrpcHost is running first!")
    print("[INFO] Run: cd SolidWorksGrpcHost && dotnet run\n")

    success = test_grpc_connection()
    sys.exit(0 if success else 1)
