import re
import textwrap

def segment_content(raw_text: str) -> list[dict]:
    """
    Splits raw text into segments based on chapter-like headings.
    Handles introductory text before the first chapter and leading whitespace on lines.

    Args:
        raw_text: The full text content from the PDF.

    Returns:
        A list of dictionaries, where each dictionary represents a segment
        with a 'title' and 'content'.
    """
    if not raw_text.strip():
        return []

    # Regex pattern updated to handle optional leading whitespace with `^\s*`.
    pattern = re.compile(
        r"^\s*(BAB|CHAPTER|BAGIAN)\s+([IVXLCDM\d]+)[\s:.-]*(.*)$",
        re.IGNORECASE | re.MULTILINE
    )

    matches = list(pattern.finditer(raw_text))

    if not matches:
        return [{"title": "Materi Lengkap", "content": raw_text.strip()}]

    segments = []

    # Handle any text before the first chapter as an "Introduction"
    first_match_start = matches[0].start()
    if first_match_start > 0:
        intro_content = raw_text[0:first_match_start].strip()
        if intro_content:
            segments.append({"title": "Pendahuluan", "content": intro_content})

    # Loop through the matches to create a segment for each chapter
    for i, match in enumerate(matches):
        title = match.group(0).strip()

        content_start = match.end()
        content_end = matches[i + 1].start() if i + 1 < len(matches) else len(raw_text)

        content = raw_text[content_start:content_end].strip()

        if content:
            segments.append({"title": title, "content": content})

    return segments

if __name__ == '__main__':
    # Using textwrap.dedent to remove the common leading whitespace from the test string.
    # This makes the test case cleaner and avoids the regex issue found earlier.
    sample_text_with_chapters = textwrap.dedent("""
    Ini adalah paragraf pengantar sebelum bab pertama dimulai.
    Tidak ada judul di sini.

    BAB 1: Pengenalan Konsep Dasar
    Ini adalah isi dari bab pertama. Menjelaskan konsep-konsep fundamental
    yang akan digunakan di seluruh buku.

    Bab II. Sejarah dan Perkembangan
    Ini adalah konten dari bab kedua. Membahas sejarah dari awal mula
    hingga perkembangan terkini. Baris ini masih bagian dari bab 2.

    BAGIAN 3 - Studi Kasus
    Ini adalah bagian studi kasus. Menerapkan semua teori yang telah
    dipelajari ke dalam contoh nyata.

    CHAPTER IV. KESIMPULAN
    Ini adalah bab kesimpulan. Merangkum semua materi.
    """)

    print("--- Menguji dengan teks yang memiliki struktur Bab ---")
    segmented_data = segment_content(sample_text_with_chapters)

    if segmented_data:
        for i, segment in enumerate(segmented_data):
            print(f"\n--- Segmen {i+1} ---")
            print(f"Judul: {segment['title']}")
            print(f"Konten (awal): {segment['content'][:100].strip()}...")
    else:
        print("Tidak ada segmen yang ditemukan.")

    print("\n" + "="*50 + "\n")

    sample_text_without_chapters = textwrap.dedent("""
    Dokumen ini tidak memiliki struktur bab yang jelas.
    Ini adalah paragraf pertama dari dokumen.

    Ini adalah paragraf kedua, yang membahas topik berbeda tetapi
    tanpa judul formal. Seluruh teks harus diperlakukan sebagai
    satu kesatuan.
    """)

    print("--- Menguji dengan teks tanpa struktur Bab ---")
    segmented_data_flat = segment_content(sample_text_without_chapters)
    if segmented_data_flat:
        for i, segment in enumerate(segmented_data_flat):
            print(f"\n--- Segmen {i+1} ---")
            print(f"Judul: {segment['title']}")
            print(f"Konten (awal): {segment['content'][:100].strip()}...")
    else:
        print("Tidak ada segmen yang ditemukan.")
