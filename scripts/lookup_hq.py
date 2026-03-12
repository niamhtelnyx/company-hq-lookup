#!/usr/bin/env python3
"""
Company HQ location lookup using multi-source waterfall approach.

Data Sources (in order - prioritizing freshness):
1. Open Funnel API basic (primary - fresh, current data)
2. Open Funnel API deep enrichment (secondary - richer processing)
3. Clearbit API (tertiary - broader coverage, potentially stale)
4. Lusha API (LAST RESORT - limited credits, 1 credit per lookup)

Usage:
    python lookup_hq.py domain.com
    python lookup_hq.py domain.com --source clearbit
    python lookup_hq.py domain.com --source openfunnel
    python lookup_hq.py domain.com --source lusha
    python lookup_hq.py domain.com --source both
    python lookup_hq.py domain.com --skip-lusha
    python lookup_hq.py --help

Example:
    python lookup_hq.py dyson.com  # Returns Singapore (fresh Open Funnel data)
    python lookup_hq.py stripe.com --source clearbit --json
    python lookup_hq.py allycall.com --skip-lusha  # Avoid Lusha credits
"""

import requests
import json
import sys
import argparse
import os
from datetime import datetime


def lookup_company_clearbit(domain):
    """
    Look up company information using Clearbit API.
    
    Args:
        domain: Company domain (e.g., 'dyson.com')
    
    Returns:
        dict: Company information with HQ location details
    """
    
    # API configuration - credentials from environment
    clearbit_api_key = os.environ.get('CLEARBIT_API_KEY')
    if not clearbit_api_key:
        return {
            'error': 'Clearbit API key not configured. Set CLEARBIT_API_KEY environment variable.',
            'domain': domain,
            'data_source': 'clearbit',
            'setup_required': True
        }
    
    api_url = f"https://company.clearbit.com/v2/companies/find?domain={domain}"
    headers = {
        "Authorization": f"Bearer {clearbit_api_key}"
    }
    
    try:
        response = requests.get(api_url, headers=headers)
        
        if response.status_code == 404:
            return {
                'error': f'No company found for domain: {domain}',
                'domain': domain,
                'data_source': 'clearbit'
            }
        
        response.raise_for_status()
        data = response.json()
        
        # Extract HQ information from Clearbit response
        geo = data.get('geo', {})
        location_parts = []
        
        # Build location string
        if geo.get('city'):
            location_parts.append(geo['city'])
        if geo.get('state'):
            location_parts.append(geo['state'])
        if geo.get('country'):
            location_parts.append(geo['country'])
        
        hq_info = {
            'domain': domain,
            'company_name': data.get('name', 'Unknown'),
            'website': data.get('domain', ''),
            'hq_location': ', '.join(location_parts) if location_parts else data.get('location', 'Unknown'),
            'hq_city': geo.get('city', 'Unknown'),
            'hq_region': geo.get('state', 'Unknown'),
            'hq_country': geo.get('country', 'Unknown'),
            'industry': data.get('category', {}).get('industry', 'Unknown'),
            'employee_count': data.get('metrics', {}).get('employees', 'Unknown'),
            'linkedin_url': data.get('linkedin', {}).get('handle', ''),
            'data_source': 'clearbit',
            'raw_response': data
        }
        
        # Clean up LinkedIn URL
        if hq_info['linkedin_url'] and not hq_info['linkedin_url'].startswith('http'):
            hq_info['linkedin_url'] = f"https://www.linkedin.com/company/{hq_info['linkedin_url']}"
        
        return hq_info
        
    except requests.exceptions.RequestException as e:
        return {
            'error': f'Clearbit API request failed: {str(e)}',
            'domain': domain,
            'data_source': 'clearbit'
        }
    except json.JSONDecodeError as e:
        return {
            'error': f'Failed to parse Clearbit API response: {str(e)}',
            'domain': domain,
            'data_source': 'clearbit'
        }


