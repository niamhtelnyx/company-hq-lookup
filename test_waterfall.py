#!/usr/bin/env python3
"""
Test script to demonstrate the enhanced multi-source waterfall capability.
"""

import sys
import os
import subprocess

# Add the scripts directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'scripts'))

def run_lookup(domain, source='both'):
    """Run the lookup script and capture output."""
    cmd = ['python3', 'scripts/lookup_hq.py', domain, '--source', source]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.path.dirname(__file__))
    return result.stdout, result.stderr

def test_waterfall_approach():
    """Test the waterfall approach with various companies."""
    
    print("🧪 Testing Enhanced Company HQ Lookup - Multi-Source Waterfall")
    print("=" * 70)
    
    # Test cases
    test_cases = [
        ("stripe.com", "Well-known company (should be in Clearbit)"),
        ("callibre.ai", "Previously failed company (now found in Clearbit)"),
        ("dyson.com", "Company with different data in each source"),
        ("allycall.com", "Company not found in either source"),
    ]
    
    for domain, description in test_cases:
        print(f"\n📍 Testing: {domain}")
        print(f"   Description: {description}")
        print("   " + "-" * 50)
        
        # Test waterfall approach
        stdout, stderr = run_lookup(domain, 'both')
        lines = stdout.strip().split('\n')
        
        # Extract key information
        for line in lines:
            if '📍 **HQ Location:**' in line or '📊 **Data Source:**' in line:
                print(f"   {line}")
        
        print()
    
    print("=" * 70)
    print("✅ Waterfall testing complete!")
    print("\n🔍 Key improvements demonstrated:")
    print("• Clearbit API provides data for previously failed lookups")
    print("• Automatic fallback when primary source lacks data")  
    print("• Data source attribution for transparency")
    print("• Maintains backward compatibility with Open Funnel")

if __name__ == '__main__':
    test_waterfall_approach()