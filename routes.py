import json
import threading
from datetime import datetime, timedelta
from flask import render_template, request, redirect, url_for, flash, jsonify
# Authentication removed for demo access
from app import app, db
from models import User, Query, Response, Analytics
from llm_integrations import query_llm_engine, get_available_engines
from analysis import analyze_response, generate_optimization_suggestions

def get_or_create_demo_user():
    """Get or create a demo user for the no-auth version"""
    demo_user = User.query.filter_by(username='demo').first()
    if not demo_user:
        demo_user = User()
        demo_user.username = 'demo'
        demo_user.email = 'demo@aeoplatform.com'
        demo_user.set_password('demo123')
        demo_user.set_brands(['Expedia', 'Kayak', 'Booking.com', 'Priceline', 'Skyscanner'])
        demo_user.set_competitors(['Orbitz', 'Travelocity', 'CheapOair'])
        demo_user.set_api_keys({})
        db.session.add(demo_user)
        db.session.commit()
    return demo_user

@app.route('/')
def index():
    return redirect(url_for('dashboard'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        # Check if user exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered')
            return render_template('register.html')
        
        # Create new user
        user = User()
        user.username = username
        user.email = email
        user.set_password(password)
        user.set_brands([])
        user.set_competitors([])
        user.set_api_keys({})
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful!')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password')
    
    return render_template('login.html')

# Logout route removed for demo access

@app.route('/dashboard')
def dashboard():
    # Create or get demo user
    demo_user = get_or_create_demo_user()
    
    # Get recent queries
    recent_queries = Query.query.filter_by(user_id=demo_user.id).order_by(Query.created_at.desc()).limit(5).all()
    
    # Get analytics for the last 30 days
    thirty_days_ago = datetime.utcnow().date() - timedelta(days=30)
    analytics_data = Analytics.query.filter(
        Analytics.user_id == demo_user.id,
        Analytics.date >= thirty_days_ago
    ).order_by(Analytics.date.desc()).all()
    
    # Calculate summary stats
    total_queries = Query.query.filter_by(user_id=demo_user.id).count()
    successful_responses = db.session.query(Response).join(Query).filter(
        Query.user_id == demo_user.id,
        Response.raw_response.is_not(None)
    ).count()
    
    avg_visibility = db.session.query(db.func.avg(Response.visibility_score)).join(Query).filter(
        Query.user_id == demo_user.id,
        Response.visibility_score > 0
    ).scalar() or 0
    
    return render_template('dashboard.html', 
                         recent_queries=recent_queries,
                         analytics_data=analytics_data,
                         total_queries=total_queries,
                         successful_responses=successful_responses,
                         avg_visibility=round(avg_visibility, 1))

@app.route('/query_builder', methods=['GET', 'POST'])
def query_builder():
    if request.method == 'POST':
        search_term = request.form['search_term']
        selected_engines = request.form.getlist('engines')
        
        if not search_term or not selected_engines:
            flash('Please provide a search term and select at least one engine')
            return render_template('query_builder.html', engines=get_available_engines())
        
        # Create query record
        demo_user = get_or_create_demo_user()
        query = Query()
        query.user_id = demo_user.id
        query.search_term = search_term
        query.status = 'pending'
        query.set_engines(selected_engines)
        
        db.session.add(query)
        db.session.commit()
        
        # Start background processing
        threading.Thread(target=process_query, args=(query.id,)).start()
        
        flash('Query submitted! Processing in background...')
        return redirect(url_for('results', query_id=query.id))
    
    return render_template('query_builder.html', engines=get_available_engines())

def process_query(query_id):
    """Background function to process LLM queries"""
    with app.app_context():
        query = Query.query.get(query_id)
        if not query:
            return
        
        user = User.query.get(query.user_id)
        brands = user.get_brands()
        competitors = user.get_competitors()
        engines = query.get_engines()
        
        query.status = 'processing'
        db.session.commit()
        
        for engine in engines:
            try:
                # Query the LLM
                result = query_llm_engine(engine, query.search_term)
                
                # Create response record
                response = Response()
                response.query_id = query.id
                response.llm_engine = engine
                
                if result['success']:
                    response.raw_response = result['response']
                    
                    # Analyze response
                    analysis = analyze_response(result['response'], brands, competitors)
                    response.set_mentions(analysis['mentions'])
                    response.set_citations(analysis['citations'])
                    response.visibility_score = analysis['visibility_score']
                else:
                    response.error_message = result['error']
                
                db.session.add(response)
                
            except Exception as e:
                # Handle any processing errors
                response = Response()
                response.query_id = query.id
                response.llm_engine = engine
                response.error_message = str(e)
                db.session.add(response)
        
        query.status = 'completed'
        query.completed_at = datetime.utcnow()
        db.session.commit()
        
        # Update analytics
        update_analytics(user.id)

def update_analytics(user_id):
    """Update daily analytics for user"""
    today = datetime.utcnow().date()
    
    # Get or create analytics record for today
    analytics = Analytics.query.filter_by(user_id=user_id, date=today).first()
    if not analytics:
        analytics = Analytics()
        analytics.user_id = user_id
        analytics.date = today
        db.session.add(analytics)
    
    # Calculate daily stats
    today_queries = Query.query.filter(
        Query.user_id == user_id,
        db.func.date(Query.created_at) == today
    ).count()
    
    today_mentions = db.session.query(db.func.sum(
        db.func.json_array_length(Response.mentions)
    )).join(Query).filter(
        Query.user_id == user_id,
        db.func.date(Query.created_at) == today,
        Response.mentions.is_not(None)
    ).scalar() or 0
    
    # Calculate average visibility scores by engine
    engine_scores = {}
    engines = get_available_engines()
    for engine in engines:
        avg_score = db.session.query(db.func.avg(Response.visibility_score)).join(Query).filter(
            Query.user_id == user_id,
            Response.llm_engine == engine,
            db.func.date(Query.created_at) == today,
            Response.visibility_score > 0
        ).scalar()
        if avg_score:
            engine_scores[engine] = round(avg_score, 1)
    
    analytics.total_queries = today_queries
    analytics.total_mentions = today_mentions
    analytics.set_visibility_scores(engine_scores)
    
    db.session.commit()

@app.route('/results/<int:query_id>')
def results(query_id):
    demo_user = get_or_create_demo_user()
    query = Query.query.filter_by(id=query_id, user_id=demo_user.id).first_or_404()
    responses = db.session.query(Response).filter_by(query_id=query_id).all()
    
    # Generate optimization suggestions if query is completed
    suggestions = []
    if query.status == 'completed' and responses:
        user = demo_user
        brands = user.get_brands()
        
        # Aggregate analysis results
        all_mentions = []
        all_citations = []
        total_score = 0
        valid_responses = 0
        
        for response in responses:
            if response.raw_response:
                all_mentions.extend(response.get_mentions())
                all_citations.extend(response.get_citations())
                total_score += response.visibility_score
                valid_responses += 1
        
        if valid_responses > 0:
            avg_analysis = {
                'mentions': list(set(all_mentions)),
                'citations': list(set(all_citations)),
                'visibility_score': total_score / valid_responses,
                'competitor_mentions': []
            }
            suggestions = generate_optimization_suggestions(avg_analysis, brands)
    
    return render_template('results.html', 
                         query=query, 
                         responses=responses,
                         suggestions=suggestions)

@app.route('/analytics')
def analytics():
    # Get analytics data for charts
    thirty_days_ago = datetime.utcnow().date() - timedelta(days=30)
    demo_user = get_or_create_demo_user()
    analytics_data = Analytics.query.filter(
        Analytics.user_id == demo_user.id,
        Analytics.date >= thirty_days_ago
    ).order_by(Analytics.date.asc()).all()
    
    # Get recent responses for engine comparison
    recent_responses = db.session.query(Response).join(Query).filter(
        Query.user_id == demo_user.id,
        Response.visibility_score > 0
    ).order_by(Response.created_at.desc()).limit(50).all()
    
    return render_template('analytics.html', 
                         analytics_data=analytics_data,
                         recent_responses=recent_responses,
                         engines=get_available_engines())

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if request.method == 'POST':
        # Update brands
        brands_text = request.form.get('brands', '')
        brands = [brand.strip() for brand in brands_text.split('\n') if brand.strip()]
        demo_user = get_or_create_demo_user()
        demo_user.set_brands(brands)
        
        # Update competitors
        competitors_text = request.form.get('competitors', '')
        competitors = [comp.strip() for comp in competitors_text.split('\n') if comp.strip()]
        demo_user.set_competitors(competitors)
        
        # Update API keys (only non-empty ones)
        api_keys = demo_user.get_api_keys()
        for engine in get_available_engines():
            key = request.form.get(f'{engine}_api_key', '').strip()
            if key:
                api_keys[engine] = key
        demo_user.set_api_keys(api_keys)
        
        db.session.commit()
        flash('Settings updated successfully!')
        return redirect(url_for('settings'))
    
    return render_template('settings.html', 
                         engines=get_available_engines())

@app.route('/api/chart_data/<chart_type>')
def chart_data(chart_type):
    """API endpoint for chart data"""
    if chart_type == 'visibility_trend':
        # Get last 30 days of visibility scores
        thirty_days_ago = datetime.utcnow().date() - timedelta(days=30)
        analytics_data = Analytics.query.filter(
            Analytics.user_id == get_or_create_demo_user().id,
            Analytics.date >= thirty_days_ago
        ).order_by(Analytics.date.asc()).all()
        
        dates = []
        scores = []
        for item in analytics_data:
            dates.append(item.date.strftime('%Y-%m-%d'))
            avg_score = sum(item.get_visibility_scores().values()) / len(item.get_visibility_scores()) if item.get_visibility_scores() else 0
            scores.append(round(avg_score, 1))
        
        return jsonify({
            'labels': dates,
            'data': scores
        })
    
    elif chart_type == 'engine_comparison':
        # Get average scores by engine
        engines = get_available_engines()
        engine_scores = {}
        
        for engine in engines:
            avg_score = db.session.query(db.func.avg(Response.visibility_score)).join(Query).filter(
                Query.user_id == get_or_create_demo_user().id,
                Response.llm_engine == engine,
                Response.visibility_score > 0
            ).scalar()
            engine_scores[engine] = round(avg_score, 1) if avg_score else 0
        
        return jsonify({
            'labels': list(engine_scores.keys()),
            'data': list(engine_scores.values())
        })
    
    elif chart_type == 'mentions_distribution':
        # Get mention counts by brand
        demo_user = get_or_create_demo_user()
        user_brands = demo_user.get_brands()
        brand_counts = {}
        
        for brand in user_brands:
            count = db.session.query(db.func.count(Response.id)).join(Query).filter(
                Query.user_id == demo_user.id,
                Response.mentions.like(f'%"{brand}"%')
            ).scalar()
            brand_counts[brand] = count
        
        return jsonify({
            'labels': list(brand_counts.keys()),
            'data': list(brand_counts.values())
        })
    
    return jsonify({'error': 'Invalid chart type'})
