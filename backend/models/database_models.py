"""
Database Models for AEO Optimizer Platform
==========================================

This file contains all SQLAlchemy database models for the AEO platform,
including User, Query, Response, Analytics and other data structures.

Author: AEO Team
Date: August 2024
"""

from datetime import datetime
import json
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from sqlalchemy.orm import DeclarativeBase

# Import db from main app context
try:
    from app import db
except ImportError:
    # Create db instance if not available from app
    db = None


class User(UserMixin, db.Model):
    """
    User model for storing user account information and preferences.
    
    This model handles user authentication, brand preferences, competitor lists,
    and API key storage for various AI engines.
    """
    
    __tablename__ = 'users'
    
    # Primary key and basic user info
    id = db.Column(db.Integer, primary_key=True, comment="Unique user identifier")
    username = db.Column(db.String(64), unique=True, nullable=False, comment="Unique username for login")
    email = db.Column(db.String(120), unique=True, nullable=False, comment="User email address")
    password_hash = db.Column(db.String(256), comment="Hashed password for security")
    
    # User preferences stored as JSON
    brands = db.Column(db.Text, comment="JSON array of user's brand names")
    competitors = db.Column(db.Text, comment="JSON array of competitor brand names")
    api_keys = db.Column(db.Text, comment="JSON object storing encrypted API keys for various AI engines")
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment="Account creation timestamp")
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="Last profile update")
    
    # Relationships
    queries = db.relationship('Query', backref='user', lazy=True, cascade='all, delete-orphan')
    analytics = db.relationship('Analytics', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def get_brands(self):
        """
        Retrieve user's brand list from JSON storage.
        
        Returns:
            list: List of brand names, empty list if none stored
        """
        try:
            return json.loads(self.brands) if self.brands else []
        except (json.JSONDecodeError, TypeError):
            return []
    
    def set_brands(self, brand_list):
        """
        Store user's brand list as JSON.
        
        Args:
            brand_list (list): List of brand names to store
        """
        self.brands = json.dumps(brand_list) if brand_list else None
    
    def get_competitors(self):
        """
        Retrieve user's competitor list from JSON storage.
        
        Returns:
            list: List of competitor names, empty list if none stored
        """
        try:
            return json.loads(self.competitors) if self.competitors else []
        except (json.JSONDecodeError, TypeError):
            return []
    
    def set_competitors(self, competitor_list):
        """
        Store user's competitor list as JSON.
        
        Args:
            competitor_list (list): List of competitor names to store
        """
        self.competitors = json.dumps(competitor_list) if competitor_list else None
    
    def get_api_keys(self):
        """
        Retrieve user's API keys from encrypted JSON storage.
        
        Returns:
            dict: Dictionary of engine_name -> api_key mappings
        """
        try:
            return json.loads(self.api_keys) if self.api_keys else {}
        except (json.JSONDecodeError, TypeError):
            return {}
    
    def set_api_keys(self, keys_dict):
        """
        Store user's API keys as encrypted JSON.
        
        Args:
            keys_dict (dict): Dictionary of engine_name -> api_key mappings
        """
        self.api_keys = json.dumps(keys_dict) if keys_dict else None
    
    def __repr__(self):
        return f'<User {self.username}>'


class Query(db.Model):
    """
    Query model for storing search queries and their metadata.
    
    Each query represents a search performed across multiple AI engines
    for brand analysis, industry research, or general queries.
    """
    
    __tablename__ = 'queries'
    
    # Primary key and basic query info  
    id = db.Column(db.Integer, primary_key=True, comment="Unique query identifier")
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment="Reference to user who created query")
    search_term = db.Column(db.String(500), nullable=False, comment="The search query text")
    country = db.Column(db.String(100), comment="Target country for localized results")
    
    # Query execution details
    status = db.Column(db.String(20), default='pending', comment="Query status: pending, processing, completed, failed")
    engines = db.Column(db.Text, comment="JSON array of AI engines to query")
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment="Query creation timestamp")
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="Last query update")
    
    # Relationships
    responses = db.relationship('Response', backref='query', lazy=True, cascade='all, delete-orphan')
    
    def get_engines(self):
        """
        Retrieve list of AI engines for this query.
        
        Returns:
            list: List of engine names (e.g., ['openai', 'anthropic', 'gemini'])
        """
        try:
            return json.loads(self.engines) if self.engines else []
        except (json.JSONDecodeError, TypeError):
            return []
    
    def set_engines(self, engine_list):
        """
        Store list of AI engines as JSON.
        
        Args:
            engine_list (list): List of engine names to query
        """
        self.engines = json.dumps(engine_list) if engine_list else None
    
    def get_completion_percentage(self):
        """
        Calculate query completion percentage based on responses received.
        
        Returns:
            float: Completion percentage (0.0 to 100.0)
        """
        total_engines = len(self.get_engines())
        if total_engines == 0:
            return 0.0
        
        completed_responses = len([r for r in self.responses if r.raw_response])
        return (completed_responses / total_engines) * 100.0
    
    def __repr__(self):
        return f'<Query {self.id}: {self.search_term[:50]}...>'