def lookup_company_openfunnel(domain):
    """
    Look up company headquarters location using Open Funnel API.
    
    Args:
        domain: Company domain (e.g., 'dyson.com')
    
    Returns:
        dict: Company information with HQ location details
    """
    
    # API configuration - credentials from environment
    openfunnel_api_key = os.environ.get('OPENFUNNEL_API_KEY')
    openfunnel_user_id = os.environ.get('OPENFUNNEL_USER_ID')
    
    if not openfunnel_api_key or not openfunnel_user_id:
        missing = []
        if not openfunnel_api_key:
            missing.append('OPENFUNNEL_API_KEY')
        if not openfunnel_user_id:
            missing.append('OPENFUNNEL_USER_ID')
        
        return {
            'error': f'Open Funnel API credentials not configured. Set environment variables: {", ".join(missing)}',
            'domain': domain,
            'data_source': 'openfunnel',
            'setup_required': True
        }
    
    api_url = "https://api.openfunnel.dev/api/v2/account/batch"
    headers = {
        "X-API-Key": openfunnel_api_key,
        "X-User-ID": openfunnel_user_id,
        "Content-Type": "application/json"
    }
    
    # Request body
    payload = {
        "account_domains": [domain]
    }
    
    try:
        response = requests.post(api_url, headers=headers, json=payload)
        response.raise_for_status()
        
        data = response.json()
        
        if not data.get('accounts'):
            return {
                'error': f'No company found for domain: {domain}',
                'domain': domain,
                'data_source': 'openfunnel'
            }
        
        # Find the account with the best firmographics data
        best_account = None
        for account in data['accounts']:
            firmographics = account.get('firmographics', {})
            # Score based on completeness of key location fields
            score = sum(1 for field in ['hq_city', 'hq_country', 'location', 'industry'] 
                       if firmographics.get(field))
            
            if best_account is None or score > best_account.get('_score', 0):
                account['_score'] = score
                best_account = account
        
        account = best_account
        
        # Extract HQ information
        firmographics = account.get('firmographics', {})
        hq_info = {
            'domain': domain,
            'company_name': account.get('name', 'Unknown'),
            'website': account.get('website', ''),
            'hq_location': firmographics.get('location', 'Unknown'),
            'hq_city': firmographics.get('hq_city', 'Unknown'),
            'hq_region': firmographics.get('hq_region', 'Unknown'),
            'hq_country': firmographics.get('hq_country', 'Unknown'),
            'industry': firmographics.get('industry', 'Unknown'),
            'employee_count': firmographics.get('employee_count', 'Unknown'),
            'linkedin_url': account.get('linkedin_url', ''),
            'data_source': 'openfunnel',
            'raw_response': data
        }
        
        return hq_info
        
    except requests.exceptions.RequestException as e:
        return {
            'error': f'Open Funnel API request failed: {str(e)}',
            'domain': domain,
            'data_source': 'openfunnel'
        }
    except json.JSONDecodeError as e:
        return {
            'error': f'Failed to parse Open Funnel API response: {str(e)}',
            'domain': domain,
            'data_source': 'openfunnel'
        }


