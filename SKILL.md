---
name: company-hq-lookup
description: Look up company headquarters location and firmographic data using multi-source waterfall approach prioritizing data freshness (Open Funnel + Clearbit APIs). Uses strict domain detection logic with NO DOMAIN GUESSING to prevent false positive matches. Use when asked to find where a company is headquartered, get location info for a domain, or research company firmographics. Triggers on requests like "Where is [company] headquartered?", "Get HQ location for domain.com", "Find company location", or any request needing company location data.
---

# Company HQ Lookup (Multi-Source, Freshness-First, No Domain Guessing)

> **⚠️ Setup Required:** This skill requires API credentials to function. See [CONFIG.md](CONFIG.md) for setup instructions before first use.

> **🚫 No Domain Guessing:** This skill uses strict domain detection to prevent false positive matches. Company names like "Credo Bank" or "Liberty Bank" will NOT be guessed as "credo.ai" or "liberty.com". Only literal domains are used for lookups.

## Overview

This skill retrieves company headquarters location and firmographic data using a freshness-prioritized waterfall approach across multiple data sources:

1. **Open Funnel API Basic** (Primary) - Fresh, current data prioritizing business accuracy
2. **Open Funnel API Deep Enrichment** (Secondary) - Richer processing from same source
3. **Clearbit API** (Tertiary) - Broader coverage but potentially stale data
4. **Lusha API** (LAST RESORT) - Limited credits, 1 credit per lookup, use sparingly

**Why freshness first?** Modern businesses relocate frequently. Open Funnel provides current HQ data (e.g., Dyson in Singapore post-2019), while Clearbit may have outdated information (e.g., Dyson still listed in UK). Lusha is only used as a final fallback when all other sources fail, due to its credit-based pricing model.

**Lusha Credit Management:** Lusha charges 1 credit per company lookup regardless of whether data is found. Use the `--skip-lusha` flag to avoid accidental credit consumption. Credit usage is automatically logged and tracked.

## Setup Required

This skill requires API credentials. **Set up environment variables before first use:**

```bash
export OPENFUNNEL_API_KEY="your_api_key"
export OPENFUNNEL_USER_ID="your_email@company.com"
export CLEARBIT_API_KEY="sk_your_api_key"
```

See [CONFIG.md](CONFIG.md) for complete setup instructions.

Check your configuration:
```bash
python scripts/lookup_hq.py --setup-check
```

## Quick Start

For direct domain lookup (legacy mode):
```bash
python scripts/lookup_hq.py dyson.com
```

For company name/website with domain detection (recommended):
```bash
# Website field provided (priority)
python scripts/lookup_hq.py --name "Stripe Inc" --website "stripe.com"

# Name is literally a domain (no website)
python scripts/lookup_hq.py --name "boomcrm.app" --website ""
python scripts/lookup_hq.py --name "getspeedpoint.com" --website ""

# Company name only (will fail safely - no guessing)
python scripts/lookup_hq.py --name "Credo Bank" --website ""        # ❌ Fails
python scripts/lookup_hq.py --name "Liberty Bank" --website ""      # ❌ Fails

# Test the domain detection logic
python scripts/lookup_hq.py --test-domain-detection
```

For source-specific lookup:
```bash
# Clearbit only
python scripts/lookup_hq.py stripe.com --source clearbit

# Open Funnel only  
python scripts/lookup_hq.py dyson.com --source openfunnel

# Lusha only (WARNING: Consumes 1 credit)
python scripts/lookup_hq.py company.com --source lusha

# Full waterfall (default) - includes Lusha as final fallback
python scripts/lookup_hq.py tesla.com --source both

# Skip Lusha to avoid credit charges
python scripts/lookup_hq.py company.com --skip-lusha

# Check Lusha credit usage
python scripts/lookup_hq.py --credits-summary

# Check API configuration
python scripts/lookup_hq.py --setup-check
```

## Data Sources

### Open Funnel API (Primary - Fresh Data)
- **Best for:** Current, accurate HQ locations for modern businesses
- **Strengths:** Fresh data reflecting recent relocations, Singapore-based companies post-2019
- **Data points:** HQ location, industry, firmographics, LinkedIn
- **Coverage:** Enterprise-focused with smart account selection
- **Why primary:** Provides current data (e.g., Dyson → Singapore) vs outdated sources

### Clearbit API (Tertiary - Broader Coverage)
- **Best for:** Companies not found in Open Funnel, comprehensive coverage
- **Strengths:** Extensive database, industry classification, employee counts
- **Data points:** HQ city/state/country, industry, employee count, LinkedIn
- **Coverage:** ~50M companies globally
- **Trade-off:** May contain stale data for companies that have relocated

### Lusha API (Last Resort - Credit-Based)
- **Best for:** Companies not found in any other source
- **Strengths:** Business contact and company data from verified sources
- **Data points:** HQ location, company name, industry, employee count, LinkedIn
- **Coverage:** 60+ million companies globally
- **Cost:** 1 credit per company lookup (regardless of data found)
- **Trade-off:** Credit consumption requires careful usage - only use when other sources fail

## Common Use Cases

### 1. Direct Domain Lookup
When user provides a domain:
- "Get the HQ location for stripe.com"
- "Where is dyson.com headquartered?"

```bash
python scripts/lookup_hq.py stripe.com
```

### 2. Company Name with Strict Domain Detection (No Guessing)
When provided with company names and/or website fields, the skill uses strict domain detection logic:

**Priority 1: Website Field**
- If Website has value → use Website domain
- Example: `--name "Stripe Inc" --website "stripe.com"` → lookup stripe.com

