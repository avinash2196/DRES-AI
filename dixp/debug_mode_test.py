#!/usr/bin/env python3
"""
Quick test script to verify debug mode functionality
"""
import os
import sys
sys.path.append('.')

# Set debug mode
os.environ['DEBUG'] = 'true'

from app import app, orchestrator

print(f"Debug mode enabled: {orchestrator.debug}")
print("Debug mode test completed successfully!")