def lookup_company_lusha(domain):
    """
    Look up company information using Lusha API.
    
    COST: 1 credit per company lookup
    
    Args:
        domain: Company domain (e.g., 'dyson.com')
    
    Returns:
        dict: Company information with HQ location details
    """
    
    # API configuration - credentials from environment
    lusha_api_key = os.environ.get('LUSHA_API_KEY')
    lusha_username = os.environ.get('LUSHA_USERNAME')
    
    if not lusha_api_key:
        return {
            'error': 'Lusha API key not configured. Set LUSHA_API_KEY environment variable.',
            'domain': domain,
            'data_source': 'lusha',
            'setup_required': True,
            'credits_charged': 0
        }
    
    api_url = "https://api.lusha.com/v2/company"
    headers = {
        "api_key": lusha_api_key
    }
    
    params = {
        "domain": domain
    }
    
    try:
        # Log credit usage attempt
        log_lusha_credit_usage(domain, "ATTEMPTING")
        
        response = requests.get(api_url, headers=headers, params=params)
        
        if response.status_code == 404:
            log_lusha_credit_usage(domain, "NO_CHARGE_404")
            return {
                'error': f'No company found for domain: {domain}',
                'domain': domain,
                'data_source': 'lusha',
                'credits_charged': 0
            }
        
        if response.status_code == 401:
            log_lusha_credit_usage(domain, "AUTH_ERROR")
            return {
                'error': f'Authentication failed - invalid API key',
                'domain': domain,
                'data_source': 'lusha',
                'credits_charged': 0
            }
        
        response.raise_for_status()
        data = response.json()
        
        # Log successful credit usage
        log_lusha_credit_usage(domain, "CHARGED_1_CREDIT")
        
        # Extract company information from Lusha response
        # Based on confirmed working response structure from stripe.com test:
        # data.location.city, data.location.state, data.location.country
        # data.location.rawLocation
        # data.mainIndustry, data.subIndustry
        company_info = data.get('data', {})
        
        # Handle location information from the correct Lusha structure
        location = company_info.get('location', {})
        
        # Build location string from available data
        location_parts = []
        
        # Extract location fields using correct Lusha API structure
        city = None
        state = None
        country = None
        
        # Handle location object safely - it should be a dict but check to be safe
        if isinstance(location, dict):
            city = location.get('city')
            state = location.get('state')
            country = location.get('country')
        
        # Fallback to company_info level if location is not structured as expected
        if not city:
            city = company_info.get('city')
        if not state:
            state = company_info.get('state')
        if not country:
            country = company_info.get('country')
        
        if city:
            location_parts.append(city)
        if state:
            location_parts.append(state)
        if country:
            location_parts.append(country)
        
        # Extract industry information - use mainIndustry as primary, subIndustry as secondary
        industry = company_info.get('mainIndustry')
        if not industry:
            industry = company_info.get('subIndustry')
        if not industry:
            industry = company_info.get('industry')  # fallback
        
        hq_info = {
            'domain': domain,
            'company_name': (company_info.get('name') or 
                           company_info.get('companyName') or 'Unknown'),
            'website': (company_info.get('website') or 
                       company_info.get('domain') or ''),
            'hq_location': ', '.join(location_parts) if location_parts else (
                location.get('rawLocation') if isinstance(location, dict) else 'Unknown'),
            'hq_city': city or 'Unknown',
            'hq_region': state or 'Unknown',
            'hq_country': country or 'Unknown',
            'industry': industry or 'Unknown',
            'employee_count': (company_info.get('employees') or 
                             company_info.get('employeeCount') or 
                             company_info.get('employeesCount') or 'Unknown'),
            'linkedin_url': (company_info.get('linkedin_url') or 
                           company_info.get('linkedinUrl') or ''),
            'data_source': 'lusha',
            'credits_charged': 1,
            'raw_response': data
        }
        
        return hq_info
        
    except requests.exceptions.RequestException as e:
        log_lusha_credit_usage(domain, f"API_ERROR: {str(e)}")
        return {
            'error': f'Lusha API request failed: {str(e)}',
            'domain': domain,
            'data_source': 'lusha',
            'credits_charged': 0
        }
    except json.JSONDecodeError as e:
        log_lusha_credit_usage(domain, f"JSON_ERROR: {str(e)}")
        return {
            'error': f'Failed to parse Lusha API response: {str(e)}',
            'domain': domain,
            'data_source': 'lusha',
            'credits_charged': 0
        }


