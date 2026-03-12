#!/usr/bin/env python3
"""
Test script to validate the removal of domain guessing logic.

This script tests the key requirements from the task:
1. Remove all domain guessing logic
2. Add strict domain detection - only use Name if it contains valid TLD
3. Update lookup methods to "name_is_domain" only when Name is literally a domain
4. Remove "guessed_domain" method entirely
5. Ensure no false positives in future enrichments

Test cases validate:
- "Credo Bank" and "Liberty Bank" now fail properly
- "boomcrm.app" still works via name_is_domain  
- No false positives in future enrichments
"""

import sys
import os
import subprocess
import json

# Add the scripts directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'scripts'))

from scripts.lookup_hq import determine_lookup_target, is_valid_domain

def run_lookup_test(name, website, expected_method, should_succeed):
    """Run a lookup test and validate results."""
    result = determine_lookup_target(name=name, website=website)
    
    success = result['domain'] is not None
    method = result['method']
    
    test_passed = (success == should_succeed) and (method == expected_method)
    
    return {
        'name': name,
        'website': website,
        'expected_method': expected_method,
        'should_succeed': should_succeed,
        'actual_method': method,
        'actual_success': success,
        'domain': result.get('domain'),
        'reason': result.get('reason'),
        'test_passed': test_passed
    }

def test_domain_validation():
    """Test the is_valid_domain function."""
    print("🧪 Testing Domain Validation Logic")
    print("=" * 50)
    
    valid_domains = [
        'boomcrm.app', 'getspeedpoint.com', 'example.ai', 'test.io', 
        'company.co', 'site.net', 'org.org', 'startup.tech', 'dev.dev'
    ]
    
    invalid_domains = [
        'Credo Bank', 'Liberty Bank', 'Microsoft Corporation', 'Apple Inc',
        'not a domain', 'missing.extension', 'test', 'example', 'com',
        '', None, 'invalid.xyz123', 'bad..domain.com'
    ]
    
    print("Testing valid domains:")
    for domain in valid_domains:
        is_valid = is_valid_domain(domain)
        status = "✅" if is_valid else "❌"
        print(f"  {status} {domain}: {is_valid}")
        if not is_valid:
            print(f"      ^ ERROR: Should be valid but marked invalid")
    
    print("\nTesting invalid domains:")
    for domain in invalid_domains:
        is_valid = is_valid_domain(domain)
        status = "✅" if not is_valid else "❌"
        print(f"  {status} {domain}: {is_valid}")
        if is_valid:
            print(f"      ^ ERROR: Should be invalid but marked valid")

def test_domain_detection():
    """Test the domain detection logic with key test cases."""
    print("\n🎯 Testing Domain Detection Logic (No Guessing)")
    print("=" * 50)
    
    # Test cases from the task requirements
    test_cases = [
        # Should succeed - name_is_domain
        ("boomcrm.app", "", "name_is_domain", True),
        ("getspeedpoint.com", "", "name_is_domain", True),
        
        # Should succeed - website priority
        ("Stripe Inc", "stripe.com", "website", True),
        ("Any Company", "example.ai", "website", True),
        
        # Should fail - no guessing (key requirement)
        ("Credo Bank", "", "all_methods_failed", False),
        ("Liberty Bank", "", "all_methods_failed", False),
        ("Microsoft Corporation", "", "all_methods_failed", False),
        ("Apple Inc", "", "all_methods_failed", False),
        
        # Edge cases
        ("", "example.com", "website", True),
        ("Company", "not-a-domain", "all_methods_failed", False),
    ]
    
    all_passed = True
    
    for name, website, expected_method, should_succeed in test_cases:
        result = run_lookup_test(name, website, expected_method, should_succeed)
        
        status = "✅" if result['test_passed'] else "❌"
        print(f"{status} Name: '{name}', Website: '{website}'")
        print(f"   Expected: {expected_method} ({'succeed' if should_succeed else 'fail'})")
        print(f"   Actual: {result['actual_method']} ({'succeed' if result['actual_success'] else 'fail'})")
        
        if result['domain']:
            print(f"   Domain: {result['domain']}")
        
        if not result['test_passed']:
            all_passed = False
            print(f"   ❌ TEST FAILED")
            print(f"   Reason: {result['reason']}")
        
        print()
    
    return all_passed

def test_no_false_positives():
    """Test specific cases that were creating false positives."""
    print("🚫 Testing No False Positives (Key Requirement)")
    print("=" * 50)
    
    # These were the problematic cases mentioned in the task
    false_positive_tests = [
        ("Credo Bank", "", "Should NOT guess credo.ai"),
        ("Liberty Bank", "", "Should NOT guess liberty.com"),
    ]
    
    all_passed = True
    
    for name, website, description in false_positive_tests:
        result = determine_lookup_target(name=name, website=website)
        
        if result['domain'] is None and result['method'] == 'all_methods_failed':
            print(f"✅ {name}: Correctly failed (no domain guessing)")
            print(f"   {description}")
        else:
            print(f"❌ {name}: FAILED - domain was guessed!")
            print(f"   {description}")
            print(f"   Incorrectly returned: {result['domain']} via {result['method']}")
            all_passed = False
        
        print()
    
    return all_passed

def main():
    print("🔍 Company HQ Lookup - No Guessing Validation Tests")
    print("=" * 70)
    print("Testing the removal of domain guessing logic and implementation")
    print("of strict domain detection to prevent false positive matches.")
    print()
    
    # Test 1: Domain validation
    test_domain_validation()
    
    # Test 2: Domain detection logic
    detection_passed = test_domain_detection()
    
    # Test 3: No false positives (key requirement)
    no_false_positives = test_no_false_positives()
    
    # Summary
    print("=" * 70)
    print("📊 TEST SUMMARY")
    print("=" * 70)
    
    if detection_passed and no_false_positives:
        print("🎉 ALL TESTS PASSED!")
        print("✅ Domain guessing logic successfully removed")
        print("✅ Strict domain detection implemented")  
        print("✅ No false positives for 'Credo Bank' and 'Liberty Bank'")
        print("✅ Valid domains like 'boomcrm.app' still work")
        print("✅ Website field takes priority when provided")
    else:
        print("❌ SOME TESTS FAILED!")
        if not detection_passed:
            print("❌ Domain detection logic has issues")
        if not no_false_positives:
            print("❌ False positive prevention failed")
    
    print()
    print("🔧 To test with actual API calls (requires credentials):")
    print("   python scripts/lookup_hq.py --name 'boomcrm.app' --website '' --skip-lusha")
    print("   python scripts/lookup_hq.py --name 'Credo Bank' --website ''")
    print("   python scripts/lookup_hq.py --test-domain-detection")

if __name__ == '__main__':
    main()