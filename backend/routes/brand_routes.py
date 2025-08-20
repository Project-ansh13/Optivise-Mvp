"""
Brand Analysis Routes for AEO Optimizer Platform
===============================================

This module contains routes specifically for brand analysis functionality:
- Brand visibility analysis across AI engines
- Competitive benchmarking and comparison
- Brand mention tracking and sentiment analysis
- Optimization suggestions and recommendations

Author: AEO Team
Date: August 2024
"""

import threading
import logging
from datetime import datetime
from flask import request, render_template, redirect, url_for, flash, jsonify

# Import models and services
try:
    from backend.models.database_models import User, Query, Response
    from backend.services.analysis_service import AnalysisService
    from backend.integrations.ai_engines import get_available_engines, query_llm_engine, create_enhanced_prompt
    from app import db
except ImportError:
    # Fallback to legacy imports
    from models import User, Query, Response
    from analysis import AnalysisService
    from llm_integrations import get_available_engines, query_llm_engine, create_enhanced_prompt
    from app import db

# Configure logging
logger = logging.getLogger(__name__)

# Initialize services
analysis_service = AnalysisService()


def get_or_create_demo_user():
    """
    Get or create demo user (shared utility function).
    
    Returns:
        User: Demo user instance
    """
    return User.query.filter_by(username='demo').first()


def register_brand_routes(app):
    """
    Register brand analysis routes with the Flask app.
    
    Args:
        app: Flask application instance
    """
    
    @app.route('/brand_analysis', methods=['GET', 'POST'])
    def brand_analysis():
        """
        Brand visibility analysis route.
        
        Provides comprehensive brand analysis including:
        - Brand visibility across multiple AI engines
        - Competitive benchmarking against competitors
        - Website analysis and optimization suggestions
        - Citation and source analysis
        """
        if request.method == 'POST':
            # Extract form data
            brand_name = request.form.get('brand_name', '').strip()
            query_text = request.form.get('query_text', '').strip()
            website_url = request.form.get('website_url', '').strip()
            country = request.form.get('country', 'India').strip()
            competitors = request.form.get('competitors', '').strip()
            selected_engines = request.form.getlist('engines')
            
            # Validate required fields
            if not brand_name or not query_text or not website_url or not selected_engines:
                flash('Please fill in all required fields and select at least one engine')
                return render_template('brand_analysis.html', engines=get_available_engines())
            
            # Process competitor list
            competitor_list = [c.strip() for c in competitors.split('\n') if c.strip()] if competitors else []
            
            # Create formatted search term for brand analysis
            formatted_search_term = f"Brand Analysis: {brand_name} - {query_text}"
            
            # Create query record
            demo_user = get_or_create_demo_user()
            query = Query()
            query.user_id = demo_user.id
            query.search_term = formatted_search_term
            query.country = country
            query.status = 'pending'
            query.set_engines(selected_engines)
            
            db.session.add(query)
            db.session.commit()
            
            # Start background processing with brand-specific parameters
            threading.Thread(
                target=process_brand_analysis,
                args=(query.id, brand_name, website_url, competitor_list)
            ).start()
            
            flash('Brand analysis started! Processing in background...')
            return redirect(url_for('brand_results', query_id=query.id))
        
        # Display brand analysis form
        return render_template('brand_analysis.html', engines=get_available_engines())
    
    @app.route('/brand_results/<int:query_id>')
    def brand_results(query_id):
        """
        Display brand analysis results.
        
        Shows comprehensive brand analysis results including:
        - Brand mentions across AI engines
        - Competitive analysis and benchmarking
        - Visibility scores and rankings
        - Optimization suggestions
        
        Args:
            query_id (int): ID of the brand analysis query
        """
        query = Query.query.get_or_404(query_id)
        responses = Response.query.filter_by(query_id=query_id).all()
        
        # Process brand analysis results
        brand_results = {
            'query': query,
            'engines': [],
            'overall_visibility': 0.0,
            'total_mentions': 0,
            'competitive_analysis': {},
            'optimization_suggestions': [],
            'citations_analysis': {
                'total_citations': 0,
                'source_types': {},
                'top_domains': []
            }
        }
        
        visibility_scores = []
        all_mentions = []
        all_citations = []
        
        # Process each engine response
        for response in responses:
            if response.status == 'completed' and response.raw_response:
                engine_data = {
                    'name': response.llm_engine,
                    'status': 'completed',
                    'visibility_score': response.visibility_score,
                    'mentions': response.get_mentions(),
                    'citations': response.get_citations(),
                    'response_snippet': response.raw_response[:300] + '...' if len(response.raw_response) > 300 else response.raw_response
                }
                
                visibility_scores.append(response.visibility_score)
                all_mentions.extend(response.get_mentions())
                all_citations.extend(response.get_citations())
                
            else:
                engine_data = {
                    'name': response.llm_engine,
                    'status': response.status,
                    'error': response.error_message,
                    'visibility_score': 0.0,
                    'mentions': [],
                    'citations': []
                }
            
            brand_results['engines'].append(engine_data)
        
        # Calculate overall metrics
        brand_results['overall_visibility'] = round(
            sum(visibility_scores) / len(visibility_scores), 1
        ) if visibility_scores else 0.0
        
        brand_results['total_mentions'] = len(all_mentions)
        
        # Analyze citations
        brand_results['citations_analysis']['total_citations'] = len(all_citations)
        
        # Group citations by source type
        source_types = {}
        domain_counts = {}
        
        for citation in all_citations:
            citation_type = citation.get('citation_type', 'general')
            source_types[citation_type] = source_types.get(citation_type, 0) + 1
            
            domain = citation.get('domain', 'unknown')
            domain_counts[domain] = domain_counts.get(domain, 0) + 1
        
        brand_results['citations_analysis']['source_types'] = source_types
        brand_results['citations_analysis']['top_domains'] = sorted(
            domain_counts.items(), key=lambda x: x[1], reverse=True
        )[:5]
        
        # Generate optimization suggestions based on analysis
        brand_results['optimization_suggestions'] = _generate_brand_optimization_suggestions(
            brand_results['overall_visibility'],
            len(all_mentions),
            len(all_citations),
            [engine['name'] for engine in brand_results['engines'] if engine['status'] == 'completed']
        )
        
        return render_template('brand_results.html', results=brand_results)