def log_lusha_credit_usage(domain, status):
    """
    Log Lusha API credit usage for tracking.
    
    Args:
        domain: Company domain looked up
        status: Status of the lookup (ATTEMPTING, CHARGED_1_CREDIT, NO_CHARGE_404, API_ERROR, etc.)
    """
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'domain': domain,
        'status': status,
        'api_service': 'lusha'
    }
    
    # Create logs directory if it doesn't exist
    log_dir = os.path.join(os.path.dirname(__file__), '..', 'logs')
    os.makedirs(log_dir, exist_ok=True)
    
    # Log to daily file
    log_file = os.path.join(log_dir, f'lusha_credits_{datetime.now().strftime("%Y-%m-%d")}.jsonl')
    with open(log_file, 'a') as f:
        f.write(json.dumps(log_entry) + '\n')
    
    # Also log to stdout for immediate tracking
    print(f"💳 Lusha Credit Log: {domain} -> {status}")


def get_lusha_credit_summary():
    """
    Get summary of Lusha credit usage from logs.
    
    Returns:
        dict: Summary of credit usage
    """
    log_dir = os.path.join(os.path.dirname(__file__), '..', 'logs')
    today_log = os.path.join(log_dir, f'lusha_credits_{datetime.now().strftime("%Y-%m-%d")}.jsonl')
    
    credits_used = 0
    total_attempts = 0
    
    if os.path.exists(today_log):
        with open(today_log, 'r') as f:
            for line in f:
                try:
                    entry = json.loads(line.strip())
                    if entry.get('status') == 'CHARGED_1_CREDIT':
                        credits_used += 1
                    total_attempts += 1
                except json.JSONDecodeError:
                    continue
    
    return {
        'credits_used_today': credits_used,
        'total_attempts_today': total_attempts,
        'log_file': today_log
    }


def has_useful_location_data(hq_info):
    """
    Check if the HQ info contains useful location data.
    
    Args:
        hq_info: Dictionary with company HQ information
        
    Returns:
        bool: True if location data is useful, False otherwise
    """
    if 'error' in hq_info:
        return False
    
    # Check for meaningful location data
    location_fields = [hq_info.get('hq_city'), hq_info.get('hq_country'), hq_info.get('hq_location')]
    useful_locations = [loc for loc in location_fields if loc and loc.lower() not in ['unknown', 'n/a', '']]
    
    return len(useful_locations) > 0


def is_credentials_error(hq_info):
    """
    Check if the error is due to missing credentials.
    
    Args:
        hq_info: Dictionary with company HQ information
        
    Returns:
        bool: True if error is due to missing credentials
    """
    return hq_info.get('setup_required', False)


def is_valid_domain(text):
    """
    Check if text is a valid domain with proper TLD.
    
    Args:
        text: String to check for domain format
        
    Returns:
        bool: True if text appears to be a valid domain
    """
    if not text or not isinstance(text, str):
        return False
    
    # Valid TLDs for domain detection
    valid_tlds = [
        '.com', '.net', '.org', '.edu', '.gov', '.mil', '.int',
        '.ai', '.app', '.io', '.co', '.uk', '.ca', '.de', '.fr',
        '.jp', '.au', '.br', '.in', '.ru', '.cn', '.kr', '.mx',
        '.it', '.es', '.nl', '.pl', '.se', '.no', '.dk', '.fi',
        '.ch', '.at', '.be', '.ie', '.pt', '.cz', '.hu', '.ro',
        '.bg', '.hr', '.si', '.sk', '.lt', '.lv', '.ee', '.mt',
        '.cy', '.lu', '.is', '.li', '.mc', '.sm', '.va', '.ad',
        '.tech', '.dev', '.startup', '.cloud', '.digital', '.online',
        '.website', '.site', '.store', '.shop', '.blog', '.news',
        '.info', '.biz', '.name', '.pro', '.mobi', '.tel', '.travel',
        '.jobs', '.cat', '.museum', '.coop', '.aero'
    ]
    
    text = text.lower().strip()
    
    # Must contain at least one dot
    if '.' not in text:
        return False
    
    # Check if it ends with a valid TLD
    for tld in valid_tlds:
        if text.endswith(tld):
            # Additional validation: should look like domain format
            # Split by dots and check parts
            parts = text.split('.')
            if len(parts) >= 2:
                # Check that domain name part exists and is reasonable
                domain_part = parts[-2]
                if len(domain_part) > 0 and domain_part.replace('-', '').isalnum():
                    return True
    
    return False


