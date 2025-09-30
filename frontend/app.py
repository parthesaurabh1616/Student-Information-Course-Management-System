import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import json

# Configuration
st.set_page_config(
    page_title="Student Management System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Configuration
API_BASE_URL = "http://localhost:8000/api"

class APIClient:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.token = None
    
    def set_token(self, token: str):
        self.token = token
    
    def _get_headers(self):
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers
    
    def login(self, username: str, password: str):
        response = requests.post(
            f"{self.base_url}/auth/login",
            json={"username": username, "password": password}
        )
        if response.status_code == 200:
            data = response.json()
            self.token = data["access_token"]
            return data
        return None
    
    def get_current_user(self):
        if not self.token:
            return None
        response = requests.get(
            f"{self.base_url}/auth/me",
            headers=self._get_headers()
        )
        if response.status_code == 200:
            return response.json()
        return None
    
    def get_students(self):
        response = requests.get(
            f"{self.base_url}/students/",
            headers=self._get_headers()
        )
        if response.status_code == 200:
            return response.json()
        return []
    
    def get_courses(self):
        response = requests.get(
            f"{self.base_url}/courses/",
            headers=self._get_headers()
        )
        if response.status_code == 200:
            return response.json()
        return []
    
    def get_enrollments(self):
        response = requests.get(
            f"{self.base_url}/enrollments/",
            headers=self._get_headers()
        )
        if response.status_code == 200:
            return response.json()
        return []
    
    def get_grades(self):
        response = requests.get(
            f"{self.base_url}/grades/",
            headers=self._get_headers()
        )
        if response.status_code == 200:
            return response.json()
        return []
    
    def get_recommendations(self, student_id: int):
        response = requests.get(
            f"{self.base_url}/ml/recommendations/{student_id}",
            headers=self._get_headers()
        )
        if response.status_code == 200:
            return response.json()
        return None
    
    def get_at_risk_students(self):
        response = requests.get(
            f"{self.base_url}/ml/at-risk-students",
            headers=self._get_headers()
        )
        if response.status_code == 200:
            return response.json()
        return None

# Initialize API client
api_client = APIClient(API_BASE_URL)

def login_page():
    st.title("🎓 Student Management System")
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.subheader("Login")
        
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit_button = st.form_submit_button("Login")
            
            if submit_button:
                if username and password:
                    login_data = api_client.login(username, password)
                    if login_data:
                        st.session_state.logged_in = True
                        st.session_state.user_data = login_data
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error("Invalid username or password")
                else:
                    st.error("Please enter both username and password")

def admin_dashboard():
    st.title("Admin Dashboard")
    st.markdown("---")
    
    # Sidebar navigation
    with st.sidebar:
        st.subheader("Navigation")
        page = st.selectbox("Select Page", [
            "Overview", "Students", "Courses", "Faculty", 
            "Enrollments", "Grades", "Attendance", "ML Analytics", "System Settings"
        ])
    
    if page == "Overview":
        show_admin_overview()
    elif page == "Students":
        show_students_management()
    elif page == "Courses":
        show_courses_management()
    elif page == "Faculty":
        show_faculty_management()
    elif page == "Enrollments":
        show_enrollments_management()
    elif page == "Grades":
        show_grades_management()
    elif page == "Attendance":
        show_attendance_management()
    elif page == "ML Analytics":
        show_ml_analytics()
    elif page == "System Settings":
        show_system_settings()

def show_admin_overview():
    st.subheader("System Overview")
    
    # Get data
    students = api_client.get_students()
    courses = api_client.get_courses()
    enrollments = api_client.get_enrollments()
    grades = api_client.get_grades()
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Students", len(students))
    
    with col2:
        st.metric("Total Courses", len(courses))
    
    with col3:
        active_enrollments = len([e for e in enrollments if e.get('status') == 'active'])
        st.metric("Active Enrollments", active_enrollments)
    
    with col4:
        avg_grade = sum([g.get('percentage', 0) for g in grades]) / len(grades) if grades else 0
        st.metric("Average Grade", f"{avg_grade:.1f}%")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Student enrollment by year
        if students:
            df_students = pd.DataFrame(students)
            year_counts = df_students['year_of_study'].value_counts().sort_index()
            
            fig = px.bar(
                x=year_counts.index, 
                y=year_counts.values,
                title="Students by Year of Study",
                labels={'x': 'Year', 'y': 'Number of Students'}
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Course enrollment distribution
        if courses:
            df_courses = pd.DataFrame(courses)
            enrollment_counts = df_courses['current_enrollment'].value_counts().sort_index()
            
            fig = px.pie(
                values=enrollment_counts.values,
                names=enrollment_counts.index,
                title="Course Enrollment Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)

def show_students_management():
    st.subheader("Student Management")
    
    # Get students data
    students = api_client.get_students()
    
    if students:
        df = pd.DataFrame(students)
        
        # Filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            majors = ['All'] + list(df['major'].dropna().unique())
            selected_major = st.selectbox("Filter by Major", majors)
        
        with col2:
            years = ['All'] + sorted(df['year_of_study'].dropna().unique())
            selected_year = st.selectbox("Filter by Year", years)
        
        with col3:
            gpa_range = st.slider("GPA Range", 0.0, 4.0, (0.0, 4.0))
        
        # Apply filters
        filtered_df = df.copy()
        
        if selected_major != 'All':
            filtered_df = filtered_df[filtered_df['major'] == selected_major]
        
        if selected_year != 'All':
            filtered_df = filtered_df[filtered_df['year_of_study'] == selected_year]
        
        filtered_df = filtered_df[
            (filtered_df['gpa'] >= gpa_range[0]) & 
            (filtered_df['gpa'] <= gpa_range[1])
        ]
        
        # Display table
        st.dataframe(filtered_df, use_container_width=True)
        
        # Student statistics
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("GPA Distribution")
            fig = px.histogram(filtered_df, x='gpa', nbins=20, title="GPA Distribution")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Students by Major")
            major_counts = filtered_df['major'].value_counts()
            fig = px.pie(values=major_counts.values, names=major_counts.index, title="Students by Major")
            st.plotly_chart(fig, use_container_width=True)
    
    else:
        st.info("No students found")

def show_courses_management():
    st.subheader("Course Management")
    
    courses = api_client.get_courses()
    
    if courses:
        df = pd.DataFrame(courses)
        
        # Course overview
        st.dataframe(df, use_container_width=True)
        
        # Course analytics
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Course Enrollment")
            fig = px.bar(
                df, 
                x='course_name', 
                y='current_enrollment',
                title="Current Enrollment by Course"
            )
            fig.update_xaxis(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Credits Distribution")
            fig = px.histogram(df, x='credits', nbins=10, title="Course Credits Distribution")
            st.plotly_chart(fig, use_container_width=True)
    
    else:
        st.info("No courses found")

def show_ml_analytics():
    st.subheader("Machine Learning Analytics")
    
    tab1, tab2, tab3 = st.tabs(["Recommendations", "At-Risk Students", "Grade Predictions"])
    
    with tab1:
        st.subheader("Course Recommendations")
        
        students = api_client.get_students()
        if students:
            student_options = {f"{s['first_name']} {s['last_name']}": s['id'] for s in students}
            selected_student = st.selectbox("Select Student", list(student_options.keys()))
            
            if st.button("Get Recommendations"):
                student_id = student_options[selected_student]
                recommendations = api_client.get_recommendations(student_id)
                
                if recommendations:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.subheader("Collaborative Filtering")
                        cf_recs = recommendations.get('collaborative_filtering', [])
                        if cf_recs:
                            for rec in cf_recs:
                                st.write(f"**{rec['course_name']}** ({rec['course_code']})")
                                st.write(f"Predicted Rating: {rec['predicted_rating']:.2f}")
                                st.write(f"Credits: {rec['credits']}")
                                st.write("---")
                    
                    with col2:
                        st.subheader("Cluster-Based")
                        cluster_recs = recommendations.get('cluster_based', [])
                        if cluster_recs:
                            for rec in cluster_recs:
                                st.write(f"**{rec['course_name']}** ({rec['course_code']})")
                                st.write(f"Popularity Score: {rec['popularity_score']}")
                                st.write(f"Credits: {rec['credits']}")
                                st.write("---")
                else:
                    st.error("Failed to get recommendations")
    
    with tab2:
        st.subheader("At-Risk Student Identification")
        
        if st.button("Analyze At-Risk Students"):
            at_risk_data = api_client.get_at_risk_students()
            
            if at_risk_data and at_risk_data.get('at_risk_students'):
                at_risk_students = at_risk_data['at_risk_students']
                
                st.write(f"Found {len(at_risk_students)} at-risk students")
                
                for student in at_risk_students:
                    with st.expander(f"{student['student_name']} - Risk: {student['risk_probability']:.2f}"):
                        st.write(f"**GPA:** {student['gpa']:.2f}")
                        st.write(f"**Average Grade:** {student['avg_grade']:.1f}%")
                        st.write(f"**Risk Probability:** {student['risk_probability']:.2f}")
                        st.write("**Recommendations:**")
                        for rec in student['recommendations']:
                            st.write(f"- {rec}")
            else:
                st.info("No at-risk students identified")
    
    with tab3:
        st.subheader("Grade Predictions")
        
        st.info("Grade prediction feature will be available after training the models")
        
        # Placeholder for grade prediction form
        with st.form("grade_prediction"):
            st.write("**Grade Prediction Form**")
            
            students = api_client.get_students()
            courses = api_client.get_courses()
            
            if students and courses:
                student_options = {f"{s['first_name']} {s['last_name']}": s['id'] for s in students}
                course_options = {f"{c['course_name']} ({c['course_code']})": c['id'] for c in courses}
                
                selected_student = st.selectbox("Student", list(student_options.keys()))
                selected_course = st.selectbox("Course", list(course_options.keys()))
                assignment_type = st.selectbox("Assignment Type", ["Quiz", "Midterm", "Final", "Project", "Homework"])
                semester = st.selectbox("Semester", ["Fall", "Spring", "Summer"])
                
                if st.form_submit_button("Predict Grade"):
                    st.success("Grade prediction feature coming soon!")

def faculty_dashboard():
    st.title("Faculty Dashboard")
    st.markdown("---")
    
    with st.sidebar:
        st.subheader("Navigation")
        page = st.selectbox("Select Page", [
            "My Courses", "Student Grades", "Course Analytics", "ML Tools"
        ])
    
    if page == "My Courses":
        show_faculty_courses()
    elif page == "Student Grades":
        show_faculty_grades()
    elif page == "Course Analytics":
        show_course_analytics()
    elif page == "ML Tools":
        show_faculty_ml_tools()

def show_faculty_courses():
    st.subheader("My Courses")
    
    courses = api_client.get_courses()
    
    if courses:
        # Filter courses for current faculty (simplified - in real app, filter by instructor)
        df = pd.DataFrame(courses)
        
        st.dataframe(df, use_container_width=True)
        
        # Course performance metrics
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Enrollment Status")
            fig = px.bar(df, x='course_name', y='current_enrollment', title="Course Enrollment")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Course Capacity")
            df['capacity_utilization'] = (df['current_enrollment'] / df['max_students']) * 100
            fig = px.bar(df, x='course_name', y='capacity_utilization', title="Capacity Utilization %")
            st.plotly_chart(fig, use_container_width=True)
    
    else:
        st.info("No courses assigned")

def show_faculty_grades():
    st.subheader("Student Grades Management")
    
    grades = api_client.get_grades()
    
    if grades:
        df = pd.DataFrame(grades)
        
        # Grade distribution
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Grade Distribution")
            fig = px.histogram(df, x='percentage', nbins=20, title="Grade Distribution")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Assignment Types")
            assignment_counts = df['assignment_type'].value_counts()
            fig = px.pie(values=assignment_counts.values, names=assignment_counts.index, title="Assignment Types")
            st.plotly_chart(fig, use_container_width=True)
        
        # Grades table
        st.subheader("All Grades")
        st.dataframe(df, use_container_width=True)
    
    else:
        st.info("No grades found")

def student_dashboard():
    st.title("Student Dashboard")
    st.markdown("---")
    
    with st.sidebar:
        st.subheader("Navigation")
        page = st.selectbox("Select Page", [
            "My Profile", "My Courses", "My Grades", "Course Recommendations"
        ])
    
    if page == "My Profile":
        show_student_profile()
    elif page == "My Courses":
        show_student_courses()
    elif page == "My Grades":
        show_student_grades()
    elif page == "Course Recommendations":
        show_student_recommendations()

def show_student_profile():
    st.subheader("My Profile")
    
    user_data = api_client.get_current_user()
    if user_data:
        st.write(f"**Username:** {user_data['username']}")
        st.write(f"**Email:** {user_data['email']}")
        st.write(f"**Role:** {user_data['role']}")
    
    # Get student data
    students = api_client.get_students()
    if students:
        # Find current student (simplified)
        current_student = students[0]  # In real app, filter by current user
        
        st.subheader("Academic Information")
        col1, col2 = st.columns(2)
        
        with col1:
            st.write(f"**Student ID:** {current_student['student_id']}")
            st.write(f"**Name:** {current_student['first_name']} {current_student['last_name']}")
            st.write(f"**Major:** {current_student['major']}")
        
        with col2:
            st.write(f"**Year of Study:** {current_student['year_of_study']}")
            st.write(f"**GPA:** {current_student['gpa']:.2f}")
            st.write(f"**Phone:** {current_student['phone']}")

def show_student_courses():
    st.subheader("My Courses")
    
    enrollments = api_client.get_enrollments()
    courses = api_client.get_courses()
    
    if enrollments and courses:
        # Create a mapping of course IDs to course names
        course_map = {c['id']: c for c in courses}
        
        # Display enrolled courses
        enrolled_courses = []
        for enrollment in enrollments:
            if enrollment['status'] == 'active':
                course = course_map.get(enrollment['course_id'])
                if course:
                    enrolled_courses.append({
                        'Course Code': course['course_code'],
                        'Course Name': course['course_name'],
                        'Credits': course['credits'],
                        'Semester': enrollment['semester'],
                        'Year': enrollment['year']
                    })
        
        if enrolled_courses:
            df = pd.DataFrame(enrolled_courses)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No active enrollments found")
    
    else:
        st.info("No course data available")

def show_student_grades():
    st.subheader("My Grades")
    
    grades = api_client.get_grades()
    
    if grades:
        df = pd.DataFrame(grades)
        
        # Grade summary
        col1, col2, col3 = st.columns(3)
        
        with col1:
            avg_grade = df['percentage'].mean()
            st.metric("Average Grade", f"{avg_grade:.1f}%")
        
        with col2:
            total_assignments = len(df)
            st.metric("Total Assignments", total_assignments)
        
        with col3:
            passing_grades = len(df[df['percentage'] >= 60])
            st.metric("Passing Grades", passing_grades)
        
        # Grade distribution
        fig = px.histogram(df, x='percentage', nbins=20, title="My Grade Distribution")
        st.plotly_chart(fig, use_container_width=True)
        
        # Grades table
        st.subheader("All Grades")
        st.dataframe(df, use_container_width=True)
    
    else:
        st.info("No grades found")

def show_student_recommendations():
    st.subheader("Course Recommendations")
    
    st.info("Personalized course recommendations based on your academic profile and similar students")
    
    if st.button("Get My Recommendations"):
        # Get current student ID (simplified)
        students = api_client.get_students()
        if students:
            student_id = students[0]['id']  # In real app, get current user's student ID
            recommendations = api_client.get_recommendations(student_id)
            
            if recommendations:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("🎯 Recommended for You")
                    cf_recs = recommendations.get('collaborative_filtering', [])
                    if cf_recs:
                        for i, rec in enumerate(cf_recs[:3], 1):
                            st.write(f"**{i}. {rec['course_name']}**")
                            st.write(f"   Course Code: {rec['course_code']}")
                            st.write(f"   Credits: {rec['credits']}")
                            st.write(f"   Predicted Interest: {rec['predicted_rating']:.2f}")
                            st.write("---")
                
                with col2:
                    st.subheader("👥 Popular Among Similar Students")
                    cluster_recs = recommendations.get('cluster_based', [])
                    if cluster_recs:
                        for i, rec in enumerate(cluster_recs[:3], 1):
                            st.write(f"**{i}. {rec['course_name']}**")
                            st.write(f"   Course Code: {rec['course_code']}")
                            st.write(f"   Credits: {rec['credits']}")
                            st.write(f"   Popularity Score: {rec['popularity_score']}")
                            st.write("---")
            else:
                st.error("Failed to get recommendations")

def show_attendance_management():
    st.subheader("Attendance Management")
    
    # Simple attendance marking form
    with st.form("attendance_form"):
        st.write("**Mark Attendance**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            students = api_client.get_students()
            if students:
                student_options = {f"{s['first_name']} {s['last_name']}": s['id'] for s in students}
                selected_student = st.selectbox("Select Student", list(student_options.keys()))
            
            courses = api_client.get_courses()
            if courses:
                course_options = {f"{c['course_name']} ({c['course_code']})": c['id'] for c in courses}
                selected_course = st.selectbox("Select Course", list(course_options.keys()))
        
        with col2:
            attendance_status = st.selectbox("Status", ["present", "absent", "late"])
            attendance_date = st.date_input("Date")
        
        if st.form_submit_button("Mark Attendance"):
            student_id = student_options[selected_student]
            course_id = course_options[selected_course]
            
            # Here you would call the API to mark attendance
            st.success(f"Attendance marked for {selected_student} in {selected_course}")
    
    # Display attendance records (placeholder)
    st.subheader("Recent Attendance Records")
    st.info("Attendance records will be displayed here once marked")

def main():
    # Check if user is logged in
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    
    if not st.session_state.logged_in:
        login_page()
    else:
        # Get current user data
        user_data = api_client.get_current_user()
        if not user_data:
            st.session_state.logged_in = False
            st.rerun()
            return
        
        # Show appropriate dashboard based on role
        role = user_data['role']
        
        if role == 'admin':
            admin_dashboard()
        elif role == 'faculty':
            faculty_dashboard()
        elif role == 'student':
            student_dashboard()
        else:
            st.error("Unknown user role")
        
        # Logout button
        if st.sidebar.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.user_data = None
            st.rerun()

if __name__ == "__main__":
    main()
