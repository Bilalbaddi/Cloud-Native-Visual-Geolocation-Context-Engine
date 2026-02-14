from flask import Blueprint, render_template, request
from app.utils.image_handlers import process_image
from app.utils.celebrity_detector import TravelLocationDetector
from app.utils.qa_engine import QAEngine
import base64

main = Blueprint("main", __name__)

# Keeping variable names as requested
celebrity_detector = TravelLocationDetector()
qa_engine = QAEngine()

@main.route("/", methods=["GET", "POST"])
def index():
    place_info = ""
    place_name = ""  # Initialize this so it's not undefined
    result_img_data = ""
    user_question = ""
    answer = ""

    if request.method == "POST":
        # --- CASE 1: User Uploads an Image ---
        if "image" in request.files:
            image_file = request.files["image"]

            if image_file:
                # 1. Process the image first
                img_bytes, status_msg = process_image(image_file)

                # 2. CHECK if it was successful BEFORE sending to AI
                if img_bytes: 
                    # Success: Identify the place
                    place_info, place_name = celebrity_detector.identify(img_bytes)
                    result_img_data = base64.b64encode(img_bytes).decode()
                else:
                    # Failure: Show the error (e.g., "Invalid Image")
                    place_info = f"Error: {status_msg}"

        # --- CASE 2: User Asks a Question ---
        elif "question" in request.form:
            user_question = request.form["question"]

            # Retrieve hidden data from the form
            place_name = request.form.get("place_name", "Unknown")
            place_info = request.form.get("place_info", "")
            result_img_data = request.form.get("result_img_data", "")

            # Call the QA Engine
            answer = qa_engine.ask_about_celebrity(place_name, user_question)

    return render_template(
        "index.html",
        place_info=place_info,
        place_name=place_name,  # <--- CRITICAL: Must send this to HTML
        result_img_data=result_img_data,
        user_question=user_question,
        answer=answer
    )