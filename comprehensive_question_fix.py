#!/usr/bin/env python3
"""
Comprehensive Question Fix - Update ALL questions across ALL combinations efficiently
Uses SQL bulk operations to avoid timeouts and ensure complete coverage
"""

from app import app, db

# Complete industry-specific question templates (10 questions per industry)
INDUSTRY_QUESTION_SETS = {
    'Technology': [
        "What are the latest AI and machine learning trends in {country}?",
        "How is cloud computing transforming businesses in {country}?", 
        "What cybersecurity threats should {country} companies watch?",
        "Which programming languages are most in-demand in {country}?",
        "How is 5G technology changing mobile development in {country}?",
        "What are the best data privacy practices in {country}?",
        "How are {country} startups disrupting traditional tech?",
        "What blockchain applications are gaining traction in {country}?",
        "How is automation affecting IT jobs in {country}?",
        "Which tech skills will be most valuable in {country} in 2024?"
    ],
    'Healthcare': [
        "What telemedicine trends are emerging in {country}?",
        "How is AI transforming medical diagnosis in {country}?",
        "What are the latest drug discovery breakthroughs in {country}?",
        "How is precision medicine changing treatment in {country}?",
        "What mental health innovations are making impact in {country}?",
        "How are wearable devices improving patient care in {country}?",
        "What healthcare data privacy concerns exist in {country}?",
        "How is robotics advancing surgical procedures in {country}?",
        "What preventive care strategies work best in {country}?",
        "How is gene therapy evolving in {country}?"
    ],
    'Finance & Banking': [
        "What fintech innovations are disrupting banking in {country}?",
        "How is cryptocurrency regulation evolving in {country}?",
        "What are the best investment strategies for {country} in 2024?",
        "How is open banking changing customer experience in {country}?",
        "What digital payment trends are emerging in {country}?",
        "How are {country} banks addressing cybersecurity threats?",
        "What sustainable finance options are available in {country}?",
        "How is AI improving fraud detection in {country}?",
        "What are the latest wealth management tools in {country}?",
        "How is blockchain transforming financial services in {country}?"
    ],
    'Retail and E-Commerce': [
        "What omnichannel retail strategies work best in {country}?",
        "How is social commerce changing shopping behavior in {country}?",
        "What personalization techniques increase sales in {country}?",
        "How are {country} retailers using augmented reality?",
        "What sustainable retail practices are trending in {country}?",
        "How is voice commerce evolving in {country}?",
        "What supply chain innovations reduce costs in {country}?",
        "How are {country} retailers improving customer loyalty?",
        "What mobile shopping trends are emerging in {country}?",
        "How is AI transforming inventory management in {country}?"
    ],
    'Automotive': [
        "What electric vehicle innovations are leading the market in {country}?",
        "How is autonomous driving technology progressing in {country}?",
        "What sustainable automotive materials are emerging in {country}?",
        "How are connected car features enhancing safety in {country}?",
        "What charging infrastructure developments are crucial in {country}?",
        "How is 5G enabling vehicle communication in {country}?",
        "What shared mobility trends are reshaping transportation in {country}?",
        "How are {country} manufacturers reducing carbon emissions?",
        "What battery technology breakthroughs are coming to {country}?",
        "How is AI improving vehicle manufacturing in {country}?"
    ],
    'Real Estate': [
        "What proptech innovations are transforming property management in {country}?",
        "How is virtual reality changing property viewing in {country}?",
        "What sustainable building materials are trending in {country}?",
        "How are smart homes affecting property values in {country}?",
        "What commercial real estate trends are emerging in {country}?",
        "How is remote work impacting office space demand in {country}?",
        "What affordable housing solutions are being developed in {country}?",
        "How is blockchain improving property transactions in {country}?",
        "What green building certifications matter most in {country}?",
        "How are demographic shifts affecting housing demand in {country}?"
    ],
    'Food & Beverage': [
        "What plant-based food innovations are gaining popularity in {country}?",
        "How is sustainable packaging transforming the industry in {country}?",
        "What food safety technologies are emerging in {country}?",
        "How are functional foods addressing health concerns in {country}?",
        "What delivery and fulfillment trends are important in {country}?",
        "How is AI optimizing supply chain efficiency in {country}?",
        "What fermentation technologies are advancing in {country}?",
        "How are alternative proteins being developed in {country}?",
        "What food waste reduction strategies work best in {country}?",
        "How is personalized nutrition evolving in {country}?"
    ],
    'Education': [
        "What online learning platforms are most effective in {country}?",
        "How is AI personalizing educational experiences in {country}?",
        "What skills-based learning approaches work best in {country}?",
        "How is virtual reality enhancing education in {country}?",
        "What microlearning strategies increase retention in {country}?",
        "How are educational institutions in {country} adapting post-pandemic?",
        "What assessment technologies provide better insights in {country}?",
        "How is gamification improving student engagement in {country}?",
        "What teacher training innovations are emerging in {country}?",
        "How is blockchain securing educational credentials in {country}?"
    ]
}

