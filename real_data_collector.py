#!/usr/bin/env python3
"""
Real Data Collector - Query Gemini and Groq APIs with actual questions
Extract domain citations and calculate real percentages
"""

import os
import re
import json
import time
from collections import Counter, defaultdict
from urllib.parse import urlparse
import requests
import google.generativeai as genai
from openai import OpenAI
from app import app, db
from models import SourceAnalysis, SourceDomainStats, IndustryQuestions

# Configure API clients
def setup_apis():
    """Initialize API clients"""
    # Gemini setup
    genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
    gemini_model = genai.GenerativeModel('gemini-1.5-flash')
    
    # Groq setup (using OpenAI-compatible interface) - using updated model
    groq_client = OpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=os.getenv('GROQ_API_KEY')
    )
    
    return gemini_model, groq_client

def extract_domains_from_response(response_text):
    """Extract domain names from AI response text"""
    domains = set()
    
    # Pattern to match URLs
    url_pattern = r'https?://(?:www\.)?([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
    urls = re.findall(url_pattern, response_text)
    
    for url in urls:
        # Clean up domain name
        domain = url.lower().strip()
        if domain and '.' in domain:
            domains.add(domain)
    
    # Also look for domain mentions without full URLs (like "according to nerdwallet.com")
    domain_pattern = r'(?:according to|from|via|source:|see)\s+([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
    domain_mentions = re.findall(domain_pattern, response_text, re.IGNORECASE)
    
    for domain in domain_mentions:
        domain = domain.lower().strip()
        if domain and '.' in domain:
            domains.add(domain)
    
    return list(domains)

def query_gemini(model, question):
    """Query Gemini API with a question"""
    try:
        prompt = f"""Please answer this question and include specific sources and citations where possible: {question}
        
        Please provide authoritative sources and website citations to support your answer."""
        
        response = model.generate_content(prompt)
        return response.text if response else ""
    except Exception as e:
        print(f"Gemini API error: {e}")
        return ""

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
        print(f"Groq API error: {e}")
        return ""

def collect_real_data(industry, country):
    """Collect real citation data for an industry/country combination"""
    print(f"Starting real data collection for {industry} + {country}")
    print("=" * 60)
    
    # Setup APIs
    gemini_model, groq_client = setup_apis()
    
    # Get questions from database
    gemini_analysis = SourceAnalysis.query.filter_by(
        industry=industry,
        country=country,
        chatbot_engine='gemini'
    ).order_by(SourceAnalysis.analysis_date.desc()).first()
    
    groq_analysis = SourceAnalysis.query.filter_by(
        industry=industry,
        country=country,
        chatbot_engine='groq'
    ).order_by(SourceAnalysis.analysis_date.desc()).first()
    
    if not gemini_analysis or not groq_analysis:
        print("❌ No analysis data found for this combination")
        return
    
    # Collect data for both engines
    engines_data = {}
    
    for engine_name, analysis in [('gemini', gemini_analysis), ('groq', groq_analysis)]:
        print(f"\n🔍 Processing {engine_name.upper()} questions...")
        
        # Get questions
        questions = IndustryQuestions.query.filter_by(
            source_analysis_id=analysis.id
        ).order_by(IndustryQuestions.question_rank.asc()).limit(10).all()
        
        all_domains = []
        
        for i, question_obj in enumerate(questions, 1):
            question = question_obj.question_text
            print(f"  Question {i}: {question[:60]}...")
            
            # Query the appropriate API
            if engine_name == 'gemini':
                response = query_gemini(gemini_model, question)
            else:
                response = query_groq(groq_client, question)
            
            if response:
                domains = extract_domains_from_response(response)
                all_domains.extend(domains)
                print(f"    Found domains: {domains}")
            
            # Rate limiting
            time.sleep(1)
        
        # Calculate percentages
        domain_counts = Counter(all_domains)
        total_questions = len(questions)
        
        domain_percentages = {}
        for domain, count in domain_counts.most_common(10):
            percentage = (count / total_questions) * 100
            domain_percentages[domain] = {
                'count': count,
                'percentage': round(percentage, 1)
            }
        
        engines_data[engine_name] = {
            'analysis_id': analysis.id,
            'domain_data': domain_percentages
        }
        
        print(f"\n  {engine_name.upper()} Results:")
        for domain, data in domain_percentages.items():
            print(f"    {domain}: {data['percentage']}% ({data['count']}/{total_questions})")
    
    return engines_data

def update_database_with_real_data(engines_data):
    """Update database with real citation percentages"""
    print(f"\n💾 Updating database with real data...")
    
    for engine_name, data in engines_data.items():
        analysis_id = data['analysis_id']
        domain_data = data['domain_data']
        
        # Clear existing synthetic data
        SourceDomainStats.query.filter_by(source_analysis_id=analysis_id).delete()
        
        # Add real data
        for domain, stats in domain_data.items():
            domain_stat = SourceDomainStats(
                source_analysis_id=analysis_id,
                domain_name=domain,
                citation_count=stats['count'],
                percentage=stats['percentage'],
                analysis_date=db.session.query(SourceAnalysis).get(analysis_id).analysis_date
            )
            db.session.add(domain_stat)
        
        print(f"  ✅ Updated {engine_name} with {len(domain_data)} real domains")
    
    db.session.commit()
    print("  💾 Database updated successfully!")

def main():
    """Main execution function"""
    with app.app_context():
        # Collect real data for Technology + United States
        engines_data = collect_real_data("Technology", "United States")
        
        if engines_data:
            # Update database
            update_database_with_real_data(engines_data)
            print("\n✅ SUCCESS: Real citation data collected and stored!")
            print("\nYou can now view the dashboard to see actual AI engine citation percentages.")
        else:
            print("\n❌ FAILED: Could not collect real data")

if __name__ == "__main__":
    main()