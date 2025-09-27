from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict
import pandas as pd

from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.models import Student, Course, Enrollment, Grade
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

try:
    from ml_models.recommendation_engine import RecommendationEngine
    from ml_models.predictive_models import PredictiveModels
    from ml_models.exam_comparison import ExamComparisonModel
except ImportError:
    # Fallback for when ML models are not available
    RecommendationEngine = None
    PredictiveModels = None
    ExamComparisonModel = None

router = APIRouter()

# Initialize ML models
recommendation_engine = RecommendationEngine() if RecommendationEngine else None
predictive_models = PredictiveModels() if PredictiveModels else None
exam_comparison = ExamComparisonModel() if ExamComparisonModel else None

@router.post("/train-recommendation-model")
async def train_recommendation_model(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Train recommendation models"""
    if current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    try:
        # Get data from database
        students_df = pd.read_sql("SELECT * FROM students", db.bind)
        courses_df = pd.read_sql("SELECT * FROM courses", db.bind)
        enrollments_df = pd.read_sql("SELECT * FROM enrollments", db.bind)
        grades_df = pd.read_sql("SELECT * FROM grades", db.bind)
        
        # Prepare data
        interactions = recommendation_engine.prepare_data(students_df, courses_df, enrollments_df, grades_df)
        
        # Train models
        recommendation_engine.train_collaborative_filtering(interactions)
        recommendation_engine.train_clustering_model()
        
        # Save models
        recommendation_engine.save_models()
        
        return {"message": "Recommendation models trained successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error training models: {str(e)}")

@router.get("/recommendations/{student_id}")
async def get_recommendations(
    student_id: int,
    n_recommendations: int = 5,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get course recommendations for a student"""
    
    # Students can only get their own recommendations
    if current_user["role"] == "student":
        student = db.query(Student).filter(Student.user_id == current_user["user"].id).first()
        if not student or student.id != student_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
    elif current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    try:
        # Load models if not already loaded
        if not recommendation_engine.load_models():
            raise HTTPException(status_code=400, detail="Models not trained yet")
        
        # Get collaborative filtering recommendations
        cf_recommendations = recommendation_engine.get_course_recommendations(student_id, n_recommendations)
        
        # Get cluster-based recommendations
        cluster_recommendations = recommendation_engine.get_cluster_based_recommendations(student_id, n_recommendations)
        
        return {
            "collaborative_filtering": cf_recommendations,
            "cluster_based": cluster_recommendations
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting recommendations: {str(e)}")

@router.post("/train-predictive-models")
async def train_predictive_models(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Train predictive models for grade prediction and at-risk identification"""
    if current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    try:
        # Get data from database
        students_df = pd.read_sql("SELECT * FROM students", db.bind)
        courses_df = pd.read_sql("SELECT * FROM courses", db.bind)
        enrollments_df = pd.read_sql("SELECT * FROM enrollments", db.bind)
        grades_df = pd.read_sql("SELECT * FROM grades", db.bind)
        
        # Train grade prediction model
        grade_data, grade_features = predictive_models.prepare_grade_prediction_data(
            students_df, courses_df, enrollments_df, grades_df
        )
        predictive_models.train_grade_prediction_model(grade_data, grade_features)
        
        # Train at-risk model
        at_risk_data, at_risk_features = predictive_models.prepare_at_risk_data(students_df, grades_df)
        predictive_models.train_at_risk_model(at_risk_data, at_risk_features)
        
        # Save models
        predictive_models.save_models()
        
        return {"message": "Predictive models trained successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error training models: {str(e)}")

@router.post("/predict-grade")
async def predict_grade(
    student_id: int,
    course_id: int,
    assignment_type: str,
    semester: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Predict grade for a student"""
    if current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    try:
        # Load models if not already loaded
        if not predictive_models.load_models():
            raise HTTPException(status_code=400, detail="Models not trained yet")
        
        # Get data for prediction
        students_df = pd.read_sql("SELECT * FROM students", db.bind)
        courses_df = pd.read_sql("SELECT * FROM courses", db.bind)
        enrollments_df = pd.read_sql("SELECT * FROM enrollments", db.bind)
        grades_df = pd.read_sql("SELECT * FROM grades", db.bind)
        
        # Prepare data
        data, _ = predictive_models.prepare_grade_prediction_data(
            students_df, courses_df, enrollments_df, grades_df
        )
        
        # Predict grade
        predicted_grade = predictive_models.predict_grade(
            student_id, course_id, assignment_type, semester, data
        )
        
        return {
            "student_id": student_id,
            "course_id": course_id,
            "predicted_grade": round(predicted_grade, 2)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error predicting grade: {str(e)}")

@router.get("/at-risk-students")
async def get_at_risk_students(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get list of at-risk students"""
    if current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    try:
        # Load models if not already loaded
        if not predictive_models.load_models():
            raise HTTPException(status_code=400, detail="Models not trained yet")
        
        # Get data
        students_df = pd.read_sql("SELECT * FROM students", db.bind)
        grades_df = pd.read_sql("SELECT * FROM grades", db.bind)
        
        # Identify at-risk students
        at_risk_students = predictive_models.identify_at_risk_students(students_df, grades_df)
        
        return {"at_risk_students": at_risk_students}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error identifying at-risk students: {str(e)}")

@router.post("/compare-exams")
async def compare_exams(
    exam1_questions: List[str],
    exam2_questions: List[str],
    current_user: dict = Depends(get_current_user)
):
    """Compare two exam papers"""
    if current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    try:
        # Load models if not already loaded
        if not exam_comparison.load_models():
            raise HTTPException(status_code=400, detail="Exam comparison models not trained yet")
        
        # Compare exams
        comparison_result = exam_comparison.compare_exam_papers(exam1_questions, exam2_questions)
        
        return comparison_result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error comparing exams: {str(e)}")

@router.post("/analyze-exam")
async def analyze_exam(
    exam_questions: List[str],
    course_name: str = "",
    current_user: dict = Depends(get_current_user)
):
    """Analyze a single exam paper"""
    if current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    try:
        # Load models if not already loaded
        if not exam_comparison.load_models():
            raise HTTPException(status_code=400, detail="Exam analysis models not trained yet")
        
        # Analyze exam
        analysis_result = exam_comparison.generate_exam_report(exam_questions, course_name)
        
        return analysis_result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing exam: {str(e)}")

@router.post("/train-exam-models")
async def train_exam_models(
    questions_data: List[Dict],
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Train exam comparison models with question bank"""
    if current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    try:
        # Convert to DataFrame
        questions_df = pd.DataFrame(questions_data)
        
        # Prepare and train models
        questions_df = exam_comparison.prepare_question_data(questions_df)
        exam_comparison.train_question_clustering(questions_df)
        
        # Save models
        exam_comparison.save_models()
        
        return {"message": "Exam comparison models trained successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error training exam models: {str(e)}")
