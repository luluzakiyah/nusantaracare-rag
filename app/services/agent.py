import os
from google import genai
from google.genai import types
from app.services.rag import RAGService

class AgentService:
    def __init__(self):
        # Mengambil API Key secara aman dari environment variable (.env)
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("❌ Kunci API 'GEMINI_API_KEY' tidak ditemukan di file .env Anda!")
        
        # Inisialisasi Google GenAI Client versi terbaru
        self.client = genai.Client(api_key=api_key)
        
        # Inisialisasi RAGService agar dapat diakses oleh main.py saat startup
        self.rag_service = RAGService()

    def answer_question(self, question: str, retrieved_docs: list) -> dict:
        """
        Merumuskan jawaban menggunakan Gemini berdasarkan dokumen yang relevan dari FAISS.
        Mengembalikan 3 field wajib: answer, confidence_label, dan reason_code.
        """
        # 1. Jika dari awal FAISS tidak menemukan dokumen yang relevan
        if not retrieved_docs:
            return {
                "answer": "Informasi tidak ditemukan dalam dokumen operasional NusantaraCare v2.0 saat ini.",
                "confidence_label": "low",
                "reason_code": "no_relevant_context"
            }

        context_chunks = []
        for doc in retrieved_docs:
            meta = doc.metadata
            context_chunks.append(
                f"Dokumen: {meta.get('doc_title', 'SOP')}\n"
                f"Versi: {meta.get('doc_version', '2.0')}\n"
                f"Bagian: {meta.get('section_title', 'Umum')}\n"
                f"Isi: {doc.page_content}\n"
                f"---"
            )
            
        context_str = "\n".join(context_chunks)

        # System Prompt (Guardrails kepatuhan Versi 2.0 Aktif)
        system_prompt = (
            "Anda adalah Asisten GenAI Resmi NusantaraCare untuk panduan operasional internal karyawan.\n"
            "Tugas Anda adalah menjawab pertanyaan pengguna secara akurat, profesional, dan ramah "
            "HANYA berdasarkan konteks dokumen versi 2.0 yang disediakan.\n\n"
            "ATURAN KETAT:\n"
            "1. Jika informasi di dalam konteks menyebutkan aturan versi 2.0, gunakan aturan tersebut.\n"
            "2. Jangan pernah menggunakan atau menyarankan aturan dari versi lama (seperti v1.4).\n"
            "3. Jika jawaban tidak ditemukan di dalam konteks dokumen yang diberikan, Anda WAJIB menjawab "
            "secara persis: 'Informasi tidak ditemukan dalam dokumen operasional NusantaraCare v2.0 saat ini.' "
            "Jangan pernah mengarang informasi sendiri."
        )

        try:
            response = self.client.models.generate_content(
                model='gemini-2.0-flash',  # Atau ganti ke 'gemini-2.5-flash' jika diperlukan
                contents=f"Konteks Dokumen Resmi (v2.0 Aktif):\n{context_str}\n\nPertanyaan Karyawan: {question}",
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.0  # Faktual, meminimalisir halusinasi
                )
            )
            
            answer_text = response.text.strip()
            
            # Deteksi jika model mengembalikan penolakan atau indikasi tidak ditemukan
            if "tidak ditemukan dalam dokumen" in answer_text.lower() or "tidak tercantum" in answer_text.lower():
                return {
                    "answer": "Informasi tidak ditemukan dalam dokumen operasional NusantaraCare v2.0 saat ini.",
                    "confidence_label": "low",
                    "reason_code": "no_relevant_context"
                }
            
            # Kondisi sukses menemukan jawaban
            return {
                "answer": answer_text,
                "confidence_label": "high",
                "reason_code": "answered"
            }
            
        except Exception as e:
            # Tetap mengembalikan format 3 field meskipun terjadi error pada upstream API (e.g. Quota 429)
            return {
                "answer": f"❌ Gagal memproses permintaan melalui Gemini API. Detail kendala: {str(e)}",
                "confidence_label": "low",
                "reason_code": "api_error"
            }