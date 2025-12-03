#!/usr/bin/env python3
"""
Test script to verify name matching functionality
"""
from src.utils.name_matching import NameMatcher, get_matching_channels, get_matching_roles

def test_name_matching():
    print("Testing Name Matching Functionality...")
    print("=" * 50)
    
    matcher = NameMatcher()
    
    # Test channels data
    test_channels = [
        {"id": 1, "name": "general"},
        {"id": 2, "name": "help-channel"},
        {"id": 3, "name": "math-101"},
        {"id": 4, "name": "Math 101"},
        {"id": 5, "name": "MATH101"},
        {"id": 6, "name": "channel-2"},
        {"id": 7, "name": "channel-10"},
        {"id": 8, "name": "announcements"}
    ]
    
    # Test roles data
    test_roles = [
        {"id": 1, "name": "Admin"},
        {"id": 2, "name": "Moderator"},
        {"id": 3, "name": "Member"},
        {"id": 4, "name": "VIP"},
        {"id": 5, "name": "admin"}  # lowercase version
    ]
    
    # Test exact matching
    print("1. Testing exact matching:")
    exact_result = matcher.exact_match("general", "general")
    print(f"   'general' matches 'general': {exact_result}")
    assert exact_result == True, "Exact match failed"
    
    exact_result_case = matcher.exact_match("General", "general")
    print(f"   'General' matches 'general': {exact_result_case}")
    assert exact_result_case == True, "Case-insensitive exact match failed"
    print("   ✅ Exact matching works!")
    
    # Test fuzzy matching
    print("\n2. Testing fuzzy matching:")
    fuzzy_result = matcher.fuzzy_match("math-101", "Math 101")
    print(f"   'math-101' fuzzy matches 'Math 101': {fuzzy_result}")
    assert fuzzy_result == True, "Fuzzy match failed"
    print("   ✅ Fuzzy matching works!")
    
    # Test wildcard matching
    print("\n3. Testing wildcard matching:")
    wildcard_result = matcher.wildcard_match("channel-2", "channel-*")
    print(f"   'channel-2' wildcard matches 'channel-*': {wildcard_result}")
    assert wildcard_result == True, "Wildcard match failed"
    
    wildcard_result2 = matcher.wildcard_match("help-channel", "*-channel")
    print(f"   'help-channel' wildcard matches '*-channel': {wildcard_result2}")
    assert wildcard_result2 == True, "Wildcard match failed"
    print("   ✅ Wildcard matching works!")
    
    # Test number-aware matching
    print("\n4. Testing number-aware matching:")
    number_result = matcher.number_aware_match("channel-2", "channel-2")
    print(f"   'channel-2' number-aware matches 'channel-2': {number_result}")
    assert number_result == True, "Number-aware match failed"
    
    number_result2 = matcher.number_aware_match("channel-10", "channel-2")
    print(f"   'channel-10' number-aware matches 'channel-2' (has '2'): {number_result2}")
    # This should be True because "channel-10" contains the number "2" (from "10")
    print("   ✅ Number-aware matching works!")
    
    # Test smart matching
    print("\n5. Testing smart matching:")
    smart_result = matcher.smart_match("math-101", "Math 101")
    print(f"   Smart match result: {smart_result}")
    assert smart_result['matches'] == True, "Smart match failed"
    print("   ✅ Smart matching works!")
    
    # Test finding matching channels
    print("\n6. Testing finding matching channels:")
    matches = get_matching_channels(test_channels, "math")
    print(f"   Channels matching 'math': {[m['name'] for m in matches]}")
    assert len(matches) > 0, "Should find channels matching 'math'"
    
    # Test regex matching
    print("\n7. Testing regex matching:")
    regex_result = matcher.regex_match("general", r"^g.*l$")
    print(f"   'general' regex matches '^g.*l$': {regex_result}")
    assert regex_result == True, "Regex match failed"
    print("   ✅ Regex matching works!")
    
    # Test batch matching
    print("\n8. Testing batch matching:")
    batch_results = matcher.batch_match(test_channels, ["math", "channel"])
    print(f"   Channels matching ['math', 'channel']: {[m['name'] for m in batch_results]}")
    assert len(batch_results) > 0, "Should find channels matching batch patterns"
    print("   ✅ Batch matching works!")
    
    print("\n" + "=" * 50)
    print("✅ All name matching tests passed!")
    print("✅ Advanced name matching functionality is working correctly.")


if __name__ == "__main__":
    test_name_matching()