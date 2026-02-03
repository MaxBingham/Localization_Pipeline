#!/usr/bin/env python3
"""Test that apply_fault_model handles both 3 and 4 column inputs"""

import numpy as np
from lfi.apply_fault_model import apply_fault_model

# Test 1: 3-column input
print("Test 1: 3-column input (x,y,z)")
points3 = np.random.rand(100, 3)
result3 = apply_fault_model(points3, 'fog', visibility=50)
print(f"  Input shape: {points3.shape}")
print(f"  Output shape: {result3.shape}")
assert result3.shape[1] == 3, f"Expected 3 columns, got {result3.shape[1]}"
print("  ✅ 3-column test PASSED\n")

# Test 2: 4-column input
print("Test 2: 4-column input (x,y,z,intensity)")
points4 = np.random.rand(100, 4)
result4 = apply_fault_model(points4, 'fog', visibility=50)
print(f"  Input shape: {points4.shape}")
print(f"  Output shape: {result4.shape}")
assert result4.shape[1] == 4, f"Expected 4 columns, got {result4.shape[1]}"
print("  ✅ 4-column test PASSED\n")

# Test 3: No fault model
print("Test 3: No fault model (pass-through)")
result_none = apply_fault_model(points3, None)
assert result_none.shape == points3.shape
assert np.array_equal(result_none, points3)
print("  ✅ Pass-through test PASSED\n")

print("="*50)
print("All tests PASSED! ✅")
print("apply_fault_model now handles both 3 and 4 columns")
