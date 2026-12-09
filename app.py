
from flask import Flask, render_template, request
import fitz
import re
from html import escape

app = Flask(__name__)

skills_list = [
    "Python",
    "Java",
    "HTML",
    "CSS",
    "JavaScript",
    "MySQL",
    "C",
    "C++",
    "Flask",
    "Machine Learning",
    "Data Analysis",
    "SQL"
]

job_roles = {
    "Software Developer": ["Python", "Java", "C", "C++", "SQL"],
    "Software Engineer": ["Python", "Java", "C", "C++", "SQL"],
    "Web Developer": ["HTML", "CSS", "JavaScript", "Python"],
    "Data Analyst": ["Python", "SQL", "MySQL", "Data Analysis"]
}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():

    if "resume" not in request.files:
        return "No file selected!"

    file = request.files["resume"]

    if file.filename == "":
        return "Please select a file!"

    job_role = request.form.get("job_role", "").strip().title()

    pdf = fitz.open(stream=file.read(), filetype="pdf")

    resume_text = ""

    for page in pdf:
        resume_text += page.get_text()

    pdf.close()

    matched_skills = []

    for skill in skills_list:
        if re.search(
            r'\b' + re.escape(skill) + r'\b',
            resume_text,
            re.IGNORECASE
        ):
            matched_skills.append(skill)

    required_skills = job_roles.get(job_role, [])

    matched_required = []

    for skill in required_skills:
        if skill in matched_skills:
            matched_required.append(skill)

    missing_skills = []

    for skill in required_skills:
        if skill not in matched_skills:
            missing_skills.append(skill)

    if len(required_skills) > 0:
        match_percentage = (
            len(matched_required) / len(required_skills)
        ) * 100
    else:
        match_percentage = 0

    skills_html = escape(", ".join(matched_skills))
    missing_html = escape(", ".join(missing_skills))
    resume_html = escape(resume_text)
    role_html = escape(job_role)

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Resume Analysis Results</title>

        <style>
            body {{
                font-family: Arial, sans-serif;
                background: #101827;
                color: white;
                padding: 40px;
            }}

            .container {{
                background: #1e293b;
                max-width: 650px;
                margin: auto;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 5px 20px rgba(0,0,0,0.3);
            }}

            h1, h2 {{
                color: #a78bfa;
            }}

            p {{
                color: #cbd5e1;
            }}

            .percentage {{
                font-size: 40px;
                color: #a78bfa;
                font-weight: bold;
            }}

            pre {{
                white-space: pre-wrap;
                overflow-wrap: anywhere;
                color: #cbd5e1;
            }}

            a {{
                display: inline-block;
                margin-top: 20px;
                color: white;
                background: #8b5cf6;
                padding: 12px 20px;
                border-radius: 8px;
                text-decoration: none;
            }}

            a:hover {{
                background: #7c3aed;
            }}
        </style>
    </head>

    <body>

        <div class="container">

            <h1>Resume Analysis Results</h1>

            <h2>Target Job Role</h2>
            <p>{role_html}</p>

            <h2>Skills Found</h2>
            <p>{skills_html}</p>

            <h2>Missing Skills</h2>
            <p>{missing_html}</p>

            <h2>Job Match</h2>
            <p class="percentage">
                {round(match_percentage, 2)}%
            </p>

            <h2>Extracted Text</h2>
            <pre>{resume_html}</pre>

            <a href="/">Analyze Another Resume</a>

        </div>

    </body>
    </html>
    """


if __name__ == "__main__":
    app.run(debug=True)