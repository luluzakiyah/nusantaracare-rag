import os
from app.services.rag import RAGService

def main():
    print("🚀 Menginisialisasi RAG Service...")
    rag = RAGService()
    
    # 1. Pastikan folder data/raw_docs ada
    if not os.path.exists("data/raw_docs"):
        os.makedirs("data/raw_docs")
        print("📁 Folder 'data/raw_docs' berhasil dibuat. Pindahkan file .md Anda ke folder tersebut terlebih dahulu!")
        return

    print("📄 Membaca dokumen dan membangun basis data FAISS (Mohon tunggu)...")
    try:
        # Menjalankan fungsi embedding & pembuatan index
        rag.initialize_knowledge_base()
        
        # 2. Paksa simpan index FAISS dari memori ke folder lokal 'faiss_index'
        output_dir = "faiss_index"
        rag.vector_store.save_local(output_dir)
        
        print(f"✅ BERHASIL! Folder '{output_dir}' telah sukses dibuat di direktori utama.")
        print("Sekarang Anda sudah bisa menjalankan server Uvicorn kembali dengan aman.")
        
    except FileNotFoundError as e:
        print(f"❌ ERROR: {e}")
        print("Silakan pastikan nama file '.md' di dalam folder 'data/raw_docs/' sudah sama persis dengan yang tertulis di kode.")
    except Exception as e:
        print(f"❌ Terjadi kesalahan: {e}")

if __name__ == "__main__":
    main()