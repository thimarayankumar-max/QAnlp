import re
import random

STOP_WORDS = {
    "the", "is", "are", "was", "were", "and", "or", "in", "on", "at",
    "to", "for", "of", "a", "an", "with", "by", "this", "that", "it",
    "as", "from", "be", "can", "will", "which", "using", "used", "into",
    "because", "shall", "also", "only", "about", "there", "their", "they",
    "these", "those", "have", "has", "had", "been", "being", "page"
}

def clean_line(line):
    return re.sub(r"\s+", " ", line.strip())

def normalize_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def get_lines(text):
    lines = text.replace("\r", "\n").split("\n")
    clean = []

    for line in lines:
        line = clean_line(line)

        if not line:
            continue

        if line.lower().startswith("m2 solved problems"):
            continue

        clean.append(line)

    if not clean:
        clean = [clean_line(x) for x in re.split(r"(?<=[.!?])\s+", text) if clean_line(x)]

    return clean

def get_keywords(text):
    words = re.findall(r"\b[A-Za-z]{4,}\b", text)
    return [w for w in words if w.lower() not in STOP_WORDS]

def get_topic(text):
    keywords = get_keywords(text)

    if len(keywords) >= 5:
        return " ".join(keywords[:5])
    if len(keywords) >= 2:
        return " ".join(keywords[:2])
    if keywords:
        return keywords[0]

    return "given topic"

def is_math_content(text):
    lower = text.lower()
    symbols = ["=", "∫", "∂", "^", "²", "³", "Σ", "√", "dy/dx", "dx", "dy"]
    words = ["problem", "answer", "solution", "laplace", "fourier", "matrix", "determinant", "equation"]

    return any(s in text for s in symbols) or any(w in lower for w in words)

def extract_problem_answer_pairs(lines):
    pairs = []
    current_problem = ""
    current_solution = []
    current_answer = ""

    for line in lines:
        lower = line.lower()

        if lower.startswith("problem"):
            if current_problem:
                pairs.append({
                    "problem": current_problem,
                    "solution": "\n".join(current_solution),
                    "answer": current_answer
                })

            current_problem = line
            current_solution = []
            current_answer = ""

        elif lower.startswith("solution"):
            current_solution.append(line)

        elif lower.startswith("answer"):
            current_answer = line

        else:
            if current_problem:
                current_solution.append(line)

    if current_problem:
        pairs.append({
            "problem": current_problem,
            "solution": "\n".join(current_solution),
            "answer": current_answer
        })

    unique = []
    seen = set()

    for p in pairs:
        key = normalize_text(p["problem"] + p["answer"])
        if key not in seen:
            unique.append(p)
            seen.add(key)

    return unique

def make_math_question(pair):
    problem = pair["problem"]
    lower = problem.lower()

    if "dy/dx" in lower:
        return "Solve the given differential equation."
    if "laplace" in lower:
        return "Find the Laplace transform."
    if "fourier" in lower:
        return "Explain the Fourier series formula."
    if "matrix" in lower or "determinant" in lower:
        return "Find the determinant or matrix result."
    if "∫" in problem:
        return "Evaluate the given integral."

    return "Solve the given problem."

def make_math_answer(pair, mark_type):
    if mark_type == "2":
        return f"{pair['problem']}\n{pair['answer']}"

    answer = "Problem:\n" + pair["problem"]

    if pair["solution"]:
        answer += "\n\nSolution:\n" + pair["solution"]

    if pair["answer"]:
        answer += "\n\nFinal Answer:\n" + pair["answer"]

    return answer

def get_theory_items(lines):
    items = []

    for line in lines:
        if len(line.split()) >= 5 and not is_math_content(line):
            items.append(line)

    return items if items else lines

def pick_item(items, index):
    return items[index % len(items)]

def short_answer(sentence, topic):
    return (
        f"{sentence} "
        f"{topic} is important because it helps in understanding the main concept clearly."
    )

def medium_answer(sentence, topic):
    return f"""
Introduction:
{topic} is an important concept.

Explanation:
{sentence}

Working:
It works by taking input, processing the information, and producing useful output.

Advantages:
1. Saves time
2. Improves accuracy
3. Reduces manual work
4. Useful in real-time applications

Applications:
It is used in education, software systems, automation, and research.

Conclusion:
Thus, {topic} is useful in modern computer science and engineering applications.
"""

def long_answer(sentence, topic):
    return f"""
Introduction:
{sentence}

Meaning:
{topic} refers to an important concept that is used to solve practical problems.

Need:
It is needed to improve speed, accuracy, automation, and efficiency.

Working:
1. Input is collected.
2. Data is processed.
3. Important information is identified.
4. Result is generated.
5. Output is displayed to the user.

Advantages:
1. Easy to use
2. Saves time
3. Reduces human effort
4. Improves productivity
5. Supports automation

Applications:
1. Education
2. Web applications
3. Business systems
4. Research
5. Online learning platforms

Conclusion:
Thus, {topic} is useful in modern computer science and engineering applications.
"""

