import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
import joblib

# 1. READ EXCEL DATA
EXCEL_FILE = "student_grade_prediction.xlsx"
print(f"Reading data from {EXCEL_FILE}...")
df = pd.read_excel(EXCEL_FILE)
df = df.dropna(how='all', axis=1).dropna(how='all', axis=0)

# 2. CALCULATE THE ACTUAL CUMULATIVE FINAL GRADE FOR TRAINING
# This adds up all components to create a real baseline column for the AI to learn from
df['final_grade'] = (
    df['assignment_marks'] +
    df['quiz_marks'] +
    df['midterm_marks'] +
    df['practical_marks'] +
    df['theory_marks']
)

# 3. PREPARE THE DATA
# Drop ID, Name, and our target columnn
X = df.drop(columns=['student_id', 'student_name', 'final_grade'])
y = df['final_grade']

X_encoded = pd.get_dummies(X, drop_first=True)

# Split data
X_train, X_test, y_train, y_test = train_test_split(X_encoded, y, test_size=0.2, random_state=42)

# 4. TRAIN THE MACHINE LEARNING MODEL
print("\nTraining Random Forest model with actual theory marks included...")
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

accuracy = model.score(X_test, y_test)
print(f"🚀 Model Retrained successfully! Accuracy Score: {accuracy * 100:.2f}%")

# Save the newly configured model structures
joblib.dump(model, "student_grade_model.pkl")
joblib.dump(X_encoded.columns.tolist(), "model_features.pkl")
print("Saved new AI model files!")