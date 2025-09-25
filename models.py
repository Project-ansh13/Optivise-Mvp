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
    share_of_voice = db.Column(db.Float, default=0.0)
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
    
    def set_share_of_voice_scores(self, scores_dict):
        self.visibility_scores = json.dumps(scores_dict)

class BrandVisibility(db.Model):
    """Track daily brand visibility scores for trend analysis"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    brand_name = db.Column(db.String(255), nullable=False)
    date = db.Column(db.Date, nullable=False)
    share_of_voice = db.Column(db.Float, default=0.0)  # Daily average share of voice
    mentions_count = db.Column(db.Integer, default=0)  # Number of mentions
    ai_engines = db.Column(db.Text)  # JSON list of engines that mentioned this brand
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='brand_visibility')
    
    def get_ai_engines(self):
        return json.loads(self.ai_engines) if self.ai_engines else []
    
    def set_ai_engines(self, engines_list):
        self.ai_engines = json.dumps(engines_list)


class QueryMetadata(db.Model):
    """Comprehensive metadata table storing detailed information about each query response"""
    id = db.Column(db.Integer, primary_key=True)
    
    # Core Query Information
    query_id = db.Column(db.Integer, db.ForeignKey('query.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Query Details
    root_query = db.Column(db.Text, nullable=False)  # Original search query/brand
    query_type = db.Column(db.String(100), nullable=False)  # 'brand_analysis', 'reddit_discovery', 'general'
    brand_name = db.Column(db.String(255))  # Target brand if applicable
    website_url = db.Column(db.String(500))  # Brand website if applicable
    competitors = db.Column(db.Text)  # JSON list of competitors
    country = db.Column(db.String(100), default='Global')
    
    # Engine and Response Details
    engine_name = db.Column(db.String(100), nullable=False)  # 'openai', 'anthropic', 'gemini', etc.
    engine_model = db.Column(db.String(100))  # Specific model used (gpt-4, claude-3, etc.)
    prompt_sent = db.Column(db.Text)  # Exact prompt sent to engine
    raw_response = db.Column(db.Text)  # Full raw response from engine
    response_length = db.Column(db.Integer)  # Character count of response
    
    # Analysis Results
    brand_mentions = db.Column(db.Integer, default=0)  # Number of brand mentions found
    total_brand_mentions = db.Column(db.Integer, default=0)  # Total mentions of all brands
    share_of_voice = db.Column(db.Float, default=0.0)  # Calculated share of voice percentage
    sentiment = db.Column(db.String(50))  # 'positive', 'negative', 'neutral'
    
    # Source and Citation Data
    sources_found = db.Column(db.Text)  # JSON list of URLs/sources mentioned
    citations_count = db.Column(db.Integer, default=0)  # Number of citations found
    citations_data = db.Column(db.Text)  # JSON detailed citation information
    
    # Execution Metadata
    execution_time_ms = db.Column(db.Integer)  # Time taken for API call in milliseconds
    tokens_used = db.Column(db.Integer)  # Number of tokens consumed (if available)
    api_cost = db.Column(db.Float)  # Estimated API cost (if available)
    status = db.Column(db.String(50), default='pending')  # 'success', 'failed', 'timeout'
    error_message = db.Column(db.Text)  # Error details if failed
    
    # Timing Information
    query_started_at = db.Column(db.DateTime, nullable=False)
    query_completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Additional Context
    user_agent = db.Column(db.String(500))  # Browser/client info
    session_id = db.Column(db.String(100))  # Session identifier for grouping
    tags = db.Column(db.Text)  # JSON list of custom tags for categorization
    notes = db.Column(db.Text)  # Optional notes about the query
    
    # Relationships
    query = db.relationship('Query', backref='metadata_records')
    user = db.relationship('User', backref='query_metadata')
    
    # Helper methods for JSON fields
    def get_competitors(self):
        return json.loads(self.competitors) if self.competitors else []
    
    def set_competitors(self, competitors_list):
        self.competitors = json.dumps(competitors_list)
    
    def get_sources_found(self):
        return json.loads(self.sources_found) if self.sources_found else []
    
    def set_sources_found(self, sources_list):
        self.sources_found = json.dumps(sources_list)
    
    def get_citations_data(self):
        return json.loads(self.citations_data) if self.citations_data else []
    
    def set_citations_data(self, citations_list):
        self.citations_data = json.dumps(citations_list)
    
    def get_tags(self):
        return json.loads(self.tags) if self.tags else []
    
    def set_tags(self, tags_list):
        self.tags = json.dumps(tags_list)
    
    def calculate_response_rate_per_minute(self):
        """Calculate words per minute based on response length and execution time"""
        if self.execution_time_ms and self.response_length:
            words = self.response_length / 5  # Rough estimate: 5 chars per word
            minutes = self.execution_time_ms / (1000 * 60)
            return round(words / minutes, 2) if minutes > 0 else 0
        return 0
    
    def get_performance_metrics(self):
        """Get comprehensive performance metrics for this query"""
        return {
            'execution_time_seconds': round(self.execution_time_ms / 1000, 2) if self.execution_time_ms else 0,
            'response_length': self.response_length or 0,
            'words_per_minute': self.calculate_response_rate_per_minute(),
            'tokens_per_second': round((self.tokens_used / (self.execution_time_ms / 1000)), 2) if self.tokens_used and self.execution_time_ms else 0,
            'cost_per_1k_tokens': round((self.api_cost / (self.tokens_used / 1000)), 4) if self.api_cost and self.tokens_used else 0
        }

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
    share_of_voice = db.Column(db.Float, default=0.0)  # Brand mentions / Total mentions
    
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


class SourceAnalysis(db.Model):
    """Track source analysis for different industries - main analysis tracker"""
    __tablename__ = 'source_analysis'
    
    id = db.Column(db.Integer, primary_key=True)
    industry = db.Column(db.String(100), nullable=False)  # Technology, Healthcare, etc.
    country = db.Column(db.String(100), nullable=False, default='United States')  # Country-specific analysis
    analysis_date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date)
    chatbot_engine = db.Column(db.String(50), nullable=False)  # gemini, groq
    
    # Analysis metrics
    total_questions_analyzed = db.Column(db.Integer, default=0)
    questions_with_sources = db.Column(db.Integer, default=0)
    total_sources_found = db.Column(db.Integer, default=0)
    unique_domains = db.Column(db.Integer, default=0)
    
    # Processing status
    status = db.Column(db.String(50), default='pending')  # pending, processing, completed, failed
    error_message = db.Column(db.Text)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    # Relationships
    questions = db.relationship('IndustryQuestions', backref='source_analysis', lazy='dynamic')
    citations = db.relationship('SourceCitations', backref='source_analysis', lazy='dynamic')
    domain_stats = db.relationship('SourceDomainStats', backref='source_analysis', lazy='dynamic')


class IndustryQuestions(db.Model):
    """Store collected questions for each industry analysis"""
    __tablename__ = 'industry_questions'
    
    id = db.Column(db.Integer, primary_key=True)
    source_analysis_id = db.Column(db.Integer, db.ForeignKey('source_analysis.id'), nullable=False)
    
    # Question details
    question_text = db.Column(db.Text, nullable=False)
    question_hash = db.Column(db.String(64), nullable=False)  # For deduplication
    question_rank = db.Column(db.Integer)  # 1-100 ranking by popularity
    
    # Source information
    collection_method = db.Column(db.String(50))  # reddit, search_engine, manual
    source_url = db.Column(db.String(500))
    popularity_score = db.Column(db.Float, default=0.0)
    
    # LLM response data
    llm_response = db.Column(db.Text)
    response_length = db.Column(db.Integer)
    sources_in_response = db.Column(db.Integer, default=0)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime)


class SourceCitations(db.Model):
    """Store individual source citations extracted from LLM responses"""
    __tablename__ = 'source_citations'
    
    id = db.Column(db.Integer, primary_key=True)
    source_analysis_id = db.Column(db.Integer, db.ForeignKey('source_analysis.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('industry_questions.id'), nullable=False)
    
    # Citation details
    citation_text = db.Column(db.Text)
    citation_url = db.Column(db.String(1000))
    domain_name = db.Column(db.String(200))  # Extracted domain (e.g., wikipedia.org)
    citation_type = db.Column(db.String(50))  # url, reference, inline_mention
    
    # Position and context
    position_in_response = db.Column(db.Integer)  # Order in the response
    context_snippet = db.Column(db.Text)  # Surrounding text
    
    # Validation
    is_valid_url = db.Column(db.Boolean, default=True)
    is_accessible = db.Column(db.Boolean, default=True)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    question = db.relationship('IndustryQuestions', backref='citations')


class SourceDomainStats(db.Model):
    """Store daily domain percentage statistics for trend analysis"""
    __tablename__ = 'source_domain_stats'
    
    id = db.Column(db.Integer, primary_key=True)
    source_analysis_id = db.Column(db.Integer, db.ForeignKey('source_analysis.id'), nullable=False)
    
    # Domain statistics
    domain_name = db.Column(db.String(200), nullable=False)
    citation_count = db.Column(db.Integer, default=0)
    percentage = db.Column(db.Float, default=0.0)  # Percentage of total citations
    rank = db.Column(db.Integer)  # Ranking by citation count
    
    # Domain categorization
    domain_category = db.Column(db.String(100))  # news, academic, commercial, social, etc.
    domain_authority = db.Column(db.Float)  # If available from external service
    
    # Metadata
    analysis_date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
