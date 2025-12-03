#!/usr/bin/env python3
"""
Test script to verify permission bits are correctly implemented
"""
from src.utils.permission_bits import Permission, get_permissions_from_bits, calculate_permission_bits

def test_permissions():
    print("Testing Discord Permission Bits Implementation...")
    print("=" * 50)
    
    # Test individual permissions
    print("1. Testing individual permissions:")
    print(f"   VIEW_CHANNEL: {Permission.VIEW_CHANNEL.value} (expected: {1 << 10})")
    print(f"   SEND_MESSAGES: {Permission.SEND_MESSAGES.value} (expected: {1 << 11})")
    print(f"   MANAGE_MESSAGES: {Permission.MANAGE_MESSAGES.value} (expected: {1 << 13})")
    print(f"   BYPASS_SLOWMODE: {Permission.BYPASS_SLOWMODE.value} (expected: {1 << 220})")
    print(f"   PIN_MESSAGES: {Permission.PIN_MESSAGES.value} (expected: {1 << 15})")
    
    # Verify values are correct
    assert Permission.VIEW_CHANNEL.value == (1 << 10), "VIEW_CHANNEL value is incorrect"
    assert Permission.SEND_MESSAGES.value == (1 << 11), "SEND_MESSAGES value is incorrect"
    assert Permission.MANAGE_MESSAGES.value == (1 << 13), "MANAGE_MESSAGES value is incorrect"
    assert Permission.BYPASS_SLOWMODE.value == (1 << 220), "BYPASS_SLOWMODE value is incorrect"
    assert Permission.PIN_MESSAGES.value == (1 << 15), "PIN_MESSAGES value is incorrect"
    
    print("   ✅ All individual permissions are correct!")
    
    # Test permission combination
    print("\n2. Testing permission combination:")
    perms_to_combine = ["VIEW_CHANNEL", "SEND_MESSAGES", "MANAGE_MESSAGES"]
    combined_bits = calculate_permission_bits(perms_to_combine)
    print(f"   Combined bits for {perms_to_combine}: {combined_bits}")
    
    # Test getting permissions back from bits
    print("\n3. Testing permission extraction from bits:")
    extracted_perms = get_permissions_from_bits(combined_bits)
    print(f"   Extracted permissions: {extracted_perms}")
    
    # Verify we get back the same permissions
    for perm in perms_to_combine:
        assert perm in extracted_perms, f"Missing permission {perm} in extracted permissions"
    
    print("   ✅ Permission extraction works correctly!")
    
    # Test special case: BYPASS_SLOWMODE (high bit value)
    print("\n4. Testing high-bit permission (BYPASS_SLOWMODE):")
    slowmode_bits = calculate_permission_bits(["BYPASS_SLOWMODE"])
    slowmode_extracted = get_permissions_from_bits(slowmode_bits)
    print(f"   BYPASS_SLOWMODE bits: {slowmode_bits}")
    print(f"   Extracted: {slowmode_extracted}")
    assert "BYPASS_SLOWMODE" in slowmode_extracted, "BYPASS_SLOWMODE not found in extracted permissions"
    print("   ✅ High-bit permission works correctly!")
    
    # Test ADMINISTRATOR (should not be affected by other permissions)
    print("\n5. Testing ADMINISTRATOR permission:")
    admin_bits = calculate_permission_bits(["ADMINISTRATOR"])
    admin_extracted = get_permissions_from_bits(admin_bits)
    print(f"   ADMINISTRATOR bits: {admin_bits}")
    print(f"   Extracted: {admin_extracted}")
    assert "ADMINISTRATOR" in admin_extracted, "ADMINISTRATOR not found in extracted permissions"
    print("   ✅ ADMINISTRATOR permission works correctly!")
    
    print("\n" + "=" * 50)
    print("✅ All tests passed! Permission bits are correctly implemented.")
    print("✅ BYPASS_SLOWMODE and PIN_MESSAGES are correctly implemented.")
    print("✅ High-bit values are properly handled with BigInt equivalent.")

if __name__ == "__main__":
    test_permissions()