# Generic questions for industries not specifically defined
GENERIC_QUESTIONS = [
    "What are the most important industry trends in {country}?",
    "How is digital transformation affecting this sector in {country}?",
    "What innovations are driving growth in {country}?",
    "How are companies in {country} adapting to change?",
    "What challenges does the industry face in {country}?",
    "What opportunities exist for new businesses in {country}?",
    "How is sustainability being prioritized in {country}?",
    "What regulatory changes are important in {country}?",
    "How are customer expectations evolving in {country}?",
    "What technologies are most disruptive in {country}?"
]

def update_all_questions_efficiently():
    """Update ALL questions using efficient SQL operations"""
    print("Comprehensive Question Fix - Starting...")
    print("=" * 60)
    
    # Build SQL CASE statements for each industry
    industry_cases = []
    
    for industry, questions in INDUSTRY_QUESTION_SETS.items():
        case_conditions = []
        for rank, question_template in enumerate(questions, 1):
            case_conditions.append(f"WHEN '{industry}' AND iq.question_rank = {rank} THEN '{question_template}'")
        
        if case_conditions:
            industry_case = f"WHEN sa.industry = '{industry}' THEN CASE " + " ".join(case_conditions) + " END"
            industry_cases.append(industry_case)
    
    # Add fallback for industries not in the specific list
    generic_case_conditions = []
    for rank, question_template in enumerate(GENERIC_QUESTIONS, 1):
        generic_case_conditions.append(f"WHEN {rank} THEN '{question_template}'")
    
    generic_case = "ELSE CASE " + " ".join(generic_case_conditions) + " ELSE question_text END"
    
    # Complete CASE statement
    full_case = "CASE " + " ".join(industry_cases) + " " + generic_case + " END"
    
    # Execute the comprehensive update
    update_sql = f"""
    UPDATE industry_questions 
    SET question_text = REPLACE(
        REPLACE(
            {full_case},
            '{{country}}', sa.country
        ),
        '{{engine}}', sa.chatbot_engine
    )
    FROM source_analysis sa 
    WHERE industry_questions.source_analysis_id = sa.id
    AND industry_questions.question_rank <= 10;
    """
    
    print("Executing comprehensive update for ALL questions...")
    result = db.session.execute(db.text(update_sql))
    updated_count = result.rowcount
    db.session.commit()
    
    print(f"Successfully updated {updated_count} questions!")
    return updated_count

def validate_question_diversity():
    """Validate that questions are now diverse across all combinations"""
    print("\nValidating question diversity...")
    
    # Check for remaining duplicate questions
    duplicate_check_sql = """
    SELECT 
        sa.country,
        sa.industry, 
        sa.chatbot_engine,
        COUNT(DISTINCT iq.question_text) as unique_questions,
        COUNT(iq.question_text) as total_questions
    FROM source_analysis sa
    JOIN industry_questions iq ON sa.id = iq.source_analysis_id
    WHERE sa.analysis_date = CURRENT_DATE
    GROUP BY sa.country, sa.industry, sa.chatbot_engine
    HAVING COUNT(DISTINCT iq.question_text) < COUNT(iq.question_text)
    ORDER BY unique_questions ASC
    LIMIT 10;
    """
    
    result = db.session.execute(db.text(duplicate_check_sql))
    duplicates = result.fetchall()
    
    if duplicates:
        print(f"⚠️  Found {len(duplicates)} combinations still with duplicate questions:")
        for row in duplicates:
            print(f"   {row.country} - {row.industry} - {row.chatbot_engine}: {row.unique_questions}/{row.total_questions} unique")
        return False
    else:
        print("✅ All combinations now have unique questions!")
        return True

def sample_verification():
    """Show sample questions from various combinations"""
    print("\nSample verification - showing questions from random combinations:")
    
    sample_sql = """
    SELECT 
        sa.country,
        sa.industry,
        sa.chatbot_engine,
        iq.question_text,
        iq.question_rank
    FROM source_analysis sa
    JOIN industry_questions iq ON sa.id = iq.source_analysis_id
    WHERE sa.analysis_date = CURRENT_DATE 
    AND iq.question_rank <= 3
    ORDER BY sa.country, sa.industry, sa.chatbot_engine, iq.question_rank
    LIMIT 15;
    """
    
    result = db.session.execute(db.text(sample_sql))
    samples = result.fetchall()
    
    for row in samples:
        print(f"   {row.country} - {row.industry} - {row.chatbot_engine}: {row.question_text}")

def main():
    """Main execution function"""
    with app.app_context():
        # Execute comprehensive fix
        updated_count = update_all_questions_efficiently()
        
        # Validate results
        all_unique = validate_question_diversity()
        
        # Show samples
        sample_verification()
        
        print("=" * 60)
        if all_unique:
            print("✅ COMPREHENSIVE FIX COMPLETED SUCCESSFULLY!")
            print(f"Updated {updated_count} questions across ALL combinations")
        else:
            print("⚠️  Some combinations may still need attention")

if __name__ == "__main__":
    main()