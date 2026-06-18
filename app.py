from flask import Flask, render_template, request, Response
from file_processor import extract_text_from_file
from question_generator import generate_all_questions

app = Flask(__name__)

def calculate_default_counts(page_count):
    return {
        "2": page_count * 5,
        "8": max(1, (page_count // 2) * 2),
        "13": max(1, page_count // 2),
        "16": max(1, int(page_count / 2.5)),
        "mcq": page_count * 10,
        "maths": page_count * 5
    }

def make_download_text(result):
    text = "QUESTION AND ANSWER GENERATION USING NLP WITH FLASK\n\n"

    names = {
        "two_mark": "2 MARK QUESTIONS",
        "eight_mark": "8 MARK QUESTIONS",
        "thirteen_mark": "13 MARK QUESTIONS",
        "sixteen_mark": "16 MARK QUESTIONS",
        "mcq": "MCQ QUESTIONS",
        "maths": "EQUATION & PROBLEM"
    }

    for key, title in names.items():
        if result.get(key):
            text += "\n" + title + "\n"
            text += "=" * len(title) + "\n"

            for i, item in enumerate(result[key], start=1):
                text += f"\nQ{i}: {item['question']}\n"

                if key == "mcq":
                    for option in item["options"]:
                        text += f"- {option}\n"
                    text += f"Correct Answer: {item['answer']}\n"
                else:
                    text += f"Answer:\n{item['answer']}\n"

    return text

@app.route("/", methods=["GET", "POST"])
def home():
    result = {}
    text = ""
    error = ""
    question_type = ""
    question_count = ""
    page_count = 1
    download_text = ""

    if request.method == "POST":
        text = request.form.get("text", "")
        question_type = request.form.get("question_type", "")
        question_count = request.form.get("question_count", "").strip()
        uploaded_file = request.files.get("file")

        if uploaded_file and uploaded_file.filename != "":
            text, page_count = extract_text_from_file(uploaded_file)

        if text.strip() and not text.startswith("Error") and not text.startswith("Unsupported"):
            default_counts = calculate_default_counts(page_count)

            if question_count:
                count_value = int(question_count)
                counts = {
                    "2": count_value,
                    "8": count_value,
                    "13": count_value,
                    "16": count_value,
                    "mcq": count_value,
                    "maths": count_value
                }
            else:
                counts = default_counts

            all_result = generate_all_questions(text, counts)

            if question_type == "2":
                result = {"two_mark": all_result["two_mark"]}
            elif question_type == "8":
                result = {"eight_mark": all_result["eight_mark"]}
            elif question_type == "13":
                result = {"thirteen_mark": all_result["thirteen_mark"]}
            elif question_type == "16":
                result = {"sixteen_mark": all_result["sixteen_mark"]}
            elif question_type == "mcq":
                result = {"mcq": all_result["mcq"]}
            elif question_type == "maths":
                result = {"maths": all_result["maths"]}
            else:
                result = {
                    "two_mark": all_result["two_mark"],
                    "eight_mark": all_result["eight_mark"],
                    "thirteen_mark": all_result["thirteen_mark"],
                    "sixteen_mark": all_result["sixteen_mark"]
                }

            download_text = make_download_text(result)

        else:
            error = "Please enter text or upload PDF, DOCX, PPTX, or TXT file."

    return render_template(
        "index.html",
        result=result,
        text=text,
        error=error,
        question_type=question_type,
        question_count=question_count,
        download_text=download_text
    )

@app.route("/download", methods=["POST"])
def download():
    content = request.form.get("download_text", "")

    return Response(
        content,
        mimetype="text/plain",
        headers={
            "Content-Disposition": "attachment; filename=generated_questions.txt"
        }
    )

if __name__ == "__main__":
    app.run(debug=True)