def determine_lookup_target(name=None, website=None):
    """
    Determine what domain to lookup based on Name and Website fields.
    
    Args:
        name: Company name field (might be domain or company name)
        website: Website field (preferred if available)
        
    Returns:
        dict: {
            'domain': domain to lookup or None,
            'method': method used ('website', 'name_is_domain', 'all_methods_failed'),
            'reason': explanation of the decision
        }
    """
    
    # Priority 1: If Website has value, use it
    if website and website.strip():
        clean_website = website.replace('https://', '').replace('http://', '').replace('www.', '').strip()
        if '/' in clean_website:
            clean_website = clean_website.split('/')[0]
        
        if is_valid_domain(clean_website):
            return {
                'domain': clean_website,
                'method': 'website',
                'reason': f'Used Website field: {website}'
            }
        else:
            return {
                'domain': None,
                'method': 'all_methods_failed',
                'reason': f'Website field contains invalid domain: {website}'
            }
    
    # Priority 2: If Website is blank AND Name contains domain extension, use Name as-is
    if name and name.strip() and is_valid_domain(name.strip()):
        clean_name = name.strip()
        return {
            'domain': clean_name,
            'method': 'name_is_domain', 
            'reason': f'Name field is a valid domain: {name}'
        }
    
    # Priority 3: If neither, fail - NO GUESSING
    return {
        'domain': None,
        'method': 'all_methods_failed',
        'reason': f'No valid domain found. Name: "{name}", Website: "{website}". No domain guessing performed.'
    }


def lookup_company_hq(target, source='both', skip_lusha=False, name=None, website=None):
    """
    Look up company HQ using waterfall approach prioritizing data freshness.
    
    Args:
        target: Company domain (e.g., 'dyson.com') OR company name for domain detection
        source: Data source preference ('clearbit', 'openfunnel', 'lusha', 'both')
        skip_lusha: If True, skip Lusha API to avoid credit charges
        name: Optional separate name field (for domain detection logic)
        website: Optional separate website field (for domain detection logic)
    
    Returns:
        dict: Company information with HQ location details
    """
    
    # If name or website parameters provided, use domain detection logic
    if name is not None or website is not None:
        detection_result = determine_lookup_target(name=name, website=website)
        
        if detection_result['domain'] is None:
            return {
                'error': detection_result['reason'],
                'method': detection_result['method'],
                'data_source': 'none',
                'lookup_failed': True
            }
        
        domain = detection_result['domain']
        print(f"🎯 Domain Detection: {detection_result['reason']}")
        print(f"📝 Method: {detection_result['method']}")
    else:
        # Legacy mode: treat target as domain directly
        domain = target.replace('https://', '').replace('http://', '').replace('www.', '')
        if '/' in domain:
            domain = domain.split('/')[0]
    
    results = []
    
    # Step 1: Open Funnel basic (primary - fresh data)
    if source in ['openfunnel', 'both']:
        print(f"🔍 Step 1: Trying Open Funnel API for {domain} (primary - fresh data)...")
        openfunnel_result = lookup_company_openfunnel(domain)
        results.append(openfunnel_result)
        
        if is_credentials_error(openfunnel_result):
            print("🔧 Open Funnel API not configured")
        elif has_useful_location_data(openfunnel_result):
            print("✅ Found fresh data in Open Funnel")
            return openfunnel_result
        else:
            print("❌ No useful data from Open Funnel")
    
    # Step 2: Open Funnel deep enrichment would go here (not implemented yet)
    # This would be a different endpoint or parameters for richer processing
    
    # Step 3: Clearbit API (tertiary - broader coverage)
    if source in ['clearbit', 'both']:
        print(f"🔍 Step 3: Trying Clearbit API for {domain} (tertiary - broader coverage)...")
        clearbit_result = lookup_company_clearbit(domain)
        results.append(clearbit_result)
        
        if is_credentials_error(clearbit_result):
            print("🔧 Clearbit API not configured")
        elif has_useful_location_data(clearbit_result):
            print("✅ Found data in Clearbit")
            return clearbit_result
        else:
            print("❌ No useful data from Clearbit")
    
    # Step 4: Lusha API (LAST RESORT - limited credits)
    if source in ['lusha', 'both'] and not skip_lusha:
        print(f"🔍 Step 4: Trying Lusha API for {domain} (LAST RESORT - 1 credit cost)...")
        print("⚠️  WARNING: This will consume 1 Lusha credit!")
        
        lusha_result = lookup_company_lusha(domain)
        results.append(lusha_result)
        
        if is_credentials_error(lusha_result):
            print("🔧 Lusha API not configured")
        elif has_useful_location_data(lusha_result):
            print("✅ Found data in Lusha")
            return lusha_result
        else:
            print("❌ No useful data from Lusha (credit still charged)")
    elif skip_lusha and source in ['both']:
        print("🚫 Step 4: Skipping Lusha API (--skip-lusha flag set)")
    
    # Handle single-source requests
    if source == 'lusha' and not skip_lusha:
        print(f"🔍 Lusha-only lookup for {domain}...")
        return lookup_company_lusha(domain)
    elif source == 'lusha' and skip_lusha:
        print("🚫 Cannot use Lusha source when --skip-lusha is set")
        return {
            'error': 'Cannot use Lusha source when --skip-lusha is set',
            'domain': domain,
            'data_source': 'none'
        }
    
    # If we get here, no source provided useful data
    # Return the first result with error context
    if results:
        result = results[0]
        if len(results) > 1:
            result['fallback_errors'] = [r.get('error', 'No error') for r in results[1:]]
        return result
    else:
        return {
            'error': f'Invalid source specified: {source}',
            'domain': domain,
            'data_source': 'none'
        }


