"""
===========================================
 AROGYA AI — Sample Healthcare Knowledge
===========================================
This script creates a sample healthcare knowledge PDF
that can be placed in data/healthcare_knowledge/ for
the RAG system to process.

Run this script ONCE to generate the sample PDF.

In production, replace with real medical PDFs from
reliable sources such as MedlinePlus or PubMed.
"""

import os

KNOWLEDGE_DIR = os.path.join(os.path.dirname(__file__), "data", "healthcare_knowledge")
os.makedirs(KNOWLEDGE_DIR, exist_ok=True)

SAMPLE_CONTENT = """
AROGYA AI — HEALTHCARE KNOWLEDGE BASE
(Sample Medical Information for Educational Use)
========================================

SECTION 1: COMMON SYMPTOMS AND CONDITIONS
------------------------------------------

HEADACHES
Headaches are one of the most common health complaints. Types include tension headaches,
migraines, and cluster headaches.

Common causes of headaches include:
- Stress and tension
- Dehydration
- Lack of sleep or poor sleep quality
- Eye strain (especially from prolonged screen use)
- Caffeine withdrawal
- Sinus congestion or infection
- Hormonal changes
- Poor posture

Warning signs that require immediate medical attention:
- Sudden, severe headache (thunderclap headache)
- Headache accompanied by fever, stiff neck, confusion, seizures, or vision changes
- Headache after a head injury
- Headache that worsens over days
- Headache with weakness, numbness, or difficulty speaking

General management:
- Stay hydrated (aim for 8 glasses of water per day)
- Maintain regular sleep patterns (7-9 hours for adults)
- Manage stress through relaxation techniques
- Take breaks from screen time (20-20-20 rule)
- Over-the-counter pain relievers may provide temporary relief
- Consult a healthcare provider for persistent or severe headaches


FATIGUE
Persistent tiredness or fatigue can have many causes:
- Insufficient sleep
- Poor nutrition
- Dehydration
- Stress and anxiety
- Depression
- Anemia (iron deficiency)
- Thyroid disorders
- Diabetes
- Sleep apnea
- Chronic fatigue syndrome

When to seek medical advice for fatigue:
- Fatigue lasting more than 2 weeks despite adequate rest
- Fatigue accompanied by unexplained weight loss
- Fatigue with fever, night sweats, or swollen lymph nodes
- Extreme fatigue that prevents daily activities

SECTION 2: MEDICATION SAFETY
-----------------------------

GENERAL MEDICATION SAFETY GUIDELINES:
- Always follow prescribed dosage instructions
- Do not share prescription medications
- Store medications as directed (temperature, light exposure)
- Check expiration dates regularly
- Inform your healthcare provider about all medications you take
- Be aware of potential drug interactions
- Do not stop prescribed medications without consulting your doctor

COMMON OVER-THE-COUNTER MEDICATIONS:

Paracetamol (Acetaminophen):
- Used for pain relief and fever reduction
- Maximum daily dose: 4000mg for adults (consult package instructions)
- Avoid with alcohol consumption
- Excessive use can cause liver damage

Ibuprofen:
- Non-steroidal anti-inflammatory drug (NSAID)
- Used for pain, fever, and inflammation
- Take with food to reduce stomach irritation
- Not recommended for those with stomach ulcers or kidney problems
- Consult doctor if taking blood thinners

SECTION 3: NUTRITION AND WELLNESS
-----------------------------------

BALANCED NUTRITION:
- Eat a variety of fruits and vegetables (aim for 5+ servings daily)
- Choose whole grains over refined grains
- Include lean proteins (fish, poultry, legumes, nuts)
- Limit processed foods, added sugars, and excessive salt
- Stay hydrated with water as the primary beverage

IMPORTANT NUTRIENTS:
- Iron: Found in red meat, spinach, legumes. Deficiency causes anemia and fatigue.
- Vitamin D: Sunlight exposure, fortified foods, fatty fish. Important for bone health.
- Vitamin B12: Found in animal products. Deficiency causes fatigue and neurological symptoms.
- Calcium: Dairy products, leafy greens, fortified foods. Essential for bone health.
- Omega-3 fatty acids: Fatty fish, walnuts, flaxseed. Important for heart and brain health.

SECTION 4: PHYSICAL ACTIVITY
------------------------------

RECOMMENDED PHYSICAL ACTIVITY (Adults):
- At least 150 minutes of moderate-intensity aerobic activity per week
  OR 75 minutes of vigorous-intensity activity per week
- Muscle-strengthening activities on 2 or more days per week
- Reduce sedentary time; break up long periods of sitting

BENEFITS OF REGULAR EXERCISE:
- Reduces risk of cardiovascular disease
- Helps maintain healthy weight
- Improves mental health and reduces anxiety/depression
- Strengthens bones and muscles
- Improves sleep quality
- Boosts immune function

WALKING GUIDELINES:
- 7,000-10,000 steps per day is associated with health benefits
- Even 4,000-5,000 steps daily provides significant benefits compared to sedentary lifestyle
- Gradually increase step count to avoid injury

SECTION 5: SLEEP HEALTH
-------------------------

RECOMMENDED SLEEP DURATION:
- Adults (18-64): 7-9 hours per night
- Older adults (65+): 7-8 hours per night
- Teenagers (14-17): 8-10 hours per night

SLEEP HYGIENE TIPS:
- Maintain a consistent sleep schedule
- Create a dark, quiet, cool sleeping environment
- Avoid screens 30-60 minutes before bed
- Limit caffeine intake, especially after noon
- Avoid large meals close to bedtime
- Regular physical activity (but not close to bedtime)

EFFECTS OF POOR SLEEP:
- Impaired cognitive function and concentration
- Increased risk of obesity and diabetes
- Weakened immune system
- Higher risk of cardiovascular disease
- Increased risk of anxiety and depression
- Impaired athletic performance

SECTION 6: HEART HEALTH
-------------------------

NORMAL VITAL SIGNS (Adults):
- Resting heart rate: 60-100 beats per minute
- Blood pressure: Less than 120/80 mmHg (normal)
  - Elevated: 120-129 / less than 80
  - High (Stage 1): 130-139 / 80-89
  - High (Stage 2): 140+ / 90+
  - Crisis: 180+ / 120+

RISK FACTORS FOR CARDIOVASCULAR DISEASE:
- High blood pressure
- High cholesterol
- Smoking
- Diabetes
- Obesity
- Physical inactivity
- Family history
- Unhealthy diet
- Excessive alcohol consumption

PREVENTION:
- Regular blood pressure monitoring
- Heart-healthy diet (fruits, vegetables, whole grains, lean proteins)
- Regular physical activity
- Maintaining healthy weight
- Not smoking
- Limiting alcohol
- Managing stress
- Regular health check-ups

SECTION 7: DIABETES AWARENESS
-------------------------------

TYPES:
- Type 1: Autoimmune condition; body does not produce insulin
- Type 2: Body does not use insulin effectively; most common type
- Gestational: Develops during pregnancy

RISK FACTORS FOR TYPE 2 DIABETES:
- Overweight or obesity
- Physical inactivity
- Family history
- Age (45+)
- High blood pressure
- Abnormal cholesterol levels

WARNING SIGNS:
- Increased thirst and frequent urination
- Unexplained weight loss
- Fatigue
- Blurred vision
- Slow-healing wounds
- Frequent infections

PREVENTION AND MANAGEMENT:
- Maintain healthy weight
- Regular physical activity
- Balanced diet with limited sugar and refined carbs
- Regular blood sugar monitoring (if diagnosed)
- Take prescribed medications as directed
- Regular check-ups with healthcare provider

SECTION 8: MENTAL HEALTH
--------------------------

COMMON MENTAL HEALTH CONDITIONS:
- Anxiety disorders
- Depression
- Stress-related conditions
- Sleep disorders

WHEN TO SEEK HELP:
- Persistent feelings of sadness or hopelessness lasting more than 2 weeks
- Excessive worry that interferes with daily activities
- Significant changes in sleep or appetite
- Withdrawal from social activities
- Difficulty concentrating or making decisions
- Thoughts of self-harm or suicide (seek immediate help)

SELF-CARE STRATEGIES:
- Regular physical activity
- Adequate sleep
- Social connection
- Mindfulness and relaxation techniques
- Limiting alcohol and avoiding substances
- Setting realistic goals
- Seeking professional support when needed

EMERGENCY CONTACTS:
- In case of medical emergency, call your local emergency number immediately.
- Mental health crisis helplines are available 24/7 in most regions.

========================================
DISCLAIMER:
This document contains general health information for educational purposes only.
It is NOT a substitute for professional medical advice, diagnosis, or treatment.
Always seek the advice of a qualified healthcare provider with any questions
regarding a medical condition.
========================================
"""

