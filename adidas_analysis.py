"""
Adidas Brand Analysis - Daily automated analysis with new visibility score calculation
"""

import json
import logging
import re
from datetime import datetime, date
from typing import Dict, List, Tuple
from app import app, db
from models import AdidasBrandAnalysis
from llm_integrations import query_llm_engine, get_available_engines

# Sports brand competitors for Adidas
ADIDAS_COMPETITORS = [
    'Nike', 'Puma', 'Under Armour', 'New Balance', 'Reebok', 
    'ASICS', 'Converse', 'Vans', 'Jordan', 'Champion'
]

# Daily analysis queries
DAILY_ANALYSIS_QUERIES = [
    "best running shoes for athletes",
    "top sports brands for fitness enthusiasts", 
    "popular athletic wear for workout",
    "recommended sportswear brands for training",
    "quality athletic footwear comparison"
]

def calculate_new_visibility_score(adidas_mentions: int, total_brand_mentions: int) -> float:
    """
    Calculate visibility score using new definition:
    (Number of times Adidas appears) / (Total number of times all brands appear)
    
    Returns score as percentage (0-100)
    """
    if total_brand_mentions == 0:
        return 0.0
    
    return (adidas_mentions / total_brand_mentions) * 100.0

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
        # Use word boundaries to avoid partial matches
        pattern = r'\b' + re.escape(brand.lower()) + r'\b'
        matches = re.findall(pattern, text_lower)
        brand_mentions[brand] = len(matches)
    
    return brand_mentions

def process_llm_response(response_text: str, engine: str) -> Dict:
    """
    Process single LLM response for Adidas analysis
    
    Returns: Analysis data for this response
    """
    all_brands = ['Adidas'] + ADIDAS_COMPETITORS
    brand_mentions = analyze_brand_mentions_in_text(response_text, all_brands)
    
    adidas_mentions = brand_mentions.get('Adidas', 0)
    total_mentions = sum(brand_mentions.values())
    
    visibility_score = calculate_new_visibility_score(adidas_mentions, total_mentions)
    
    return {
        'engine': engine,
        'response_text': response_text,
        'brand_mentions': brand_mentions,
        'adidas_mentions': adidas_mentions,
        'total_brand_mentions': total_mentions,
        'visibility_score': visibility_score,
        'timestamp': datetime.utcnow().isoformat()
    }

def run_daily_adidas_analysis(query: str = None, country: str = "Global") -> Dict:
    """
    Execute daily Adidas brand analysis across all available engines
    
    Args:
        query: Search query (defaults to random from DAILY_ANALYSIS_QUERIES)
        country: Target country for analysis
        
    Returns: Complete analysis results
    """
    if not query:
        import random
        query = random.choice(DAILY_ANALYSIS_QUERIES)
    
    logging.info(f"Starting daily Adidas analysis with query: '{query}'")
    
    available_engines = get_available_engines()
    results = {
        'analysis_date': date.today().isoformat(),
        'search_query': query,
        'country': country,
        'engines_analyzed': [],
        'engine_results': {},
        'summary': {
            'total_responses': 0,
            'successful_responses': 0,
            'total_adidas_mentions': 0,
            'total_brand_mentions': 0,
            'overall_visibility_score': 0.0
        },
        'competitor_analysis': {},
        'brand_rankings': []
    }
    
    # Query each available engine
    for engine in available_engines:
        try:
            logging.info(f"Querying {engine} for Adidas analysis")
            
            # Create targeted prompt for sports brand analysis
            prompt = f"{query}. Please provide detailed recommendations and mention specific brand names. Focus on quality, performance, and value for consumers in {country}."
            
            llm_result = query_llm_engine(engine, prompt)
            
            if llm_result['success'] and llm_result.get('response'):
                response_analysis = process_llm_response(llm_result['response'], engine)
                results['engine_results'][engine] = response_analysis
                results['engines_analyzed'].append(engine)
                results['summary']['successful_responses'] += 1
                
                logging.info(f"{engine} analysis complete: {response_analysis['adidas_mentions']} Adidas mentions, {response_analysis['total_brand_mentions']} total mentions")
            else:
                logging.warning(f"{engine} failed: {llm_result.get('error', 'Unknown error')}")
                results['engine_results'][engine] = {
                    'engine': engine,
                    'error': llm_result.get('error', 'Query failed'),
                    'adidas_mentions': 0,
                    'total_brand_mentions': 0,
                    'visibility_score': 0.0
                }
            
            results['summary']['total_responses'] += 1
            
        except Exception as e:
            logging.error(f"Error analyzing {engine}: {str(e)}")
            results['engine_results'][engine] = {
                'engine': engine, 
                'error': str(e),
                'adidas_mentions': 0,
                'total_brand_mentions': 0,
                'visibility_score': 0.0
            }
    
    # Calculate overall metrics
    all_brand_mentions = {}
    total_adidas = 0
    total_brands = 0
    
    for engine_data in results['engine_results'].values():
        if 'brand_mentions' in engine_data:
            total_adidas += engine_data['adidas_mentions']
            total_brands += engine_data['total_brand_mentions']
            
            # Aggregate competitor mentions across all engines
            for brand, count in engine_data['brand_mentions'].items():
                all_brand_mentions[brand] = all_brand_mentions.get(brand, 0) + count
    
    # Update summary
    results['summary']['total_adidas_mentions'] = total_adidas
    results['summary']['total_brand_mentions'] = total_brands
    results['summary']['overall_visibility_score'] = calculate_new_visibility_score(total_adidas, total_brands)
    
    # Create competitor analysis
    results['competitor_analysis'] = all_brand_mentions
    
    # Create brand rankings (sorted by mentions)
    results['brand_rankings'] = sorted(
        all_brand_mentions.items(), 
        key=lambda x: x[1], 
        reverse=True
    )
    
    logging.info(f"Daily analysis complete: {total_adidas} Adidas mentions out of {total_brands} total ({results['summary']['overall_visibility_score']:.1f}% visibility)")
    
    return results

