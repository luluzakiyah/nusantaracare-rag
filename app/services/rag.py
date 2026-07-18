import os
import re
from typing import List, Any
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

load_dotenv()

class RAGService:
    def __init__(self):
        # Menggunakan model embedding sumber terbuka yang efisien
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.vector_store = None
        self.doc_path = "data/raw_docs/nusantaracare_panduan_operasional_internal_v2.md"
        
    def initialize_knowledge_base(self):
        """
        Membaca dokumen internal NusantaraCare, melakukan pemotongan (chunking) cerdas,
        menyuntikkan metadata, dan membangun Vector Database FAISS.
        """
        if not os.path.exists(self.doc_path):
            raise FileNotFoundError(f"Dokumen tidak ditemukan di lokasi: {self.doc_path}")
            
        with open(self.doc_path, "r", encoding="utf-8") as f:
            text = f.read()
            
        # Strategi Pemotongan: Memisahkan dokumen berdasarkan Heading '## ' (Sub-bab SOP)
        sections = re.split(r'(?=^## )', text, flags=re.MULTILINE)
        
        chunks = []
        metadatas = []
        
        base_meta = {
            "doc_id": "NC-OPS-001",
            "doc_title": "Panduan Operasional Layanan Internal NusantaraCare",
            "doc_version": "2.0",
            "effective_date": "2026-07-01"
        }
        
        # Potong lagi jika sub-bab terlalu panjang (max 800 karakter, overlap 150)
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)
        
        for section in sections:
            if not section.strip():
                continue
                
            header_match = re.search(r'^##\s+(.*)', section, re.MULTILINE)
            section_title = header_match.group(1).strip() if header_match else "Umum"
            
            # --- PROTEKSI KETAT: DETEKSI ARSIP NONAKTIF v1.4 ---
            is_active = True
            version = "2.0"
            if "Arsip Kebijakan v1.4" in section or "v1.4" in section_title:
                is_active = False
                version = "1.4"
            # --------------------------------------------------
                
            sub_chunks = text_splitter.split_text(section)
            for i, sub_chunk in enumerate(sub_chunks):
                chunks.append(sub_chunk)
                metadatas.append({
                    **base_meta,
                    "chunk_id": f"{base_meta['doc_id']}_{section_title.replace(' ', '_')}_{i}",
                    "section_title": section_title,
                    "doc_version": version,
                    "is_active": is_active
                })
                
        # Membangun Vector Store FAISS di dalam memori
        self.vector_store = FAISS.from_texts(chunks, self.embeddings, metadatas=metadatas)
        
    def retrieve_context(self, query: str, top_k: int = 3) -> List[Any]:
        """
        Mengambil potongan teks (chunk) yang paling relevan berdasarkan pertanyaan karyawan.
        HANYA mengambil dokumen yang berstatus aktif (is_active == True).
        """
        if not self.vector_store:
            self.initialize_knowledge_base()
            
        # Pencarian kemiripan dengan filter ketat metadata is_active=True
        docs_and_scores = self.vector_store.similarity_search_with_score(
            query, 
            k=top_k * 2, 
            filter=lambda metadata: metadata.get("is_active") is True
        )
        
        # Threshold Filtering: Menepis pencarian yang melantur / tidak relevan
        valid_contexts = []
        for doc, score in docs_and_scores:
            if score < 1.2: 
                valid_contexts.append(doc)
                
        return valid_contexts[:top_k]