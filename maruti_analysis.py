"""
Maruti Brand Analysis - Daily automated analysis with visibility score calculation
"""

import json
import logging
import re
from datetime import datetime, date
from typing import Dict, List, Tuple
from app import app, db
from models import BrandVisibility
from llm_integrations import query_llm_engine, get_available_engines

# Automotive brand competitors for Maruti (focusing on Indian market)
MARUTI_COMPETITORS = [
    'Hyundai', 'Tata Motors', 'Mahindra', 'Honda', 'Toyota',
    'Kia', 'Nissan', 'Renault', 'Ford', 'Volkswagen', 'Skoda'
]

# Daily analysis queries focused on Indian automotive market
DAILY_ANALYSIS_QUERIES = [
    "best cars for Indian families",
    "most reliable car brands in India",
    "affordable cars with good mileage in India",
    "top car manufacturers in India",
    "budget-friendly cars for first-time buyers India"
]

def calculate_new_visibility_score(maruti_mentions: int, total_brand_mentions: int) -> float:
    """
    Calculate visibility score using new definition:
    (Number of times Maruti appears) / (Total number of times all brands appear)
    
    Returns score as percentage (0-100)
    """
    if total_brand_mentions == 0:
        return 0.0
    
    return (maruti_mentions / total_brand_mentions) * 100.0

def analyze_brand_mentions_in_text(text: str, brands: List[str]) -> Dict[str, int]:
    """
    Count brand mentions in text using case-insensitive matching
    
    Returns: Dict of brand_name: mention_count
    """
    if not text:
        return {}
    
    text_lower = text.lower()
    brand_mentions = {}
    
    for brand in brands:
        # Handle special cases for brand matching
        if brand == 'Maruti':
            # Match both "Maruti" and "Maruti Suzuki"
            pattern1 = r'\bmaruti\b'
            pattern2 = r'\bmaruti suzuki\b'
            matches1 = re.findall(pattern1, text_lower)
            matches2 = re.findall(pattern2, text_lower)
            brand_mentions[brand] = len(matches1) + len(matches2)
        elif brand == 'Tata Motors':
            # Match both "Tata" and "Tata Motors"
            pattern1 = r'\btata\b'
            pattern2 = r'\btata motors\b'
            matches1 = re.findall(pattern1, text_lower)
            matches2 = re.findall(pattern2, text_lower)
            brand_mentions[brand] = len(matches1) + len(matches2)
        else:
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(brand.lower()) + r'\b'
            matches = re.findall(pattern, text_lower)
            brand_mentions[brand] = len(matches)
    
    return brand_mentions

def process_llm_response(response_text: str, engine: str) -> Dict:
    """
    Process single LLM response for Maruti analysis
    
    Returns: Analysis data for this response
    """
    all_brands = ['Maruti'] + MARUTI_COMPETITORS
    brand_mentions = analyze_brand_mentions_in_text(response_text, all_brands)
    
    maruti_mentions = brand_mentions.get('Maruti', 0)
    total_mentions = sum(brand_mentions.values())
    
    visibility_score = calculate_new_visibility_score(maruti_mentions, total_mentions)
    
    return {
        'engine': engine,
        'response_text': response_text,
        'brand_mentions': brand_mentions,
        'maruti_mentions': maruti_mentions,
        'total_brand_mentions': total_mentions,
        'visibility_score': visibility_score,
        'competitors_found': [brand for brand, count in brand_mentions.items() 
                            if count > 0 and brand != 'Maruti']
    }

def run_daily_maruti_analysis() -> Dict:
    """
    Run complete daily Maruti brand analysis
    
    Returns: Comprehensive analysis results
    """
    logging.info("Starting daily Maruti brand analysis...")
    
    # Get available engines
    available_engines = get_available_engines()
    if not available_engines:
        logging.error("No LLM engines available for Maruti analysis")
        return {"error": "No LLM engines available"}
    
    analysis_results = []
    total_maruti_mentions = 0
    total_brand_mentions = 0
    engines_processed = []
    
    # Process each query across available engines
    for query in DAILY_ANALYSIS_QUERIES:
        logging.info(f"Processing query: {query}")
        
        for engine in available_engines:
            try:
                logging.info(f"Querying {engine} for: {query}")
                
                # Query the LLM engine
                response = query_llm_engine(engine, query)
                
                if response and 'error' not in response:
                    response_text = response.get('response', '')
                    
                    # Process the response
                    analysis_data = process_llm_response(response_text, engine)
                    analysis_data['query'] = query
                    analysis_data['timestamp'] = datetime.now().isoformat()
                    
                    analysis_results.append(analysis_data)
                    
                    # Accumulate totals
                    total_maruti_mentions += analysis_data['maruti_mentions']
                    total_brand_mentions += analysis_data['total_brand_mentions']
                    
                    if engine not in engines_processed:
                        engines_processed.append(engine)
                    
                    logging.info(f"Successfully processed {engine} response - "
                               f"Maruti: {analysis_data['maruti_mentions']}, "
                               f"Total: {analysis_data['total_brand_mentions']}")
                else:
                    logging.warning(f"Failed to get response from {engine} for query: {query}")
                    
            except Exception as e:
                logging.error(f"Error processing {engine} for query '{query}': {str(e)}")
    
    # Calculate overall metrics
    overall_visibility_score = calculate_new_visibility_score(total_maruti_mentions, total_brand_mentions)
    
    # Aggregate competitor mentions
    competitor_totals = {}
    for result in analysis_results:
        for brand, count in result['brand_mentions'].items():
            if brand != 'Maruti':
                competitor_totals[brand] = competitor_totals.get(brand, 0) + count
    
    # Create summary
    analysis_summary = {
        'date': date.today().isoformat(),
        'timestamp': datetime.now().isoformat(),
        'total_queries_processed': len(DAILY_ANALYSIS_QUERIES),
        'engines_used': engines_processed,
        'engines_count': len(engines_processed),
        'total_responses': len(analysis_results),
        'maruti_mentions_total': total_maruti_mentions,
        'total_brand_mentions': total_brand_mentions,
        'overall_visibility_score': round(overall_visibility_score, 1),
        'competitor_mentions': dict(sorted(competitor_totals.items(), key=lambda x: x[1], reverse=True)),
        'top_competitor': max(competitor_totals.items(), key=lambda x: x[1])[0] if competitor_totals else None,
        'detailed_results': analysis_results
    }
    
    logging.info(f"Maruti analysis complete - Overall visibility score: {analysis_summary['overall_visibility_score']}%")
    
    return analysis_summary

