#!/bin/bash

# Generate Python gRPC code from proto file

PROTO_DIR="SolidWorksWrapper/protos"
PYTHON_OUT_DIR="src/grpc_generated"

# Create output directory
mkdir -p "$PYTHON_OUT_DIR"

# Generate Python code from proto
python -m grpc_tools.protoc \
    -I"$PROTO_DIR" \
    --python_out="$PYTHON_OUT_DIR" \
    --grpc_python_out="$PYTHON_OUT_DIR" \
    "$PROTO_DIR/solidworks.proto"

echo "gRPC Python code generated in $PYTHON_OUT_DIR"
ls -la "$PYTHON_OUT_DIR"
