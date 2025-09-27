import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_squared_error, accuracy_score, classification_report
from sklearn.cluster import KMeans
from imbalanced_learn.over_sampling import SMOTE
import pickle
import os
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

class PredictiveModels:
    def __init__(self):
        self.grade_predictor = None
        self.at_risk_classifier = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        
    def prepare_grade_prediction_data(self, students_df: pd.DataFrame, courses_df: pd.DataFrame, 
                                   enrollments_df: pd.DataFrame, grades_df: pd.DataFrame):
        """Prepare data for grade prediction"""
        
        # Merge all data
        data = grades_df.merge(students_df, left_on='student_id', right_on='id', how='left')
        data = data.merge(courses_df, left_on='course_id', right_on='id', how='left')
        data = data.merge(enrollments_df, on=['student_id', 'course_id'], how='left')
        
        # Feature engineering
        features = []
        
        # Student features
        student_features = ['gpa', 'year_of_study']
        for feature in student_features:
            if feature in data.columns:
                features.append(feature)
        
        # Course features
        course_features = ['credits']
        for feature in course_features:
            if feature in data.columns:
                features.append(feature)
        
        # Historical performance features
        student_avg_grades = grades_df.groupby('student_id')['percentage'].mean().reset_index()
        student_avg_grades.columns = ['student_id', 'avg_historical_grade']
        data = data.merge(student_avg_grades, on='student_id', how='left')
        features.append('avg_historical_grade')
        
        # Course difficulty (average grade in course)
        course_avg_grades = grades_df.groupby('course_id')['percentage'].mean().reset_index()
        course_avg_grades.columns = ['course_id', 'course_avg_grade']
        data = data.merge(course_avg_grades, on='course_id', how='left')
        features.append('course_avg_grade')
        
        # Assignment type encoding
        if 'assignment_type' in data.columns:
            le_assignment = LabelEncoder()
            data['assignment_type_encoded'] = le_assignment.fit_transform(data['assignment_type'])
            self.label_encoders['assignment_type'] = le_assignment
            features.append('assignment_type_encoded')
        
        # Semester encoding
        if 'semester' in data.columns:
            le_semester = LabelEncoder()
            data['semester_encoded'] = le_semester.fit_transform(data['semester'])
            self.label_encoders['semester'] = le_semester
            features.append('semester_encoded')
        
        # Fill missing values
        data[features] = data[features].fillna(data[features].mean())
        
        return data, features
    
    def train_grade_prediction_model(self, data: pd.DataFrame, features: List[str]):
        """Train grade prediction model"""
        
        X = data[features]
        y = data['percentage']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train Random Forest Regressor
        self.grade_predictor = RandomForestRegressor(
            n_estimators=100,
            random_state=42,
            max_depth=10,
            min_samples_split=5
        )
        
        self.grade_predictor.fit(X_train_scaled, y_train)
        
        # Evaluate model
        y_pred = self.grade_predictor.predict(X_test_scaled)
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        
        print(f"Grade Prediction RMSE: {rmse:.2f}")
        print(f"Grade Prediction R²: {self.grade_predictor.score(X_test_scaled, y_test):.3f}")
        
        return self.grade_predictor
    
    def prepare_at_risk_data(self, students_df: pd.DataFrame, grades_df: pd.DataFrame):
        """Prepare data for at-risk student identification"""
        
        # Calculate student performance metrics
        student_stats = grades_df.groupby('student_id').agg({
            'percentage': ['mean', 'std', 'min', 'count'],
            'score': 'sum'
        }).fillna(0)
        
        student_stats.columns = ['avg_grade', 'grade_std', 'min_grade', 'course_count', 'total_score']
        
        # Merge with student data
        data = students_df.merge(student_stats, left_on='id', right_on='student_id', how='left')
        data = data.fillna(0)
        
        # Define at-risk students (GPA < 2.0 or avg grade < 60%)
        data['is_at_risk'] = ((data['gpa'] < 2.0) | (data['avg_grade'] < 60)).astype(int)
        
        # Feature engineering
        features = ['gpa', 'year_of_study', 'avg_grade', 'grade_std', 'min_grade', 'course_count']
        
        # Add course load features
        data['course_load'] = data['course_count'] / data['year_of_study'].clip(lower=1)
        features.append('course_load')
        
        # Add performance trend (simplified)
        data['performance_trend'] = data['avg_grade'] - data['min_grade']
        features.append('performance_trend')
        
        return data, features
    
    def train_at_risk_model(self, data: pd.DataFrame, features: List[str]):
        """Train at-risk student identification model"""
        
        X = data[features]
        y = data['is_at_risk']
        
        # Handle class imbalance
        smote = SMOTE(random_state=42)
        X_resampled, y_resampled = smote.fit_resample(X, y)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_resampled, y_resampled, test_size=0.2, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train Random Forest Classifier
        self.at_risk_classifier = RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            max_depth=10,
            min_samples_split=5,
            class_weight='balanced'
        )
        
        self.at_risk_classifier.fit(X_train_scaled, y_train)
        
        # Evaluate model
        y_pred = self.at_risk_classifier.predict(X_test_scaled)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"At-Risk Classification Accuracy: {accuracy:.3f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred))
        
        return self.at_risk_classifier
    
    def predict_grade(self, student_id: int, course_id: int, assignment_type: str, 
                     semester: str, data: pd.DataFrame) -> float:
        """Predict grade for a student in a specific course"""
        
        if self.grade_predictor is None:
            raise ValueError("Grade prediction model not trained")
        
        # Get student and course data
        student_data = data[data['student_id'] == student_id].iloc[0]
        course_data = data[data['course_id'] == course_id].iloc[0]
        
        # Prepare features
        features = []
        
        # Student features
        features.extend([student_data['gpa'], student_data['year_of_study']])
        
        # Course features
        features.append(course_data['credits'])
        
        # Historical performance
        features.append(student_data['avg_historical_grade'])
        features.append(course_data['course_avg_grade'])
        
        # Encode categorical features
        if 'assignment_type' in self.label_encoders:
            features.append(self.label_encoders['assignment_type'].transform([assignment_type])[0])
        
        if 'semester' in self.label_encoders:
            features.append(self.label_encoders['semester'].transform([semester])[0])
        
        # Scale features and predict
        features_scaled = self.scaler.transform([features])
        predicted_grade = self.grade_predictor.predict(features_scaled)[0]
        
        return max(0, min(100, predicted_grade))  # Clamp between 0-100
    
    def identify_at_risk_students(self, students_df: pd.DataFrame, grades_df: pd.DataFrame) -> List[Dict]:
        """Identify at-risk students"""
        
        if self.at_risk_classifier is None:
            raise ValueError("At-risk classification model not trained")
        
        # Prepare data
        data, features = self.prepare_at_risk_data(students_df, grades_df)
        
        # Predict at-risk status
        X = data[features]
        X_scaled = self.scaler.transform(X)
        at_risk_probabilities = self.at_risk_classifier.predict_proba(X_scaled)[:, 1]
        
        # Get at-risk students
        at_risk_students = []
        for idx, row in data.iterrows():
            if at_risk_probabilities[idx] > 0.5:  # Threshold for at-risk
                at_risk_students.append({
                    'student_id': row['id'],
                    'student_name': f"{row['first_name']} {row['last_name']}",
                    'gpa': row['gpa'],
                    'avg_grade': row['avg_grade'],
                    'risk_probability': at_risk_probabilities[idx],
                    'recommendations': self._get_at_risk_recommendations(row)
                })
        
        # Sort by risk probability
        at_risk_students.sort(key=lambda x: x['risk_probability'], reverse=True)
        
        return at_risk_students
    
    def _get_at_risk_recommendations(self, student_data: pd.Series) -> List[str]:
        """Get recommendations for at-risk students"""
        recommendations = []
        
        if student_data['gpa'] < 2.0:
            recommendations.append("Consider academic counseling")
        
        if student_data['avg_grade'] < 60:
            recommendations.append("Attend tutoring sessions")
        
        if student_data['course_count'] > 5:
            recommendations.append("Consider reducing course load")
        
        if student_data['grade_std'] > 20:
            recommendations.append("Focus on consistent study habits")
        
        return recommendations
    
    def save_models(self, model_dir: str = "ml_models"):
        """Save trained models"""
        os.makedirs(model_dir, exist_ok=True)
        
        if self.grade_predictor:
            with open(os.path.join(model_dir, "grade_predictor.pkl"), "wb") as f:
                pickle.dump(self.grade_predictor, f)
        
        if self.at_risk_classifier:
            with open(os.path.join(model_dir, "at_risk_classifier.pkl"), "wb") as f:
                pickle.dump(self.at_risk_classifier, f)
        
        with open(os.path.join(model_dir, "predictive_scaler.pkl"), "wb") as f:
            pickle.dump(self.scaler, f)
        
        with open(os.path.join(model_dir, "label_encoders.pkl"), "wb") as f:
            pickle.dump(self.label_encoders, f)
    
    def load_models(self, model_dir: str = "ml_models"):
        """Load trained models"""
        try:
            with open(os.path.join(model_dir, "grade_predictor.pkl"), "rb") as f:
                self.grade_predictor = pickle.load(f)
            
            with open(os.path.join(model_dir, "at_risk_classifier.pkl"), "rb") as f:
                self.at_risk_classifier = pickle.load(f)
            
            with open(os.path.join(model_dir, "predictive_scaler.pkl"), "rb") as f:
                self.scaler = pickle.load(f)
            
            with open(os.path.join(model_dir, "label_encoders.pkl"), "rb") as f:
                self.label_encoders = pickle.load(f)
            
            return True
        except FileNotFoundError:
            return False
