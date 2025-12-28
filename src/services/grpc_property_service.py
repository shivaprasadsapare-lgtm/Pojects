"""
gRPC Property Service
Handles custom property operations via gRPC C# service
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'grpc_generated'))

import grpc
import solidworks_pb2
import solidworks_pb2_grpc
from typing import List, Optional
from agno.agent import Agent


class GrpcPropertyService:
    """Service for custom property operations via gRPC"""

    def __init__(self, grpc_channel: str = 'localhost:50051'):
        self.channel = grpc.insecure_channel(grpc_channel)
        self.stub = solidworks_pb2_grpc.SolidWorksServiceStub(self.channel)

    def close(self):
        if self.channel:
            self.channel.close()

    def agent(self):
        """Create an agent for property operations"""
        agent = Agent(
            name="SolidWorks Property Service (gRPC)",
            role="Service for getting and setting custom properties in SolidWorks via gRPC",
            tools=[
                self.get_custom_properties,
                self.set_custom_property,
            ],
        )
        return agent

    def get_custom_properties(self, configuration: str = "") -> dict:
        """
        Get all custom properties

        Args:
            configuration: Configuration name (empty for document custom properties)

        Returns:
            dict: {
                success: bool,
                properties: List[{name, value, resolved_value, type}],
                message: str
            }
        """
        try:
            request = solidworks_pb2.GetCustomPropertiesRequest(configuration=configuration)
            response = self.stub.GetCustomProperties(request)

            properties = []
            for prop in response.properties:
                properties.append({
                    "name": prop.name,
                    "value": prop.value,
                    "resolved_value": prop.resolved_value,
                    "type": prop.type
                })

            return {
                "success": response.success,
                "properties": properties,
                "message": response.message
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "properties": [],
                "message": f"gRPC error: {e.details()}"
            }

    def set_custom_property(self, name: str, value: str, configuration: str = "") -> dict:
        """
        Set or add a custom property

        Args:
            name: Property name
            value: Property value
            configuration: Configuration name (empty for document custom properties)

        Returns:
            dict: {success: bool, message: str, entity_name: str}
        """
        try:
            request = solidworks_pb2.SetCustomPropertyRequest(
                name=name,
                value=value,
                configuration=configuration
            )
            response = self.stub.SetCustomProperty(request)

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


class GrpcPropertyServiceContext(GrpcPropertyService):
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False
