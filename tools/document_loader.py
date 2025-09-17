import os
from typing import List, Dict
import PyPDF2
import pdfplumber
from pathlib import Path


class DocumentLoader:
    """Handles loading and processing of various document formats"""

    def __init__(self, applications_dir: str = "Applications"):
        self.applications_dir = applications_dir

    def load_txt_file(self, file_path: str) -> str:
        """Load content from a text file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            return content.strip() if content.strip() else None
        except Exception as e:
            print(f"Error loading TXT file {file_path}: {e}")
            return None

    def load_md_file(self, file_path: str) -> str:
        """Load content from a markdown file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            return content.strip() if content.strip() else None
        except Exception as e:
            print(f"Error loading MD file {file_path}: {e}")
            return None

    def load_pdf_file(self, file_path: str) -> str:
        """Load content from a PDF file using pdfplumber for better text extraction"""
        try:
            text = ""
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"

            # Fallback to PyPDF2 if pdfplumber fails
            if not text.strip():
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"

            return text.strip() if text.strip() else None
        except Exception as e:
            print(f"Error loading PDF file {file_path}: {e}")
            return None

    def load_all_documents(self) -> List[Dict[str, str]]:
        """Load all supported documents from the applications directory"""
        documents = []

        if not os.path.exists(self.applications_dir):
            print(f"Applications directory '{self.applications_dir}' not found")
            return documents

        supported_extensions = {'.txt', '.md', '.pdf'}

        for file_path in Path(self.applications_dir).rglob('*'):
            if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
                file_path_str = str(file_path)
                content = None

                if file_path.suffix.lower() == '.txt':
                    content = self.load_txt_file(file_path_str)
                elif file_path.suffix.lower() == '.md':
                    content = self.load_md_file(file_path_str)
                elif file_path.suffix.lower() == '.pdf':
                    content = self.load_pdf_file(file_path_str)

                if content:
                    documents.append({
                        'filename': file_path.name,
                        'filepath': file_path_str,
                        'content': content,
                        'type': file_path.suffix.lower()[1:]  # Remove the dot
                    })
                else:
                    print(f"Skipped empty or unreadable file: {file_path_str}")

        print(f"Loaded {len(documents)} documents from {self.applications_dir}")
        return documents

    def get_document_summary(self) -> Dict[str, int]:
        """Get a summary of document types and counts"""
        documents = self.load_all_documents()
        summary = {}

        for doc in documents:
            doc_type = doc['type']
            summary[doc_type] = summary.get(doc_type, 0) + 1

        return summary


if __name__ == "__main__":
    # Test the document loader
    loader = DocumentLoader()
    docs = loader.load_all_documents()
    summary = loader.get_document_summary()

    print("Document Summary:")
    for doc_type, count in summary.items():
        print(f"  {doc_type.upper()}: {count} files")

    print("\nFirst few documents:")
    for i, doc in enumerate(docs[:3]):
        print(f"\n{i+1}. {doc['filename']} ({doc['type']})")
        print(f"   Content preview: {doc['content'][:200]}...")