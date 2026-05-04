import os
from serpapi import GoogleSearch
from pymongo import MongoClient

# --- CONFIGURATION ---
# Ganti API_KEY dengan key SerpApi Anda jika berbeda
SERPAPI_KEY = "ae3c2a847b6d8ea4c9634cc85474530d4e95fe9d934c972095712fccfd5ff03f"

# URI MongoDB Atlas dari user
MONGO_URI = "mongodb+srv://hafizzada15_db_user:HpxQwitet128535@cluster16.zrqnpxj.mongodb.net/"

# Ganti query di bawah ini dengan daerah asal Anda masing-masing
# Contoh: "Cafe di Jakarta", "Bengkel di Surabaya", dll.
SEARCH_QUERY = "Tempat Wisata di Pacitan" 

def fetch_and_store_data():
    print(f"--- Memulai pencarian untuk: '{SEARCH_QUERY}' ---")
    
    # 1. Setup SerpApi Search
    params = {
        "engine": "google_maps",
        "q": SEARCH_QUERY,
        "api_key": SERPAPI_KEY,
        "type": "search"
    }

    search = GoogleSearch(params)
    results = search.get_dict()
    
    # Ambil data dari 'local_results'
    local_results = results.get("local_results", [])
    
    if not local_results:
        print("Data tidak ditemukan atau limit API tercapai.")
        return

    print(f"Berhasil mengambil {len(local_results)} data dari SerpApi.")

    # 2. Setup MongoDB Connection
    client = None
    try:
        # Menambahkan tlsAllowInvalidCertificates=True untuk menghindari hang SSL di Windows
        client = MongoClient(MONGO_URI, tlsAllowInvalidCertificates=True)
        db = client['praktikum_db'] # Nama database
        collection = db['google_maps_locations'] # Nama koleksi
        
        # 3. Simpan data ke MongoDB
        # Bersihkan koleksi sebelumnya agar tidak duplikat saat dijalankan ulang
        collection.delete_many({}) 
        print("Data lama dibersihkan (untuk mencegah duplikat).")

        data_to_insert = local_results[:10] if len(local_results) >= 10 else local_results
        
        if data_to_insert:
            result = collection.insert_many(data_to_insert)
            print(f"Berhasil menyimpan {len(result.inserted_ids)} data ke MongoDB Atlas.")
        else:
            print("Tidak ada data untuk disimpan.")

        # 4. Tampilkan data yang tersimpan untuk verifikasi
        print("\n--- Data yang tersimpan di MongoDB: ---")
        for doc in collection.find().limit(5):
            print(f"- {doc.get('title')} ({doc.get('address')})")
        print("... (dan data lainnya)")

    except Exception as e:
        print(f"Terjadi kesalahan pada MongoDB: {e}")
    finally:
        if client:
            client.close()

if __name__ == "__main__":
    # Pastikan library sudah terinstall:
    # pip install google-search-results pymongo dnspython
    
    fetch_and_store_data()
