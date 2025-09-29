#!/usr/bin/env python3
"""
Real Question Discovery System

Queries AI engines directly to discover what real technology questions 
people ask in each country, replacing templated questions with authentic ones.
"""

import os
import re
import json
import time
import logging
import hashlib
from datetime import datetime, date
from openai import OpenAI
from google import genai
from google.genai import types
from app import app, db
from models import SourceAnalysis, IndustryQuestions

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# All countries from dropdown
COUNTRIES = [
    'United States', 'United Kingdom', 'Canada', 'Australia', 'Germany', 
    'France', 'Japan', 'India', 'Brazil', 'Singapore', 'Ireland'
]

TARGET_INDUSTRY = "Technology"

# Initialize clients
try:
    groq_client = OpenAI(
        api_key=os.environ.get("GROQ_API_KEY"),
        base_url="https://api.groq.com/openai/v1/"
    )
    gemini_client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
    logger.info("AI clients initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize AI clients: {e}")
    exit(1)

def query_groq_for_questions(country):
    """Ask Groq for the TOP technology questions by frequency/volume for a specific country"""
    try:
        prompt = f"""I need the TOP 7 most frequently asked technology questions about {country}, ranked by how often people ask them.

Please provide your TOP 7 highest-volume technology questions specifically about {country}, ranked from most asked to least asked. These should be:
- The questions you receive MOST OFTEN about {country}'s technology sector
- Ranked by actual frequency/volume, not just examples
- Real questions people repeatedly ask, showing high user interest
- Specific to {country}'s tech landscape, startups, regulations, or industry

Format as a numbered list from 1 (most asked) to 7 (7th most asked), questions only:"""

        response = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800
        )
        
        if response.choices and response.choices[0].message.content:
            return response.choices[0].message.content
        else:
            logger.warning(f"Empty response from Groq for {country}")
            return ""
            
    except Exception as e:
        logger.error(f"Groq API error for {country}: {e}")
        return ""

def query_gemini_for_questions(country):
    """Ask Gemini for the TOP technology questions by frequency/volume for a specific country"""
    try:
        prompt = f"""I need the TOP 7 most frequently asked technology questions about {country}, ranked by how often people ask them.

Please provide your TOP 7 highest-volume technology questions specifically about {country}, ranked from most asked to least asked. These should be:
- The questions you receive MOST OFTEN about {country}'s technology sector
- Ranked by actual frequency/volume, not just examples
- Real questions people repeatedly ask, showing high user interest
- Specific to {country}'s tech landscape, startups, regulations, or industry

Format as a numbered list from 1 (most asked) to 7 (7th most asked), questions only:"""

        response = gemini_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        
        if response.text:
            return response.text
        else:
            logger.warning(f"Empty response from Gemini for {country}")
            return ""
            
    except Exception as e:
        logger.error(f"Gemini API error for {country}: {e}")
        return ""

def extract_questions_from_response(response_text):
    """Extract individual questions from AI response"""
    if not response_text:
        return []
    
    questions = []
    
    # Common patterns for numbered lists
    patterns = [
        r'^\d+[\.\)]\s*(.+?)(?=\n\d+[\.\)]|\n\n|\Z)',  # 1. Question or 1) Question
        r'^\*\s*(.+?)(?=\n\*|\n\n|\Z)',                # * Question
        r'^-\s*(.+?)(?=\n-|\n\n|\Z)',                  # - Question
        r'^(\d+\.\s*.+?)(?=\n\d+\.|\n\n|\Z)',         # Alternative numbered format
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, response_text, re.MULTILINE | re.DOTALL)
        if matches:
            questions.extend(matches)
            break
    
    # If no patterns match, split by lines and filter
    if not questions:
        lines = response_text.split('\n')
        for line in lines:
            line = line.strip()
            if line and '?' in line and len(line) > 20:  # Basic question heuristic
                # Clean up line numbers and bullet points
                line = re.sub(r'^\d+[\.\)]\s*', '', line)
                line = re.sub(r'^\*\s*', '', line)
                line = re.sub(r'^-\s*', '', line)
                questions.append(line)
    
    # Clean and filter questions
    cleaned_questions = []
    for q in questions:
        q = q.strip()
        if q and '?' in q and len(q) > 15 and len(q) < 200:
            # Remove extra whitespace
            q = ' '.join(q.split())
            cleaned_questions.append(q)
    
    return cleaned_questions[:7]  # Limit to 7 questions max

def get_or_create_analysis(country, engine):
    """Get or create analysis record for country/engine combination"""
    today = date.today()
    
    analysis = SourceAnalysis.query.filter_by(
        industry=TARGET_INDUSTRY,
        country=country,
        chatbot_engine=engine,
        analysis_date=today
    ).first()
    
    if not analysis:
        analysis = SourceAnalysis(
            industry=TARGET_INDUSTRY,
            country=country,
            chatbot_engine=engine,
            analysis_date=today,
            total_questions_analyzed=0,
            total_sources_found=0,
            unique_domains=0,
            status='pending'
        )
        db.session.add(analysis)
        db.session.commit()
        logger.info(f"Created analysis record for {country} + {engine}")
    
    return analysis

def store_real_questions(analysis, questions, engine):
    """Store real questions for an analysis"""
    if not questions:
        logger.warning(f"No questions to store for {analysis.country} + {engine}")
        return
    
    # Clear existing questions for this analysis
    existing_questions = IndustryQuestions.query.filter_by(source_analysis_id=analysis.id).all()
    for q in existing_questions:
        db.session.delete(q)
    
    # Store new real questions
    for rank, question_text in enumerate(questions, 1):
        question_hash = hashlib.sha256(question_text.encode()).hexdigest()
        
        question = IndustryQuestions(
            source_analysis_id=analysis.id,
            question_rank=rank,
            question_text=question_text,
            question_hash=question_hash
        )
        db.session.add(question)
    
    # Update analysis
    analysis.total_questions_analyzed = len(questions)
    analysis.status = 'completed'
    
    db.session.commit()
    logger.info(f"Stored {len(questions)} real questions for {analysis.country} + {engine}")

def discover_questions_for_country(country):
    """Discover real questions for a specific country from both engines"""
    logger.info(f"🌍 Discovering questions for {country}...")
    
    # Query both engines
    logger.info(f"  Asking Groq about {country}...")
    groq_response = query_groq_for_questions(country)
    time.sleep(1)  # Rate limiting
    
    logger.info(f"  Asking Gemini about {country}...")
    gemini_response = query_gemini_for_questions(country)
    time.sleep(1)  # Rate limiting
    
    # Extract questions
    groq_questions = extract_questions_from_response(groq_response)
    gemini_questions = extract_questions_from_response(gemini_response)
    
    logger.info(f"  Groq found {len(groq_questions)} questions")
    logger.info(f"  Gemini found {len(gemini_questions)} questions")
    
    # Store questions for each engine
    if groq_questions:
        groq_analysis = get_or_create_analysis(country, 'groq')
        store_real_questions(groq_analysis, groq_questions, 'groq')
    
    if gemini_questions:
        gemini_analysis = get_or_create_analysis(country, 'gemini')
        store_real_questions(gemini_analysis, gemini_questions, 'gemini')
    
    return groq_questions, gemini_questions

def main():
    """Main execution function"""
    logger.info("=" * 80)
    logger.info("REAL QUESTION DISCOVERY - Technology Industry")
    logger.info("Discovering authentic questions for all countries")
    logger.info("=" * 80)
    
    total_countries = len(COUNTRIES)
    successful_countries = 0
    
    try:
        with app.app_context():
            for i, country in enumerate(COUNTRIES, 1):
                logger.info(f"[{i}/{total_countries}] Processing {country}...")
                
                try:
                    groq_q, gemini_q = discover_questions_for_country(country)
                    if groq_q or gemini_q:
                        successful_countries += 1
                        logger.info(f"✅ {country} completed successfully")
                    else:
                        logger.warning(f"⚠️  {country} had no questions discovered")
                    
                    # Progress update
                    if i % 3 == 0:  # Every 3 countries
                        logger.info(f"Progress: {i}/{total_countries} countries processed")
                    
                except Exception as e:
                    logger.error(f"❌ {country} failed: {e}")
                    continue
                
                # Rate limiting between countries
                time.sleep(2)
            
            logger.info("=" * 80)
            logger.info(f"DISCOVERY COMPLETE: {successful_countries}/{total_countries} countries successful")
            
            if successful_countries == total_countries:
                logger.info("🎉 All countries discovered real questions successfully!")
                return 0
            elif successful_countries > 0:
                logger.warning("⚠️  Some countries failed, but partial success achieved")
                return 0
            else:
                logger.error("💀 No countries succeeded!")
                return 1
                
    except Exception as e:
        logger.error(f"Discovery error: {e}")
        return 1

if __name__ == "__main__":
    exit(main())