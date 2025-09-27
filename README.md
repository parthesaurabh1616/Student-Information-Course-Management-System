# Student Information & Course Management System

A comprehensive full-stack web application for managing student records, courses, and enrollments with role-based dashboards and machine learning capabilities.

## 🚀 Features

### Core Functionality
- **Role-based Authentication**: Admin, Faculty, and Student dashboards
- **Complete CRUD Operations**: Manage students, courses, enrollments, and grades
- **Real-time Analytics**: Interactive dashboards with visualizations
- **Responsive Design**: Modern UI built with Streamlit

### Machine Learning Integration
- **🎯 Course Recommendations**: 
  - Collaborative filtering using SVD
  - Student clustering for personalized suggestions
- **📊 Predictive Analytics**:
  - Grade prediction using Random Forest
  - At-risk student identification
- **📝 Exam Analysis**:
  - Exam paper comparison using TF-IDF and cosine similarity
  - Question similarity detection
  - Difficulty analysis

## 🛠️ Tech Stack

- **Backend**: Python, FastAPI, SQLAlchemy
- **Frontend**: Streamlit, Plotly
- **Database**: SQLite (easily configurable for PostgreSQL)
- **Machine Learning**: scikit-learn, pandas, numpy, surprise
- **Authentication**: JWT tokens
- **Visualization**: Plotly, Matplotlib

## 📁 Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/           # API endpoints
│   │   ├── core/          # Configuration and security
│   │   ├── models/        # Database models
│   │   └── schemas/       # Pydantic schemas
│   ├── ml_models/         # Machine learning models
│   └── init_db.py         # Database initialization
├── frontend/
│   └── app.py             # Streamlit application
├── data/                   # Sample data and ML training data
├── requirements.txt       # Python dependencies
├── start_system.py        # System startup script
└── generate_data.py       # Data generation for ML training
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip package manager

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/parthesaurabh1616/Student-Information-Course-Management-System.git
cd Student-Information-Course-Management-System
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Start the system**
```bash
python start_system.py
```

The system will automatically:
- Initialize the database with sample data
- Start the FastAPI backend server (port 8000)
- Start the Streamlit frontend (port 8501)

### Access the Application

- **Frontend**: http://localhost:8501
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

### Default Login Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Faculty | prof_smith | faculty123 |
| Student | student1 | student123 |

## 📊 Machine Learning Features

### Course Recommendations
- **Collaborative Filtering**: Uses SVD algorithm to predict course ratings
- **Student Clustering**: Groups similar students for recommendation
- **Personalized Suggestions**: Based on academic history and peer preferences

### Predictive Analytics
- **Grade Prediction**: Random Forest model predicts student performance
- **At-Risk Identification**: Identifies students who may need academic support
- **Performance Trends**: Analyzes student progress over time

### Exam Analysis
- **Question Similarity**: Detects similar questions across exams
- **Difficulty Assessment**: Analyzes exam complexity and balance
- **Topic Coverage**: Evaluates comprehensive subject coverage

## 🔧 API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - User registration
- `GET /api/auth/me` - Get current user info

### Students
- `GET /api/students/` - List all students
- `POST /api/students/` - Create new student
- `GET /api/students/{id}` - Get student details
- `PUT /api/students/{id}` - Update student
- `DELETE /api/students/{id}` - Delete student

### Courses
- `GET /api/courses/` - List all courses
- `POST /api/courses/` - Create new course
- `GET /api/courses/{id}` - Get course details
- `PUT /api/courses/{id}` - Update course
- `DELETE /api/courses/{id}` - Delete course

### Machine Learning
- `POST /api/ml/train-recommendation-model` - Train recommendation models
- `GET /api/ml/recommendations/{student_id}` - Get course recommendations
- `POST /api/ml/train-predictive-models` - Train predictive models
- `POST /api/ml/predict-grade` - Predict student grade
- `GET /api/ml/at-risk-students` - Get at-risk students
- `POST /api/ml/compare-exams` - Compare exam papers

## 🎯 Use Cases

### For Administrators
- System-wide analytics and reporting
- Student and faculty management
- Course scheduling and capacity planning
- Academic performance monitoring

### For Faculty
- Course management and grading
- Student performance tracking
- Exam analysis and improvement
- ML-powered insights for teaching

### For Students
- Course enrollment and management
- Grade tracking and analytics
- Personalized course recommendations
- Academic progress monitoring

## 🔒 Security Features

- JWT-based authentication
- Role-based access control
- Password hashing with bcrypt
- CORS protection
- Input validation and sanitization

## 📈 Performance Features

- Efficient database queries with SQLAlchemy
- Caching for ML model predictions
- Optimized data visualization
- Responsive UI design

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- FastAPI for the robust backend framework
- Streamlit for the intuitive frontend
- scikit-learn for machine learning capabilities
- Plotly for interactive visualizations

## 📞 Support

For support and questions, please open an issue in the GitHub repository or contact the development team.

---

**Built with ❤️ for educational institutions**