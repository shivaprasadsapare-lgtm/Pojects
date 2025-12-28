"""
Document Service
Handles document operations: open, close, save, create
"""
import os
import time
from typing import Optional, Any
from src.constants import DocumentType, OpenOptions, SaveOptions


# Agent
from agno.agent import Agent

from src.utils.tool_logger import log_tool


class DocumentService:
    """Service for managing SolidWorks documents"""

    def __init__(self, sw_app):
        """
        Initialize Document Service

        Args:
            sw_app: SolidWorks application object
        """
        self.sw_app = sw_app

    def _verify_condition(self, check_func, timeout_ms: int = 500, poll_interval_ms: int = 50, error_msg: str = "Operation timeout"):
        """
        Poll until a condition is met

        Args:
            check_func: Function that returns True when condition is met
            timeout_ms: Maximum time to wait in milliseconds
            poll_interval_ms: Time between checks in milliseconds
            error_msg: Error message if timeout occurs

        Returns:
            True if condition met within timeout

        Raises:
            Exception if timeout occurs
        """
        attempts = timeout_ms // poll_interval_ms
        for _ in range(attempts):
            if check_func():
                return True
            time.sleep(poll_interval_ms / 1000.0)
        raise Exception(error_msg)

    def open_document(self, file_path: str, doc_type: Optional[int] = None,
                     read_only: bool = False) -> Any:
        """
        Open a SolidWorks document

        Args:
            file_path: Full path to the file
            doc_type: Document type (auto-detected if None)
            read_only: Open in read-only mode

        Returns:
            Document object

        Raises:
            Exception: If file not found or open fails
        """
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")

            # Auto-detect document type from extension
            if doc_type is None:
                ext = os.path.splitext(file_path)[1]
                doc_type = DocumentType.from_extension(ext)

            # Set open options
            options = OpenOptions.SILENT
            if read_only:
                options |= OpenOptions.READ_ONLY

            # Open the document
            # Note: OpenDoc6 with comtypes returns (errors, warnings, doc) not (doc, errors, warnings)
            result = self.sw_app.OpenDoc6(
                file_path,
                doc_type,
                options,
                "",  # Configuration name (empty = default)
                0,
                0
            )

            # The return order is actually: (errors, warnings, doc)
            errors = result[0]
            warnings = result[1]
            doc = result[2] if len(result) > 2 else None

            print(f"[DEBUG] OpenDoc6 returned: errors={errors}, warnings={warnings}, doc={doc}")

            if doc is None or doc == 0:
                raise Exception(f"Failed to open document: {file_path} (Error code: {errors}, Warnings: {warnings})")

            # Verify document is ready
            self._verify_condition(
                lambda: self.sw_app.IActiveDoc2 is not None,
                timeout_ms=1500,  # Larger files need more time
                poll_interval_ms=100,
                error_msg=f"Document open timeout: {file_path}"
            )

            print(f"[OK] Opened {DocumentType.to_string(doc_type)}: {os.path.basename(file_path)}")
            return doc

        except Exception as e:
            print(f"[ERROR] Failed to open document: {e}")
            raise

    def close_document(self, doc, save: bool = False) -> bool:
        """
        Close a SolidWorks document

        Args:
            doc: Document object to close
            save: Save before closing

        Returns:
            True if closed successfully
        """
        try:
            if doc is None:
                return True

            doc_name = doc.GetTitle()

            if save:
                doc.Save()
                print(f"[OK] Saved: {doc_name}")

            self.sw_app.CloseDoc(doc_name)
            print(f"[OK] Closed: {doc_name}")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to close document: {e}")
            return False

    def save_document(self, doc, file_path: Optional[str] = None) -> bool:
        """
        Save a SolidWorks document

        Args:
            doc: Document object
            file_path: Path to save (SaveAs if provided, Save if None)

        Returns:
            True if saved successfully
        """
        try:
            if doc is None:
                raise Exception("Document is None")

            if file_path:
                # SaveAs
                options = SaveOptions.SAVE_SILENT
                errors = 0
                warnings = 0

                success = doc.SaveAs4(
                    file_path,
                    0,  # Save version (0 = current)
                    options,
                    errors,
                    warnings
                )

                if success:
                    print(f"[OK] Saved as: {file_path}")
                else:
                    raise Exception(f"SaveAs failed (Error: {errors})")

            else:
                # Save
                errors = 0
                warnings = 0
                success = doc.Save3(SaveOptions.SAVE_SILENT, errors, warnings)

                if success:
                    print(f"[OK] Saved: {doc.GetTitle()}")
                else:
                    raise Exception(f"Save failed (Error: {errors})")

            return True

        except Exception as e:
            print(f"[ERROR] Failed to save document: {e}")
            return False

    @log_tool
    def create_new_part(self) -> Any:
        """
        Create a new part document

        Returns:
            New part document object
        """
        try:
            # Use NewPart method (simpler than NewDocument)
            doc = self.sw_app.NewPart()

            if doc is None:
                raise Exception("Failed to create new part")

            # Verify document is ready
            self._verify_condition(
                lambda: self.sw_app.IActiveDoc2 is not None,
                error_msg="New part creation timeout"
            )

            print("[OK] Created new part")
            return doc

        except Exception as e:
            print(f"[ERROR] Failed to create new part: {e}")
            raise

    @log_tool
    def create_new_assembly(self) -> Any:
        """
        Create a new assembly document

        Returns:
            New assembly document object
        """
        try:
            # Use NewAssembly method (simpler than NewDocument)
            doc = self.sw_app.NewAssembly()

            if doc is None:
                raise Exception("Failed to create new assembly")

            # Verify document is ready
            self._verify_condition(
                lambda: self.sw_app.IActiveDoc2 is not None,
                error_msg="New assembly creation timeout"
            )

            print("[OK] Created new assembly")
            return doc

        except Exception as e:
            print(f"[ERROR] Failed to create new assembly: {e}")
            raise
    
    @log_tool
    def create_new_drawing(self) -> Any:
        """
        Create a new drawing document

        Returns:
            New drawing document object
        """
        try:
            # Use NewDrawing method with default template (empty string uses SolidWorks default)
            doc = self.sw_app.NewDrawing("")

            if doc is None:
                raise Exception("Failed to create new drawing")

            # Verify document is ready
            self._verify_condition(
                lambda: self.sw_app.IActiveDoc2 is not None,
                error_msg="New drawing creation timeout"
            )

            print("[OK] Created new drawing")
            return doc

        except Exception as e:
            print(f"[ERROR] Failed to create new drawing: {e}")
            raise

    def get_active_document(self) -> Optional[Any]:
        """
        Get the currently active document

        Returns:
            Active document object or None
        """
        try:
            # Use IActiveDoc2 for properly typed interface with GetTitle/GetPathName support
            doc = self.sw_app.IActiveDoc2

            if doc is None:
                print("[INFO] No active document in SolidWorks")
                return None

            # # Try to get document details for debugging
            # try:
            #     title = doc.GetTitle()
            #     print(f"[OK] Active document: {title}")

            #     try:
            #         path = doc.GetPathName()
            #         if path:
            #             print(f"[OK] Document path: {path}")
            #         else:
            #             print("[INFO] Document not saved yet (no path)")
            #     except:
            #         print("[INFO] Could not retrieve document path")

            # except AttributeError as e:
            #     print(f"[WARNING] GetTitle not available on document interface: {e}")
            #     print("[OK] Active document found (using generic interface)")
            # except Exception as e:
            #     print(f"[WARNING] Could not get document details: {e}")

            return doc

        except Exception as e:
            print(f"[ERROR] Failed to get active document: {e}")
            return None

    def activate_document(self, doc) -> bool:
        """
        Activate (bring to front) a specific document

        Args:
            doc: Document object to activate

        Returns:
            True if successfully activated, False otherwise
        """
        try:
            if doc is None:
                print("[ERROR] Cannot activate None document")
                return False

            # Get the document title/path for activation
            try:
                title = doc.GetTitle()
            except:
                print("[ERROR] Cannot get document title for activation")
                return False

            # Use ActivateDoc3 to bring the document to front
            # Returns:
            #   True if the document was activated successfully
            #   False otherwise
            result = self.sw_app.ActivateDoc3(
                title,  # Document title
                False,  # UseUserPreferences
                0,      # Options (0 = default)
                0       # Errors (output)
            )

            if result:
                print(f"[OK] Activated document: {title}")
            else:
                print(f"[WARNING] Failed to activate document: {title}")

            return result

        except Exception as e:
            print(f"[ERROR] Failed to activate document: {e}")
            return False

    def get_document_count(self) -> int:
        """
        Get count of open documents

        Returns:
            Number of open documents
        """
        try:
            count = self.sw_app.GetDocumentCount()
            return count
        except:
            return 0

    @log_tool
    def close_all_documents(self, save: bool = False) -> bool:
        """
        Close all open SolidWorks documents

        Args:
            save: Save all documents before closing

        Returns:
            True if all documents closed successfully
        """
        try:
            doc_count = self.get_document_count()

            if doc_count == 0:
                print("[INFO] No documents to close")
                return True

            print(f"[INFO] Closing {doc_count} document(s)...")

            # Use CloseAllDocuments method if available
            # Options: swCloseDocuments_e enum values
            # swCloseDocumentsPromptToSave = 0
            # swCloseDocumentsDoNotSave = 1
            # swCloseDocumentsSaveAll = 2

            option = 2 if save else 1  # SaveAll or DoNotSave

            try:
                # Try using CloseAllDocuments API method
                result = self.sw_app.CloseAllDocuments(option)

                if result:
                    print(f"[OK] All documents closed successfully")
                    return True
                else:
                    print(f"[WARNING] CloseAllDocuments returned False")
                    return False

            except AttributeError:
                # Fallback: Close documents one by one if CloseAllDocuments not available
                print("[INFO] Using fallback method to close documents individually")

                # Get all document names first to avoid iteration issues
                doc_names = []
                for i in range(doc_count):
                    try:
                        # Get document by index (COM enumeration starts at 0)
                        doc = self.sw_app.GetDocuments().Item(i)
                        if doc:
                            doc_names.append(doc.GetTitle())
                    except:
                        pass

                # Close each document
                success = True
                for doc_name in doc_names:
                    try:
                        if save:
                            doc = self.sw_app.IActiveDoc2
                            if doc and doc.GetTitle() == doc_name:
                                doc.Save()
                                print(f"[OK] Saved: {doc_name}")

                        self.sw_app.CloseDoc(doc_name)
                        print(f"[OK] Closed: {doc_name}")
                    except Exception as e:
                        print(f"[ERROR] Failed to close {doc_name}: {e}")
                        success = False

                return success

        except Exception as e:
            print(f"[ERROR] Failed to close all documents: {e}")
            return False


    def agent(self):
        agent = Agent(
            name="SolidWorks documents service",
            role="Service for managing SolidWorks documents",
            tools=[
                self.close_all_documents, 
                self.create_new_part, 
                self.create_new_assembly,
                self.create_new_drawing
            ],

        )
        return agent
