#!/usr/bin/env python3
"""
Multi-Country Data Collector
Runs data collection for all 10 countries in Technology industry
"""

import os
import sys
import logging
import subprocess
import tempfile
import shutil
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# All target countries
COUNTRIES = [
    "United States",
    "United Kingdom", 
    "Canada",
    "Australia",
    "Germany",
    "France",
    "Japan",
    "India", 
    "Brazil",
    "Singapore",
    "Ireland"
]

def create_country_collector(template_file, country, engine_name):
    """Create a temporary collector script for a specific country"""
    
    # Read the template
    with open(template_file, 'r') as f:
        content = f.read()
    
    # Replace the TARGET_COUNTRY
    content = content.replace('TARGET_COUNTRY = "United States"', f'TARGET_COUNTRY = "{country}"')
    
    # Create temporary file
    temp_file = f"temp_{engine_name}_{country.replace(' ', '_').lower()}_collector.py"
    with open(temp_file, 'w') as f:
        f.write(content)
    
    return temp_file

def run_country_collection(country, engine_name, template_file):
    """Run data collection for a specific country and engine"""
    logger.info(f"🌍 Starting {engine_name} collection for {country}...")
    
    try:
        # Create temporary collector for this country
        temp_file = create_country_collector(template_file, country, engine_name)
        
        # Run the collector
        result = subprocess.run([sys.executable, temp_file], 
                              capture_output=True, 
                              text=True, 
                              timeout=900)  # 15 minute timeout per country
        
        # Clean up temp file
        if os.path.exists(temp_file):
            os.remove(temp_file)
        
        if result.returncode == 0:
            logger.info(f"✅ {engine_name} collection for {country} completed successfully!")
            return True
        else:
            logger.error(f"❌ {engine_name} collection for {country} failed!")
            logger.error(f"Error: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        logger.error(f"⏰ {engine_name} collection for {country} timed out")
        return False
    except Exception as e:
        logger.error(f"💥 {engine_name} collection for {country} crashed: {e}")
        return False

def main():
    """Run data collection for all countries and both engines"""
    logger.info("=" * 80)
    logger.info("MULTI-COUNTRY DATA COLLECTOR - Technology Industry")
    logger.info(f"Processing {len(COUNTRIES)} countries with 2 engines each")
    logger.info(f"Started at: {datetime.now()}")
    logger.info("=" * 80)
    
    engines = [
        ("daily_data_collector.py", "Groq"),
        ("daily_data_collector_gemini.py", "Gemini")
    ]
    
    total_success = 0
    total_attempts = 0
    
    for country in COUNTRIES:
        logger.info(f"\n📍 Processing {country}...")
        
        for template_file, engine_name in engines:
            total_attempts += 1
            
            if run_country_collection(country, engine_name, template_file):
                total_success += 1
            
            # Brief pause between collections
            import time
            time.sleep(2)
    
    logger.info("=" * 80)
    logger.info(f"COLLECTION SUMMARY: {total_success}/{total_attempts} successful")
    logger.info(f"Countries processed: {len(COUNTRIES)}")
    logger.info(f"Success rate: {(total_success/total_attempts)*100:.1f}%")
    
    if total_success == total_attempts:
        logger.info("🎉 All collections completed successfully!")
        return 0
    elif total_success > 0:
        logger.warning("⚠️  Some collections failed, but data was collected")
        return 0
    else:
        logger.error("💀 All collections failed!")
        return 1

if __name__ == "__main__":
    exit(main())