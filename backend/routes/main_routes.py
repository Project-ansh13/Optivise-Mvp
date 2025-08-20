"""
Main Routes for AEO Optimizer Platform
=====================================

This module contains the main application routes including:
- Dashboard and analytics views
- Query processing and results display
- Brand analysis and industry analysis
- User authentication and session management

Author: AEO Team
Date: August 2024
"""

import threading
import logging
from datetime import datetime, timedelta
from flask import request, render_template, redirect, url_for, flash, jsonify
from werkzeug.security import check_password_hash, generate_password_hash

# Import models and services
try:
    from backend.models.database_models import User, Query, Response, Analytics
    from backend.services.analysis_service import AnalysisService
    from backend.integrations.ai_engines import get_available_engines, query_llm_engine, create_enhanced_prompt
    from backend.integrations.reddit_service import RedditService
    from app import db
except ImportError:
    # Fallback to legacy imports
    from models import User, Query, Response, Analytics
    from analysis import AnalysisService
    from llm_integrations import get_available_engines, query_llm_engine, create_enhanced_prompt
    from reddit_integration import RedditService
    from app import db

# Configure logging
logger = logging.getLogger(__name__)

# Initialize services
analysis_service = AnalysisService()
reddit_service = RedditService()


def get_or_create_demo_user():
    """
    Get or create a demo user for the platform.
    
    This function ensures there's always a demo user available for
    testing and demonstration purposes. In a production environment,
    this would be replaced with proper user authentication.
    
    Returns:
        User: Demo user instance
    """
    demo_user = User.query.filter_by(username='demo').first()
    
    if not demo_user:
        # Create demo user with default settings
        demo_user = User()
        demo_user.username = 'demo'
        demo_user.email = 'demo@example.com'
        demo_user.password_hash = generate_password_hash('demo123')
        
        # Set default brands and competitors
        demo_user.set_brands(['Tesla', 'Apple', 'Google', 'Microsoft'])
        demo_user.set_competitors(['BMW', 'Samsung', 'Amazon', 'Meta'])
        
        db.session.add(demo_user)
        db.session.commit()
        
        logger.info("Created demo user for platform access")
    
    return demo_user


