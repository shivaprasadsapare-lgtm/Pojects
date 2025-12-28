"""
gRPC Dimension Service
Handles dimension operations via gRPC C# service
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'grpc_generated'))

import grpc
import solidworks_pb2
import solidworks_pb2_grpc
from typing import List, Optional
from agno.agent import Agent


class GrpcDimensionService:
    """Service for dimension operations via gRPC"""

    def __init__(self, grpc_channel: str = 'localhost:50052'):
        self.channel = grpc.insecure_channel(grpc_channel)
        self.stub = solidworks_pb2_grpc.SolidWorksServiceStub(self.channel)

    def close(self):
        if self.channel:
            self.channel.close()

    def agent(self):
        """Create an agent for dimension operations"""
        agent = Agent(
            name="SolidWorks Dimension Service (gRPC)",
            role="Service for getting and setting dimensions in SolidWorks via gRPC",
            tools=[
                self.get_dimensions,
                self.set_dimension_value,
            ],
        )
        return agent

    def get_dimensions(self, feature_name: str = "") -> dict:
        """
        Get all dimensions in the model

        Args:
            feature_name: Optional filter by feature name (empty for all)

        Returns:
            dict: {
                success: bool,
                dimensions: List[{name, value, type, feature_name}],
                message: str
            }
        """
        try:
            request = solidworks_pb2.GetDimensionsRequest(feature_name=feature_name)
            response = self.stub.GetDimensions(request)

            dimensions = []
            for dim in response.dimensions:
                dimensions.append({
                    "name": dim.name,
                    "value": dim.value,
                    "type": dim.type,
                    "feature_name": dim.feature_name
                })

            return {
                "success": response.success,
                "dimensions": dimensions,
                "message": response.message
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "dimensions": [],
                "message": f"gRPC error: {e.details()}"
            }

    def set_dimension_value(self, dimension_name: str, value: float) -> dict:
        """
        Set a dimension value by name

        Args:
            dimension_name: Full dimension name (e.g., "D1@Sketch1") or partial name
            value: New value in mm

        Returns:
            dict: {success: bool, message: str, entity_name: str}
        """
        try:
            request = solidworks_pb2.SetDimensionValueRequest(
                dimension_name=dimension_name,
                value=value
            )
            response = self.stub.SetDimensionValue(request)

            return {
                "success": response.success,
                "message": response.message,
                "entity_name": response.entity_name
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }


class GrpcDimensionServiceContext(GrpcDimensionService):
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False
