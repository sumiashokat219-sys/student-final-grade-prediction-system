from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import joblib
import pandas as pd
import traceback

# ---------------------------------------------------
# FASTAPI INITIALIZATION
# ---------------------------------------------------

app = FastAPI(
    title="Academic Final Grade Predictor",
    version="3.0.0"
)

# ---------------------------------------------------
# CORS CONFIGURATION
# ---------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------
# LOAD TRAINED MODEL FILES
# ---------------------------------------------------

try:
    model = joblib.load("student_grade_model.pkl")
    model_features = joblib.load("model_features.pkl")

    print("\n🚀 SUCCESS: Final Grade Analytics Engine Online!")
    print(f"✅ Features expected by ML model: {model_features}")

except Exception as e:
    print("\n❌ ERROR LOADING MODEL FILES")
    print(str(e))

# ---------------------------------------------------
# INPUT DATA STRUCTURE
# ---------------------------------------------------

class AnalyticsInput(BaseModel):
    attendance_percentage: float
    assignment_marks: float
    quiz_marks: float
    midterm_marks: float
    practical_marks: float
    theory_marks: float

# ---------------------------------------------------
# GRADE CALCULATION FUNCTION
# TOTAL MARKS = 64
# ---------------------------------------------------

def compute_letter_grade(score: float):

    if score >= 54:
        return ("A", "Excellent")

    elif score >= 45:
        return ("B", "Good Performance")

    elif score >= 35:
        return ("C", "Satisfactory")

    elif score >= 25:
        return ("D", "Marginal Pass")

    else:
        return ("F", "Academic Failure")

# ---------------------------------------------------
# PREDICTION API
# ---------------------------------------------------

@app.post("/predict")
def process_analytics(data: AnalyticsInput):

    print(f"\n📥 INCOMING REQUEST:")
    print(data)

    try:

        # Create dataframe from frontend input
        input_dict = {
            "attendance_percentage": [data.attendance_percentage],
            "assignment_marks": [data.assignment_marks],
            "quiz_marks": [data.quiz_marks],
            "midterm_marks": [data.midterm_marks],
            "practical_marks": [data.practical_marks],
            "theory_marks": [data.theory_marks]
        }

        input_df = pd.DataFrame(input_dict)

        # Match training feature order
        input_df = input_df.reindex(columns=model_features, fill_value=0)

        print("\n📊 INPUT DATAFRAME:")
        print(input_df)

        # Make prediction
        predicted_final_grade = float(model.predict(input_df)[0])

        # Limit prediction between 0 and 64
        predicted_final_grade = max(0, min(64, predicted_final_grade))

        # Grade calculation
        letter, status = compute_letter_grade(predicted_final_grade)

        # Pass/fail status
        is_passed = "PASS" if letter != "F" else "FAIL"

        # Final response
        response_payload = {
            "success": True,
            "metrics": {
                "final_score": round(predicted_final_grade, 1),
                "letter_grade": letter,
                "performance_tier": status,
                "status": is_passed
            }
        }

        print("\n📤 RESPONSE SENT:")
        print(response_payload)

        return response_payload

    except Exception as e:

        print("\n❌ ERROR INSIDE PREDICTION ENGINE")
        traceback.print_exc()

        return {
            "success": False,
            "error": str(e)
        }

# ---------------------------------------------------
# RUN SERVER
# ---------------------------------------------------

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )