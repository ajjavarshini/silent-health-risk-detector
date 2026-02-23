# ============================================================================
# SILENT HEALTH RISK IDENTIFIER - COMPLETE APPLICATION CODE
# ============================================================================
# This file contains all the code you need. Follow the instructions below.
# ============================================================================

"""
INSTALLATION INSTRUCTIONS:
==========================

1. Create project structure:
   mkdir health_risk_app
   cd health_risk_app
   mkdir templates

2. Save this file as: app.py

3. Create requirements.txt with:
   Flask==3.0.0
   Flask-CORS==4.0.0

4. Install dependencies:
   pip install -r requirements.txt

5. Run the application:
   python app.py

6. Open browser to: http://localhost:5000

==========================
Below is the BACKEND CODE (app.py):
"""

# ============================================================================
# BACKEND CODE - Save as: app.py
# ============================================================================

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from datetime import datetime
import sqlite3
import json
import os

app = Flask(__name__)
CORS(app)

DATABASE = 'health_risk.db'

def get_db():
    """Create database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with tables"""
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                gender TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.execute('''
            CREATE TABLE IF NOT EXISTS assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                sleep_hours REAL,
                stress_level INTEGER,
                physical_activity INTEGER,
                screen_time REAL,
                smoking BOOLEAN,
                alcohol_frequency INTEGER,
                family_history TEXT,
                diet_quality INTEGER,
                water_intake REAL,
                bmi REAL,
                risk_score INTEGER,
                risk_level TEXT,
                recommendations TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.execute('''
            CREATE TABLE IF NOT EXISTS health_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                assessment_id INTEGER NOT NULL,
                metric_name TEXT NOT NULL,
                metric_value REAL,
                risk_contribution INTEGER,
                FOREIGN KEY (assessment_id) REFERENCES assessments (id)
            )
        ''')
        conn.commit()

def calculate_health_risk(data):
    """Calculate comprehensive health risk score based on lifestyle factors"""
    risk_score = 0
    risk_factors = []
    recommendations = []
    
    # Sleep Analysis (0-15 points)
    sleep_hours = data.get('sleep_hours', 7)
    if sleep_hours < 6:
        risk_score += 15
        risk_factors.append({'factor': 'Severe Sleep Deprivation', 'points': 15})
        recommendations.append('Critical: Aim for 7-9 hours of sleep. Poor sleep increases risk of heart disease, diabetes, and obesity.')
    elif sleep_hours < 7:
        risk_score += 10
        risk_factors.append({'factor': 'Insufficient Sleep', 'points': 10})
        recommendations.append('Increase sleep to 7-9 hours. Current sleep may affect metabolism and immunity.')
    elif sleep_hours > 9:
        risk_score += 5
        risk_factors.append({'factor': 'Excessive Sleep', 'points': 5})
        recommendations.append('Excessive sleep may indicate underlying health issues. Consult a doctor.')
    
    # Stress Level (0-15 points)
    stress_level = data.get('stress_level', 5)
    if stress_level >= 8:
        risk_score += 15
        risk_factors.append({'factor': 'High Chronic Stress', 'points': 15})
        recommendations.append('High stress increases cardiovascular risk. Practice meditation, yoga, or seek counseling.')
    elif stress_level >= 6:
        risk_score += 10
        risk_factors.append({'factor': 'Moderate Stress', 'points': 10})
        recommendations.append('Manage stress through regular breaks, hobbies, and relaxation techniques.')
    elif stress_level >= 4:
        risk_score += 5
        risk_factors.append({'factor': 'Mild Stress', 'points': 5})
    
    # Physical Activity (0-15 points)
    activity_mins = data.get('physical_activity', 30)
    if activity_mins < 15:
        risk_score += 15
        risk_factors.append({'factor': 'Sedentary Lifestyle', 'points': 15})
        recommendations.append('Critical: Start with 15-20 minutes daily walking. Sedentary lifestyle increases all-cause mortality.')
    elif activity_mins < 30:
        risk_score += 10
        risk_factors.append({'factor': 'Low Physical Activity', 'points': 10})
        recommendations.append('Increase to 30+ minutes of moderate activity daily for optimal health.')
    elif activity_mins < 60:
        risk_score += 5
        risk_factors.append({'factor': 'Below Optimal Activity', 'points': 5})
        recommendations.append('Good start! Aim for 60 minutes for maximum benefit.')
    
    # Screen Time (0-10 points)
    screen_time = data.get('screen_time', 6)
    if screen_time > 8:
        risk_score += 10
        risk_factors.append({'factor': 'Excessive Screen Time', 'points': 10})
        recommendations.append('Reduce screen time to prevent eye strain, sleep disruption, and sedentary behavior.')
    elif screen_time > 6:
        risk_score += 7
        risk_factors.append({'factor': 'High Screen Time', 'points': 7})
        recommendations.append('Take regular breaks using 20-20-20 rule: every 20 min, look 20 feet away for 20 seconds.')
    elif screen_time > 4:
        risk_score += 3
        risk_factors.append({'factor': 'Moderate Screen Time', 'points': 3})
    
    # Smoking (0-15 points)
    if data.get('smoking', False):
        risk_score += 15
        risk_factors.append({'factor': 'Smoking', 'points': 15})
        recommendations.append('URGENT: Smoking is the leading preventable cause of death. Seek cessation programs immediately.')
    
    # Alcohol Consumption (0-10 points)
    alcohol_freq = data.get('alcohol_frequency', 0)
    if alcohol_freq > 7:
        risk_score += 10
        risk_factors.append({'factor': 'Heavy Alcohol Use', 'points': 10})
        recommendations.append('Reduce alcohol consumption. Heavy drinking damages liver, heart, and increases cancer risk.')
    elif alcohol_freq > 4:
        risk_score += 6
        risk_factors.append({'factor': 'Moderate-High Alcohol Use', 'points': 6})
        recommendations.append('Limit alcohol to 1-2 drinks per week for optimal health.')
    elif alcohol_freq > 2:
        risk_score += 3
        risk_factors.append({'factor': 'Moderate Alcohol Use', 'points': 3})
    
    # Family History (0-10 points)
    family_history = data.get('family_history', [])
    if isinstance(family_history, str):
        family_history = [fh.strip() for fh in family_history.split(',') if fh.strip()]
    
    history_risk = 0
    if 'heart_disease' in family_history or 'Heart Disease' in family_history:
        history_risk += 4
        recommendations.append('Family history of heart disease: Get regular cardiovascular checkups, monitor blood pressure.')
    if 'diabetes' in family_history or 'Diabetes' in family_history:
        history_risk += 4
        recommendations.append('Family history of diabetes: Monitor blood sugar, maintain healthy weight, exercise regularly.')
    if 'hypertension' in family_history or 'Hypertension' in family_history:
        history_risk += 3
        recommendations.append('Family history of hypertension: Reduce salt intake, exercise, monitor blood pressure monthly.')
    if 'cancer' in family_history or 'Cancer' in family_history:
        history_risk += 3
        recommendations.append('Family history of cancer: Maintain healthy lifestyle, avoid tobacco, get recommended screenings.')
    
    if history_risk > 0:
        risk_score += min(history_risk, 10)
        risk_factors.append({'factor': 'Family Health History', 'points': min(history_risk, 10)})
    
    # Diet Quality (0-10 points)
    diet_quality = data.get('diet_quality', 5)
    if diet_quality <= 3:
        risk_score += 10
        risk_factors.append({'factor': 'Poor Diet Quality', 'points': 10})
        recommendations.append('Improve diet with more fruits, vegetables, whole grains, and lean proteins.')
    elif diet_quality <= 5:
        risk_score += 6
        risk_factors.append({'factor': 'Below Average Diet', 'points': 6})
        recommendations.append('Add more colorful vegetables, reduce processed foods and sugary drinks.')
    elif diet_quality <= 7:
        risk_score += 3
        risk_factors.append({'factor': 'Average Diet', 'points': 3})
    
    # Water Intake (0-5 points)
    water_intake = data.get('water_intake', 2)
    if water_intake < 1.5:
        risk_score += 5
        risk_factors.append({'factor': 'Low Water Intake', 'points': 5})
        recommendations.append('Increase water intake to 2-3 liters daily for proper hydration and organ function.')
    elif water_intake < 2:
        risk_score += 3
        risk_factors.append({'factor': 'Suboptimal Hydration', 'points': 3})
    
    # BMI (0-10 points)
    bmi = data.get('bmi', 22)
    if bmi < 18.5:
        risk_score += 6
        risk_factors.append({'factor': 'Underweight', 'points': 6})
        recommendations.append('Underweight status: Consult nutritionist to achieve healthy weight and prevent deficiencies.')
    elif bmi >= 30:
        risk_score += 10
        risk_factors.append({'factor': 'Obesity', 'points': 10})
        recommendations.append('Obesity increases risk of diabetes, heart disease, and many other conditions. Seek medical guidance.')
    elif bmi >= 25:
        risk_score += 6
        risk_factors.append({'factor': 'Overweight', 'points': 6})
        recommendations.append('Gradual weight loss through diet and exercise can significantly reduce health risks.')
    
    # Determine risk level
    if risk_score >= 60:
        risk_level = 'Critical'
        overall_recommendation = 'URGENT: Your lifestyle factors indicate significant health risks. Consult a healthcare provider immediately.'
    elif risk_score >= 40:
        risk_level = 'High'
        overall_recommendation = 'WARNING: Multiple risk factors detected. Take immediate action to improve your lifestyle.'
    elif risk_score >= 25:
        risk_level = 'Moderate'
        overall_recommendation = 'Attention needed: Several areas require improvement to prevent future health issues.'
    elif risk_score >= 10:
        risk_level = 'Low-Moderate'
        overall_recommendation = 'Good overall, but some lifestyle adjustments would be beneficial.'
    else:
        risk_level = 'Low'
        overall_recommendation = 'Excellent! Maintain your healthy lifestyle habits.'
    
    recommendations.insert(0, overall_recommendation)
    
    return {
        'risk_score': risk_score,
        'risk_level': risk_level,
        'risk_factors': risk_factors,
        'recommendations': recommendations
    }

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/assess', methods=['POST'])
def assess_health_risk():
    """Create new health risk assessment"""
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['name', 'age', 'gender']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Calculate risk
        risk_result = calculate_health_risk(data)
        
        # Save to database
        with get_db() as conn:
            # Insert user
            cursor = conn.execute(
                'INSERT INTO users (name, age, gender) VALUES (?, ?, ?)',
                (data['name'], data['age'], data['gender'])
            )
            user_id = cursor.lastrowid
            
            # Insert assessment
            cursor = conn.execute('''
                INSERT INTO assessments (
                    user_id, sleep_hours, stress_level, physical_activity, 
                    screen_time, smoking, alcohol_frequency, family_history,
                    diet_quality, water_intake, bmi, risk_score, risk_level, recommendations
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user_id,
                data.get('sleep_hours', 7),
                data.get('stress_level', 5),
                data.get('physical_activity', 30),
                data.get('screen_time', 6),
                data.get('smoking', False),
                data.get('alcohol_frequency', 0),
                json.dumps(data.get('family_history', [])),
                data.get('diet_quality', 5),
                data.get('water_intake', 2),
                data.get('bmi', 22),
                risk_result['risk_score'],
                risk_result['risk_level'],
                json.dumps(risk_result['recommendations'])
            ))
            assessment_id = cursor.lastrowid
            
            # Insert risk factors
            for factor in risk_result['risk_factors']:
                conn.execute('''
                    INSERT INTO health_metrics (assessment_id, metric_name, risk_contribution)
                    VALUES (?, ?, ?)
                ''', (assessment_id, factor['factor'], factor['points']))
            
            conn.commit()
            
        return jsonify({
            'success': True,
            'assessment_id': assessment_id,
            'user_id': user_id,
            **risk_result
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history/<int:user_id>', methods=['GET'])
def get_user_history(user_id):
    """Get assessment history for a user"""
    try:
        with get_db() as conn:
            assessments = conn.execute('''
                SELECT a.*, u.name, u.age, u.gender
                FROM assessments a
                JOIN users u ON a.user_id = u.id
                WHERE a.user_id = ?
                ORDER BY a.created_at DESC
            ''', (user_id,)).fetchall()
            
            result = []
            for assessment in assessments:
                result.append({
                    'id': assessment['id'],
                    'name': assessment['name'],
                    'age': assessment['age'],
                    'gender': assessment['gender'],
                    'risk_score': assessment['risk_score'],
                    'risk_level': assessment['risk_level'],
                    'recommendations': json.loads(assessment['recommendations']),
                    'created_at': assessment['created_at']
                })
            
            return jsonify({'success': True, 'assessments': result})
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_statistics():
    """Get overall statistics"""
    try:
        with get_db() as conn:
            stats = {
                'total_assessments': conn.execute('SELECT COUNT(*) as count FROM assessments').fetchone()['count'],
                'total_users': conn.execute('SELECT COUNT(*) as count FROM users').fetchone()['count'],
                'risk_distribution': {}
            }
            
            risk_dist = conn.execute('''
                SELECT risk_level, COUNT(*) as count
                FROM assessments
                GROUP BY risk_level
            ''').fetchall()
            
            for row in risk_dist:
                stats['risk_distribution'][row['risk_level']] = row['count']
            
            return jsonify({'success': True, 'stats': stats})
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Initialize database
    init_db()
    
    # Run the app
    app.run(debug=True, host='0.0.0.0', port=5000)


"""
==========================
COPY THE FRONTEND CODE BELOW TO: templates/index.html
==========================
"""
