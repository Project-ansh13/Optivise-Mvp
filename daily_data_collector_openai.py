#!/usr/bin/env python3
"""
Daily Data Collector for OpenAI (ChatGPT) - Technology + United States

Collects real citation data from OpenAI ChatGPT for Technology industry questions
in the United States market. Runs daily to build authentic trends.
"""

import os
import re
import json
import time
import logging
import hashlib
from datetime import datetime, date
from collections import Counter
from openai import OpenAI
from app import app, db
from models import SourceAnalysis, SourceDomainStats, IndustryQuestions

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration for focused data collection
TARGET_INDUSTRY = "Technology"
TARGET_COUNTRY = "United States"
TARGET_ENGINE = "openai"

# Initialize OpenAI client
try:
    openai_client = OpenAI(
        api_key=os.environ.get("OPENAI_API_KEY")
    )
    logger.info("OpenAI client initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize OpenAI client: {e}")
    exit(1)

def extract_citations_from_response(response_text):
    """Extract website citations from OpenAI response"""
    citations = []
    
    # Common citation patterns for various formats
    patterns = [
        r'https?://[^\s\)]+',  # Direct URLs
        r'www\.[^\s\)]+',      # www URLs without protocol
        r'\b[a-zA-Z0-9.-]+\.(com|org|net|edu|gov|io)\b',  # Domain names
        r'according to ([^,\n]+\.(?:com|org|net|edu|gov|io))',  # "according to domain.com"
        r'source: ([^,\n]+\.(?:com|org|net|edu|gov|io))',       # "source: domain.com"
        r'\(([^)]+\.(?:com|org|net|edu|gov|io))\)',             # Citations in parentheses
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, response_text, re.IGNORECASE)
        for match in matches:
            if isinstance(match, tuple):
                match = match[0]  # For grouped patterns
            
            # Clean up the citation
            citation = match.strip().lower()
            citation = re.sub(r'^https?://', '', citation)
            citation = re.sub(r'^www\.', '', citation)
            citation = citation.split('/')[0]  # Get just domain
            
            if citation and '.' in citation:
                citations.append(citation)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_citations = []
    for citation in citations:
        if citation not in seen:
            seen.add(citation)
            unique_citations.append(citation)
    
    return unique_citations

def query_chatgpt_with_citations(question):
    """Query OpenAI ChatGPT and request citations"""
    try:
        prompt = f"""Answer this technology industry question with specific website citations and sources.

Question: {question}

Please provide authoritative sources and include website URLs or domain names in your answer where possible."""

        response = openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800,
            temperature=0.7
        )
        
        if response.choices[0].message.content:
            return response.choices[0].message.content
        return None
        
    except Exception as e:
        logger.error(f"OpenAI API error: {e}")
        return None

def get_or_create_analysis():
    """Get or create today's analysis record for Technology + US + OpenAI"""
    today = date.today()
    
    # Check if we already have an analysis for today
    analysis = SourceAnalysis.query.filter_by(
        industry=TARGET_INDUSTRY,
        country=TARGET_COUNTRY,
        chatbot_engine=TARGET_ENGINE,
        analysis_date=today
    ).first()
    
    if analysis:
        logger.info(f"Found existing analysis {analysis.id} for {today}")
        return analysis
    
    # Create new analysis
    analysis = SourceAnalysis(
        industry=TARGET_INDUSTRY,
        country=TARGET_COUNTRY,
        chatbot_engine=TARGET_ENGINE,
        analysis_date=today,
        status='processing',
        questions_analyzed=0,
        sources_found=0
    )
    db.session.add(analysis)
    db.session.commit()
    logger.info(f"Created new analysis {analysis.id} for {today}")
    
    return analysis

