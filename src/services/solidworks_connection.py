"""
SolidWorks Connection Manager
Provides early binding connection to SolidWorks using comtypes
"""
import comtypes.client
from typing import Optional


class SolidWorksConnection:
    """
    Context manager for SolidWorks connections with early binding support.

    Usage:
        with SolidWorksConnection(visible=True) as sw:
            # Use sw to interact with SolidWorks
            print(f"SolidWorks version: {sw.RevisionNumber()}")
    """

    def __init__(self, visible: bool = True):
        """
        Initialize SolidWorks connection manager.

        Args:
            visible: If True, SolidWorks window will be visible. If False, runs hidden.
        """
        self.visible = visible
        self.sw_app = None
        self._connected = False

    def connect(self):
        """
        Connect to SolidWorks. Auto-starts if not running.

        Returns:
            The SolidWorks application object

        Raises:
            Exception: If connection fails
        """
        try:
            print("Connecting to SolidWorks...")

            # Create or get SolidWorks instance
            # This will auto-start SolidWorks if not running
            self.sw_app = comtypes.client.CreateObject("SldWorks.Application")

            if self.sw_app is None:
                raise Exception("Failed to create SolidWorks instance")

            # Set visibility
            self.sw_app.Visible = self.visible

            # Force SolidWorks window to display properly
            if self.visible:
                self.sw_app.UserControl = True
                try:
                    frame = self.sw_app.Frame()
                    if frame:
                        frame.Show()
                except:
                    pass

            # Get early binding interface
            # comtypes will automatically generate type library wrappers on first use
            self.sw_app = comtypes.client.GetBestInterface(self.sw_app)

            self._connected = True
            print(f"[OK] Connected to SolidWorks {self.sw_app.RevisionNumber()}")

            return self.sw_app

        except Exception as e:
            self._connected = False
            print(f"[ERROR] Failed to connect to SolidWorks: {e}")
            raise

    def disconnect(self):
        """
        Disconnect from SolidWorks and clean up resources.
        """
        if self.sw_app and self._connected:
            try:
                print("Disconnecting from SolidWorks...")

                # Note: We don't close SolidWorks here to avoid losing work
                # Just release the COM object
                self.sw_app = None
                self._connected = False

                print("[OK] Disconnected from SolidWorks")

            except Exception as e:
                print(f"[WARNING] Error during disconnect: {e}")

    def __enter__(self):
        """Context manager entry - establishes connection."""
        return self.connect()

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - cleans up connection."""
        self.disconnect()
        return False  # Don't suppress exceptions

    @property
    def is_connected(self) -> bool:
        """Check if currently connected to SolidWorks."""
        return self._connected and self.sw_app is not None


# # Simple function API for quick scripts
# def connect_to_solidworks(visible: bool = True):
#     """
#     Simple function to connect to SolidWorks.

#     Args:
#         visible: If True, SolidWorks window will be visible

#     Returns:
#         SolidWorks application object

#     Example:
#         sw = connect_to_solidworks()
#         print(sw.RevisionNumber())
#     """
#     conn = SolidWorksConnection(visible=visible)
#     return conn.connect()