def extra_long_answer(sentence, topic):
    return f"""
Introduction:
{sentence}

Definition:
{topic} is an important topic in computer science and engineering.

Objectives:
1. To reduce manual work
2. To improve accuracy
3. To increase speed
4. To support automation

Architecture:
1. Input Module
2. Processing Module
3. Storage Module
4. Output Module

Working Principle:
1. User gives input.
2. System reads the input.
3. Input is cleaned and processed.
4. Important concepts are extracted.
5. Output is generated based on the selected operation.

Advantages:
1. Saves time
2. Improves accuracy
3. Reduces human effort
4. Easy to access
5. Useful for students and teachers

Disadvantages:
1. Accuracy depends on input quality
2. Large files may take more time
3. Scanned PDFs may not work properly

Applications:
1. Question paper generation
2. E-learning systems
3. Online exams
4. Research support
5. Educational tools

Conclusion:
Therefore, {topic} is an effective concept for developing useful engineering applications.
"""

def generate_math_questions(pairs, count, mark_type):
    questions = []
    seen = set()

    for pair in pairs:
        if len(questions) >= count:
            break

        key = normalize_text(pair["problem"] + pair["answer"])
        if key in seen:
            continue

        questions.append({
            "question": make_math_question(pair),
            "answer": make_math_answer(pair, mark_type)
        })

        seen.add(key)

    return questions

def generate_theory_questions(items, count, mark_type):
    questions = []
    seen = set()

    for i in range(len(items)):
        if len(questions) >= count:
            break

        sentence = pick_item(items, i)
        topic = get_topic(sentence)

        if mark_type == "2":
            q = f"What is {topic}?"
            a = short_answer(sentence, topic)

        elif mark_type == "8":
            q = f"Explain {topic} with suitable examples."
            a = medium_answer(sentence, topic)

        elif mark_type == "13":
            q = f"Discuss {topic} with applications."
            a = long_answer(sentence, topic)

        else:
            q = f"Explain {topic} in detail."
            a = extra_long_answer(sentence, topic)

        key = normalize_text(q)
        if key in seen:
            continue

        questions.append({
            "question": q,
            "answer": a
        })

        seen.add(key)

    return questions

def generate_two_mark(lines, count):
    pairs = extract_problem_answer_pairs(lines)

    if pairs:
        return generate_math_questions(pairs, count, "2")

    items = get_theory_items(lines)
    return generate_theory_questions(items, count, "2")

def generate_eight_mark(lines, count):
    pairs = extract_problem_answer_pairs(lines)

    if pairs:
        return generate_math_questions(pairs, count, "8")

    items = get_theory_items(lines)
    return generate_theory_questions(items, count, "8")

def generate_thirteen_mark(lines, count):
    pairs = extract_problem_answer_pairs(lines)

    if pairs:
        return generate_math_questions(pairs, count, "13")

    items = get_theory_items(lines)
    return generate_theory_questions(items, count, "13")

def generate_sixteen_mark(lines, count):
    pairs = extract_problem_answer_pairs(lines)

    if pairs:
        return generate_math_questions(pairs, count, "16")

    items = get_theory_items(lines)
    return generate_theory_questions(items, count, "16")

def generate_mcq(lines, count):
    keywords = []

    for line in lines:
        keywords.extend(get_keywords(line))

    keywords = list(set(keywords))

    if len(keywords) < 4:
        keywords = ["System", "Data", "Process", "Technology", "Software"]

    mcqs = []
    seen = set()

    for line in lines:
        if len(mcqs) >= count:
            break

        topic = get_topic(line)
        q = f"Choose the correct keyword related to: {topic}"

        if q in seen:
            continue

        correct_words = get_keywords(line)
        correct = correct_words[0] if correct_words else keywords[0]

        wrong = [w for w in keywords if w.lower() != correct.lower()]
        if len(wrong) < 3:
            wrong = ["System", "Data", "Process", "Technology"]

        options = random.sample(wrong, 3)
        options.append(correct)
        random.shuffle(options)

        mcqs.append({
            "question": q,
            "options": options,
            "answer": correct
        })

        seen.add(q)

    return mcqs

def generate_engineering_maths(count):
    base = [
        {
            "question": "Find determinant of matrix [[2,3],[1,4]]",
            "answer": "Determinant = (2×4) - (3×1) = 8 - 3 = 5"
        },
        {
            "question": "Find Eigen Values of matrix [[2,1],[1,2]]",
            "answer": "Eigen Values are 3 and 1"
        },
        {
            "question": "Evaluate ∫(x²+3x+2)dx",
            "answer": "x³/3 + 3x²/2 + 2x + C"
        },
        {
            "question": "Solve dy/dx + y = eˣ",
            "answer": "Using integrating factor method, solution can be obtained."
        },
        {
            "question": "Solve the system of equations: 2x + y = 10 and x - y = 2",
            "answer": "Adding both equations: 3x = 12, so x = 4. Then y = 2"
        }
    ]

    return base[:min(count, len(base))]

def generate_all_questions(text, counts):
    lines = get_lines(text)

    return {
        "two_mark": generate_two_mark(lines, counts["2"]),
        "eight_mark": generate_eight_mark(lines, counts["8"]),
        "thirteen_mark": generate_thirteen_mark(lines, counts["13"]),
        "sixteen_mark": generate_sixteen_mark(lines, counts["16"]),
        "mcq": generate_mcq(lines, counts["mcq"]),
        "maths": generate_engineering_maths(counts["maths"])
    }