def format_hq_info(hq_info):
    """Format HQ information for display."""
    
    if 'error' in hq_info:
        if hq_info.get('setup_required'):
            error_msg = f"🔧 Setup Required: {hq_info['error']}\n\n"
            error_msg += "See CONFIG.md for setup instructions or run with --help for more info."
            return error_msg
        else:
            error_msg = f"❌ Error: {hq_info['error']}"
            if 'fallback_errors' in hq_info:
                error_msg += f" (Fallback errors: {', '.join(hq_info['fallback_errors'])})"
            return error_msg
    
    # Build formatted output
    output = []
    data_source = hq_info.get('data_source', 'unknown')
    output.append(f"🏢 **{hq_info['company_name']}** ({hq_info['domain']})")
    
    # HQ Location
    if hq_info['hq_location'] != 'Unknown':
        output.append(f"📍 **HQ Location:** {hq_info['hq_location']}")
    elif any(loc != 'Unknown' for loc in [hq_info['hq_city'], hq_info['hq_region'], hq_info['hq_country']]):
        location_parts = [loc for loc in [hq_info['hq_city'], hq_info['hq_region'], hq_info['hq_country']] if loc != 'Unknown']
        output.append(f"📍 **HQ Location:** {', '.join(location_parts)}")
    else:
        output.append("📍 **HQ Location:** Not available")
    
    # Additional info
    if hq_info['industry'] != 'Unknown':
        output.append(f"🏭 **Industry:** {hq_info['industry']}")
    
    if hq_info['employee_count'] != 'Unknown':
        output.append(f"👥 **Employees:** {hq_info['employee_count']}")
    
    if hq_info['website']:
        output.append(f"🌐 **Website:** {hq_info['website']}")
    
    if hq_info['linkedin_url']:
        output.append(f"💼 **LinkedIn:** {hq_info['linkedin_url']}")
    
    # Data source attribution
    data_source_line = f"📊 **Data Source:** {data_source.title()}"
    
    # Add credit information for Lusha
    if data_source == 'lusha':
        credits_charged = hq_info.get('credits_charged', 0)
        data_source_line += f" (Credits charged: {credits_charged})"
    
    output.append(data_source_line)
    
    return '\n'.join(output)


