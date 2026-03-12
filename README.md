# Company HQ Lookup Skill

Look up company headquarters location using multiple API sources with a freshness-first waterfall approach.

## Quick Start

1. **Setup APIs** (required):
   ```bash
   export OPENFUNNEL_API_KEY="your_api_key"
   export OPENFUNNEL_USER_ID="your_email@company.com"
   export CLEARBIT_API_KEY="sk_your_api_key"
   ```

2. **Check configuration**:
   ```bash
   python3 scripts/lookup_hq.py --setup-check
   ```

3. **Look up a company**:
   ```bash
   python3 scripts/lookup_hq.py dyson.com
   ```

## Files

- **[SKILL.md](SKILL.md)** - Complete skill documentation and usage guide
- **[CONFIG.md](CONFIG.md)** - Detailed API setup instructions
- **[scripts/lookup_hq.py](scripts/lookup_hq.py)** - Main lookup script
- **[.env.example](.env.example)** - Template for environment variables

## Security

This skill is GitHub-safe:
- ✅ No hardcoded API credentials
- ✅ Environment variable configuration
- ✅ .gitignore for sensitive files
- ✅ Graceful error handling for missing credentials

## Data Sources

1. **Open Funnel API** (Primary) - Fresh, current company data
2. **Clearbit API** (Secondary) - Broad coverage
3. **Lusha API** (Optional) - Credit-based, use sparingly

## Need Help?

- **Setup issues**: See [CONFIG.md](CONFIG.md)
- **Usage examples**: See [SKILL.md](SKILL.md)
- **Configuration check**: `python3 scripts/lookup_hq.py --setup-check`
- **Help**: `python3 scripts/lookup_hq.py --help`