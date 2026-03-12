# Configuration Guide

This skill requires API credentials for external data sources. Follow the setup instructions below to configure each service.

## Required Environment Variables

Set these environment variables to use the skill:

```bash
# Required for Open Funnel API (Primary source)
export OPENFUNNEL_API_KEY="your_openfunnel_api_key"
export OPENFUNNEL_USER_ID="your_email@company.com"

# Required for Clearbit API (Secondary source) 
export CLEARBIT_API_KEY="sk_your_clearbit_api_key"

# Optional for Lusha API (Last resort - credit-based)
export LUSHA_API_KEY="your_lusha_api_key"
export LUSHA_USERNAME="your_lusha_username@company.com"
```

## Setup Instructions

### 1. Open Funnel API (Primary - Recommended)

**Why:** Provides fresh, current company data. Best for accurate HQ locations.

**Steps:**
1. Sign up at [Open Funnel](https://www.openfunnel.dev/)
2. Generate an API key from your dashboard
3. Set environment variables:
   ```bash
   export OPENFUNNEL_API_KEY="your_api_key_here"
   export OPENFUNNEL_USER_ID="your_email@company.com"
   ```

**Test:**
```bash
python scripts/lookup_hq.py dyson.com --source openfunnel
```

### 2. Clearbit API (Secondary - Recommended)

**Why:** Broad coverage of companies worldwide. Good fallback when Open Funnel doesn't have data.

**Steps:**
1. Sign up at [Clearbit](https://clearbit.com/)
2. Get your API key from the dashboard (starts with `sk_`)
3. Set environment variable:
   ```bash
   export CLEARBIT_API_KEY="sk_your_clearbit_api_key"
   ```

**Test:**
```bash
python scripts/lookup_hq.py stripe.com --source clearbit
```

### 3. Lusha API (Optional - Credit-based)

**Why:** Additional coverage for companies not found in other sources. Use sparingly due to credit costs.

**⚠️ Warning:** Lusha charges 1 credit per lookup, even if no data is found.

**Steps:**
1. Sign up at [Lusha](https://www.lusha.com/)
2. Purchase credits and get your API key
3. Set environment variables:
   ```bash
   export LUSHA_API_KEY="your_lusha_api_key"
   export LUSHA_USERNAME="your_username@company.com"
   ```

**Test (consumes 1 credit):**
```bash
python scripts/lookup_hq.py company.com --source lusha
```

## Configuration Methods

### Option 1: Environment Variables (Recommended)

Add to your shell profile (`~/.bashrc`, `~/.zshrc`, etc.):
```bash
# Company HQ Lookup APIs
export OPENFUNNEL_API_KEY="your_key_here"
export OPENFUNNEL_USER_ID="your_email@company.com"
export CLEARBIT_API_KEY="sk_your_key_here"
export LUSHA_API_KEY="your_key_here"
export LUSHA_USERNAME="your_email@company.com"
```

Reload your shell or run:
```bash
source ~/.bashrc  # or ~/.zshrc
```

### Option 2: .env File (Local Development)

Create a `.env` file in the skill root directory:

```env
# Open Funnel API
OPENFUNNEL_API_KEY=your_openfunnel_api_key
OPENFUNNEL_USER_ID=your_email@company.com

# Clearbit API
CLEARBIT_API_KEY=sk_your_clearbit_api_key

# Lusha API (optional)
LUSHA_API_KEY=your_lusha_api_key
LUSHA_USERNAME=your_lusha_username@company.com
```

Then load it before running:
```bash
# Load .env file (if using a tool like direnv)
source .env
python scripts/lookup_hq.py company.com
```

### Option 3: Docker/Container Environments

Pass environment variables to your container:
```bash
docker run -e OPENFUNNEL_API_KEY=your_key \
           -e OPENFUNNEL_USER_ID=your_email@company.com \
           -e CLEARBIT_API_KEY=sk_your_key \
           your_container_image
```

## Verification

Check your configuration:
```bash
python scripts/lookup_hq.py --setup-check
```

This will show which APIs are configured and which need setup.

## Cost Management

### Lusha Credits
Lusha charges credits for each lookup. To manage costs:

- **Use `--skip-lusha`** for exploratory research
- **Monitor usage:** `python scripts/lookup_hq.py --credits-summary`
- **Set source explicitly** to avoid accidental Lusha usage:
  ```bash
  python scripts/lookup_hq.py company.com --source clearbit
  ```

### Free Tiers
- **Open Funnel:** Check their pricing page for current limits
- **Clearbit:** Has a limited free tier for testing
- **Lusha:** Requires paid credits

## Troubleshooting

### Common Errors

**"API key not configured"**
- Set the required environment variables
- Check spelling of environment variable names
- Restart your terminal session after setting variables

**"Authentication failed"**
- Verify your API key is correct
- Check that your API key is active and has proper permissions
- Some APIs require account verification before keys work

**"No useful data found"**
- Try different sources: `--source clearbit` or `--source openfunnel`
- The domain might not be in the databases
- Check if the domain is spelled correctly

**"Rate limit exceeded"**
- Wait a few minutes and try again
- Consider using a different source temporarily

### Debug Mode

For detailed troubleshooting:
```bash
python scripts/lookup_hq.py company.com --debug
```

This shows full API responses and helps identify issues.

## Security Notes

- **Never commit credentials to version control**
- **Use environment variables or secure secret management**
- **Rotate API keys regularly**
- **Monitor usage to detect unauthorized access**

The `.gitignore` file is configured to prevent accidental credential commits.

## Minimum Setup

For basic functionality, you need **at least one** of:
1. **Open Funnel API** (recommended for fresh data)
2. **Clearbit API** (recommended for coverage)

Lusha is optional and should be used sparingly due to credit costs.