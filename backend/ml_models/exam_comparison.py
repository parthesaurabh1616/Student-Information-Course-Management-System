import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.cluster import KMeans
import re
import pickle
import os
from typing import List, Dict, Tuple
import warnings
warnings.filterwarnings('ignore')

class ExamComparisonModel:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        self.clustering_model = None
        self.question_bank = None
        
    def preprocess_text(self, text: str) -> str:
        """Preprocess text for analysis"""
        if not text:
            return ""
        
        # Remove special characters and normalize
        text = re.sub(r'[^\w\s]', ' ', text.lower())
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def prepare_question_data(self, questions_df: pd.DataFrame):
        """Prepare question data for analysis"""
        
        # Preprocess questions
        questions_df['processed_text'] = questions_df['question_text'].apply(self.preprocess_text)
        
        # Create question features
        questions_df['word_count'] = questions_df['processed_text'].apply(lambda x: len(x.split()))
        questions_df['char_count'] = questions_df['processed_text'].apply(len)
        
        # Extract topics/keywords
        questions_df['topics'] = questions_df['processed_text'].apply(self._extract_topics)
        
        return questions_df
    
    def _extract_topics(self, text: str) -> List[str]:
        """Extract key topics from text"""
        # Simple keyword extraction (can be enhanced with NLP libraries)
        words = text.split()
        # Filter out common words and keep meaningful terms
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        topics = [word for word in words if len(word) > 3 and word not in stop_words]
        return topics[:10]  # Keep top 10 topics
    
    def train_question_clustering(self, questions_df: pd.DataFrame):
        """Train clustering model for question similarity"""
        
        # Vectorize questions
        question_vectors = self.vectorizer.fit_transform(questions_df['processed_text'])
        
        # Train clustering model
        self.clustering_model = KMeans(n_clusters=10, random_state=42)
        clusters = self.clustering_model.fit_predict(question_vectors)
        
        questions_df['cluster'] = clusters
        
        # Store question bank
        self.question_bank = questions_df
        
        print(f"Question clustering completed with {len(set(clusters))} clusters")
        
        return self.clustering_model
    
    def compare_exam_papers(self, exam1_questions: List[str], exam2_questions: List[str]) -> Dict:
        """Compare two exam papers"""
        
        if self.vectorizer is None or self.clustering_model is None:
            raise ValueError("Models not trained")
        
        # Preprocess questions
        exam1_processed = [self.preprocess_text(q) for q in exam1_questions]
        exam2_processed = [self.preprocess_text(q) for q in exam2_questions]
        
        # Vectorize questions
        exam1_vectors = self.vectorizer.transform(exam1_processed)
        exam2_vectors = self.vectorizer.transform(exam2_processed)
        
        # Calculate similarities
        similarities = cosine_similarity(exam1_vectors, exam2_vectors)
        
        # Find most similar questions
        similar_pairs = []
        for i, exam1_q in enumerate(exam1_questions):
            for j, exam2_q in enumerate(exam2_questions):
                similarity = similarities[i][j]
                if similarity > 0.3:  # Threshold for similarity
                    similar_pairs.append({
                        'exam1_question': exam1_q,
                        'exam2_question': exam2_q,
                        'similarity_score': similarity
                    })
        
        # Sort by similarity
        similar_pairs.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        # Calculate overall exam similarity
        overall_similarity = np.mean(similarities)
        
        # Analyze difficulty levels
        exam1_difficulty = self._analyze_difficulty(exam1_processed)
        exam2_difficulty = self._analyze_difficulty(exam2_processed)
        
        # Analyze topic coverage
        exam1_topics = self._analyze_topics(exam1_processed)
        exam2_topics = self._analyze_topics(exam2_processed)
        
        return {
            'overall_similarity': overall_similarity,
            'similar_questions': similar_pairs[:10],  # Top 10 similar questions
            'exam1_difficulty': exam1_difficulty,
            'exam2_difficulty': exam2_difficulty,
            'exam1_topics': exam1_topics,
            'exam2_topics': exam2_topics,
            'topic_overlap': self._calculate_topic_overlap(exam1_topics, exam2_topics)
        }
    
    def _analyze_difficulty(self, questions: List[str]) -> Dict:
        """Analyze difficulty level of questions"""
        
        difficulty_metrics = {
            'avg_word_count': np.mean([len(q.split()) for q in questions]),
            'avg_char_count': np.mean([len(q) for q in questions]),
            'complexity_score': 0
        }
        
        # Simple complexity scoring
        for question in questions:
            complexity = 0
            # Longer questions are generally more complex
            complexity += len(question.split()) * 0.1
            # Questions with multiple clauses
            complexity += question.count(',') * 0.5
            complexity += question.count(';') * 1.0
            # Questions with technical terms
            technical_terms = ['analyze', 'evaluate', 'compare', 'contrast', 'explain', 'describe']
            complexity += sum(1 for term in technical_terms if term in question.lower()) * 0.5
            
            difficulty_metrics['complexity_score'] += complexity
        
        difficulty_metrics['complexity_score'] /= len(questions)
        
        return difficulty_metrics
    
    def _analyze_topics(self, questions: List[str]) -> Dict:
        """Analyze topics covered in questions"""
        
        all_topics = []
        for question in questions:
            topics = self._extract_topics(question)
            all_topics.extend(topics)
        
        # Count topic frequency
        topic_counts = {}
        for topic in all_topics:
            topic_counts[topic] = topic_counts.get(topic, 0) + 1
        
        # Sort by frequency
        sorted_topics = sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)
        
        return {
            'top_topics': sorted_topics[:10],
            'total_unique_topics': len(set(all_topics)),
            'topic_distribution': topic_counts
        }
    
    def _calculate_topic_overlap(self, topics1: Dict, topics2: Dict) -> float:
        """Calculate topic overlap between two exams"""
        
        topics1_set = set([topic for topic, _ in topics1['top_topics']])
        topics2_set = set([topic for topic, _ in topics2['top_topics']])
        
        if not topics1_set or not topics2_set:
            return 0.0
        
        intersection = topics1_set.intersection(topics2_set)
        union = topics1_set.union(topics2_set)
        
        return len(intersection) / len(union) if union else 0.0
    
    def find_similar_questions(self, question: str, threshold: float = 0.5) -> List[Dict]:
        """Find similar questions in the question bank"""
        
        if self.question_bank is None:
            raise ValueError("Question bank not loaded")
        
        # Preprocess input question
        processed_question = self.preprocess_text(question)
        
        # Vectorize
        question_vector = self.vectorizer.transform([processed_question])
        
        # Calculate similarities with question bank
        similarities = cosine_similarity(question_vector, self.vectorizer.transform(self.question_bank['processed_text']))
        
        # Find similar questions
        similar_questions = []
        for idx, similarity in enumerate(similarities[0]):
            if similarity > threshold:
                similar_questions.append({
                    'question': self.question_bank.iloc[idx]['question_text'],
                    'similarity_score': similarity,
                    'cluster': self.question_bank.iloc[idx]['cluster'],
                    'topics': self.question_bank.iloc[idx]['topics']
                })
        
        # Sort by similarity
        similar_questions.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        return similar_questions
    
    def generate_exam_report(self, exam_questions: List[str], course_name: str = "") -> Dict:
        """Generate comprehensive exam analysis report"""
        
        processed_questions = [self.preprocess_text(q) for q in exam_questions]
        
        # Analyze exam characteristics
        difficulty = self._analyze_difficulty(processed_questions)
        topics = self._analyze_topics(processed_questions)
        
        # Calculate question diversity
        question_vectors = self.vectorizer.transform(processed_questions)
        similarities = cosine_similarity(question_vectors)
        
        # Remove diagonal (self-similarity)
        np.fill_diagonal(similarities, 0)
        avg_similarity = np.mean(similarities)
        diversity_score = 1 - avg_similarity
        
        # Analyze question length distribution
        word_counts = [len(q.split()) for q in processed_questions]
        
        return {
            'course_name': course_name,
            'total_questions': len(exam_questions),
            'difficulty_analysis': difficulty,
            'topic_coverage': topics,
            'diversity_score': diversity_score,
            'question_length_stats': {
                'min_words': min(word_counts),
                'max_words': max(word_counts),
                'avg_words': np.mean(word_counts),
                'std_words': np.std(word_counts)
            },
            'recommendations': self._generate_exam_recommendations(difficulty, topics, diversity_score)
        }
    
    def _generate_exam_recommendations(self, difficulty: Dict, topics: Dict, diversity: float) -> List[str]:
        """Generate recommendations for exam improvement"""
        
        recommendations = []
        
        # Difficulty recommendations
        if difficulty['complexity_score'] < 2.0:
            recommendations.append("Consider adding more complex questions to test higher-order thinking")
        elif difficulty['complexity_score'] > 4.0:
            recommendations.append("Consider simplifying some questions for better accessibility")
        
        # Topic coverage recommendations
        if topics['total_unique_topics'] < 5:
            recommendations.append("Expand topic coverage to ensure comprehensive assessment")
        
        # Diversity recommendations
        if diversity < 0.3:
            recommendations.append("Increase question diversity to avoid redundancy")
        
        # Length recommendations
        if difficulty['avg_word_count'] < 10:
            recommendations.append("Consider adding more detailed questions")
        elif difficulty['avg_word_count'] > 30:
            recommendations.append("Consider breaking down very long questions")
        
        return recommendations
    
    def save_models(self, model_dir: str = "ml_models"):
        """Save trained models"""
        os.makedirs(model_dir, exist_ok=True)
        
        if self.vectorizer:
            with open(os.path.join(model_dir, "exam_vectorizer.pkl"), "wb") as f:
                pickle.dump(self.vectorizer, f)
        
        if self.clustering_model:
            with open(os.path.join(model_dir, "exam_clustering.pkl"), "wb") as f:
                pickle.dump(self.clustering_model, f)
        
        if self.question_bank is not None:
            self.question_bank.to_pickle(os.path.join(model_dir, "question_bank.pkl"))
    
    def load_models(self, model_dir: str = "ml_models"):
        """Load trained models"""
        try:
            with open(os.path.join(model_dir, "exam_vectorizer.pkl"), "rb") as f:
                self.vectorizer = pickle.load(f)
            
            with open(os.path.join(model_dir, "exam_clustering.pkl"), "rb") as f:
                self.clustering_model = pickle.load(f)
            
            self.question_bank = pd.read_pickle(os.path.join(model_dir, "question_bank.pkl"))
            
            return True
        except FileNotFoundError:
            return False
