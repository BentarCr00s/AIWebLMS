import PyPDF2
import io

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extracts text content from a given PDF file.

    Args:
        pdf_path: The file path to the PDF document.

    Returns:
        A string containing all the extracted text from the PDF.
        Returns an error message if the file is not found or cannot be processed.
    """
    try:
        text_content = ""
        with open(pdf_path, 'rb') as pdf_file:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            for page in pdf_reader.pages:
                text_content += page.extract_text() or ""
        return text_content
    except FileNotFoundError:
        return f"Error: File not found at {pdf_path}"
    except Exception as e:
        return f"Error processing PDF file: {e}"

if __name__ == '__main__':
    # This is an example of how to use the function.
    # To run this, you would need a PDF file named 'sample.pdf' in the same directory.
    # For now, this part will not execute as we don't have a sample PDF yet.

    # Create a dummy PDF for demonstration if it doesn't exist
    from PyPDF2 import PdfWriter

    try:
        open('sample.pdf', 'rb')
    except FileNotFoundError:
        writer = PdfWriter()
        writer.add_blank_page(width=210, height=297) # A4 page size in points
        with open("sample.pdf", "wb") as f:
            writer.write(f)

        # We can't easily add text to a PDF with PyPDF2, so this will be a blank PDF.
        # This is just to ensure the script can run without error.
        print("Created a blank 'sample.pdf' for testing.")


    file_path = 'sample.pdf'
    extracted_text = extract_text_from_pdf(file_path)

    if "Error:" not in extracted_text:
        print(f"Successfully extracted text from {file_path}.")
        # As the created PDF is blank, the extracted text will be empty.
        print("Extracted Text (first 500 chars):", extracted_text[:500])
    else:
        print(extracted_text)
