import os
import google.generativeai as genai
import json

# --- Konfigurasi API Google Gemini ---
try:
    genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
    IS_MOCK_MODE = False
    model = genai.GenerativeModel('gemini-pro')
except (KeyError, ValueError):
    IS_MOCK_MODE = True
    model = None
    print("Peringatan: Variabel lingkungan GOOGLE_API_KEY tidak ditemukan atau tidak valid.")
    print("Menjalankan dalam mode tiruan (mock mode). Respons AI akan disimulasikan.")

def generate_quiz(text_content: str, num_questions: int = 1) -> dict:
    """
    Generates a quiz with a specified number of questions using Google Gemini.

    Args:
        text_content: The source material for the quiz.
        num_questions: The number of questions to generate.

    Returns:
        A dictionary containing a list of question objects.
    """
    if not text_content.strip():
        return {"error": "Input text cannot be empty."}

    if IS_MOCK_MODE or model is None:
        mock_questions = [
            {
                "question": f"Ini adalah pertanyaan tiruan #{i+1}. Apa ibukota Indonesia?",
                "options": ["Jakarta", "Bandung", "Surabaya", "Medan"],
                "answer": "Jakarta"
            } for i in range(num_questions)
        ]
        return {"questions": mock_questions, "is_mock": True}

    prompt = f"""
    Anda adalah asisten AI yang ahli dalam membuat soal ujian pendidikan yang kreatif dan bervariasi.
    Berdasarkan teks berikut, buatlah sebuah kuis dengan total {num_questions} pertanyaan pilihan ganda yang relevan dalam Bahasa Indonesia.
    PENTING: Setiap pertanyaan harus unik dan menguji aspek yang sedikit berbeda dari teks. Hindari membuat pertanyaan yang terlalu mirip satu sama lain.

    Teks:
    ---
    {text_content[:4000]}
    ---

    Format output harus berupa satu objek JSON tunggal yang berisi sebuah key "questions".
    Value dari "questions" harus berupa sebuah LIST (array) dari objek-objek pertanyaan.
    Setiap objek pertanyaan harus memiliki struktur: {{"question": "...", "options": ["...", "...", "..."], "answer": "..."}}.
    Pastikan untuk hanya mengembalikan JSON, tanpa teks atau markup tambahan.

    Contoh format JSON yang diinginkan:
    {{
      "questions": [
        {{
          "question": "Apa ibukota Indonesia?",
          "options": ["Jakarta", "Bandung", "Surabaya", "Medan"],
          "answer": "Jakarta"
        }},
        {{
          "question": "Pulau terbesar di Indonesia adalah?",
          "options": ["Jawa", "Sumatra", "Kalimantan", "Papua"],
          "answer": "Kalimantan"
        }}
      ]
    }}
    """

    try:
        # Menambahkan konfigurasi generasi untuk meningkatkan variasi
        generation_config = genai.types.GenerationConfig(
            temperature=0.8
        )
        response = model.generate_content(prompt, generation_config=generation_config)
        quiz_json_string = response.text.strip().replace("```json", "").replace("```", "").strip()
        quiz_data = json.loads(quiz_json_string)

        if "questions" not in quiz_data or not isinstance(quiz_data["questions"], list):
            raise ValueError("Format JSON dari AI tidak sesuai (key 'questions' tidak ada atau bukan list).")

        return quiz_data

    except Exception as e:
        return {"error": f"Gagal menghasilkan kuis dari AI (Gemini): {e}"}


def generate_topic_for_segment(text_content: str) -> dict:
    """
    Generates a concise topic title for a given text segment using Google Gemini.
    """
    if not text_content.strip():
        return {"error": "Input text cannot be empty."}

    if IS_MOCK_MODE or model is None:
        return {"topic": "Topik Tiruan (Mock) untuk Segmen Ini", "is_mock": True}

    prompt = f"""
    Baca teks berikut dan buatlah satu judul topik yang singkat, padat, dan deskriptif dalam Bahasa Indonesia.
    Judul topik harus merangkum ide utama dari teks. Panjang judul maksimal 5-7 kata.
    Teks:
    ---
    {text_content[:2000]}
    ---
    Format output harus dalam bentuk JSON yang valid dan hanya JSON saja: {{"topic": "judul topik di sini"}}
    """

    try:
        response = model.generate_content(prompt)
        topic_json_string = response.text.strip().replace("```json", "").replace("```", "").strip()
        topic_data = json.loads(topic_json_string)

        if "topic" not in topic_data:
            raise ValueError("Format JSON dari AI tidak sesuai.")

        return topic_data

    except Exception as e:
        return {"error": f"Gagal menghasilkan topik dari AI (Gemini): {e}"}


if __name__ == '__main__':
    sample_text = """
    Indonesia adalah negara kepulauan terbesar di dunia, terdiri dari lima pulau besar:
    Jawa, Sumatra, Kalimantan, Sulawesi, dan Papua. Ibukota negara ini adalah Jakarta,
    yang terletak di pulau Jawa. Bahasa resmi yang digunakan adalah Bahasa Indonesia.
    Negara ini memiliki iklim tropis karena letaknya yang dilintasi garis khatulistiwa.
    Benua maritim ini juga kaya akan sumber daya alam, termasuk minyak, gas, dan berbagai mineral.
    """

    print("--- PENGUJIAN FUNGSI PEMBUATAN KUIS (MULTI-SOAL) ---")
    num_test_questions = 3
    print(f"Mencoba membuat kuis dengan {num_test_questions} soal...")
    quiz_data = generate_quiz(sample_text, num_questions=num_test_questions)

    if "error" in quiz_data:
        print("\nTerjadi kesalahan:")
        print(quiz_data["error"])
    else:
        questions = quiz_data.get("questions", [])
        print(f"\nKuis Berhasil Dibuat dengan {len(questions)} soal!")
        print("-" * 30)
        for i, q in enumerate(questions):
            print(f"\nSoal #{i+1}: {q.get('question')}")
            print("  Pilihan:", q.get('options'))
            print(f"  Jawaban: {q.get('answer')}")
        if quiz_data.get('is_mock'):
            print("\n\n(Note: Ini adalah respons tiruan karena API key Google tidak tersedia)")

    print("\n" + "="*50 + "\n")

    print("--- PENGUJIAN FUNGSI PEMBUATAN TOPIK ---")
    topic_data = generate_topic_for_segment(sample_text)
    if "error" in topic_data:
        print("\nTerjadi kesalahan:")
        print(topic_data["error"])
    else:
        print("\nTopik Berhasil Dibuat!")
        print(f"Judul Topik: {topic_data.get('topic')}")
        if topic_data.get('is_mock'):
            print("\n(Note: Ini adalah respons tiruan karena API key Google tidak tersedia)")
