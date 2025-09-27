#!/usr/bin/env python3
"""
Daily Data Collector - Focused on Technology + United States + Groq
Runs daily at 2AM UK time to collect real citation data and build authentic trends
"""

import os
import re
import json
import time
import logging
import hashlib
from datetime import datetime, date
from collections import Counter
import requests
from openai import OpenAI
from app import app, db
from models import SourceAnalysis, SourceDomainStats, IndustryQuestions

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Focused configuration - only Technology + US + Groq
TARGET_INDUSTRY = "Technology"
TARGET_COUNTRY = "United States"
TARGET_ENGINE = "groq"

def setup_groq_client():
    """Initialize Groq API client"""
    try:
        client = OpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=os.getenv('GROQ_API_KEY')
        )
        return client
    except Exception as e:
        logger.error(f"Failed to setup Groq client: {e}")
        return None

def extract_domains_from_response(response_text):
    """Extract domain names from AI response text"""
    domains = set()
    
    # Pattern to match URLs
    url_pattern = r'https?://(?:www\.)?([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
    urls = re.findall(url_pattern, response_text)
    
    for url in urls:
        domain = url.lower().strip()
        if domain and '.' in domain:
            domains.add(domain)
    
    # Look for domain mentions without full URLs
    domain_pattern = r'(?:according to|from|via|source:|see|citing|reports)\s+([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
    domain_mentions = re.findall(domain_pattern, response_text, re.IGNORECASE)
    
    for domain in domain_mentions:
        domain = domain.lower().strip()
        if domain and '.' in domain:
            domains.add(domain)
    
    return list(domains)

def query_groq(client, question):
    """Query Groq API with a question"""
    try:
        prompt = f"""Please answer this question and include specific sources and citations where possible: {question}
        
        Please provide authoritative sources and website citations to support your answer."""
        
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "user", "content": prompt}
            ],
            max_tokens=1000
        )
        return response.choices[0].message.content if response.choices else ""
    except Exception as e:
        logger.error(f"Groq API error: {e}")
        return ""

def get_today_analysis():
    """Get or create today's analysis record for Technology + US + Groq"""
    today = date.today()
    
    # Check if today's analysis already exists
    analysis = SourceAnalysis.query.filter_by(
        industry=TARGET_INDUSTRY,
        country=TARGET_COUNTRY,
        chatbot_engine=TARGET_ENGINE,
        analysis_date=today
    ).first()
    
    if analysis:
        logger.info(f"Found existing analysis for {today}")
        # Check if questions exist
        question_count = IndustryQuestions.query.filter_by(source_analysis_id=analysis.id).count()
        if question_count == 0:
            logger.info("No questions found, creating questions for existing analysis")
            create_questions_for_analysis(analysis)
        return analysis
    
    # Create new analysis record for today
    analysis = SourceAnalysis(
        industry=TARGET_INDUSTRY,
        country=TARGET_COUNTRY,
        chatbot_engine=TARGET_ENGINE,
        analysis_date=today,
        total_questions_analyzed=10,
        total_sources_found=0,  # Will be updated after collection
        unique_domains=0,       # Will be updated after collection
        status='processing'
    )
    
    db.session.add(analysis)
    db.session.commit()
    logger.info(f"Created new analysis record for {today}")
    
    # Create questions for the new analysis
    create_questions_for_analysis(analysis)
    return analysis

def create_questions_for_analysis(analysis):
    """Create Technology questions for an analysis"""
    tech_questions = [
        f'What are the latest AI and machine learning trends in {TARGET_COUNTRY}?',
        f'How is cloud computing transforming businesses in {TARGET_COUNTRY}?',
        f'What cybersecurity threats should {TARGET_COUNTRY} companies watch?',
        f'Which programming languages are most in-demand in {TARGET_COUNTRY}?',
        f'How is 5G technology changing mobile development in {TARGET_COUNTRY}?',
        f'What are the best data privacy practices in {TARGET_COUNTRY}?',
        f'How are {TARGET_COUNTRY} startups disrupting traditional tech?',
        f'What blockchain applications are gaining traction in {TARGET_COUNTRY}?',
        f'How is automation affecting IT jobs in {TARGET_COUNTRY}?',
        f'Which tech skills will be most valuable in {TARGET_COUNTRY} in 2024?'
    ]
    
    for rank, question_text in enumerate(tech_questions, 1):
        # Create hash for deduplication
        question_hash = hashlib.sha256(question_text.encode()).hexdigest()
        
        question = IndustryQuestions(
            source_analysis_id=analysis.id,
            question_rank=rank,
            question_text=question_text,
            question_hash=question_hash
        )
        db.session.add(question)
    
    db.session.commit()
    logger.info(f"Created {len(tech_questions)} questions for analysis {analysis.id}")