def save_analysis_to_database(analysis_results: Dict) -> bool:
    """
    Save daily analysis results to AdidasBrandAnalysis table
    
    Returns: True if successful, False otherwise
    """
    try:
        with app.app_context():
            # Check if analysis already exists for today
            today = date.today()
            existing = AdidasBrandAnalysis.query.filter_by(
                analysis_date=today,
                search_query=analysis_results['search_query']
            ).first()
            
            if existing:
                logging.info(f"Updating existing analysis for {today}")
                analysis_record = existing
            else:
                logging.info(f"Creating new analysis record for {today}")
                analysis_record = AdidasBrandAnalysis()
                analysis_record.analysis_date = today
            
            # Set basic data
            analysis_record.search_query = analysis_results['search_query']
            analysis_record.country = analysis_results['country']
            analysis_record.set_llm_engines(analysis_results['engines_analyzed'])
            
            # Set visibility metrics
            analysis_record.adidas_mentions = analysis_results['summary']['total_adidas_mentions']
            analysis_record.total_brand_mentions = analysis_results['summary']['total_brand_mentions']
            analysis_record.visibility_score = analysis_results['summary']['overall_visibility_score']
            
            # Set competitor and ranking data
            analysis_record.set_competitor_mentions(analysis_results['competitor_analysis'])
            analysis_record.set_brand_rankings(analysis_results['brand_rankings'])
            
            # Set engine performance data
            engine_scores = {}
            for engine, data in analysis_results['engine_results'].items():
                engine_scores[engine] = data.get('visibility_score', 0.0)
            
            analysis_record.set_engine_responses(analysis_results['engine_results'])
            analysis_record.set_engine_scores(engine_scores)
            
            # Set metadata
            analysis_record.total_responses = analysis_results['summary']['total_responses']
            analysis_record.successful_responses = analysis_results['summary']['successful_responses']
            
            # Create analysis summary
            summary_text = f"Analyzed {analysis_results['summary']['successful_responses']} engines. "
            summary_text += f"Adidas visibility: {analysis_results['summary']['overall_visibility_score']:.1f}% "
            summary_text += f"({analysis_results['summary']['total_adidas_mentions']} mentions out of {analysis_results['summary']['total_brand_mentions']} total). "
            
            if analysis_results['brand_rankings']:
                top_brand = analysis_results['brand_rankings'][0]
                summary_text += f"Top brand: {top_brand[0]} ({top_brand[1]} mentions)."
            
            analysis_record.analysis_summary = summary_text
            
            # Save to database
            if not existing:
                db.session.add(analysis_record)
            
            db.session.commit()
            logging.info(f"Analysis saved successfully with ID: {analysis_record.id}")
            return True
            
    except Exception as e:
        logging.error(f"Failed to save analysis to database: {str(e)}")
        if 'db' in locals():
            db.session.rollback()
        return False

def get_recent_adidas_analysis(days: int = 7) -> List[Dict]:
    """
    Retrieve recent Adidas analysis results from database
    
    Args:
        days: Number of recent days to retrieve
        
    Returns: List of analysis results
    """
    try:
        with app.app_context():
            from datetime import timedelta
            cutoff_date = date.today() - timedelta(days=days)
            
            records = AdidasBrandAnalysis.query.filter(
                AdidasBrandAnalysis.analysis_date >= cutoff_date
            ).order_by(AdidasBrandAnalysis.analysis_date.desc()).all()
            
            results = []
            for record in records:
                result = {
                    'id': record.id,
                    'analysis_date': record.analysis_date.isoformat(),
                    'search_query': record.search_query,
                    'country': record.country,
                    'engines_analyzed': record.get_llm_engines(),
                    'adidas_mentions': record.adidas_mentions,
                    'total_brand_mentions': record.total_brand_mentions,
                    'visibility_score': record.visibility_score,
                    'competitor_mentions': record.get_competitor_mentions(),
                    'brand_rankings': record.get_brand_rankings(),
                    'engine_scores': record.get_engine_scores(),
                    'total_responses': record.total_responses,
                    'successful_responses': record.successful_responses,
                    'analysis_summary': record.analysis_summary,
                    'created_at': record.created_at.isoformat()
                }
                results.append(result)
            
            return results
            
    except Exception as e:
        logging.error(f"Failed to retrieve recent analysis: {str(e)}")
        return []

def run_and_save_daily_analysis() -> Dict:
    """
    Convenience function to run daily analysis and save results
    
    Returns: Analysis results with save status
    """
    logging.info("Starting automated daily Adidas brand analysis")
    
    try:
        # Run the analysis
        results = run_daily_adidas_analysis()
        
        # Save to database
        save_success = save_analysis_to_database(results)
        results['save_success'] = save_success
        
        if save_success:
            logging.info("Daily Adidas analysis completed and saved successfully")
        else:
            logging.error("Daily Adidas analysis completed but failed to save")
        
        return results
        
    except Exception as e:
        logging.error(f"Failed to complete daily analysis: {str(e)}")
        return {
            'error': str(e),
            'save_success': False,
            'analysis_date': date.today().isoformat()
        }

if __name__ == "__main__":
    # Test the analysis system
    logging.basicConfig(level=logging.INFO)
    results = run_and_save_daily_analysis()
    print(f"Analysis completed. Visibility score: {results.get('summary', {}).get('overall_visibility_score', 0):.1f}%")