# Write as a text file that can be converted to PDF
# For RAG purposes, we'll save it as a text file and process it
txt_path = os.path.join(KNOWLEDGE_DIR, "healthcare_knowledge_base.txt")
with open(txt_path, "w", encoding="utf-8") as f:
    f.write(SAMPLE_CONTENT)

print(f"Sample healthcare knowledge created at: {txt_path}")
print("NOTE: For RAG, place actual PDF files in data/healthcare_knowledge/")
print("      The RAGService will process all PDFs in that directory.")

# Also try to create a simple PDF using reportlab if available
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import inch

    pdf_path = os.path.join(KNOWLEDGE_DIR, "healthcare_knowledge_base.pdf")
    doc = SimpleDocTemplate(pdf_path, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    for line in SAMPLE_CONTENT.strip().split("\n"):
        line = line.strip()
        if not line:
            story.append(Spacer(1, 0.1 * inch))
        elif line.startswith("SECTION") or line.startswith("AROGYA"):
            story.append(Paragraph(line, styles["Heading1"]))
        elif line.startswith("---") or line.startswith("==="):
            continue
        else:
            # Escape special characters for reportlab
            safe_line = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            story.append(Paragraph(safe_line, styles["Normal"]))

    doc.build(story)
    print(f"PDF created at: {pdf_path}")
except ImportError:
    print("reportlab not installed. PDF not created.")
    print("You can install it with: pip install reportlab")
    print("Or place your own healthcare PDFs in data/healthcare_knowledge/")