def process_brand_analysis(query_id, brand_name, website_url, competitors):
    """
    Background function to process brand analysis queries.
    
    This function performs comprehensive brand analysis including:
    - AI engine responses analysis
    - Brand mention extraction and sentiment analysis  
    - Competitive benchmarking
    - Website optimization suggestions
    
    Args:
        query_id (int): ID of the query to process
        brand_name (str): Name of the brand being analyzed
        website_url (str): Brand's website URL for analysis
        competitors (list): List of competitor brand names
    """
    try:
        with app.app_context():  # Will be injected when routes are registered
            query = Query.query.get(query_id)
            if not query:
                logger.error(f"Brand analysis query {query_id} not found")
                return
            
            # Get user configuration
            user = User.query.get(query.user_id)
            user_brands = user.get_brands()
            user_competitors = user.get_competitors()
            
            # Combine provided competitors with user's default competitors
            all_competitors = list(set(competitors + user_competitors))
            
            # Update query status
            query.status = 'processing'
            db.session.commit()
            
            engines = query.get_engines()
            logger.info(f"Processing brand analysis {query_id} for {brand_name} with {len(engines)} engines")
            
            # Process each AI engine
            for engine in engines:
                try:
                    # Create brand-specific enhanced prompt
                    brand_prompt = _create_brand_analysis_prompt(
                        brand_name=brand_name,
                        website_url=website_url,
                        query_text=query.search_term.replace('Brand Analysis: ', '').replace(f'{brand_name} - ', ''),
                        competitors=all_competitors,
                        country=query.country or 'India'
                    )
                    
                    # Query the AI engine
                    result = query_llm_engine(engine, brand_prompt)
                    
                    # Create response record
                    response = Response()
                    response.query_id = query.id
                    response.llm_engine = engine
                    
                    if result['success']:
                        response.raw_response = result['response']
                        
                        # Perform brand-specific analysis
                        analysis_result = analysis_service.analyze_response(
                            response_text=result['response'],
                            user_brands=[brand_name] + user_brands,
                            competitors=all_competitors
                        )
                        
                        # Store analysis results
                        response.set_mentions(analysis_result['mentions'])
                        response.set_citations(analysis_result['citations'])
                        response.visibility_score = analysis_result['visibility_score']
                        response.status = 'completed'
                        
                        logger.info(f"Brand analysis: {engine} completed for {brand_name}")
                        
                    else:
                        response.status = 'error'
                        response.error_message = result.get('error', 'API call failed')
                        logger.error(f"Brand analysis: {engine} failed for {brand_name}: {result.get('error')}")
                    
                    db.session.add(response)
                    db.session.commit()
                    
                except Exception as e:
                    logger.error(f"Error in brand analysis {engine} for {brand_name}: {e}")
                    
                    # Create error response
                    response = Response()
                    response.query_id = query.id
                    response.llm_engine = engine
                    response.status = 'error'
                    response.error_message = str(e)
                    
                    db.session.add(response)
                    db.session.commit()
            
            # Update query status to completed
            query.status = 'completed'
            db.session.commit()
            
            logger.info(f"Brand analysis {query_id} for {brand_name} completed")
            
    except Exception as e:
        logger.error(f"Critical error in brand analysis {query_id}: {e}")
        
        # Update query status to failed
        try:
            with app.app_context():
                query = Query.query.get(query_id)
                if query:
                    query.status = 'failed'
                    db.session.commit()
        except Exception as db_error:
            logger.error(f"Failed to update brand analysis query status: {db_error}")


