from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
import json

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    brands = db.Column(db.Text)  # JSON string of brand list
    competitors = db.Column(db.Text)  # JSON string of competitor list
    api_keys = db.Column(db.Text)  # JSON string of API keys
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_brands(self):
        return json.loads(self.brands) if self.brands else []
    
    def set_brands(self, brands_list):
        self.brands = json.dumps(brands_list)
    
    def get_competitors(self):
        return json.loads(self.competitors) if self.competitors else []
    
    def set_competitors(self, competitors_list):
        self.competitors = json.dumps(competitors_list)
    
    def get_api_keys(self):
        return json.loads(self.api_keys) if self.api_keys else {}
    
    def set_api_keys(self, api_keys_dict):
        self.api_keys = json.dumps(api_keys_dict)

class Query(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    search_term = db.Column(db.String(255), nullable=False)
    llm_engines = db.Column(db.Text)  # JSON list of engines
    status = db.Column(db.String(50), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    # Brand analysis specific fields
    brand_name = db.Column(db.String(255))  # Target brand for analysis
    website_url = db.Column(db.String(500))  # Brand website URL for optimization analysis
    competitors = db.Column(db.Text)  # JSON list of competitors
    selected_engines = db.Column(db.Text)  # JSON list of selected engines
    country = db.Column(db.String(100), default='India')  # Target country for analysis
    industry = db.Column(db.String(100))  # Industry sector for analysis
    optimization_suggestions = db.Column(db.Text)  # JSON dict of engine: suggestions
    
    user = db.relationship('User', backref='queries')
    
    def get_engines(self):
        return json.loads(self.llm_engines) if self.llm_engines else []
    
    def set_engines(self, engines_list):
        self.llm_engines = json.dumps(engines_list)
    
    def get_optimization_suggestions(self):
        return json.loads(self.optimization_suggestions) if self.optimization_suggestions else {}
    
    def set_optimization_suggestions(self, suggestions_dict):
        self.optimization_suggestions = json.dumps(suggestions_dict)

class Response(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    query_id = db.Column(db.Integer, db.ForeignKey('query.id'), nullable=False)
    llm_engine = db.Column(db.String(50), nullable=False)
    raw_response = db.Column(db.Text)
    mentions = db.Column(db.Text)  # JSON list of brand mentions
    citations = db.Column(db.Text)  # JSON list of citations
    visibility_score = db.Column(db.Float, default=0.0)
    competitor_mentions = db.Column(db.Text)  # JSON list of competitor mentions
    sentiment = db.Column(db.String(20), default='neutral')  # positive, negative, neutral
    status = db.Column(db.String(20), default='success')  # success, error
    error_message = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    query = db.relationship('Query', backref='responses')
    
    def get_mentions(self):
        return json.loads(self.mentions) if self.mentions else []
    
    def set_mentions(self, mentions_list):
        self.mentions = json.dumps(mentions_list)
    
    def get_citations(self):
        return json.loads(self.citations) if self.citations else []
    
    def set_citations(self, citations_list):
        self.citations = json.dumps(citations_list)
    
    def get_competitor_mentions(self):
        return json.loads(self.competitor_mentions) if self.competitor_mentions else []

class Analytics(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.Date, default=datetime.utcnow().date)
    visibility_scores = db.Column(db.Text)  # JSON dict of engine: score
    total_queries = db.Column(db.Integer, default=0)
    total_mentions = db.Column(db.Integer, default=0)
    
    user = db.relationship('User', backref='analytics')
    
    def get_visibility_scores(self):
        return json.loads(self.visibility_scores) if self.visibility_scores else {}
    
    def set_visibility_scores(self, scores_dict):
        self.visibility_scores = json.dumps(scores_dict)

class BrandVisibility(db.Model):
    """Track daily brand visibility scores for trend analysis"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    brand_name = db.Column(db.String(255), nullable=False)
    date = db.Column(db.Date, nullable=False)
    visibility_score = db.Column(db.Float, default=0.0)  # Daily average visibility score
    mentions_count = db.Column(db.Integer, default=0)  # Number of mentions
    ai_engines = db.Column(db.Text)  # JSON list of engines that mentioned this brand
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='brand_visibility')
    
    def get_ai_engines(self):
        return json.loads(self.ai_engines) if self.ai_engines else []
    
    def set_ai_engines(self, engines_list):
        self.ai_engines = json.dumps(engines_list)


class QuestionDiscovery(db.Model):
    """Store Query Builder (Question Discovery) analysis results"""
    id = db.Column(db.Integer, primary_key=True)
    root_query = db.Column(db.String(500), nullable=False)
    industry = db.Column(db.String(100), nullable=False)
    country = db.Column(db.String(100), nullable=False)
    custom_subreddit = db.Column(db.String(100), nullable=True)
    
    # Results summary
    total_questions_found = db.Column(db.Integer, default=0)
    research_questions = db.Column(db.Integer, default=0)
    consideration_questions = db.Column(db.Integer, default=0)
    purchase_questions = db.Column(db.Integer, default=0)
    subreddits_analyzed = db.Column(db.Text)  # JSON string of subreddits
    posts_analyzed = db.Column(db.Integer, default=0)
    
    # Full results data
    top_questions = db.Column(db.Text)  # JSON string of complete question data
    question_categories = db.Column(db.Text)  # JSON string of questions by category
    
    # Metadata
    status = db.Column(db.String(50), default='completed')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_subreddits_analyzed(self):
        return json.loads(self.subreddits_analyzed) if self.subreddits_analyzed else []
    
    def set_subreddits_analyzed(self, subreddits_list):
        self.subreddits_analyzed = json.dumps(subreddits_list)
    
    def get_top_questions(self):
        return json.loads(self.top_questions) if self.top_questions else []
    
    def set_top_questions(self, questions_list):
        self.top_questions = json.dumps(questions_list)
    
    def get_question_categories(self):
        return json.loads(self.question_categories) if self.question_categories else {}
    
    def set_question_categories(self, categories_dict):
        self.question_categories = json.dumps(categories_dict)


class AdidasBrandAnalysis(db.Model):
    """Daily Adidas brand analysis results with new visibility score calculation"""
    __tablename__ = 'adidas_brand_analysis'
    
    id = db.Column(db.Integer, primary_key=True)
    analysis_date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date)
    
    # Query metadata
    search_query = db.Column(db.String(500), nullable=False)
    llm_engines = db.Column(db.Text)  # JSON list of engines queried
    country = db.Column(db.String(100), default='Global')
    
    # Brand visibility metrics (new calculation)
    adidas_mentions = db.Column(db.Integer, default=0)  # Count of Adidas mentions
    total_brand_mentions = db.Column(db.Integer, default=0)  # Total mentions of all brands
    visibility_score = db.Column(db.Float, default=0.0)  # Adidas mentions / Total mentions
    
    # Competitor data
    competitor_mentions = db.Column(db.Text)  # JSON dict of competitor: mention_count
    brand_rankings = db.Column(db.Text)  # JSON list of brands ranked by mentions
    
    # LLM engine performance
    engine_responses = db.Column(db.Text)  # JSON dict of engine: response_data
    engine_scores = db.Column(db.Text)  # JSON dict of engine: visibility_score
    
    # Analysis metadata
    total_responses = db.Column(db.Integer, default=0)
    successful_responses = db.Column(db.Integer, default=0)
    analysis_summary = db.Column(db.Text)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_llm_engines(self):
        return json.loads(self.llm_engines) if self.llm_engines else []
    
    def set_llm_engines(self, engines_list):
        self.llm_engines = json.dumps(engines_list)
    
    def get_competitor_mentions(self):
        return json.loads(self.competitor_mentions) if self.competitor_mentions else {}
    
    def set_competitor_mentions(self, mentions_dict):
        self.competitor_mentions = json.dumps(mentions_dict)
    
    def get_brand_rankings(self):
        return json.loads(self.brand_rankings) if self.brand_rankings else []
    
    def set_brand_rankings(self, rankings_list):
        self.brand_rankings = json.dumps(rankings_list)
    
    def get_engine_responses(self):
        return json.loads(self.engine_responses) if self.engine_responses else {}
    
    def set_engine_responses(self, responses_dict):
        self.engine_responses = json.dumps(responses_dict)
    
    def get_engine_scores(self):
        return json.loads(self.engine_scores) if self.engine_scores else {}
    
    def set_engine_scores(self, scores_dict):
        self.engine_scores = json.dumps(scores_dict)
