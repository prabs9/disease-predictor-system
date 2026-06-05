import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
import pickle
import numpy as np
import json
import os
import json
from datetime import datetime
from werkzeug.utils import secure_filename
from config import Config
from models import db, User, Prediction, Prescription

app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Create database tables and uploads folder
with app.app_context():
    db.create_all()
    if not os.path.exists('static/uploads'):
        os.makedirs('static/uploads')

app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# Loading the different saved models for different diseases
diabetes_predict = pickle.load(open('diabetes.pkl', 'rb'))
heart_predict = pickle.load(open('heart.pkl', 'rb'))
parkinsons_predict = pickle.load(open('parkinsons.pkl', 'rb'))

# ========== Auth Routes ==========

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required.', 'error')
            return render_template('signup.html')
        
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('signup.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
            return render_template('signup.html')
        
        # Check if user exists
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return render_template('signup.html')
        
        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'error')
            return render_template('signup.html')
        
        # Create new user
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash(f'Welcome back, {user.username}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('home'))
        else:
            flash('Invalid email or password.', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

# ========== Main Routes ==========

@app.route('/')
def home():
    return render_template("home.html")

@app.route('/diabetes')
@login_required
def diabetes():
    return render_template("diabetes.html")

@app.route('/parkinsons/')
@login_required
def parkinsons():
    return render_template("parkinsons.html") 

@app.route('/heartdisease/')
@login_required
def heartdisease():
    return render_template("heartdisease.html")

# ========== Prediction Routes ==========

@app.route('/predictdiabetes/', methods=['POST']) 
@login_required
def predictdiabetes():
    int_features = [x for x in request.form.values()]
    processed_feature_diabetes = [np.array(int_features, dtype=float)]
    prediction_val = diabetes_predict.predict(processed_feature_diabetes)
    
    if prediction_val[0] == 1:
        display_text = "This person has Diabetes"
    else:
        display_text = "This person doesn't have Diabetes"
        
    # Save to history
    new_prediction = Prediction(
        user_id=current_user.id,
        disease_type="Diabetes",
        result=display_text,
        features_json=json.dumps(int_features)
    )
    db.session.add(new_prediction)
    db.session.commit()
    
    return render_template('diabetes.html', output_text="Result: {}".format(display_text))

@app.route('/predictparkinson/', methods=['POST']) 
@login_required
def predictparkinsons():
    int_features = [x for x in request.form.values()]
    processed_feature_parkinsons = [np.array(int_features, dtype=float)]
    prediction_val = parkinsons_predict.predict(processed_feature_parkinsons)
    
    if prediction_val[0] == 1:
        display_text = "This person has Parkinson's"
    else:
        display_text = "This person doesn't have Parkinson's"
        
    # Save to history
    new_prediction = Prediction(
        user_id=current_user.id,
        disease_type="Parkinson's",
        result=display_text,
        features_json=json.dumps(int_features)
    )
    db.session.add(new_prediction)
    db.session.commit()
    
    return render_template('parkinsons.html', output_text="Result: {}".format(display_text))

@app.route('/predictheartdisease/', methods=['POST']) 
@login_required
def predictheartdisease():
    int_features = [x for x in request.form.values()]
    processed_feature_heart = [np.array(int_features, dtype=float)]
    prediction_val = heart_predict.predict(processed_feature_heart)
    
    if prediction_val[0] == 1: 
        display_text = "This person has Heart Disease"
    else:
        display_text = "This person doesn't have Heart Disease"
        
    # Save to history
    new_prediction = Prediction(
        user_id=current_user.id,
        disease_type="Heart Disease",
        result=display_text,
        features_json=json.dumps(int_features)
    )
    db.session.add(new_prediction)
    db.session.commit()
    
    return render_template('heartdisease.html', output_text="Result: {}".format(display_text))

# History and Profile Routes

@app.route('/history')
@login_required
def history():
    predictions = Prediction.query.filter_by(user_id=current_user.id).order_by(Prediction.timestamp.desc()).all()
    return render_template('history.html', predictions=predictions)

@app.route('/history/update_note/<int:id>', methods=['POST'])
@login_required
def update_prediction_note(id):
    prediction = Prediction.query.get_or_404(id)
    if prediction.user_id != current_user.id:
        flash("Unauthorized action.", "error")
        return redirect(url_for('history'))
    
    prediction.notes = request.form.get('notes')
    db.session.commit()
    flash("Note updated successfully.", "success")
    return redirect(url_for('history'))

@app.route('/history/delete/<int:id>', methods=['POST'])
@login_required
def delete_prediction(id):
    prediction = Prediction.query.get_or_404(id)
    if prediction.user_id != current_user.id:
        flash("Unauthorized action.", "error")
        return redirect(url_for('history'))
    
    db.session.delete(prediction)
    db.session.commit()
    flash("History record deleted.", "success")
    return redirect(url_for('history'))

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        bio = request.form.get('bio')
        
        # Validation
        if full_name and len(full_name) > 100:
            flash("Name too long (max 100 chars).", "error")
            return redirect(url_for('profile'))
            
        current_user.full_name = full_name
        current_user.bio = bio
        
        # Handle Profile Picture
        if 'profile_pic' in request.files:
            file = request.files['profile_pic']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(f"user_{current_user.id}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                current_user.profile_pic = filename
        
        db.session.commit()
        flash("Profile updated successfully.", "success")
        return redirect(url_for('profile'))
        
    return render_template('profile.html')

# ========== Prescription CRUD Routes ==========

@app.route('/prescriptions')
@login_required
def prescriptions():
    prescriptions_list = Prescription.query.filter_by(user_id=current_user.id).order_by(Prescription.created_at.desc()).all()
    return render_template('prescriptions.html', prescriptions=prescriptions_list)

@app.route('/prescriptions/add', methods=['POST'])
@login_required
def add_prescription():
    medication_name = request.form.get('medication_name')
    dosage = request.form.get('dosage')
    frequency = request.form.get('frequency')
    start_date_str = request.form.get('start_date')
    end_date_str = request.form.get('end_date')
    notes = request.form.get('notes')
    
    if not medication_name or not dosage or not frequency:
        flash("Please fill in all required fields.", "error")
        return redirect(url_for('prescriptions'))
    
    start_date = None
    if start_date_str:
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
    
    end_date = None
    if end_date_str:
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        
    new_prescription = Prescription(
        user_id=current_user.id,
        medication_name=medication_name,
        dosage=dosage,
        frequency=frequency,
        start_date=start_date,
        end_date=end_date,
        notes=notes
    )
    db.session.add(new_prescription)
    db.session.commit()
    
    flash("Prescription added successfully!", "success")
    return redirect(url_for('prescriptions'))

@app.route('/prescriptions/edit/<int:id>', methods=['POST'])
@login_required
def edit_prescription(id):
    prescription = Prescription.query.get_or_404(id)
    if prescription.user_id != current_user.id:
        flash("Unauthorized action.", "error")
        return redirect(url_for('prescriptions'))
    
    prescription.medication_name = request.form.get('medication_name')
    prescription.dosage = request.form.get('dosage')
    prescription.frequency = request.form.get('frequency')
    
    start_date_str = request.form.get('start_date')
    if start_date_str:
        prescription.start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
    else:
        prescription.start_date = None
        
    end_date_str = request.form.get('end_date')
    if end_date_str:
        prescription.end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
    else:
        prescription.end_date = None
        
    prescription.notes = request.form.get('notes')
    
    db.session.commit()
    flash("Prescription updated successfully.", "success")
    return redirect(url_for('prescriptions'))

@app.route('/prescriptions/delete/<int:id>', methods=['POST'])
@login_required
def delete_prescription_record(id):
    prescription = Prescription.query.get_or_404(id)
    if prescription.user_id != current_user.id:
        flash("Unauthorized action.", "error")
        return redirect(url_for('prescriptions'))
    
    db.session.delete(prescription)
    db.session.commit()
    flash("Prescription deleted.", "success")
    return redirect(url_for('prescriptions'))


if __name__ == "__main__":
    app.run(debug=True)
   