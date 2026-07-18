from pydantic import BaseModel, Field
from typing import List

class QueryRequest(BaseModel):
    """
    Skema untuk memvalidasi request body yang dikirim oleh pengguna.
    Pengguna wajib mengirimkan payload JSON berisi field 'question'.
    """
    question: str = Field(
        ..., 
        description="Pertanyaan karyawan mengenai panduan operasional atau SOP internal NusantaraCare"
    )

class DocumentSource(BaseModel):
    """
    Skema untuk menyusun metadata kutipan sumber (citation) 
    agar transparan dan dapat ditelusuri ke dokumen aslinya.
    """
    doc_id: str = Field(..., description="ID unik dokumen sumber")
    doc_title: str = Field(..., description="Judul besar dokumen")
    section_title: str = Field(..., description="Judul bab atau bagian SOP tempat informasi ditemukan")
    doc_version: str = Field(..., description="Versi dokumen (wajib v2.0 untuk dokumen aktif)")
    page_content: str = Field(..., description="Potongan teks asli dokumen yang dijadikan acuan")

class QueryResponse(BaseModel):
    """
    Skema akhir untuk response API yang dikembalikan ke pengguna.
    Menjamin response seragam dan memenuhi kriteria sukses manajemen.
    """
    answer: str = Field(..., description="Jawaban final berbasis konteks dokumen aktif")
    sources: List[DocumentSource] = Field(
        default=[], 
        description="Daftar kutipan sumber dokumen yang sah untuk mendukung jawaban"
    )
    status: str = Field(
        "SUCCESS", 
        description="Status respons untuk deteksi keamanan (SUCCESS, REJECTED, atau ERROR)"
    )