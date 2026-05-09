"""
AI Resume Analyzer — Smart rule-based resume scoring engine.
Extracts text from PDF/DOCX files and evaluates against industry best practices.
"""

import re
import io
import PyPDF2
import docx


def extract_text_from_pdf(file_obj):
    """Extract text from a PDF file object."""
    text = ""
    try:
        reader = PyPDF2.PdfReader(io.BytesIO(file_obj.read()))
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception:
        pass
    return text.strip()


def extract_text_from_docx(file_obj):
    """Extract text from a DOCX file object."""
    text = ""
    try:
        doc = docx.Document(io.BytesIO(file_obj.read()))
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception:
        pass
    return text.strip()


def extract_text(uploaded_file):
    """Extract text from an uploaded file based on its extension."""
    name = uploaded_file.name.lower()
    uploaded_file.seek(0)
    if name.endswith('.pdf'):
        return extract_text_from_pdf(uploaded_file)
    elif name.endswith('.docx'):
        return extract_text_from_docx(uploaded_file)
    elif name.endswith('.doc'):
        return None  # .doc format not supported
    elif name.endswith('.txt'):
        return uploaded_file.read().decode('utf-8', errors='ignore')
    return None


# ── Scoring Criteria ──────────────────────────────────────────────

ESSENTIAL_SECTIONS = {
    'contact': {
        'patterns': [r'email', r'phone', r'mobile', r'contact', r'address', r'linkedin', r'github'],
        'weight': 10,
        'label': 'Contact Information',
        'tip': 'Include your email, phone number, LinkedIn profile, and location.',
    },
    'education': {
        'patterns': [r'education', r'academic', r'degree', r'university', r'college', r'bachelor', r'master', r'b\.?tech', r'b\.?e\.?', r'm\.?tech', r'bca', r'mca', r'bsc', r'msc', r'diploma'],
        'weight': 10,
        'label': 'Education',
        'tip': 'Add your educational background with degree names, institutions, and graduation year.',
    },
    'experience': {
        'patterns': [r'experience', r'work\s*history', r'employment', r'professional\s*experience', r'internship'],
        'weight': 12,
        'label': 'Work Experience / Internships',
        'tip': 'List your work experience or internships with company names, roles, and dates.',
    },
    'skills': {
        'patterns': [r'skill', r'technical\s*skill', r'technologies', r'proficien', r'competenc', r'tools', r'programming'],
        'weight': 12,
        'label': 'Skills / Technical Skills',
        'tip': 'Add a dedicated Skills section listing your technical and soft skills.',
    },
    'projects': {
        'patterns': [r'project', r'portfolio', r'personal\s*project', r'academic\s*project'],
        'weight': 8,
        'label': 'Projects',
        'tip': 'Include 2-3 relevant projects with descriptions, technologies used, and outcomes.',
    },
    'summary': {
        'patterns': [r'summary', r'objective', r'about\s*me', r'profile\s*summary', r'career\s*objective', r'professional\s*summary'],
        'weight': 8,
        'label': 'Professional Summary / Objective',
        'tip': 'Write a 2-3 line professional summary highlighting your key strengths and career goals.',
    },
}

BONUS_SECTIONS = {
    'certifications': {
        'patterns': [r'certificat', r'certified', r'credential', r'license'],
        'weight': 5,
        'label': 'Certifications',
        'tip': 'Add relevant certifications (e.g., AWS, Google, Coursera) to stand out.',
    },
    'achievements': {
        'patterns': [r'achieve', r'award', r'honor', r'recognition', r'accomplishment'],
        'weight': 4,
        'label': 'Achievements / Awards',
        'tip': 'Mention any awards, competition wins, or notable achievements.',
    },
    'languages': {
        'patterns': [r'language', r'english', r'hindi', r'spoken'],
        'weight': 3,
        'label': 'Languages',
        'tip': 'List languages you speak with proficiency levels.',
    },
    'hobbies': {
        'patterns': [r'hobby', r'hobbies', r'interest', r'extracurricular', r'volunteer'],
        'weight': 2,
        'label': 'Hobbies / Extracurriculars',
        'tip': 'Optionally add hobbies or volunteer work to show a well-rounded personality.',
    },
}

TECH_KEYWORDS = [
    'python', 'java', 'javascript', 'html', 'css', 'react', 'angular', 'vue',
    'node', 'django', 'flask', 'spring', 'sql', 'mysql', 'postgresql', 'mongodb',
    'docker', 'kubernetes', 'aws', 'azure', 'git', 'linux', 'rest', 'api',
    'machine learning', 'data science', 'deep learning', 'tensorflow', 'pytorch',
    'typescript', 'go', 'rust', 'c\\+\\+', 'c#', 'swift', 'kotlin',
    'flutter', 'react native', 'figma', 'photoshop', 'illustrator',
    'agile', 'scrum', 'jira', 'ci/cd', 'devops', 'excel', 'tableau', 'power bi',
]

ACTION_VERBS = [
    'developed', 'designed', 'built', 'created', 'implemented', 'managed',
    'led', 'analyzed', 'improved', 'optimized', 'launched', 'deployed',
    'collaborated', 'mentored', 'automated', 'integrated', 'delivered',
    'resolved', 'increased', 'reduced', 'achieved', 'coordinated',
    'engineered', 'architected', 'spearheaded', 'streamlined',
]

QUANTIFIABLE_PATTERNS = [
    r'\d+\s*%', r'\d+\s*percent',
    r'\$\s*\d+', r'₹\s*\d+',
    r'\d+\s*(?:users|clients|customers|employees|projects|team\s*members)',
    r'\d+x', r'\d+\s*(?:million|thousand|hundred|lakh|crore)',
]


def _check_section(text_lower, section_info):
    """Check if a section exists in the text."""
    for pattern in section_info['patterns']:
        if re.search(pattern, text_lower):
            return True
    return False


def analyze_resume(text):
    """
    Analyze resume text and return a score, breakdown, and improvement suggestions.
    Returns dict with: score, grade, breakdown, improvements, strengths
    """
    if not text or len(text.strip()) < 50:
        return {
            'score': 0,
            'grade': 'F',
            'grade_color': '#ef4444',
            'breakdown': [],
            'improvements': ['Your resume appears to be empty or too short. Please upload a valid resume.'],
            'strengths': [],
            'word_count': 0,
        }

    text_lower = text.lower()
    words = text.split()
    word_count = len(words)
    score = 0
    max_score = 0
    breakdown = []
    improvements = []
    strengths = []

    # ── 1. Essential Sections (60 pts max) ─────────────────────
    for key, info in ESSENTIAL_SECTIONS.items():
        max_score += info['weight']
        found = _check_section(text_lower, info)
        if found:
            score += info['weight']
            breakdown.append({'label': info['label'], 'found': True, 'points': info['weight'], 'max': info['weight']})
            strengths.append(f"✅ {info['label']} section detected.")
        else:
            breakdown.append({'label': info['label'], 'found': False, 'points': 0, 'max': info['weight']})
            improvements.append(f"**Add {info['label']}**: {info['tip']}")

    # ── 2. Bonus Sections (14 pts max) ─────────────────────────
    for key, info in BONUS_SECTIONS.items():
        max_score += info['weight']
        found = _check_section(text_lower, info)
        if found:
            score += info['weight']
            breakdown.append({'label': info['label'], 'found': True, 'points': info['weight'], 'max': info['weight']})
            strengths.append(f"✅ {info['label']} section found — great addition!")
        else:
            breakdown.append({'label': info['label'], 'found': False, 'points': 0, 'max': info['weight']})
            improvements.append(f"**Consider adding {info['label']}**: {info['tip']}")

    # ── 3. Length Check (8 pts) ────────────────────────────────
    max_score += 8
    if 200 <= word_count <= 800:
        score += 8
        strengths.append(f"✅ Good resume length ({word_count} words).")
        breakdown.append({'label': 'Resume Length', 'found': True, 'points': 8, 'max': 8})
    elif 100 <= word_count < 200:
        score += 4
        improvements.append("**Resume is a bit short**: Aim for 200–800 words for a 1-page resume. Add more detail to your experience and projects.")
        breakdown.append({'label': 'Resume Length', 'found': True, 'points': 4, 'max': 8})
    elif word_count > 800:
        score += 5
        improvements.append("**Resume may be too long**: Try to keep it concise (under 800 words for freshers, 2 pages max for experienced).")
        breakdown.append({'label': 'Resume Length', 'found': True, 'points': 5, 'max': 8})
    else:
        improvements.append("**Resume is too short**: Add more content — aim for at least 200 words.")
        breakdown.append({'label': 'Resume Length', 'found': False, 'points': 0, 'max': 8})

    # ── 4. Technical Keywords (8 pts) ──────────────────────────
    max_score += 8
    found_tech = []
    for kw in TECH_KEYWORDS:
        if re.search(r'\b' + kw + r'\b', text_lower):
            found_tech.append(kw.title())
    tech_count = len(found_tech)
    if tech_count >= 8:
        score += 8
        strengths.append(f"✅ Excellent technical keywords ({tech_count} found): {', '.join(found_tech[:10])}")
        breakdown.append({'label': 'Technical Keywords', 'found': True, 'points': 8, 'max': 8})
    elif tech_count >= 4:
        pts = 5
        score += pts
        strengths.append(f"✅ Good technical keywords ({tech_count} found): {', '.join(found_tech[:8])}")
        improvements.append("**Add more technical keywords**: Include specific technologies, tools, and frameworks relevant to your target role.")
        breakdown.append({'label': 'Technical Keywords', 'found': True, 'points': pts, 'max': 8})
    elif tech_count >= 1:
        pts = 2
        score += pts
        improvements.append(f"**Very few technical keywords found** ({tech_count}). Add specific tools, languages, and frameworks you know.")
        breakdown.append({'label': 'Technical Keywords', 'found': True, 'points': pts, 'max': 8})
    else:
        improvements.append("**No technical keywords detected**: List the tools, languages, and technologies you are proficient in.")
        breakdown.append({'label': 'Technical Keywords', 'found': False, 'points': 0, 'max': 8})

    # ── 5. Action Verbs (5 pts) ────────────────────────────────
    max_score += 5
    found_verbs = []
    for verb in ACTION_VERBS:
        if re.search(r'\b' + verb + r'\b', text_lower):
            found_verbs.append(verb.title())
    verb_count = len(found_verbs)
    if verb_count >= 5:
        score += 5
        strengths.append(f"✅ Strong action verbs used ({verb_count}): {', '.join(found_verbs[:6])}")
        breakdown.append({'label': 'Action Verbs', 'found': True, 'points': 5, 'max': 5})
    elif verb_count >= 2:
        score += 3
        improvements.append("**Use more action verbs**: Start bullet points with verbs like 'Developed', 'Designed', 'Built', 'Led', 'Improved'.")
        breakdown.append({'label': 'Action Verbs', 'found': True, 'points': 3, 'max': 5})
    else:
        improvements.append("**Use action verbs** to describe your experience: 'Developed a web app…', 'Led a team of…', 'Implemented CI/CD…'")
        breakdown.append({'label': 'Action Verbs', 'found': False, 'points': 0, 'max': 5})

    # ── 6. Quantifiable Results (5 pts) ────────────────────────
    max_score += 5
    has_numbers = False
    for pattern in QUANTIFIABLE_PATTERNS:
        if re.search(pattern, text_lower):
            has_numbers = True
            break
    if has_numbers:
        score += 5
        strengths.append("✅ Quantifiable metrics/results found — very impressive!")
        breakdown.append({'label': 'Quantifiable Results', 'found': True, 'points': 5, 'max': 5})
    else:
        improvements.append("**Add quantifiable results**: Use numbers like 'Increased sales by 20%', 'Managed a team of 5', 'Reduced load time by 40%'.")
        breakdown.append({'label': 'Quantifiable Results', 'found': False, 'points': 0, 'max': 5})

    # ── 7. Contact Details Check (5 pts) ───────────────────────
    max_score += 5
    has_email = bool(re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text))
    has_phone = bool(re.search(r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text))
    has_linkedin = bool(re.search(r'linkedin', text_lower))
    contact_pts = 0
    if has_email:
        contact_pts += 2
    else:
        improvements.append("**Add your email address**: Recruiters need a way to contact you directly.")
    if has_phone:
        contact_pts += 2
    else:
        improvements.append("**Add your phone number**: Include a professional phone number.")
    if has_linkedin:
        contact_pts += 1
    else:
        improvements.append("**Add LinkedIn profile link**: Most recruiters check LinkedIn — include your profile URL.")
    score += contact_pts
    breakdown.append({'label': 'Contact Details (Email/Phone/LinkedIn)', 'found': contact_pts >= 3, 'points': contact_pts, 'max': 5})
    if contact_pts >= 4:
        strengths.append("✅ Good contact information provided.")

    # ── Calculate final percentage ─────────────────────────────
    percentage = round((score / max_score) * 100) if max_score > 0 else 0
    percentage = min(percentage, 100)

    # Grade
    if percentage >= 85:
        grade, grade_color = 'A+', '#10b981'
    elif percentage >= 75:
        grade, grade_color = 'A', '#22c55e'
    elif percentage >= 65:
        grade, grade_color = 'B+', '#84cc16'
    elif percentage >= 55:
        grade, grade_color = 'B', '#eab308'
    elif percentage >= 45:
        grade, grade_color = 'C', '#f97316'
    elif percentage >= 30:
        grade, grade_color = 'D', '#ef4444'
    else:
        grade, grade_color = 'F', '#dc2626'

    return {
        'score': percentage,
        'grade': grade,
        'grade_color': grade_color,
        'breakdown': breakdown,
        'improvements': improvements[:12],  # Limit to top 12
        'strengths': strengths[:8],
        'word_count': word_count,
        'tech_keywords_found': found_tech[:15],
    }
