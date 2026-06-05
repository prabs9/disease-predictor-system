# AI-Powered Disease Predictor

A comprehensive healthcare web application built with Flask and Machine Learning to predict multiple diseases and manage user health data.

## 🌟 Key Features

- **Multi-Disease Prediction**: Instantly predict the likelihood of **Diabetes**, **Heart Disease**, and **Parkinson's** using trained ML models.
- **User Authentication**: Secure signup and login system with features like password visibility toggles.
- **Disease History (CRUD)**: Keep track of all your previous predictions. Add custom notes, update them, or delete old records.
- **Profile Management (CRUD)**: Personalize your account with a full name, bio, and profile picture.
- **Medication Tracker (CRUD)**: Manage your prescriptions, dosages, and schedules in one place.
- **Premium UI/UX**: Modern glassmorphism design, responsive layout, and a sleek user dropdown menu for easy navigation.

## 🛠️ Tech Stack

- **Backend**: Python, Flask
- **Database**: SQLite with SQLAlchemy
- **Machine Learning**: Scikit-learn, NumPy, Pickle
- **Frontend**: HTML5, CSS3 (Vanilla), JavaScript (Vanilla)
- **Auth**: Flask-Login

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- `pip` (Python package manager)

### Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   cd disease-predictor
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv env
   source env/bin/activate  # On Windows: env\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the Database**:
   The app uses `db.create_all()` to create the database automatically on the first run. However, to ensure all columns (like profile fields) are present:
   ```bash
   python migrate_db.py
   ```

5. **Run the Application**:
   ```bash
   python app.py
   ```
   Open your browser and navigate to `http://127.0.0.1:5000`.

## 📸 Screenshots

> [!NOTE]  
> Replace the placeholders below with your actual screenshots. To add a screenshot, save the image in a folder (e.g., `docs/screenshots/`) and update the path.

### Home Dashboard
![Home Dashboard Placeholder](https://via.placeholder.com/800x450?text=Home+Dashboard+Screenshot)

### Prediction Result
![Prediction Result Placeholder](https://via.placeholder.com/800x450?text=Prediction+Result+Screenshot)

### User History
![History Manager Placeholder](https://via.placeholder.com/800x450?text=Prediction+History+Screenshot)

### Medication Tracker
![Prescription Tracker Placeholder](https://via.placeholder.com/800x450?text=Medication+Tracker+Screenshot)

## 📁 Project Structure

```text
├── app.py              # Main Flask application and routes
├── models.py           # Database models (User, Prediction, Prescription)
├── config.py           # App configuration
├── static/
│   ├── css/            # Stylesheets (style.css)
│   ├── uploads/        # User-uploaded profile pictures
│   └── backgroundimage.jpg
├── templates/          # HTML templates
└── instance/           # SQLite database file
```

## ⚖️ Disclaimer

This application is for educational purposes and provides insights based on machine learning models. It is **not** a substitute for professional medical advice, diagnosis, or treatment. Always consult with a qualified healthcare provider for medical concerns.