class Response(db.Model):
    """
    Response model for storing AI engine responses to queries.
    
    Each response represents the output from a single AI engine
    for a specific query, including analysis results and metadata.
    """
    
    __tablename__ = 'responses'
    
    # Primary key and relationships
    id = db.Column(db.Integer, primary_key=True, comment="Unique response identifier")
    query_id = db.Column(db.Integer, db.ForeignKey('queries.id'), nullable=False, comment="Reference to parent query")
    llm_engine = db.Column(db.String(50), nullable=False, comment="AI engine name (openai, anthropic, etc.)")
    
    # Response content and analysis
    raw_response = db.Column(db.Text, comment="Raw text response from AI engine")
    mentions = db.Column(db.Text, comment="JSON array of brand/competitor mentions found")
    citations = db.Column(db.Text, comment="JSON array of source URLs and citations")
    visibility_score = db.Column(db.Float, default=0.0, comment="Brand visibility score (0.0 to 10.0)")
    
    # Response metadata
    status = db.Column(db.String(20), default='pending', comment="Response status: pending, completed, error")
    error_message = db.Column(db.Text, comment="Error message if response failed")
    response_time = db.Column(db.Float, comment="Response time in seconds")
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment="Response creation timestamp")
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="Last response update")
    
    def get_mentions(self):
        """
        Retrieve brand mentions from JSON storage.
        
        Returns:
            list: List of brand mention objects with metadata
        """
        try:
            return json.loads(self.mentions) if self.mentions else []
        except (json.JSONDecodeError, TypeError):
            return []
    
    def set_mentions(self, mentions_list):
        """
        Store brand mentions as JSON.
        
        Args:
            mentions_list (list): List of mention objects to store
        """
        self.mentions = json.dumps(mentions_list) if mentions_list else None
    
    def get_citations(self):
        """
        Retrieve source citations from JSON storage.
        
        Returns:
            list: List of citation objects with URLs and metadata
        """
        try:
            return json.loads(self.citations) if self.citations else []
        except (json.JSONDecodeError, TypeError):
            return []
    
    def set_citations(self, citations_list):
        """
        Store source citations as JSON.
        
        Args:
            citations_list (list): List of citation objects to store
        """
        self.citations = json.dumps(citations_list) if citations_list else None
    
    def __repr__(self):
        return f'<Response {self.id}: {self.llm_engine} for Query {self.query_id}>'


