"""
gRPC Document Service
Handles document operations via gRPC C# service instead of direct COM
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'grpc_generated'))

import grpc
import solidworks_pb2
import solidworks_pb2_grpc
from typing import Optional, List, Dict
from agno.agent import Agent


class GrpcDocumentService:
    """Service for document operations via gRPC"""

    def __init__(self, grpc_channel: str = 'localhost:50051'):
        """
        Initialize gRPC Document Service

        Args:
            grpc_channel: gRPC server address (default: localhost:50051)
        """
        self.channel = grpc.insecure_channel(grpc_channel)
        self.stub = solidworks_pb2_grpc.SolidWorksServiceStub(self.channel)

    def close(self):
        """Close gRPC channel"""
        if self.channel:
            self.channel.close()

    def agent(self):
        """
        Create an agent for document operations via gRPC

        Returns:
            Agent configured with document tools
        """
        agent = Agent(
            name="SolidWorks Document Service (gRPC)",
            role="Service for document management in SolidWorks via gRPC",
            tools=[
                self.create_new_part,
                self.save_document,
                self.close_document,
                self.get_document_info,
                self.rebuild_model,
            ],
        )
        return agent

    # ========== Document Creation & Management ==========

    def create_new_part(self, template_path: Optional[str] = None) -> dict:
        """
        Create a new part document

        Args:
            template_path: Optional path to part template file

        Returns:
            dict: {success: bool, message: str}
        """
        try:
            request = solidworks_pb2.CreateNewPartRequest(
                template_path=template_path or ""
            )
            response = self.stub.CreateNewPart(request)

            return {
                "success": response.success,
                "message": response.message
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }

    def save_document(self, path: str) -> dict:
        """
        Save the active document

        Args:
            path: File path to save to

        Returns:
            dict: {success: bool, message: str}
        """
        try:
            request = solidworks_pb2.SaveDocumentRequest(
                path=path
            )
            response = self.stub.SaveDocument(request)

            return {
                "success": response.success,
                "message": response.message
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }

    def close_document(self, save: bool = False) -> dict:
        """
        Close the active document

        Args:
            save: Whether to save before closing

        Returns:
            dict: {success: bool, message: str}
        """
        try:
            request = solidworks_pb2.CloseDocumentRequest(
                save=save
            )
            response = self.stub.CloseDocument(request)

            return {
                "success": response.success,
                "message": response.message
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }

    def get_document_info(self) -> dict:
        """
        Get information about the active document

        Returns:
            dict: {
                success: bool,
                title: str,
                path: str,
                type: str,
                saved: bool,
                modified: bool,
                message: str (if error)
            }
        """
        try:
            request = solidworks_pb2.GetDocumentInfoRequest()
            response = self.stub.GetDocumentInfo(request)

            return {
                "success": True,
                "title": response.title,
                "path": response.path,
                "type": response.type,
                "saved": response.saved,
                "modified": response.modified
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "message": f"gRPC error: {e.details()}"
            }

    # ========== Rebuild ==========

    def rebuild_model(self) -> dict:
        """
        Rebuild the model

        Returns:
            dict: {
                success: bool,
                errors: List[str]  # Any rebuild errors
            }
        """
        try:
            request = solidworks_pb2.RebuildModelRequest()
            response = self.stub.RebuildModel(request)

            return {
                "success": response.success,
                "errors": list(response.errors)
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "errors": [f"gRPC error: {e.details()}"]
            }

    # ========== Utility Methods ==========

    def is_connected(self) -> bool:
        """
        Check if gRPC connection is alive

        Returns:
            bool: True if connected
        """
        try:
            result = self.get_document_info()
            return result.get("success", False)
        except:
            return False


# ========== Context Manager Support ==========

class GrpcDocumentServiceContext(GrpcDocumentService):
    """Context manager version of GrpcDocumentService"""

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False


# ========== Convenience Function ==========

def get_grpc_document_service(grpc_channel: str = 'localhost:50051') -> GrpcDocumentService:
    """
    Get a GrpcDocumentService instance

    Args:
        grpc_channel: gRPC server address

    Returns:
        GrpcDocumentService instance
    """
    return GrpcDocumentService(grpc_channel)
