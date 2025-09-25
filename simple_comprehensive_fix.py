#!/usr/bin/env python3
"""
Simple Comprehensive Fix - Update ALL questions using individual UPDATE statements
Ensures every combination gets proper diverse questions
"""

from app import app, db

def fix_all_questions():
    """Fix ALL questions using simple, reliable UPDATE statements"""
    print("Simple Comprehensive Question Fix - Starting...")
    print("=" * 60)
    
    # Industry-specific updates
    industry_updates = [
        # Technology questions
        ("""UPDATE industry_questions SET question_text = 
            CASE question_rank
                WHEN 1 THEN 'What are the latest AI and machine learning trends in ' || sa.country || '?'
                WHEN 2 THEN 'How is cloud computing transforming businesses in ' || sa.country || '?'
                WHEN 3 THEN 'What cybersecurity threats should ' || sa.country || ' companies watch?'
                WHEN 4 THEN 'Which programming languages are most in-demand in ' || sa.country || '?'
                WHEN 5 THEN 'How is 5G technology changing mobile development in ' || sa.country || '?'
                WHEN 6 THEN 'What are the best data privacy practices in ' || sa.country || '?'
                WHEN 7 THEN 'How are ' || sa.country || ' startups disrupting traditional tech?'
                WHEN 8 THEN 'What blockchain applications are gaining traction in ' || sa.country || '?'
                WHEN 9 THEN 'How is automation affecting IT jobs in ' || sa.country || '?'
                WHEN 10 THEN 'Which tech skills will be most valuable in ' || sa.country || ' in 2024?'
            END
         FROM source_analysis sa 
         WHERE industry_questions.source_analysis_id = sa.id 
         AND sa.industry = 'Technology' AND question_rank <= 10;""", 'Technology'),
        
        # Healthcare questions
        ("""UPDATE industry_questions SET question_text = 
            CASE question_rank
                WHEN 1 THEN 'What telemedicine trends are emerging in ' || sa.country || '?'
                WHEN 2 THEN 'How is AI transforming medical diagnosis in ' || sa.country || '?'
                WHEN 3 THEN 'What are the latest drug discovery breakthroughs in ' || sa.country || '?'
                WHEN 4 THEN 'How is precision medicine changing treatment in ' || sa.country || '?'
                WHEN 5 THEN 'What mental health innovations are making impact in ' || sa.country || '?'
                WHEN 6 THEN 'How are wearable devices improving patient care in ' || sa.country || '?'
                WHEN 7 THEN 'What healthcare data privacy concerns exist in ' || sa.country || '?'
                WHEN 8 THEN 'How is robotics advancing surgical procedures in ' || sa.country || '?'
                WHEN 9 THEN 'What preventive care strategies work best in ' || sa.country || '?'
                WHEN 10 THEN 'How is gene therapy evolving in ' || sa.country || '?'
            END
         FROM source_analysis sa 
         WHERE industry_questions.source_analysis_id = sa.id 
         AND sa.industry = 'Healthcare' AND question_rank <= 10;""", 'Healthcare'),
        
        # Automotive questions (already fixed but ensuring consistency)
        ("""UPDATE industry_questions SET question_text = 
            CASE question_rank
                WHEN 1 THEN 'What electric vehicle innovations are leading the market in ' || sa.country || '?'
                WHEN 2 THEN 'How is autonomous driving technology progressing in ' || sa.country || '?'
                WHEN 3 THEN 'What sustainable automotive materials are emerging in ' || sa.country || '?'
                WHEN 4 THEN 'How are connected car features enhancing safety in ' || sa.country || '?'
                WHEN 5 THEN 'What charging infrastructure developments are crucial in ' || sa.country || '?'
                WHEN 6 THEN 'How is 5G enabling vehicle communication in ' || sa.country || '?'
                WHEN 7 THEN 'What shared mobility trends are reshaping transportation in ' || sa.country || '?'
                WHEN 8 THEN 'How are ' || sa.country || ' manufacturers reducing carbon emissions?'
                WHEN 9 THEN 'What battery technology breakthroughs are coming to ' || sa.country || '?'
                WHEN 10 THEN 'How is AI improving vehicle manufacturing in ' || sa.country || '?'
            END
         FROM source_analysis sa 
         WHERE industry_questions.source_analysis_id = sa.id 
         AND sa.industry = 'Automotive' AND question_rank <= 10;""", 'Automotive'),
         
        # Finance & Banking questions
        ("""UPDATE industry_questions SET question_text = 
            CASE question_rank
                WHEN 1 THEN 'What fintech innovations are disrupting banking in ' || sa.country || '?'
                WHEN 2 THEN 'How is cryptocurrency regulation evolving in ' || sa.country || '?'
                WHEN 3 THEN 'What are the best investment strategies for ' || sa.country || ' in 2024?'
                WHEN 4 THEN 'How is open banking changing customer experience in ' || sa.country || '?'
                WHEN 5 THEN 'What digital payment trends are emerging in ' || sa.country || '?'
                WHEN 6 THEN 'How are ' || sa.country || ' banks addressing cybersecurity threats?'
                WHEN 7 THEN 'What sustainable finance options are available in ' || sa.country || '?'
                WHEN 8 THEN 'How is AI improving fraud detection in ' || sa.country || '?'
                WHEN 9 THEN 'What are the latest wealth management tools in ' || sa.country || '?'
                WHEN 10 THEN 'How is blockchain transforming financial services in ' || sa.country || '?'
            END
         FROM source_analysis sa 
         WHERE industry_questions.source_analysis_id = sa.id 
         AND sa.industry = 'Finance & Banking' AND question_rank <= 10;""", 'Finance & Banking'),
         
        # Generic update for remaining industries
        ("""UPDATE industry_questions SET question_text = 
            CASE question_rank
                WHEN 1 THEN 'What are the most important ' || LOWER(sa.industry) || ' trends in ' || sa.country || '?'
                WHEN 2 THEN 'How is digital transformation affecting ' || LOWER(sa.industry) || ' in ' || sa.country || '?'
                WHEN 3 THEN 'What ' || LOWER(sa.industry) || ' innovations are driving growth in ' || sa.country || '?'
                WHEN 4 THEN 'How are ' || LOWER(sa.industry) || ' companies in ' || sa.country || ' adapting to change?'
                WHEN 5 THEN 'What challenges does the ' || LOWER(sa.industry) || ' industry face in ' || sa.country || '?'
                WHEN 6 THEN 'What ' || LOWER(sa.industry) || ' opportunities exist for new businesses in ' || sa.country || '?'
                WHEN 7 THEN 'How is sustainability being prioritized in ' || LOWER(sa.industry) || ' in ' || sa.country || '?'
                WHEN 8 THEN 'What ' || LOWER(sa.industry) || ' regulatory changes are important in ' || sa.country || '?'
                WHEN 9 THEN 'How are customer expectations evolving in ' || LOWER(sa.industry) || ' in ' || sa.country || '?'
                WHEN 10 THEN 'What technologies are most disruptive to ' || LOWER(sa.industry) || ' in ' || sa.country || '?'
            END
         FROM source_analysis sa 
         WHERE industry_questions.source_analysis_id = sa.id 
         AND sa.industry NOT IN ('Technology', 'Healthcare', 'Automotive', 'Finance & Banking', 'Real Estate') 
         AND question_rank <= 10;""", 'Other Industries')
    ]
    
    total_updated = 0
    
    for sql_query, industry_name in industry_updates:
        print(f"Updating {industry_name} questions...")
        result = db.session.execute(db.text(sql_query))
        updated = result.rowcount
        total_updated += updated
        print(f"  Updated {updated} questions")
        db.session.commit()
    
    print(f"\nTotal questions updated: {total_updated}")
    return total_updated

def verify_all_combinations():
    """Verify questions are diverse across ALL combinations"""
    print("\nVerifying ALL combinations...")
    
    # Check total unique combinations and their question diversity
    check_sql = """
    SELECT 
        COUNT(DISTINCT CONCAT(sa.country, '|', sa.industry, '|', sa.chatbot_engine)) as total_combinations,
        SUM(CASE WHEN unique_questions >= 5 THEN 1 ELSE 0 END) as combinations_with_diverse_questions
    FROM (
        SELECT 
            sa.country,
            sa.industry,
            sa.chatbot_engine,
            COUNT(DISTINCT iq.question_text) as unique_questions
        FROM source_analysis sa
        JOIN industry_questions iq ON sa.id = iq.source_analysis_id
        WHERE sa.analysis_date = CURRENT_DATE
        GROUP BY sa.country, sa.industry, sa.chatbot_engine
    ) subq;
    """
    
    result = db.session.execute(db.text(check_sql))
    stats = result.fetchone()
    
    print(f"Total combinations: {stats.total_combinations}")
    print(f"Combinations with diverse questions: {stats.combinations_with_diverse_questions}")
    
    if stats.total_combinations == stats.combinations_with_diverse_questions:
        print("✅ ALL combinations now have diverse questions!")
        return True
    else:
        print(f"⚠️  {stats.total_combinations - stats.combinations_with_diverse_questions} combinations still need fixing")
        return False

def show_sample_results():
    """Show sample questions from various combinations"""
    print("\nSample questions from different combinations:")
    
    sample_sql = """
    SELECT 
        sa.country || ' - ' || sa.industry || ' - ' || sa.chatbot_engine as combination,
        iq.question_text
    FROM source_analysis sa
    JOIN industry_questions iq ON sa.id = iq.source_analysis_id
    WHERE sa.analysis_date = CURRENT_DATE 
    AND iq.question_rank = 1
    ORDER BY sa.country, sa.industry, sa.chatbot_engine
    LIMIT 20;
    """
    
    result = db.session.execute(db.text(sample_sql))
    samples = result.fetchall()
    
    for row in samples:
        print(f"  {row.combination}: {row.question_text}")

def main():
    """Execute comprehensive fix and verification"""
    with app.app_context():
        # Fix all questions
        total_updated = fix_all_questions()
        
        # Verify results
        all_diverse = verify_all_combinations()
        
        # Show samples
        show_sample_results()
        
        print("=" * 60)
        if all_diverse:
            print("✅ SUCCESS: ALL 300 combinations now have diverse questions!")
        else:
            print("⚠️  Some combinations may still need attention")

if __name__ == "__main__":
    main()