def save_maruti_analysis_to_db(analysis_data: Dict):
    """
    Save Maruti analysis results to database using BrandVisibility model
    """
    try:
        # Use demo user ID (consistent with other parts of the app)
        demo_user_id = 1
        
        # Create new visibility record
        visibility = BrandVisibility()
        visibility.user_id = demo_user_id
        visibility.brand_name = 'Maruti'
        visibility.date = date.today()
        visibility.visibility_score = analysis_data['overall_visibility_score']
        visibility.mentions_count = analysis_data['maruti_mentions_total']
        visibility.set_ai_engines(analysis_data['engines_used'])
        
        # Store detailed analysis data
        visibility.analysis_data = json.dumps({
            'competitor_mentions': analysis_data['competitor_mentions'],
            'total_responses': analysis_data['total_responses'],
            'queries_processed': analysis_data['total_queries_processed'],
            'detailed_results': analysis_data['detailed_results'][:5]  # Store sample of detailed results
        })
        
        db.session.add(visibility)
        db.session.commit()
        
        logging.info(f"Maruti analysis saved to database for {date.today()}")
        
    except Exception as e:
        logging.error(f"Error saving Maruti analysis to database: {str(e)}")
        db.session.rollback()

def generate_maruti_insights(analysis_data: Dict) -> List[str]:
    """
    Generate actionable insights from Maruti analysis
    
    Returns: List of insight strings
    """
    insights = []
    
    visibility_score = analysis_data['overall_visibility_score']
    maruti_mentions = analysis_data['maruti_mentions_total']
    competitor_mentions = analysis_data['competitor_mentions']
    
    # Visibility score insights
    if visibility_score >= 30:
        insights.append(f"🟢 Strong Performance: Maruti achieved {visibility_score}% visibility score, showing strong brand presence in automotive discussions")
    elif visibility_score >= 15:
        insights.append(f"🟡 Moderate Performance: Maruti has {visibility_score}% visibility score, with room for improvement in brand mentions")
    else:
        insights.append(f"🔴 Low Visibility: Maruti's {visibility_score}% visibility score indicates need for stronger content strategy")
    
    # Competitive analysis
    if competitor_mentions:
        top_competitor = max(competitor_mentions.items(), key=lambda x: x[1])
        if top_competitor[1] > maruti_mentions:
            insights.append(f"⚠️ Competitive Challenge: {top_competitor[0]} leads with {top_competitor[1]} mentions vs Maruti's {maruti_mentions}")
        else:
            insights.append(f"✅ Market Leadership: Maruti outperforms top competitor {top_competitor[0]} ({top_competitor[1]} mentions)")
    
    # Trend analysis (if we have historical data)
    insights.append("📈 Daily Monitoring: Regular analysis helps track brand perception trends in the automotive market")
    
    return insights

def run_complete_maruti_analysis():
    """
    Complete Maruti analysis workflow - analyze, save, and generate insights
    """
    with app.app_context():
        try:
            # Run the analysis
            analysis_results = run_daily_maruti_analysis()
            
            if 'error' in analysis_results:
                logging.error(f"Maruti analysis failed: {analysis_results['error']}")
                return analysis_results
            
            # Save to database
            save_maruti_analysis_to_db(analysis_results)
            
            # Generate insights
            insights = generate_maruti_insights(analysis_results)
            analysis_results['insights'] = insights
            
            logging.info("Complete Maruti analysis workflow finished successfully")
            return analysis_results
            
        except Exception as e:
            logging.error(f"Error in complete Maruti analysis: {str(e)}")
            return {"error": str(e)}

if __name__ == "__main__":
    # For testing - run the analysis manually
    results = run_complete_maruti_analysis()
    print(json.dumps(results, indent=2, default=str))