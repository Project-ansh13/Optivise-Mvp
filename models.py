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
    competitors = db.Column(db.Text)  # JSON list of competitors
    selected_engines = db.Column(db.Text)  # JSON list of selected engines
    country = db.Column(db.String(100), default='India')  # Target country for analysis
    
    user = db.relationship('User', backref='queries')
    
    def get_engines(self):
        return json.loads(self.llm_engines) if self.llm_engines else []
    
    def set_engines(self, engines_list):
        self.llm_engines = json.dumps(engines_list)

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
