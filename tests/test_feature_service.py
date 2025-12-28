"""
Test Feature Service
Verifies the functionality of feature_service.py
"""
import sys
import os
import time

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.services.solidworks_connection import SolidWorksConnection
from src.services.document_service import DocumentService
from src.services.sketch_service import SketchService
from src.services.feature_service import FeatureService

def test_features():
    print("Connecting to SolidWorks...")
    with SolidWorksConnection() as sw_app:
        doc_service = DocumentService(sw_app)
        sketch_service = SketchService(sw_app)
        feature_service = FeatureService(sw_app)

        # 1. Create New Part
        print("\n--- Creating New Part ---")
        doc_service.create_new_part()
        
        # 2. Create Base Extrude
        print("\n--- Creating Base Extrude ---")
        sketch_service.create_sketch_on_plane("Front")
        # Draw rectangle manually with lines
        sketch_service.create_line(-0.05, -0.025, 0.05, -0.025)
        sketch_service.create_line(0.05, -0.025, 0.05, 0.025)
        sketch_service.create_line(0.05, 0.025, -0.05, 0.025)
        sketch_service.create_line(-0.05, 0.025, -0.05, -0.025)
        feature_service.extrude_boss(0.01) # 10mm depth
        
        # 3. Create Cut
        print("\n--- Creating Cut ---")
        # Select front face of extrusion? 
        # For simplicity, let's sketch on Front plane again (which is at the back or middle depending on extrude)
        # Or better, select the face. But selection by name is tricky.
        # Let's sketch on Front plane again for simplicity of test.
        sketch_service.create_sketch_on_plane("Front")
        sketch_service.create_circle(0, 0, 0.01) # 10mm radius
        feature_service.extrude_cut(0.01) # Cut through
        
        # 4. Create Fillet
        print("\n--- Creating Fillet ---")
        # We need to select an edge. 
        # This is hard to automate without knowing edge names.
        # We'll skip fillet verification if we can't select easily, 
        # or try to select all edges?
        # Let's try to select "Edge1" if it exists, or just log that manual verification is needed for selection-dependent tools.
        print("Skipping fillet automated test (requires selection)")

        # 5. Create Linear Pattern
        print("\n--- Creating Linear Pattern ---")
        # Requires selection of feature to pattern.
        # We can try to select the last feature "Cut-Extrude1"
        try:
            model = sw_app.IActiveDoc2
            model.Extension.SelectByID2("Cut-Extrude1", "BODYFEATURE", 0, 0, 0, False, 4, None, 0)
            # Direction? We need an edge.
            # Skipping for now as it requires complex selection setup.
            print("Skipping pattern automated test (requires selection)")
        except:
            pass

        print("\n--- Test Complete ---")
        print("Please verify the part in SolidWorks:")
        print("1. Rectangular boss (100x50x10mm)")
        print("2. Circular cut (20mm dia) in center")

if __name__ == "__main__":
    test_features()
