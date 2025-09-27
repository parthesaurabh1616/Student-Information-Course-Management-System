import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
from surprise import Dataset, Reader, SVD
from surprise.model_selection import train_test_split
from surprise import accuracy
import pickle
import os
from typing import List, Dict, Tuple
import warnings
warnings.filterwarnings('ignore')

class RecommendationEngine:
    def __init__(self):
        self.collaborative_model = None
        self.clustering_model = None
        self.scaler = StandardScaler()
        self.student_features = None
        self.course_features = None
        
    def prepare_data(self, students_df: pd.DataFrame, courses_df: pd.DataFrame, 
                    enrollments_df: pd.DataFrame, grades_df: pd.DataFrame):
        """Prepare data for recommendation algorithms"""
        
        # Create student-course interaction matrix
        interactions = enrollments_df.merge(grades_df, on=['student_id', 'course_id'], how='left')
        interactions['rating'] = interactions['percentage'].fillna(0) / 100  # Normalize to 0-1
        
        # Student features for clustering
        student_stats = grades_df.groupby('student_id').agg({
            'percentage': ['mean', 'std', 'count'],
            'score': 'sum'
        }).fillna(0)
        
        student_stats.columns = ['avg_grade', 'grade_std', 'course_count', 'total_score']
        
        # Merge with student info
        self.student_features = students_df.merge(student_stats, left_on='id', right_on='student_id', how='left')
        self.student_features = self.student_features.fillna(0)
        
        # Course features
        course_stats = grades_df.groupby('course_id').agg({
            'percentage': ['mean', 'std', 'count'],
            'score': 'mean'
        }).fillna(0)
        
        course_stats.columns = ['avg_grade', 'grade_std', 'student_count', 'avg_score']
        
        self.course_features = courses_df.merge(course_stats, left_on='id', right_on='course_id', how='left')
        self.course_features = self.course_features.fillna(0)
        
        return interactions
    
    def train_collaborative_filtering(self, interactions_df: pd.DataFrame):
        """Train collaborative filtering model using SVD"""
        
        # Prepare data for Surprise library
        reader = Reader(rating_scale=(0, 1))
        data = Dataset.load_from_df(interactions_df[['student_id', 'course_id', 'rating']], reader)
        
        # Split data
        trainset, testset = train_test_split(data, test_size=0.2, random_state=42)
        
        # Train SVD model
        self.collaborative_model = SVD(n_factors=50, random_state=42)
        self.collaborative_model.fit(trainset)
        
        # Evaluate model
        predictions = self.collaborative_model.test(testset)
        rmse = accuracy.rmse(predictions)
        
        print(f"Collaborative Filtering RMSE: {rmse:.4f}")
        return self.collaborative_model
    
    def train_clustering_model(self):
        """Train clustering model for student segmentation"""
        
        # Prepare features for clustering
        features = self.student_features[['gpa', 'avg_grade', 'grade_std', 'course_count', 'year_of_study']].fillna(0)
        
        # Scale features
        features_scaled = self.scaler.fit_transform(features)
        
        # Train K-means clustering
        self.clustering_model = KMeans(n_clusters=4, random_state=42)
        clusters = self.clustering_model.fit_predict(features_scaled)
        
        # Add cluster labels
        self.student_features['cluster'] = clusters
        
        print("Student clustering completed:")
        print(self.student_features.groupby('cluster').agg({
            'gpa': 'mean',
            'avg_grade': 'mean',
            'course_count': 'mean'
        }))
        
        return self.clustering_model
    
    def get_course_recommendations(self, student_id: int, n_recommendations: int = 5) -> List[Dict]:
        """Get course recommendations for a student using collaborative filtering"""
        
        if self.collaborative_model is None:
            raise ValueError("Collaborative filtering model not trained")
        
        # Get student's cluster
        student_data = self.student_features[self.student_features['id'] == student_id]
        if student_data.empty:
            return []
        
        student_cluster = student_data['cluster'].iloc[0]
        
        # Get courses not yet taken by student
        taken_courses = self.student_features[self.student_features['id'] == student_id]['course_count'].iloc[0]
        
        # Predict ratings for all courses
        recommendations = []
        for _, course in self.course_features.iterrows():
            try:
                predicted_rating = self.collaborative_model.predict(student_id, course['id']).est
                recommendations.append({
                    'course_id': course['id'],
                    'course_code': course['course_code'],
                    'course_name': course['course_name'],
                    'predicted_rating': predicted_rating,
                    'credits': course['credits'],
                    'department': course['department']
                })
            except:
                continue
        
        # Sort by predicted rating and return top N
        recommendations.sort(key=lambda x: x['predicted_rating'], reverse=True)
        return recommendations[:n_recommendations]
    
    def get_cluster_based_recommendations(self, student_id: int, n_recommendations: int = 5) -> List[Dict]:
        """Get recommendations based on student cluster"""
        
        if self.clustering_model is None:
            raise ValueError("Clustering model not trained")
        
        # Get student's cluster
        student_data = self.student_features[self.student_features['id'] == student_id]
        if student_data.empty:
            return []
        
        student_cluster = student_data['cluster'].iloc[0]
        
        # Get similar students in the same cluster
        cluster_students = self.student_features[self.student_features['cluster'] == student_cluster]
        
        # Find popular courses in this cluster
        cluster_courses = []
        for _, student in cluster_students.iterrows():
            # Get courses taken by similar students
            student_courses = self.course_features[self.course_features['student_count'] > 0]
            cluster_courses.extend(student_courses.to_dict('records'))
        
        # Count course popularity in cluster
        course_popularity = {}
        for course in cluster_courses:
            course_id = course['course_id']
            if course_id in course_popularity:
                course_popularity[course_id] += 1
            else:
                course_popularity[course_id] = 1
        
        # Sort by popularity
        sorted_courses = sorted(course_popularity.items(), key=lambda x: x[1], reverse=True)
        
        recommendations = []
        for course_id, popularity in sorted_courses[:n_recommendations]:
            course_info = self.course_features[self.course_features['course_id'] == course_id].iloc[0]
            recommendations.append({
                'course_id': course_id,
                'course_code': course_info['course_code'],
                'course_name': course_info['course_name'],
                'popularity_score': popularity,
                'credits': course_info['credits'],
                'department': course_info['department']
            })
        
        return recommendations
    
    def save_models(self, model_dir: str = "ml_models"):
        """Save trained models"""
        os.makedirs(model_dir, exist_ok=True)
        
        if self.collaborative_model:
            with open(os.path.join(model_dir, "collaborative_model.pkl"), "wb") as f:
                pickle.dump(self.collaborative_model, f)
        
        if self.clustering_model:
            with open(os.path.join(model_dir, "clustering_model.pkl"), "wb") as f:
                pickle.dump(self.clustering_model, f)
        
        with open(os.path.join(model_dir, "scaler.pkl"), "wb") as f:
            pickle.dump(self.scaler, f)
        
        # Save features
        self.student_features.to_pickle(os.path.join(model_dir, "student_features.pkl"))
        self.course_features.to_pickle(os.path.join(model_dir, "course_features.pkl"))
    
    def load_models(self, model_dir: str = "ml_models"):
        """Load trained models"""
        try:
            with open(os.path.join(model_dir, "collaborative_model.pkl"), "rb") as f:
                self.collaborative_model = pickle.load(f)
            
            with open(os.path.join(model_dir, "clustering_model.pkl"), "rb") as f:
                self.clustering_model = pickle.load(f)
            
            with open(os.path.join(model_dir, "scaler.pkl"), "rb") as f:
                self.scaler = pickle.load(f)
            
            self.student_features = pd.read_pickle(os.path.join(model_dir, "student_features.pkl"))
            self.course_features = pd.read_pickle(os.path.join(model_dir, "course_features.pkl"))
            
            return True
        except FileNotFoundError:
            return False
