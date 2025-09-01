from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.sql import func
import json

# Inisialisasi extension SQLAlchemy.
# Objek 'db' ini akan diimpor dan dihubungkan ke aplikasi Flask utama kita di app.py
db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    # Relasi ke Course: seorang User bisa mengunggah banyak Course
    courses = db.relationship('Course', backref='uploader', lazy=True)

    def __repr__(self):
        return f'<User {self.username}>'

class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), server_default=func.now())
    # Foreign Key untuk menghubungkan ke User
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    # Relasi ke Question: sebuah Course bisa memiliki banyak Question
    questions = db.relationship('Question', backref='course', lazy=True)

    def __repr__(self):
        return f'<Course {self.filename}>'

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question_text = db.Column(db.Text, nullable=False)

    # Simpan pilihan ganda sebagai string JSON
    _options = db.Column('options', db.Text, nullable=False)

    answer = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), server_default=func.now())

    # Foreign Key untuk menghubungkan ke Course
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)

    @property
    def options(self):
        """Properti untuk mendapatkan 'options' sebagai list Python."""
        return json.loads(self._options)

    @options.setter
    def options(self, value):
        """Setter untuk menyimpan list 'options' sebagai string JSON."""
        if not isinstance(value, list):
            raise TypeError("Options must be a list")
        self._options = json.dumps(value)

    def __repr__(self):
        return f'<Question {self.question_text[:30]}...>'
