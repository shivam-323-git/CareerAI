"""
IntelliRAG — Document Loader

Supports loading documents from multiple sources:
- PDF files (via PyPDF)
- Markdown files
- Web pages (via URL scraping)

Each loader returns a list of LangChain Document objects with metadata.
"""

from pathlib import Path
from typing import List

from langchain_core.documents import Document
from langchain_community.document_loaders import (
    PyPDFLoader,
    UnstructuredMarkdownLoader,
    WebBaseLoader,
)


def load_pdf(file_path: str | Path) -> List[Document]:
    """Load and parse a PDF file into Document objects.

    Args:
        file_path: Path to the PDF file.

    Returns:
        List of Document objects, one per page.
    """
    loader = PyPDFLoader(str(file_path))
    documents = loader.load()
    # Inject source metadata for citation tracking
    for doc in documents:
        doc.metadata["source_type"] = "pdf"
        doc.metadata["source_file"] = str(file_path)
    return documents


def load_markdown(file_path: str | Path) -> List[Document]:
    """Load a Markdown file into Document objects.

    Args:
        file_path: Path to the Markdown file.

    Returns:
        List of Document objects.
    """
    loader = UnstructuredMarkdownLoader(str(file_path))
    documents = loader.load()
    for doc in documents:
        doc.metadata["source_type"] = "markdown"
        doc.metadata["source_file"] = str(file_path)
    return documents


def load_web(url: str) -> List[Document]:
    """Scrape and load a web page into Document objects.

    Args:
        url: The URL to scrape.

    Returns:
        List of Document objects.
    """
    loader = WebBaseLoader(url)
    documents = loader.load()
    for doc in documents:
        doc.metadata["source_type"] = "web"
        doc.metadata["source_url"] = url
    return documents


def load_directory(dir_path: str | Path) -> List[Document]:
    """Load all supported documents from a directory.

    Scans for .pdf, .md files and processes each.

    Args:
        dir_path: Path to the directory containing documents.

    Returns:
        Combined list of Document objects from all files.
    """
    dir_path = Path(dir_path)
    all_documents: List[Document] = []

    for pdf_file in dir_path.glob("**/*.pdf"):
        all_documents.extend(load_pdf(pdf_file))

    for md_file in dir_path.glob("**/*.md"):
        all_documents.extend(load_markdown(md_file))

    return all_documents
