#!/usr/bin/env python3
"""
Daily Data Collector for Gemini - Technology + United States

Collects real citation data from Gemini AI for Technology industry questions
in the United States market. Runs daily at 2AM UK time to build authentic trends.
"""

import os
import re
import json
import time
import logging
import hashlib
from datetime import datetime, date
from collections import Counter
from google import genai
from google.genai import types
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
TARGET_ENGINE = "gemini"

# Initialize Gemini client
try:
    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
    logger.info("Gemini client initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Gemini client: {e}")
    exit(1)

def extract_citations_from_response(response_text):
    """Extract website citations from Gemini response"""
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

def query_gemini(question):
    """Query Gemini AI and return response"""
    try:
        prompt = f"""Please answer this question and include specific sources and citations where possible: {question}
        
        Please provide authoritative sources and website citations to support your answer."""
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        
        if response.text:
            logger.debug(f"Gemini response length: {len(response.text)}")
            return response.text
        else:
            logger.warning("Empty response from Gemini")
            return ""
            
    except Exception as e:
        logger.error(f"Gemini API error: {e}")
        return ""

def get_today_analysis():
    """Get or create today's analysis record for Technology + US + Gemini"""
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
    """Create questions for an analysis that doesn't have questions yet"""
    from real_question_discovery import discover_questions_for_country
    
    try:
        logger.info(f"Creating questions for analysis {analysis.id} - {analysis.industry} in {analysis.country}")
        
        # Get frequency-ranked questions for this country
        questions_data = discover_questions_for_country(analysis.country)
        
        # discover_questions_for_country returns (groq_questions, gemini_questions)
        if analysis.chatbot_engine == 'groq':
            questions = questions_data[0] if questions_data else []
        else:  # gemini
            questions = questions_data[1] if questions_data else []
        
        if not questions:
            logger.error(f"No questions discovered for {analysis.country}")
            return False
            
        # Store questions in database
        for rank, question_text in enumerate(questions, 1):
            question = IndustryQuestions(
                source_analysis_id=analysis.id,
                question_text=question_text,
                question_rank=rank,
                discovery_method='real_time_discovery',
                discovery_date=analysis.analysis_date
            )
            db.session.add(question)
        
        db.session.commit()
        logger.info(f"Created {len(questions)} questions for analysis {analysis.id}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to create questions for analysis: {e}")
        db.session.rollback()
        return False

def save_incremental_progress(analysis, all_citations):
    """Save progress incrementally to avoid losing data on timeout"""
    if not all_citations:
        return
        
    # Count citations
    citation_counts = Counter(all_citations)
    total_citations = len(all_citations)
    
    # Clear existing stats to avoid duplicates
    existing_stats = SourceDomainStats.query.filter_by(source_analysis_id=analysis.id).all()
    for stat in existing_stats:
        db.session.delete(stat)
    
    # Save current progress
    for domain, count in citation_counts.items():
        percentage = (count / total_citations) * 100
        domain_stat = SourceDomainStats(
            source_analysis_id=analysis.id,
            domain_name=domain,
            citation_count=count,
            percentage=round(percentage, 1),
            analysis_date=date.today()
        )
        db.session.add(domain_stat)
    
    # Update analysis with current progress
    analysis.total_sources_found = total_citations
    analysis.unique_domains = len(citation_counts)
    
    db.session.commit()

def collect_daily_data():
    """Collect real citation data for today"""
    logger.info(f"Starting daily data collection for {TARGET_INDUSTRY} + {TARGET_COUNTRY} + {TARGET_ENGINE}")
    
    # Get today's analysis
    analysis = get_today_analysis()
    
    # Get questions for this analysis
    questions = IndustryQuestions.query.filter_by(source_analysis_id=analysis.id).all()
    if not questions:
        logger.error("No questions found for today's analysis")
        return False
    
    # Reduce number of questions for faster processing
    max_questions = 5  # Process only 5 questions for speed
    questions = questions[:max_questions]
    logger.info(f"Processing {len(questions)} questions (reduced for speed)...")
    
    all_citations = []
    
    # Process each question
    for i, question in enumerate(questions, 1):
        logger.info(f"Question {i}/{len(questions)}: {question.question_text[:50]}...")
        
        try:
            # Query Gemini with timeout handling
            response = query_gemini(question.question_text)
            if not response:
                logger.warning(f"No response for question {i}")
                continue
            
            # Extract citations
            citations = extract_citations_from_response(response)
            all_citations.extend(citations)
            logger.info(f"  Found domains: {citations}")
            
            # Save progress incrementally every 2 questions
            if i % 2 == 0 and all_citations:
                save_incremental_progress(analysis, all_citations)
                logger.info(f"  Saved progress after {i} questions")
            
        except Exception as e:
            logger.error(f"Error processing question {i}: {e}")
            continue
        
        # Rate limiting - be gentle with Gemini API  
        time.sleep(0.5)
    
    # Analyze citation frequency
    if not all_citations:
        logger.warning("No citations found in any responses")
        return False
    
    citation_counts = Counter(all_citations)
    total_citations = len(all_citations)
    unique_domains = len(citation_counts)
    
    # Clear any existing domain stats for today
    existing_stats = SourceDomainStats.query.filter_by(source_analysis_id=analysis.id).all()
    for stat in existing_stats:
        db.session.delete(stat)
    
    # Store domain statistics (handle potential duplicates)
    for domain, count in citation_counts.items():
        percentage = (count / total_citations) * 100
        
        # Check if this domain already exists for this analysis
        existing_stat = SourceDomainStats.query.filter_by(
            source_analysis_id=analysis.id,
            domain_name=domain
        ).first()
        
        if existing_stat:
            # Update existing record
            existing_stat.citation_count += count
            existing_stat.percentage = round((existing_stat.citation_count / total_citations) * 100, 1)
        else:
            # Create new record
            domain_stat = SourceDomainStats(
                source_analysis_id=analysis.id,
                domain_name=domain,
                citation_count=count,
                percentage=round(percentage, 1),
                analysis_date=date.today()
            )
            db.session.add(domain_stat)
    
    # Update analysis summary
    analysis.total_sources_found = total_citations
    analysis.unique_domains = unique_domains
    analysis.status = 'completed'
    
    db.session.commit()
    
    # Log results
    logger.info("✅ Daily collection complete!")
    logger.info(f"  Total questions processed: {len(questions)}")
    logger.info(f"  Total source citations: {total_citations}")
    logger.info(f"  Unique domains found: {unique_domains}")
    
    # Show top domains
    for domain, count in citation_counts.most_common(5):
        percentage = (count / total_citations) * 100
        logger.info(f"  {domain}: {percentage:.1f}% ({count}/{total_citations})")
    
    return True

def main():
    """Main execution function"""
    logger.info("=" * 60)
    logger.info(f"DAILY DATA COLLECTOR - {TARGET_INDUSTRY} + {TARGET_COUNTRY} + Gemini")
    logger.info("=" * 60)
    
    try:
        with app.app_context():
            success = collect_daily_data()
            if success:
                logger.info("✅ Daily data collection completed successfully!")
            else:
                logger.error("❌ Daily data collection failed!")
                return 1
    except Exception as e:
        logger.error(f"Daily collection error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())