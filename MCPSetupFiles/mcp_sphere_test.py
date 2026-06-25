#!/usr/bin/env python3
"""
Test script using proper MCP protocol to create a sphere in Blender
"""

import socket
import json
import time

def mcp_initialize():
    """Initialize MCP connection"""
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {
                "tools": {}
            },
            "clientInfo": {
                "name": "claude-test",
                "version": "1.0.0"
            }
        }
    }
    return request

def mcp_list_tools():
    """List available tools"""
    request = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list",
        "params": {}
    }
    return request

def mcp_create_sphere():
    """Create a sphere using MCP"""
    request = {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {
            "name": "create_sphere",
            "arguments": {
                "location": [2, 0, 0],
                "radius": 1.0
            }
        }
    }
    return request

def send_mcp_request(request, timeout=10):
    """Send MCP request and get response"""
    host = 'localhost'
    port = 9876
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            print(f"🔌 Connecting to MCP server at {host}:{port}...")
            s.connect((host, port))
            print("✅ Connected!")
            
            # Send request
            message = json.dumps(request) + '\n'
            s.sendall(message.encode('utf-8'))
            print(f"📤 Sent: {request['method']}")
            
            # Get response
            response = s.recv(4096).decode('utf-8')
            print(f"📥 Received: {len(response)} bytes")
            
            try:
                result = json.loads(response)
                return result
            except json.JSONDecodeError:
                print(f"Raw response: {response}")
                return {"error": "Invalid JSON response"}
                
    except Exception as e:
        print(f"❌ Error: {e}")
        return {"error": str(e)}

def main():
    print("🎯 MCP Sphere Creation Test")
    print("=" * 50)
    
    # Step 1: Initialize MCP
    print("\n1️⃣ Initializing MCP...")
    init_response = send_mcp_request(mcp_initialize())
    print(f"Init response: {init_response}")
    
    if "error" in init_response:
        print("❌ Initialization failed")
        return
    
    # Step 2: List available tools
    print("\n2️⃣ Listing available tools...")
    tools_response = send_mcp_request(mcp_list_tools())
    print(f"Tools response: {tools_response}")
    
    # Step 3: Create sphere
    print("\n3️⃣ Creating sphere...")
    sphere_response = send_mcp_request(mcp_create_sphere())
    print(f"Sphere response: {sphere_response}")
    
    if "result" in sphere_response:
        print("✅ Sphere created successfully!")
    else:
        print("❌ Sphere creation failed")
        
        # Try alternative command format
        print("\n🔄 Trying alternative format...")
        alt_request = {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "add_sphere",
                "arguments": {
                    "x": 2,
                    "y": 0,
                    "z": 0,
                    "radius": 1.0
                }
            }
        }
        alt_response = send_mcp_request(alt_request)
        print(f"Alternative response: {alt_response}")

if __name__ == "__main__":
    main()