class Analytics(db.Model):
    """
    Analytics model for storing daily aggregated metrics.
    
    This model tracks user activity, query performance, and visibility scores
    over time for dashboard analytics and reporting.
    """
    
    __tablename__ = 'analytics'
    
    # Primary key and relationships
    id = db.Column(db.Integer, primary_key=True, comment="Unique analytics record identifier")
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment="Reference to user")
    date = db.Column(db.Date, nullable=False, comment="Analytics date (daily aggregation)")
    
    # Aggregated metrics
    total_queries = db.Column(db.Integer, default=0, comment="Total queries performed on this date")
    total_responses = db.Column(db.Integer, default=0, comment="Total responses received on this date")
    total_mentions = db.Column(db.Integer, default=0, comment="Total brand mentions found on this date")
    
    # Performance metrics stored as JSON
    visibility_scores = db.Column(db.Text, comment="JSON object of engine -> average visibility score")
    engine_performance = db.Column(db.Text, comment="JSON object of engine -> performance metrics")
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment="Record creation timestamp")
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="Last record update")
    
    def get_visibility_scores(self):
        """
        Retrieve visibility scores by engine from JSON storage.
        
        Returns:
            dict: Dictionary of engine_name -> average_score mappings
        """
        try:
            return json.loads(self.visibility_scores) if self.visibility_scores else {}
        except (json.JSONDecodeError, TypeError):
            return {}
    
    def set_visibility_scores(self, scores_dict):
        """
        Store visibility scores as JSON.
        
        Args:
            scores_dict (dict): Dictionary of engine_name -> score mappings
        """
        self.visibility_scores = json.dumps(scores_dict) if scores_dict else None
    
    def get_engine_performance(self):
        """
        Retrieve engine performance metrics from JSON storage.
        
        Returns:
            dict: Dictionary of engine_name -> performance_metrics mappings
        """
        try:
            return json.loads(self.engine_performance) if self.engine_performance else {}
        except (json.JSONDecodeError, TypeError):
            return {}
    
    def set_engine_performance(self, performance_dict):
        """
        Store engine performance metrics as JSON.
        
        Args:
            performance_dict (dict): Dictionary of engine performance data
        """
        self.engine_performance = json.dumps(performance_dict) if performance_dict else None
    
    def __repr__(self):
        return f'<Analytics {self.date} for User {self.user_id}>'


class QuestionDiscovery(db.Model):
    """
    Question Discovery model for storing Reddit question analysis results.
    
    This model stores the results of Reddit question discovery queries,
    including the questions found and their engagement metrics.
    """
    
    __tablename__ = 'question_discoveries'
    
    # Primary key and query details
    id = db.Column(db.Integer, primary_key=True, comment="Unique discovery record identifier")
    root_query = db.Column(db.String(200), nullable=False, comment="Original search query")
    industry = db.Column(db.String(100), nullable=False, comment="Target industry category")
    country = db.Column(db.String(100), nullable=False, comment="Target country/region")
    
    # Discovery results stored as JSON
    questions_data = db.Column(db.Text, comment="JSON array of discovered questions with metadata")
    subreddits_analyzed = db.Column(db.Text, comment="JSON array of subreddits that were analyzed")
    total_posts_analyzed = db.Column(db.Integer, default=0, comment="Total number of posts analyzed")
    
    # Discovery metadata
    data_source = db.Column(db.String(50), default='reddit_api', comment="Source of data: reddit_api, contextual_generation")
    status = db.Column(db.String(20), default='completed', comment="Discovery status")
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment="Discovery creation timestamp")
    
    def get_questions_data(self):
        """
        Retrieve discovered questions from JSON storage.
        
        Returns:
            list: List of question objects with engagement metrics
        """
        try:
            return json.loads(self.questions_data) if self.questions_data else []
        except (json.JSONDecodeError, TypeError):
            return []
    
    def set_questions_data(self, questions_list):
        """
        Store discovered questions as JSON.
        
        Args:
            questions_list (list): List of question objects to store
        """
        self.questions_data = json.dumps(questions_list) if questions_list else None
    
    def get_subreddits_analyzed(self):
        """
        Retrieve list of analyzed subreddits from JSON storage.
        
        Returns:
            list: List of subreddit names that were analyzed
        """
        try:
            return json.loads(self.subreddits_analyzed) if self.subreddits_analyzed else []
        except (json.JSONDecodeError, TypeError):
            return []
    
    def set_subreddits_analyzed(self, subreddits_list):
        """
        Store analyzed subreddits as JSON.
        
        Args:
            subreddits_list (list): List of subreddit names to store
        """
        self.subreddits_analyzed = json.dumps(subreddits_list) if subreddits_list else None
    
    def __repr__(self):
        return f'<QuestionDiscovery {self.id}: {self.root_query} in {self.industry}>'