def register_main_routes(app):
    """
    Register all main application routes with the Flask app.
    
    Args:
        app: Flask application instance
    """
    
    @app.route('/')
    def index():
        """
        Landing page route.
        
        Displays the main landing page with platform overview
        and navigation to key features.
        """
        return render_template('index.html')
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        """
        User login route (demo functionality).
        
        Handles user authentication. Currently configured for demo mode
        with hardcoded credentials for testing purposes.
        """
        if request.method == 'POST':
            username = request.form['username']
            password = request.form['password']
            
            # Demo login - in production, use proper authentication
            if username == 'demo' and password == 'demo':
                flash('Successfully logged in as demo user!')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid username or password')
        
        return render_template('login.html')
    
    @app.route('/dashboard')
    def dashboard():
        """
        Main dashboard route.
        
        Displays user analytics, recent queries, and key metrics
        including brand analysis and industry analysis results.
        """
        # Get demo user for consistent experience
        demo_user = get_or_create_demo_user()
        
        # Fetch recent queries (increased limit for better categorization)
        recent_queries = Query.query.filter_by(user_id=demo_user.id)\
                              .order_by(Query.created_at.desc())\
                              .limit(15).all()
        
        # Get analytics data for the last 30 days
        thirty_days_ago = datetime.utcnow().date() - timedelta(days=30)
        analytics_data = Analytics.query.filter(
            Analytics.user_id == demo_user.id,
            Analytics.date >= thirty_days_ago
        ).order_by(Analytics.date.desc()).all()
        
        # Calculate summary statistics
        total_queries = Query.query.filter_by(user_id=demo_user.id).count()
        
        successful_responses = db.session.query(Response)\
                                        .join(Query)\
                                        .filter(Query.user_id == demo_user.id,
                                               Response.raw_response.is_not(None))\
                                        .count()
        
        avg_visibility = db.session.query(db.func.avg(Response.visibility_score))\
                                  .join(Query)\
                                  .filter(Query.user_id == demo_user.id,
                                         Response.visibility_score > 0)\
                                  .scalar() or 0
        
        # Handle question discovery gracefully
        try:
            from backend.models.database_models import QuestionDiscovery
            question_discoveries = QuestionDiscovery.query\
                                                  .order_by(QuestionDiscovery.created_at.desc())\
                                                  .limit(5).all()
        except:
            question_discoveries = []
        
        # Categorize queries for dashboard sections
        brand_queries = [q for q in recent_queries if q.search_term.startswith('Brand Analysis:')][:5]
        industry_queries = [q for q in recent_queries if q.search_term.startswith('Industry Analysis:')][:5]
        
        # Fallback for industry queries if none found with prefix
        if not industry_queries:
            industry_queries = [q for q in recent_queries 
                              if not q.search_term.startswith('Brand Analysis:') 
                              and len(q.search_term.split()) > 2][:5]
        
        return render_template('dashboard.html',
                             recent_queries=recent_queries,
                             analytics_data=analytics_data,
                             total_queries=total_queries,
                             successful_responses=successful_responses,
                             avg_visibility=round(avg_visibility, 1),
                             question_discoveries=question_discoveries,
                             brand_queries=brand_queries,
                             industry_queries=industry_queries)
    
    @app.route('/query_builder', methods=['GET', 'POST'])
    @app.route('/industry_analysis', methods=['GET', 'POST'])  
    def query_builder():
        """
        Query Builder route for industry analysis.
        
        Handles both GET requests (display form) and POST requests (process query).
        Creates queries that are processed by AI engines for industry insights.
        """
        if request.method == 'POST':
            search_term = request.form['search_term']
            country = request.form.get('country', 'India')
            selected_engines = request.form.getlist('engines')
            
            # Validate input parameters
            if not search_term or not selected_engines:
                flash('Please provide a search term and select at least one engine')
                return render_template('query_builder.html', engines=get_available_engines())
            
            # Format search term based on route
            if 'industry_analysis' in request.url:
                formatted_search_term = f"Industry Analysis: {search_term}"
            else:
                formatted_search_term = search_term
            
            # Create and save query record
            demo_user = get_or_create_demo_user()
            query = Query()
            query.user_id = demo_user.id
            query.search_term = formatted_search_term
            query.country = country
            query.status = 'pending'
            query.set_engines(selected_engines)
            
            db.session.add(query)
            db.session.commit()
            
            # Start background processing
            threading.Thread(target=process_query, args=(query.id,)).start()
            
            flash('Query submitted! Processing in background...')
            return redirect(url_for('results', query_id=query.id))
        
        # Display query builder form
        return render_template('query_builder.html', engines=get_available_engines())
    
    @app.route('/analytics')
    def analytics():
        """
        Analytics page route (Query Builder page).
        
        Displays the main query builder interface for discovering
        questions from Reddit and other sources.
        """
        return render_template('analytics.html')
    
    @app.route('/discover_questions', methods=['POST'])
    def discover_questions():
        """
        API endpoint for discovering questions from Reddit.
        
        Processes question discovery requests and returns JSON results
        with discovered questions, categories, and engagement metrics.
        """
        try:
            # Extract parameters from request
            root_query = request.form.get('root_query', '').strip()
            industry = request.form.get('industry', '').strip()
            country = request.form.get('country', '').strip()
            custom_subreddit = request.form.get('custom_subreddit', '').strip()
            
            # Validate required parameters
            if not root_query or not industry or not country:
                return jsonify({
                    'success': False,
                    'error': 'Missing required parameters',
                    'message': 'Root query, industry, and country are required'
                }), 400
            
            # Use Reddit service to discover questions
            results = reddit_service.discover_top_questions(
                root_query=root_query,
                industry=industry,
                country=country,
                custom_subreddit=custom_subreddit
            )
            
            # Format response for frontend
            response = {
                'success': True,
                'query_params': {
                    'root_query': root_query,
                    'industry': industry,
                    'country': country,
                    'custom_subreddit': custom_subreddit
                },
                'results': results
            }
            
            logger.info(f"Question discovery completed for query: {root_query}")
            return jsonify(response)
            
        except Exception as e:
            logger.error(f"Question discovery failed: {e}")
            return jsonify({
                'success': False,
                'error': str(e),
                'message': 'Question discovery failed. Please check your inputs and try again.'
            }), 500
    
    @app.route('/results/<int:query_id>')
    def results(query_id):
        """
        Display query results and analysis.
        
        Shows the results of a query including responses from all AI engines,
        brand mentions, citations, and visibility scores.
        
        Args:
            query_id (int): ID of the query to display results for
        """
        query = Query.query.get_or_404(query_id)
        responses = Response.query.filter_by(query_id=query_id).all()
        
        # Process results for display
        results = []
        for response in responses:
            result_data = {
                'engine': response.llm_engine,
                'response': response.raw_response,
                'status': response.status,
                'mentions': response.get_mentions(),
                'citations': response.get_citations(),
                'visibility_score': response.visibility_score,
                'error': response.error_message
            }
            results.append(result_data)
        
        return render_template('results.html', 
                             query=query, 
                             results=results,
                             completion_percentage=query.get_completion_percentage())