def _create_brand_analysis_prompt(brand_name, website_url, query_text, competitors, country):
    """
    Create a comprehensive prompt for brand analysis.
    
    Args:
        brand_name (str): Name of the brand to analyze
        website_url (str): Brand's website URL
        query_text (str): Original query text
        competitors (list): List of competitor names
        country (str): Target country for analysis
        
    Returns:
        str: Enhanced prompt for brand analysis
    """
    prompt = f"""
    Please provide a comprehensive analysis of {brand_name} in relation to the following query: "{query_text}"

    Brand Details:
    - Brand Name: {brand_name}
    - Website: {website_url}
    - Target Market: {country}

    Analysis Requirements:
    1. Brand Visibility: How prominently does {brand_name} appear in responses to queries about "{query_text}"?
    
    2. Competitive Position: How does {brand_name} compare to competitors such as {', '.join(competitors[:5])} in this context?
    
    3. Brand Perception: What are the key strengths and advantages of {brand_name} mentioned in relation to "{query_text}"?
    
    4. Website Optimization: Based on {website_url}, what recommendations would improve {brand_name}'s visibility for "{query_text}" related searches?
    
    5. Citation Sources: Please provide specific URLs, studies, reviews, and authoritative sources that support your analysis of {brand_name}.

    Please structure your response with clear sections for each requirement and include specific, actionable recommendations for improving {brand_name}'s visibility and competitive position.
    """
    
    return prompt.strip()


def _generate_brand_optimization_suggestions(visibility_score, mention_count, citation_count, successful_engines):
    """
    Generate optimization suggestions based on brand analysis results.
    
    Args:
        visibility_score (float): Overall brand visibility score
        mention_count (int): Total number of brand mentions found
        citation_count (int): Total number of citations found
        successful_engines (list): List of engines that completed successfully
        
    Returns:
        list: List of optimization suggestion strings
    """
    suggestions = []
    
    # Visibility score based suggestions
    if visibility_score < 3.0:
        suggestions.append("Low brand visibility detected. Consider increasing content marketing and SEO efforts to improve brand recognition.")
    elif visibility_score < 6.0:
        suggestions.append("Moderate brand visibility. Focus on improving content quality and building authoritative backlinks.")
    else:
        suggestions.append("Strong brand visibility. Maintain current strategies and explore new market opportunities.")
    
    # Mention count based suggestions
    if mention_count < 5:
        suggestions.append("Limited brand mentions found. Increase PR activities, content creation, and industry engagement.")
    elif mention_count < 15:
        suggestions.append("Moderate brand presence. Consider partnerships and influencer collaborations to boost mentions.")
    else:
        suggestions.append("Good brand mention frequency. Focus on maintaining positive sentiment and thought leadership.")
    
    # Citation count based suggestions
    if citation_count < 3:
        suggestions.append("Few authoritative sources citing your brand. Invest in creating research-backed content and industry reports.")
    elif citation_count < 10:
        suggestions.append("Some citations present. Work on building relationships with industry publications and thought leaders.")
    else:
        suggestions.append("Strong citation presence. Continue producing high-quality, citable content and maintain media relationships.")
    
    # Engine coverage suggestions
    if len(successful_engines) < 4:
        suggestions.append("Limited AI engine coverage. Ensure your brand information is accessible across different platforms and formats.")
    
    return suggestions