#!/usr/bin/env python3
"""
Daily Maruti Brand Analysis Script
For use with Replit Scheduled Deployments

Schedule: Daily at 2AM UK time
Command: python run_maruti_daily.py
"""

import logging
import sys
from datetime import datetime
import pytz
from maruti_analysis import run_complete_maruti_analysis

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('maruti_analysis.log')
    ]
)

def main():
    """Main function for daily Maruti analysis"""
    uk_tz = pytz.timezone('Europe/London')
    current_time = datetime.now(uk_tz)
    
    logging.info(f"Starting daily Maruti analysis at {current_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    
    try:
        # Run the complete analysis
        results = run_complete_maruti_analysis()
        
        if 'error' in results:
            logging.error(f"Analysis failed: {results['error']}")
            sys.exit(1)
        
        # Log results
        visibility_score = results.get('overall_visibility_score', 0)
        total_mentions = results.get('maruti_mentions_total', 0)
        engines_used = results.get('engines_used', [])
        top_competitor = results.get('top_competitor', 'None')
        
        logging.info(f"Analysis completed successfully!")
        logging.info(f"Visibility Score: {visibility_score}%")
        logging.info(f"Total Mentions: {total_mentions}")
        logging.info(f"Engines Used: {', '.join(engines_used)}")
        logging.info(f"Top Competitor: {top_competitor}")
        
        # Log insights
        insights = results.get('insights', [])
        if insights:
            logging.info("Key Insights:")
            for insight in insights:
                logging.info(f"  - {insight}")
        
        logging.info("Daily Maruti analysis completed successfully")
        print(f"SUCCESS: Maruti analysis completed - Visibility score: {visibility_score}%")
        
    except Exception as e:
        logging.error(f"Fatal error in daily analysis: {str(e)}")
        print(f"ERROR: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()