**Priority 2: Name Field (Only if Literally a Domain)**
- If Website is blank AND Name contains valid domain extension → use Name as-is
- Example: `--name "boomcrm.app" --website ""` → lookup boomcrm.app
- Example: `--name "getspeedpoint.com" --website ""` → lookup getspeedpoint.com

**Priority 3: No Guessing (Fail Safely)**
- If neither condition met → fail as all_methods_failed
- Example: `--name "Credo Bank" --website ""` → fail (no guessing credo.ai)
- Example: `--name "Liberty Bank" --website ""` → fail (no guessing liberty.com)

This prevents false positive HQ matches while preserving the ability to use domains in the Name field.

### 3. Source-Specific Research
When you need to compare data sources or troubleshoot:

```bash
# Compare sources
python scripts/lookup_hq.py airbnb.com --source clearbit
python scripts/lookup_hq.py airbnb.com --source openfunnel

# Force specific source
python scripts/lookup_hq.py obscure-company.com --source openfunnel
```

### 4. Bulk Research
For multiple companies, run the script for each domain and aggregate results.

## Output Format

The enhanced script returns formatted company information with data source attribution:

```
🏢 **Dyson** (dyson.com)
📍 **HQ Location:** Singapore, Singapore, SG
🏭 **Industry:** Appliances, Electrical, And Electronics Manufacturing
👥 **Employees:** 14000
🌐 **Website:** https://www.dyson.com
💼 **LinkedIn:** https://www.linkedin.com/company/dyson
📊 **Data Source:** Clearbit
```

## Advanced Usage

### Raw JSON Output
For integration or detailed analysis:
```bash
python scripts/lookup_hq.py dyson.com --json
```

### Debug Mode
To see full API response and waterfall logic:
```bash
python scripts/lookup_hq.py dyson.com --debug
```

### Source Control
Control which data sources to use:
```bash
# Clearbit only (fastest for known companies)
python scripts/lookup_hq.py startup.com --source clearbit

# Open Funnel only (broader coverage)
python scripts/lookup_hq.py enterprise.com --source openfunnel

# Both sources with waterfall (default, best coverage)
python scripts/lookup_hq.py unknown-company.com --source both
```

## Waterfall Logic (Freshness-First with Credit Protection)

The script implements intelligent source selection prioritizing data accuracy over coverage while protecting against unnecessary credit consumption:

1. **Try Open Funnel Basic** - Fresh, current data for accurate business intelligence
2. **Try Open Funnel Deep Enrichment** - Richer processing from same source (future implementation)
3. **Fallback to Clearbit** - If Open Funnel has no/poor data (broader coverage)
4. **LAST RESORT: Lusha** - Only if all other sources failed AND --skip-lusha is not set
5. **Return best result** - From whichever source provided useful data

This ensures business accuracy over raw coverage while minimizing credit consumption. Lusha is only accessed when absolutely necessary, and credit usage is logged for tracking.

## Error Handling

The enhanced script handles various failure scenarios:
- API connectivity issues for either source
- Domain not found in specific databases  
- Malformed responses from either API
- Graceful fallback when primary source fails
- Clear attribution of which source provided data

## Data Source Selection Guide

**Use Open Funnel when:**
- Need current, accurate HQ locations (default primary choice)
- Researching modern companies that may have relocated
- Enterprise/B2B company research
- Data freshness is critical for business decisions

**Use Clearbit when:**
- Open Funnel doesn't have the company
- Need detailed industry classifications
- Want reliable employee count estimates
- Building historical datasets where staleness is acceptable

**Use Lusha when:**
- All other sources have failed to provide data
- Have sufficient credits and budget for the lookup
- Need to exhaust all possible sources for critical research
- Working with companies not covered by traditional B2B databases

**Use waterfall (both) when:**
- Maximum coverage with freshness priority (default recommended)
- Unsure which source will have better data
- Building comprehensive datasets with current data preference
- Want automatic fallback with credit protection (use --skip-lusha to avoid Lusha charges)

**Credit Management Best Practices:**
- Always use --skip-lusha for exploratory research
- Only enable Lusha for critical, targeted lookups
- Monitor credit usage with --credits-summary
- Consider batch processing to optimize credit efficiency

## API Details

### Clearbit API
- **Endpoint:** `https://company.clearbit.com/v2/companies/find?domain={domain}`
- **Auth:** Bearer token (requires `CLEARBIT_API_KEY` environment variable)
- **Rate limits:** Generous for typical usage
- **Response:** Rich JSON with nested geo and category data

### Open Funnel API  
- **Endpoint:** `https://api.openfunnel.dev/api/v2/account/batch`
- **Auth:** API key + User ID (requires `OPENFUNNEL_API_KEY` and `OPENFUNNEL_USER_ID` environment variables)
- **Features:** Smart account selection based on data completeness
- **Response:** Structured firmographics with location details

### Lusha API
- **Endpoint:** `https://api.lusha.com/v2/company?domain={domain}`
- **Auth:** API key header (requires `LUSHA_API_KEY` environment variable)
- **Rate limits:** 25 requests per second
- **Billing:** 1 credit per lookup (charged even if no data found)
- **Response:** JSON with company data or error message
- **Error handling:** Returns 404 for companies not found (still charges credit)

**Configuration Required:** All APIs require environment variables to be set. See [CONFIG.md](CONFIG.md) for detailed setup instructions. Lusha usage is automatically logged to `logs/lusha_credits_YYYY-MM-DD.jsonl` for tracking.