def collect_daily_data():
    """Collect real citation data for today"""
    logger.info(f"Starting daily data collection for {TARGET_INDUSTRY} + {TARGET_COUNTRY} + {TARGET_ENGINE}")
    
    # Setup API client
    groq_client = setup_groq_client()
    if not groq_client:
        logger.error("Failed to setup Groq client, aborting")
        return False
    
    # Get or create today's analysis
    today_analysis = get_today_analysis()
    
    # Get questions for this analysis
    questions = IndustryQuestions.query.filter_by(
        source_analysis_id=today_analysis.id
    ).order_by(IndustryQuestions.question_rank.asc()).limit(10).all()
    
    if not questions:
        logger.error("No questions found for today's analysis")
        return False
    
    logger.info(f"Processing {len(questions)} questions...")
    
    # Collect domain citations
    all_domains = []
    successful_queries = 0
    
    for i, question_obj in enumerate(questions, 1):
        question = question_obj.question_text
        logger.info(f"Question {i}: {question[:60]}...")
        
        # Query Groq API
        response = query_groq(groq_client, question)
        
        if response:
            domains = extract_domains_from_response(response)
            all_domains.extend(domains)
            successful_queries += 1
            logger.info(f"  Found domains: {domains}")
        else:
            logger.warning(f"  No response for question {i}")
        
        # Rate limiting
        time.sleep(1)
    
    # Calculate domain statistics
    domain_counts = Counter(all_domains)
    total_questions = successful_queries
    
    if total_questions == 0:
        logger.error("No successful queries, aborting")
        return False
    
    # Clear existing domain stats for today
    SourceDomainStats.query.filter_by(source_analysis_id=today_analysis.id).delete()
    
    # Store new domain statistics
    unique_domains = 0
    total_sources = sum(domain_counts.values())
    
    for domain, count in domain_counts.most_common(10):
        percentage = (count / total_questions) * 100
        
        domain_stat = SourceDomainStats(
            source_analysis_id=today_analysis.id,
            domain_name=domain,
            citation_count=count,
            percentage=round(percentage, 1),
            analysis_date=today_analysis.analysis_date
        )
        db.session.add(domain_stat)
        unique_domains += 1
    
    # Update analysis summary
    today_analysis.total_sources_found = total_sources
    today_analysis.unique_domains = unique_domains
    today_analysis.status = 'completed'
    
    db.session.commit()
    
    logger.info(f"✅ Daily collection complete!")
    logger.info(f"  Total questions processed: {total_questions}")
    logger.info(f"  Total source citations: {total_sources}")
    logger.info(f"  Unique domains found: {unique_domains}")
    
    # Log top domains
    for domain, count in domain_counts.most_common(5):
        percentage = (count / total_questions) * 100
        logger.info(f"  {domain}: {percentage:.1f}% ({count}/{total_questions})")
    
    return True

def clear_synthetic_data():
    """Clear synthetic historical data for Technology + US + Groq"""
    logger.info("Clearing synthetic historical data...")
    
    # Find all synthetic analyses for this combination
    synthetic_analyses = SourceAnalysis.query.filter(
        SourceAnalysis.industry == TARGET_INDUSTRY,
        SourceAnalysis.country == TARGET_COUNTRY,
        SourceAnalysis.chatbot_engine == TARGET_ENGINE,
        SourceAnalysis.analysis_date < date.today()
    ).all()
    
    count = 0
    for analysis in synthetic_analyses:
        # Delete associated domain stats
        SourceDomainStats.query.filter_by(source_analysis_id=analysis.id).delete()
        # Delete associated questions
        IndustryQuestions.query.filter_by(source_analysis_id=analysis.id).delete()
        # Delete the analysis record
        db.session.delete(analysis)
        count += 1
    
    db.session.commit()
    logger.info(f"Cleared {count} synthetic analysis records")

def main():
    """Main execution function"""
    logger.info("=" * 60)
    logger.info("DAILY DATA COLLECTOR - Technology + United States + Groq")
    logger.info("=" * 60)
    
    with app.app_context():
        try:
            # Clear synthetic data (only on first run)
            if os.getenv('CLEAR_SYNTHETIC', 'false').lower() == 'true':
                clear_synthetic_data()
            
            # Collect today's real data
            success = collect_daily_data()
            
            if success:
                logger.info("✅ Daily data collection completed successfully!")
            else:
                logger.error("❌ Daily data collection failed!")
                
        except Exception as e:
            logger.error(f"Daily collection error: {e}")

if __name__ == "__main__":
    main()