def main():
    parser = argparse.ArgumentParser(
        description='Look up company HQ location using multiple data sources',
        epilog="""
Configuration Required:
  Set these environment variables before using:
  
  OPENFUNNEL_API_KEY    - Your Open Funnel API key
  OPENFUNNEL_USER_ID    - Your Open Funnel user ID (email)
  CLEARBIT_API_KEY      - Your Clearbit API key (starts with sk_)
  LUSHA_API_KEY         - Your Lusha API key (optional)
  LUSHA_USERNAME        - Your Lusha username (optional)
  
  See CONFIG.md for detailed setup instructions.

Domain Detection Logic:
  1. If --website provided → use Website domain
  2. If --website blank AND --name contains domain extension → use Name as-is
  3. If neither → fail as all_methods_failed, NO GUESSING
  
  Examples:
    python lookup_hq.py --name "boomcrm.app" --website ""           # ✅ use name_is_domain
    python lookup_hq.py --name "getspeedpoint.com" --website ""     # ✅ use name_is_domain  
    python lookup_hq.py --name "Credo Bank" --website ""            # ❌ fail, no guessing
    python lookup_hq.py --name "Liberty Bank" --website ""          # ❌ fail, no guessing
    python lookup_hq.py --name "Stripe" --website "stripe.com"      # ✅ use website
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('domain', nargs='?', help='Company domain (e.g., dyson.com) - legacy mode')
    parser.add_argument('--name', help='Company name field (for domain detection logic)')
    parser.add_argument('--website', help='Website field (priority over name for domain detection)')
    parser.add_argument('--source', choices=['clearbit', 'openfunnel', 'lusha', 'both'], default='both',
                       help='Data source to use (default: both - waterfall approach)')
    parser.add_argument('--skip-lusha', action='store_true', 
                       help='Skip Lusha API to avoid credit charges (ignored if source=lusha)')
    parser.add_argument('--json', action='store_true', help='Output raw JSON response')
    parser.add_argument('--debug', action='store_true', help='Include debug information')
    parser.add_argument('--credits-summary', action='store_true', 
                       help='Show Lusha credit usage summary and exit')
    parser.add_argument('--setup-check', action='store_true',
                       help='Check which API credentials are configured')
    parser.add_argument('--test-domain-detection', action='store_true',
                       help='Test domain detection logic with built-in examples')
    
    args = parser.parse_args()
    
    # Handle credits summary request
    if args.credits_summary:
        summary = get_lusha_credit_summary()
        print("💳 Lusha Credit Usage Summary")
        print("=" * 40)
        print(f"Credits used today: {summary['credits_used_today']}")
        print(f"Total attempts today: {summary['total_attempts_today']}")
        print(f"Log file: {summary['log_file']}")
        return
    
    # Handle setup check request
    if args.setup_check:
        print("🔧 API Configuration Check")
        print("=" * 40)
        
        # Check each credential
        configs = [
            ('Open Funnel API Key', 'OPENFUNNEL_API_KEY'),
            ('Open Funnel User ID', 'OPENFUNNEL_USER_ID'),
            ('Clearbit API Key', 'CLEARBIT_API_KEY'),
            ('Lusha API Key', 'LUSHA_API_KEY'),
            ('Lusha Username', 'LUSHA_USERNAME')
        ]
        
        all_configured = True
        for name, env_var in configs:
            value = os.environ.get(env_var)
            if value:
                # Mask the value for security
                masked = value[:8] + '...' if len(value) > 8 else value
                print(f"✅ {name}: {masked}")
            else:
                print(f"❌ {name}: Not set ({env_var})")
                all_configured = False
        
        print()
        if all_configured:
            print("🎉 All APIs configured! You're ready to go.")
        else:
            print("🔧 Some APIs need configuration. See CONFIG.md for setup instructions.")
        
        return
    
    # Handle domain detection test
    if args.test_domain_detection:
        print("🧪 Testing Domain Detection Logic")
        print("=" * 50)
        
        test_cases = [
            # Expected to work - name_is_domain
            ("boomcrm.app", "", "✅ Should use name_is_domain"),
            ("getspeedpoint.com", "", "✅ Should use name_is_domain"),
            ("example.ai", "", "✅ Should use name_is_domain"),
            ("startup.io", "", "✅ Should use name_is_domain"),
            
            # Expected to work - website priority
            ("Stripe", "stripe.com", "✅ Should use website"),
            ("Random Company Name", "realcompany.co", "✅ Should use website"),
            
            # Expected to fail - no guessing
            ("Credo Bank", "", "❌ Should fail, no guessing"),
            ("Liberty Bank", "", "❌ Should fail, no guessing"),
            ("Microsoft Corporation", "", "❌ Should fail, no guessing"),
            ("Apple Inc", "", "❌ Should fail, no guessing"),
            
            # Edge cases
            ("", "example.com", "✅ Should use website despite empty name"),
            ("Company", "not-a-domain", "❌ Should fail, invalid website"),
        ]
        
        for name, website, expected in test_cases:
            print(f"\nTest: Name='{name}', Website='{website}'")
            print(f"Expected: {expected}")
            
            result = determine_lookup_target(name=name, website=website)
            
            if result['domain']:
                print(f"✅ Result: {result['method']} -> {result['domain']}")
            else:
                print(f"❌ Result: {result['method']}")
            print(f"   Reason: {result['reason']}")
        
        print("\n" + "=" * 50)
        print("🎯 Domain Detection Test Complete")
        return
    
    # Require input for lookup operations
    if not args.domain and not args.name and not args.website:
        print("Error: Either domain argument OR --name/--website is required for lookup")
        print("Use --test-domain-detection to test the domain detection logic")
        parser.print_help()
        return
    
    # Handle domain detection mode vs legacy mode
    if args.name is not None or args.website is not None:
        # Domain detection mode
        print(f"🔍 Looking up company using domain detection logic")
        print(f"📝 Name: '{args.name}'")
        print(f"🌐 Website: '{args.website}'")
        print(f"📊 Source strategy: {args.source}")
        if args.skip_lusha:
            print("🚫 Lusha API will be skipped (--skip-lusha)")
        print()
        
        hq_info = lookup_company_hq(
            target=args.domain or "", 
            source=args.source, 
            skip_lusha=args.skip_lusha,
            name=args.name,
            website=args.website
        )
    else:
        # Legacy mode - domain provided directly
        domain = args.domain.replace('https://', '').replace('http://', '').replace('www.', '')
        if '/' in domain:
            domain = domain.split('/')[0]
        
        print(f"🔍 Looking up HQ location for: {domain}")
        print(f"📊 Source strategy: {args.source}")
        if args.skip_lusha:
            print("🚫 Lusha API will be skipped (--skip-lusha)")
        print()
        
        hq_info = lookup_company_hq(domain, source=args.source, skip_lusha=args.skip_lusha)
    
    if args.json or args.debug:
        print("Raw API Response:")
        print(json.dumps(hq_info, indent=2))
        print()
    
    if not args.json:
        print(format_hq_info(hq_info))
        print()
        
        # Show credit summary after Lusha usage
        if hq_info.get('data_source') == 'lusha':
            summary = get_lusha_credit_summary()
            print("💳 Lusha Credit Usage Today:")
            print(f"   Total credits used: {summary['credits_used_today']}")
            print(f"   Total attempts: {summary['total_attempts_today']}")


if __name__ == '__main__':
    main()