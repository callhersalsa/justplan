"""Azure Blob Storage wrapper for project file handling."""

import io
import mimetypes
import fitz  # PyMuPDF
from datetime import datetime, timedelta

from azure.storage.blob import (
    BlobServiceClient,
    generate_blob_sas,
    BlobSasPermissions,
)

from docx import Document
from app.config import get_settings

settings = get_settings()

_blob_client: BlobServiceClient | None = None


# =========================================================
# CLIENT INITIALIZATION
# =========================================================

def get_blob_client() -> BlobServiceClient:
    """Lazy initialization of BlobServiceClient."""
    global _blob_client

    if _blob_client is None:
        _blob_client = BlobServiceClient.from_connection_string(
            settings.AZURE_STORAGE_CONNECTION_STRING
        )

    return _blob_client


def get_container():
    client = get_blob_client()
    return client.get_container_client(settings.AZURE_STORAGE_CONTAINER)


# =========================================================
# FILE OPERATIONS
# =========================================================

def upload_file(file, project_id: str) -> str:
    """Uploads file to Azure Blob Storage."""

    try:
        timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
        blob_name = f"{project_id}/{timestamp}_{file.filename}"

        container = get_container()

        container.upload_blob(
            name=blob_name,
            data=file.file,
            overwrite=True,
        )

        client = get_blob_client()

        return (
            f"https://{client.account_name}.blob.core.windows.net/"
            f"{settings.AZURE_STORAGE_CONTAINER}/{blob_name}"
        )

    except Exception as e:
        raise RuntimeError(f"Blob upload failed: {e}")


def download_as_text(blob_url: str) -> str:
    """Downloads and extracts TXT/DOCX/PDF text."""

    try:
        blob_name = blob_url.split(
            f"/{settings.AZURE_STORAGE_CONTAINER}/"
        )[-1]

        container = get_container()
        blob_data = container.download_blob(blob_name).readall()

        mime_type, _ = mimetypes.guess_type(blob_name)

        # TXT
        if mime_type == "text/plain":
            return blob_data.decode("utf-8", errors="ignore")

        # DOCX
        if (
            mime_type
            == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            or blob_name.endswith(".docx")
        ):
            document = Document(io.BytesIO(blob_data))
            return "\n".join(p.text for p in document.paragraphs)

        # PDF
        if mime_type == "application/pdf" or blob_name.endswith(".pdf"):
            text_segments = []
            with fitz.open(stream=blob_data, filetype="pdf") as pdf_doc:
                for page in pdf_doc:
                    text_segments.append(page.get_text())
            return "\n".join(text_segments)

        raise ValueError(f"Unsupported file type: {blob_name}")

    except Exception as e:
        raise RuntimeError(f"Blob download failed: {e}")


def delete_blob(blob_url: str) -> bool:
    """Deletes blob from Azure Blob Storage."""

    try:
        blob_name = blob_url.split(
            f"/{settings.AZURE_STORAGE_CONTAINER}/"
        )[-1]

        container = get_container()
        container.delete_blob(blob_name)

        return True

    except Exception:
        return False


def get_sas_url(blob_url: str, expiry_hours: int = 24) -> str:
    """Generates temporary SAS URL."""

    blob_name = blob_url.split(
        f"/{settings.AZURE_STORAGE_CONTAINER}/"
    )[-1]

    expiry_time = datetime.utcnow() + timedelta(hours=expiry_hours)

    client = get_blob_client()

    sas_token = generate_blob_sas(
        account_name=client.account_name,
        container_name=settings.AZURE_STORAGE_CONTAINER,
        blob_name=blob_name,
        permission=BlobSasPermissions(read=True),
        expiry=expiry_time,
    )

    return (
        f"https://{client.account_name}.blob.core.windows.net/"
        f"{settings.AZURE_STORAGE_CONTAINER}/{blob_name}"
        f"?{sas_token}"
    )


# =========================================================
# STARTUP / SHUTDOWN
# =========================================================

def warm_up():
    """Warm up Azure Blob service."""

    try:
        client = get_blob_client()
        client.get_service_properties()
        print("✓ Azure Blob service warmup successful.")

    except Exception as e:
        print(f"⚠ Azure Blob service warmup failed: {e}")


def close_connections():
    """Reset blob client (no real async close exists)."""

    global _blob_client

    _blob_client = None
    print("✓ Azure Blob client reset.")