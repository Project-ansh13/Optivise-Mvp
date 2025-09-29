#!/usr/bin/env python3
"""
Daily Data Collector - Both Technology and Beauty & Cosmetics Industries
Runs daily data collection for both industries to build historical trend data
"""

import os
import sys
import logging
import subprocess
from datetime import datetime, date

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_collection_script(script_name, industry_name):
    """Run a collection script and return success status"""
    try:
        logger.info(f"Starting {industry_name} data collection...")
        
        result = subprocess.run([
            sys.executable, script_name
        ], capture_output=True, text=True, timeout=1800)  # 30 min timeout
        
        if result.returncode == 0:
            logger.info(f"✅ {industry_name} collection completed successfully")
            return True
        else:
            logger.error(f"❌ {industry_name} collection failed with exit code {result.returncode}")
            logger.error(f"Error output: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        logger.error(f"❌ {industry_name} collection timed out after 30 minutes")
        return False
    except Exception as e:
        logger.error(f"❌ {industry_name} collection error: {e}")
        return False

def main():
    """Main daily collection process for both industries"""
    logger.info("=" * 80)
    logger.info("DAILY DATA COLLECTOR - Technology + Beauty & Cosmetics")
    logger.info(f"Date: {date.today()}")
    logger.info(f"Started at: {datetime.now()}")
    logger.info("=" * 80)
    
    success_count = 0
    total_collections = 2
    
    # Collection scripts to run
    collections = [
        ("daily_data_collector_gemini.py", "Technology (Gemini)"),
        ("beauty_data_collector_gemini.py", "Beauty & Cosmetics (Gemini)")
    ]
    
    for script_name, industry_name in collections:
        if os.path.exists(script_name):
            if run_collection_script(script_name, industry_name):
                success_count += 1
        else:
            logger.error(f"❌ Collection script not found: {script_name}")
    
    # Summary
    logger.info("=" * 80)
    logger.info(f"DAILY COLLECTION SUMMARY")
    logger.info(f"Successful collections: {success_count}/{total_collections}")
    logger.info(f"Success rate: {(success_count/total_collections)*100:.1f}%")
    
    if success_count == total_collections:
        logger.info("🎉 All daily collections completed successfully!")
        return 0
    elif success_count > 0:
        logger.warning("⚠️  Some collections failed, but data was collected")
        return 0
    else:
        logger.error("💀 All daily collections failed!")
        return 1

if __name__ == "__main__":
    exit(main())