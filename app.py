import os
from flask import Flask, request, render_template, redirect, url_for, flash
from werkzeug.utils import secure_filename

# Impor dari proyek kita
from src.pdf_extractor import extract_text_from_pdf
from src.content_segmenter import segment_content
from src.quiz_generator import generate_topic_for_segment, generate_quiz
from src.models import db, User, Course, Question

# --- Konfigurasi Aplikasi Flask ---
app = Flask(__name__)

# Konfigurasi dasar
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['SECRET_KEY'] = 'supersecretkey_for_lms'

# Konfigurasi Database
# Menentukan path absolut untuk database di root direktori proyek
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'lms.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inisialisasi Database dengan aplikasi Flask
db.init_app(app)


# --- Fungsi Bantuan ---
def allowed_file(filename):
    """Memeriksa apakah ekstensi file diizinkan."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# --- Rute Aplikasi ---
@app.route('/', methods=['GET', 'POST'])
def upload_and_process():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('Tidak ada bagian file dalam request.')
            return redirect(request.url)

        file = request.files['file']
        if file.filename == '':
            flash('Tidak ada file yang dipilih.')
            return redirect(request.url)

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            # --- Mulai Interaksi Database ---
            # Untuk sekarang, kita buat user dummy jika belum ada
            dummy_user = User.query.filter_by(username='testuser').first()
            if not dummy_user:
                dummy_user = User(username='testuser')
                db.session.add(dummy_user)
                db.session.commit()

            # Simpan informasi kursus ke database
            new_course = Course(filename=filename, uploader=dummy_user)
            db.session.add(new_course)
            db.session.commit()

            # --- Pipeline Pemrosesan AI (sama seperti sebelumnya) ---
            full_text = extract_text_from_pdf(filepath)
            segments = segment_content(full_text)

            learning_path = []
            for segment in segments:
                topic_data = generate_topic_for_segment(segment['content'])
                learning_path.append({
                    'original_title': segment['title'],
                    'ai_topic': topic_data.get('topic', 'Gagal membuat topik'),
                    'is_mock': topic_data.get('is_mock', False)
                })

            quiz_data = generate_quiz(full_text, num_questions=3)

            # 5. Simpan pertanyaan yang dihasilkan ke database
            flash('Menyimpan pertanyaan ke database...')
            if 'questions' in quiz_data:
                for q_data in quiz_data['questions']:
                    new_question = Question(
                        question_text=q_data['question'],
                        answer=q_data['answer'],
                        course_id=new_course.id
                    )
                    # The 'options' property setter will handle JSON conversion
                    new_question.options = q_data['options']
                    db.session.add(new_question)
                db.session.commit()

            # Alihkan pengguna ke halaman detail kursus yang baru dibuat
            return redirect(url_for('course_detail', course_id=new_course.id))

    return render_template('index.html')

@app.route('/course/<int:course_id>')
def course_detail(course_id):
    """Halaman untuk menampilkan detail kursus dan alur belajarnya."""
    course = Course.query.get_or_404(course_id)
    return render_template('course_detail.html', course=course)

@app.route('/exam/<int:course_id>')
def take_exam(course_id):
    """Menampilkan halaman ujian dengan pertanyaan untuk kursus tertentu."""
    course = Course.query.get_or_404(course_id)
    questions = course.questions
    return render_template('exam.html', course=course, questions=questions)

@app.route('/submit_exam/<int:course_id>', methods=['POST'])
def submit_exam(course_id):
    """Memproses jawaban ujian, menghitung skor, dan menampilkan hasil."""
    course = Course.query.get_or_404(course_id)
    questions = course.questions

    score = 0
    total = len(questions)
    user_answers = {}

    for question in questions:
        question_id_str = str(question.id)
        selected_option = request.form.get(question_id_str)
        user_answers[question_id_str] = selected_option
        if selected_option == question.answer:
            score += 1

    return render_template('exam_result.html', course=course, score=score, total=total, user_answers=user_answers, questions=questions)


# --- Main execution ---
if __name__ == '__main__':
    # Pastikan folder 'uploads' ada
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)

    # Buat tabel database jika belum ada
    with app.app_context():
        db.create_all()

    app.run(host='0.0.0.0', port=5001, debug=True)