def process_query(query_id):
    """
    Background function to process queries through AI engines.
    
    This function runs in a separate thread to process queries asynchronously.
    It sends the query to all selected AI engines and analyzes the responses.
    
    Args:
        query_id (int): ID of the query to process
    """
    try:
        with app.app_context():  # This will be injected when routes are registered
            query = Query.query.get(query_id)
            if not query:
                logger.error(f"Query {query_id} not found for processing")
                return
            
            # Get user and configuration
            user = User.query.get(query.user_id)
            brands = user.get_brands()
            competitors = user.get_competitors()
            engines = query.get_engines()
            
            # Update query status
            query.status = 'processing'
            db.session.commit()
            
            logger.info(f"Processing query {query_id} with {len(engines)} engines")
            
            # Process each selected engine
            for engine in engines:
                try:
                    # Create enhanced prompt with source URL request
                    enhanced_prompt = create_enhanced_prompt(
                        base_prompt=f"{query.search_term} in {query.country or 'India'}",
                        request_sources=True,
                        country=query.country or 'India'
                    )
                    
                    # Query the AI engine
                    result = query_llm_engine(engine, enhanced_prompt)
                    
                    # Create response record
                    response = Response()
                    response.query_id = query.id
                    response.llm_engine = engine
                    
                    if result['success']:
                        response.raw_response = result['response']
                        
                        # Analyze the response
                        analysis_result = analysis_service.analyze_response(
                            response_text=result['response'],
                            user_brands=brands,
                            competitors=competitors
                        )
                        
                        # Store analysis results
                        response.set_mentions(analysis_result['mentions'])
                        response.set_citations(analysis_result['citations'])
                        response.visibility_score = analysis_result['visibility_score']
                        response.status = 'completed'
                        
                        logger.info(f"Successfully processed {engine} for query {query_id}")
                        
                    else:
                        response.status = 'error'
                        response.error_message = result.get('error', 'API call failed')
                        logger.error(f"Engine {engine} failed for query {query_id}: {result.get('error', 'Unknown error')}")
                    
                    db.session.add(response)
                    db.session.commit()
                    
                except Exception as e:
                    logger.error(f"Error processing engine {engine} for query {query_id}: {e}")
                    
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
            
            logger.info(f"Query {query_id} processing completed")
            
    except Exception as e:
        logger.error(f"Critical error processing query {query_id}: {e}")
        
        # Update query status to failed
        try:
            with app.app_context():
                query = Query.query.get(query_id)
                if query:
                    query.status = 'failed'
                    db.session.commit()
        except Exception as db_error:
            logger.error(f"Failed to update query status: {db_error}")


def register_chart_api_routes(app):
    """
    Register API routes for chart data.
    
    Args:
        app: Flask application instance
    """
    
    @app.route('/api/chart_data/<chart_type>')
    def chart_data(chart_type):
        """
        API endpoint for chart data used in dashboard analytics.
        
        Provides data for various chart types including visibility trends,
        engine comparisons, and brand mention distributions.
        
        Args:
            chart_type (str): Type of chart data to return
        """
        demo_user = get_or_create_demo_user()
        
        if chart_type == 'visibility_trend':
            # Get last 30 days of visibility scores
            thirty_days_ago = datetime.utcnow().date() - timedelta(days=30)
            analytics_data = Analytics.query.filter(
                Analytics.user_id == demo_user.id,
                Analytics.date >= thirty_days_ago
            ).order_by(Analytics.date.asc()).all()
            
            dates = []
            scores = []
            for item in analytics_data:
                dates.append(item.date.strftime('%Y-%m-%d'))
                visibility_scores = item.get_visibility_scores()
                avg_score = (sum(visibility_scores.values()) / len(visibility_scores)) if visibility_scores else 0
                scores.append(round(avg_score, 1))
            
            return jsonify({'labels': dates, 'data': scores})
        
        elif chart_type == 'engine_comparison':
            # Get average scores by engine
            engines = get_available_engines()
            engine_scores = {}
            
            for engine in engines:
                avg_score = db.session.query(db.func.avg(Response.visibility_score))\
                                     .join(Query)\
                                     .filter(Query.user_id == demo_user.id,
                                            Response.llm_engine == engine,
                                            Response.visibility_score > 0)\
                                     .scalar()
                engine_scores[engine] = round(avg_score, 1) if avg_score else 0
            
            return jsonify({'labels': list(engine_scores.keys()), 'data': list(engine_scores.values())})
        
        elif chart_type == 'mentions_distribution':
            # Get mention counts by brand
            user_brands = demo_user.get_brands()
            brand_counts = {}
            
            for brand in user_brands:
                count = db.session.query(db.func.count(Response.id))\
                                 .join(Query)\
                                 .filter(Query.user_id == demo_user.id,
                                        Response.mentions.like(f'%"{brand}"%'))\
                                 .scalar()
                brand_counts[brand] = count
            
            return jsonify({'labels': list(brand_counts.keys()), 'data': list(brand_counts.values())})
        
        return jsonify({'error': 'Invalid chart type'}), 400