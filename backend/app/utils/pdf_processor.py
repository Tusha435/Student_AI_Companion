"""
PDF Processor Utility
Processes PDF documents containing psychology resources
Extracts text and adds to vector store
Implements requirement #5: PDF psychology resources
"""

from typing import List, Dict, Optional
import PyPDF2
import pdfplumber
import os
from pathlib import Path
from app.config import get_settings
from app.services.vector_store import vector_store
from loguru import logger


class PDFProcessor:
    """Utility for processing PDF documents"""

    def __init__(self):
        self.settings = get_settings()
        os.makedirs(self.settings.pdf_dir, exist_ok=True)

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract text from PDF file

        Args:
            pdf_path: Path to PDF file

        Returns:
            Extracted text content
        """
        try:
            # Try with pdfplumber first (better for complex PDFs)
            with pdfplumber.open(pdf_path) as pdf:
                text = ""
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"
                return text.strip()

        except Exception as e:
            logger.warning(f"pdfplumber failed, trying PyPDF2: {e}")

            try:
                # Fallback to PyPDF2
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    text = ""
                    for page in pdf_reader.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n\n"
                    return text.strip()

            except Exception as e2:
                logger.error(f"Failed to extract text from PDF: {e2}")
                return ""

    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """
        Split text into chunks for vector storage

        Args:
            text: Input text
            chunk_size: Size of each chunk in characters
            overlap: Overlap between chunks

        Returns:
            List of text chunks
        """
        if not text:
            return []

        chunks = []
        start = 0

        while start < len(text):
            end = start + chunk_size

            # Try to break at sentence or paragraph boundary
            if end < len(text):
                # Look for period, newline, or space
                for char in ['\n\n', '\n', '. ', ' ']:
                    last_break = text.rfind(char, start, end)
                    if last_break != -1:
                        end = last_break + len(char)
                        break

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            start = end - overlap

        return chunks

    def process_pdf_to_vector_store(
        self,
        pdf_path: str,
        metadata: Optional[Dict] = None
    ) -> bool:
        """
        Process PDF and add to vector store

        Args:
            pdf_path: Path to PDF file
            metadata: Optional metadata for the document

        Returns:
            Success status
        """
        try:
            # Extract text
            logger.info(f"Processing PDF: {pdf_path}")
            text = self.extract_text_from_pdf(pdf_path)

            if not text:
                logger.error(f"No text extracted from {pdf_path}")
                return False

            # Chunk text
            chunks = self.chunk_text(text, chunk_size=800, overlap=150)
            logger.info(f"Created {len(chunks)} chunks from PDF")

            # Prepare metadata
            pdf_name = os.path.basename(pdf_path)
            if metadata is None:
                metadata = {}

            metadata.update({
                'source': 'pdf',
                'filename': pdf_name,
                'type': 'psychology_resource'
            })

            # Create metadata for each chunk
            metadatas = []
            for i, chunk in enumerate(chunks):
                chunk_metadata = metadata.copy()
                chunk_metadata['chunk_id'] = i
                chunk_metadata['total_chunks'] = len(chunks)
                metadatas.append(chunk_metadata)

            # Add to vector store
            success = vector_store.add_documents(
                documents=chunks,
                metadatas=metadatas
            )

            if success:
                logger.info(f"Successfully added PDF to vector store: {pdf_name}")
            else:
                logger.error(f"Failed to add PDF to vector store: {pdf_name}")

            return success

        except Exception as e:
            logger.error(f"Error processing PDF: {e}")
            return False

    def process_all_pdfs_in_directory(self, directory: Optional[str] = None) -> Dict[str, bool]:
        """
        Process all PDF files in a directory

        Args:
            directory: Directory path (default: settings.pdf_dir)

        Returns:
            Dictionary of filename -> success status
        """
        if directory is None:
            directory = self.settings.pdf_dir

        results = {}

        # Find all PDF files
        pdf_files = list(Path(directory).glob("*.pdf"))

        if not pdf_files:
            logger.warning(f"No PDF files found in {directory}")
            return results

        logger.info(f"Found {len(pdf_files)} PDF files to process")

        # Process each PDF
        for pdf_path in pdf_files:
            filename = pdf_path.name
            success = self.process_pdf_to_vector_store(
                str(pdf_path),
                metadata={'category': 'child_psychology', 'grade_range': '6-12'}
            )
            results[filename] = success

        # Summary
        successful = sum(1 for v in results.values() if v)
        logger.info(f"Processed {successful}/{len(pdf_files)} PDFs successfully")

        return results


# Singleton instance
pdf_processor = PDFProcessor()