def get_questions_for_analysis(analysis):
    """Get top 10 questions for this analysis"""
    # First, try to get existing questions for this analysis
    existing_questions = IndustryQuestions.query.filter_by(
        source_analysis_id=analysis.id
    ).all()
    
    if existing_questions:
        logger.info(f"Using {len(existing_questions)} existing questions")
        return existing_questions
    
    # If no questions exist, find questions from a previous analysis to reuse
    reference_analysis = SourceAnalysis.query.join(
        IndustryQuestions, SourceAnalysis.id == IndustryQuestions.source_analysis_id
    ).filter(
        SourceAnalysis.industry == TARGET_INDUSTRY,
        SourceAnalysis.country == TARGET_COUNTRY
    ).order_by(SourceAnalysis.analysis_date.desc()).first()
    
    if not reference_analysis:
        logger.error("No reference questions found! Need to run question discovery first.")
        return []
    
    # Copy questions from reference analysis
    reference_questions = IndustryQuestions.query.filter_by(
        source_analysis_id=reference_analysis.id
    ).order_by(IndustryQuestions.engagement_score.desc()).limit(10).all()
    
    new_questions = []
    for q in reference_questions:
        new_question = IndustryQuestions(
            source_analysis_id=analysis.id,
            question_text=q.question_text,
            question_category=q.question_category,
            engagement_score=q.engagement_score
        )
        db.session.add(new_question)
        new_questions.append(new_question)
    
    db.session.commit()
    logger.info(f"Copied {len(new_questions)} questions from reference analysis")
    
    return new_questions

def collect_daily_data():
    """Main data collection function"""
    logger.info("=" * 80)
    logger.info(f"STARTING OPENAI DAILY DATA COLLECTION")
    logger.info(f"Industry: {TARGET_INDUSTRY}")
    logger.info(f"Country: {TARGET_COUNTRY}")
    logger.info(f"Engine: {TARGET_ENGINE}")
    logger.info(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 80)
    
    # Get or create analysis record
    analysis = get_or_create_analysis()
    
    # Get questions
    questions = get_questions_for_analysis(analysis)
    if not questions:
        logger.error("No questions available. Exiting.")
        analysis.status = 'failed'
        db.session.commit()
        return
    
    logger.info(f"Processing {len(questions)} questions...")
    
    # Track citations across all questions
    domain_counter = Counter()
    processed_count = 0
    
    for idx, question in enumerate(questions, 1):
        logger.info(f"\n[{idx}/{len(questions)}] Processing: {question.question_text[:80]}...")
        
        # Query OpenAI ChatGPT
        response_text = query_chatgpt_with_citations(question.question_text)
        
        if not response_text:
            logger.warning(f"No response for question {idx}")
            time.sleep(1)
            continue
        
        # Extract citations
        citations = extract_citations_from_response(response_text)
        logger.info(f"  Found {len(citations)} citations: {', '.join(citations[:5])}")
        
        # Update domain counter
        for citation in citations:
            domain_counter[citation] += 1
        
        processed_count += 1
        
        # Rate limiting to respect API limits
        time.sleep(2)
    
    # Save domain statistics
    logger.info(f"\nSaving statistics for {len(domain_counter)} unique domains...")
    
    # Clear old domain stats for this analysis
    SourceDomainStats.query.filter_by(source_analysis_id=analysis.id).delete()
    
    # Create new domain stats
    for domain, count in domain_counter.items():
        percentage = round((count / processed_count) * 100, 2) if processed_count > 0 else 0
        
        domain_stat = SourceDomainStats(
            source_analysis_id=analysis.id,
            domain=domain,
            mention_count=count,
            citation_percentage=percentage
        )
        db.session.add(domain_stat)
    
    # Update analysis summary
    analysis.questions_analyzed = processed_count
    analysis.sources_found = len(domain_counter)
    analysis.status = 'completed'
    db.session.commit()
    
    # Final summary
    logger.info("\n" + "=" * 80)
    logger.info("COLLECTION COMPLETE")
    logger.info(f"Questions processed: {processed_count}")
    logger.info(f"Unique domains found: {len(domain_counter)}")
    logger.info(f"Top 10 domains:")
    for domain, count in domain_counter.most_common(10):
        percentage = (count / processed_count) * 100 if processed_count > 0 else 0
        logger.info(f"  {domain}: {count} mentions ({percentage:.1f}%)")
    logger.info("=" * 80)

if __name__ == "__main__":
    with app.app_context():
        collect_daily_data()
