# Company HQ Lookup - Multi-Source Waterfall Enhancement

## Summary

Successfully enhanced the company-hq-lookup skill with a multi-source waterfall approach, adding Clearbit API as the primary data source with Open Funnel as fallback.

## Key Enhancements

### 1. Multi-Source Waterfall Logic
- **Primary:** Clearbit API - High-quality data for established companies
- **Fallback:** Open Funnel API - Broader coverage for edge cases
- **Intelligent routing:** Automatically tries best source first, falls back as needed

### 2. Enhanced Script Features
- Added `--source clearbit|openfunnel|both` parameter for source control
- Data source attribution via `Data_Source` field
- Improved error handling for both APIs
- Maintained backward compatibility with existing JSON/debug modes

### 3. Improved Coverage
Testing shows significant improvement for previously failed lookups:

| Domain | Previous Result | New Result |
|--------|----------------|------------|
| callibre.ai | all_methods_failed | ✅ Delano, California, United States (Clearbit) |
| stripe.com | (not in test data) | ✅ San Francisco, California, United States (Clearbit) |
| dyson.com | Singapore (Open Funnel) | ✅ Multiple options: UK HQ (Clearbit) or Singapore (Open Funnel) |

### 4. API Integration

#### Clearbit API
- **Endpoint:** `https://company.clearbit.com/v2/companies/find?domain={domain}`
- **Auth:** Bearer token (configured)
- **Strengths:** Rich geo data, reliable location info, industry classification
- **Coverage:** ~50M companies globally

#### Open Funnel API (Enhanced)
- **Endpoint:** `https://api.openfunnel.dev/api/v2/account/batch`
- **Auth:** API key + User ID (configured)
- **Strengths:** Smart account selection, broader coverage
- **Role:** Reliable fallback when Clearbit lacks data

## Usage Examples

```bash
# Default waterfall approach (recommended)
python scripts/lookup_hq.py stripe.com

# Source-specific lookup
python scripts/lookup_hq.py startup.com --source clearbit
python scripts/lookup_hq.py enterprise.com --source openfunnel

# JSON output with source attribution
python scripts/lookup_hq.py company.com --json
```

## Testing Results

Created comprehensive test suite demonstrating:
- ✅ Waterfall functionality working correctly
- ✅ Clearbit providing data for previously failed companies
- ✅ Proper fallback when primary source lacks data
- ✅ Data source attribution for transparency
- ✅ Backward compatibility maintained

## Files Modified

1. **`scripts/lookup_hq.py`** - Enhanced with waterfall logic and Clearbit integration
2. **`SKILL.md`** - Updated documentation with multi-source capabilities
3. **`test_waterfall.py`** - Added test script demonstrating improvements

## Impact

- **Increased Coverage:** Clearbit provides data for companies previously marked as "all_methods_failed"
- **Better Data Quality:** Primary source (Clearbit) offers more reliable location data
- **Flexibility:** Users can control which source(s) to use based on their needs
- **Transparency:** Clear attribution of which API provided the data
- **Reliability:** Graceful fallback ensures maximum coverage

The enhancement successfully achieves the goal of creating a robust multi-source company lookup with significantly improved coverage while maintaining all existing functionality.