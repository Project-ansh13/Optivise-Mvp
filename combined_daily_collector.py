#!/usr/bin/env python3
"""
Combined Daily Data Collector

Runs both Groq and Gemini collectors for Technology + United States
Used for Replit Scheduled Deployment to run both engines daily at 2AM UK time
"""

import os
import sys
import logging
import subprocess
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_collector(script_name, engine_name):
    """Run a specific collector script"""
    logger.info(f"🚀 Starting {engine_name} data collection...")
    
    try:
        result = subprocess.run([sys.executable, script_name], 
                              capture_output=True, 
                              text=True, 
                              timeout=600)  # 10 minute timeout per engine
        
        if result.returncode == 0:
            logger.info(f"✅ {engine_name} collection completed successfully!")
            return True
        else:
            logger.error(f"❌ {engine_name} collection failed!")
            logger.error(f"Error output: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        logger.error(f"⏰ {engine_name} collection timed out after 10 minutes")
        return False
    except Exception as e:
        logger.error(f"💥 {engine_name} collection crashed: {e}")
        return False

def main():
    """Run both collectors"""
    logger.info("=" * 80)
    logger.info("COMBINED DAILY DATA COLLECTOR - Technology + United States")
    logger.info(f"Started at: {datetime.now()}")
    logger.info("=" * 80)
    
    collectors = [
        ("daily_data_collector.py", "Groq"),
        ("daily_data_collector_gemini.py", "Gemini")
    ]
    
    success_count = 0
    total_count = len(collectors)
    
    for script, engine in collectors:
        if run_collector(script, engine):
            success_count += 1
        
        # Small break between engines
        import time
        time.sleep(5)
    
    logger.info("=" * 80)
    logger.info(f"DAILY COLLECTION SUMMARY: {success_count}/{total_count} engines completed successfully")
    
    if success_count == total_count:
        logger.info("🎉 All engines collected data successfully!")
        return 0
    elif success_count > 0:
        logger.warning("⚠️  Some engines failed, but at least one succeeded")
        return 0
    else:
        logger.error("💀 All engines failed!")
        return 1

if __name__ == "__main__":
    exit(main())