# AI Router Design (API Load Balancer)

## Latar Belakang

Aplikasi AI Tutor menggunakan beberapa API Key Google Gemini yang memiliki limit penggunaan (RPM dan RPD). Apabila seluruh pengguna menggunakan satu API Key yang sama, maka limit akan cepat habis sehingga pengguna lain tidak dapat menggunakan layanan.

Daripada mengganti API Key setiap kali limit tercapai untuk setiap request, sistem akan menggunakan konsep **AI Router** yang membagi pengguna ke beberapa "server" (API Key).

---

# Konsep

Setiap API Key dianggap sebagai sebuah **Server AI**.

Contoh:

- Server_A → API Key 1
- Server_B → API Key 2
- Server_C → API Key 3

Seluruh API Key disimpan di dalam file `.env`.

```env
SERVER_A=xxxxxxxxxxxxxxxx
SERVER_B=xxxxxxxxxxxxxxxx
SERVER_C=xxxxxxxxxxxxxxxx
```

Pengguna **tidak mengetahui** API mana yang digunakan. Mereka hanya terhubung dengan sebuah nama server.

---

# Cara Kerja

Saat pengguna pertama kali login menggunakan akun Google/email:

1. Sistem mengambil User ID dari database.
2. AI Router memeriksa apakah User ID tersebut sudah memiliki server.
3. Jika belum:
   - Router mencari server yang masih memiliki slot kosong.
   - User akan ditempatkan pada server tersebut.
   - Mapping User ID ↔ Server disimpan di database.
4. Jika sudah memiliki server:
   - Router langsung menggunakan server yang telah tersimpan.

Dengan cara ini, seorang pengguna akan **selalu menggunakan API yang sama** selama server tersebut masih aktif.

---

# Pembagian Pengguna

Setiap server hanya boleh menampung maksimal **15 pengguna**.

Contoh:

Server_A

- User 1
- User 2
- ...
- User 15

Server_B

- User 16
- User 17
- ...
- User 30

Server_C

- User 31
- User 32
- ...
- User 45

Apabila Server_A sudah penuh, maka pengguna baru otomatis ditempatkan ke Server_B.

Jika Server_B penuh, maka berpindah ke Server_C.

---

# Database

Diperlukan tabel untuk menyimpan hubungan antara User ID dan Server.

Contoh:

| User ID | Server |
|----------|---------|
| 101 | Server_A |
| 102 | Server_A |
| 103 | Server_B |
| 104 | Server_C |

Saat AI membutuhkan API Key:

```
User Login
      │
      ▼
Cari User ID
      │
      ▼
Cari Server User
      │
      ▼
Server_A
      │
      ▼
Ambil API Key Server_A
      │
      ▼
Gemini API
```

Dengan demikian, aplikasi utama tidak perlu mengetahui API Key secara langsung. Cukup mengetahui nama server yang dimiliki pengguna.

---

# Struktur File

```
.env

SERVER_A=xxxxxxxx
SERVER_B=xxxxxxxx
SERVER_C=xxxxxxxx
```

```
router/
│
├── ai_router.py
├── server_manager.py
└── database.py
```

---

# Tugas AI Router

AI Router bertanggung jawab untuk:

- Menentukan server bagi pengguna baru.
- Menyimpan mapping User ID ↔ Server.
- Mengambil API Key berdasarkan nama server.
- Memastikan jumlah pengguna pada setiap server tidak melebihi kapasitas.

---

# Flow

```
             User Login
                  │
                  ▼
         Apakah User Sudah Ada?
             │             │
            Ya            Tidak
             │             │
             ▼             ▼
     Ambil Server     Cari Server Kosong
             │             │
             │             ▼
             │      Simpan Mapping
             │             │
             └──────┬──────┘
                    ▼
          Ambil API Key Server
                    │
                    ▼
              Kirim ke Gemini
                    │
                    ▼
             Kembalikan Response
```

---

# Keuntungan Pendekatan Ini

- API Key tidak berganti setiap request.
- Pengguna selalu menggunakan server yang sama.
- Distribusi beban lebih merata.
- Implementasi lebih sederhana dibanding melakukan failover setiap request.
- Mudah menambah server baru (misalnya Server_D, Server_E, dan seterusnya).
- AI utama tidak perlu mengetahui API Key, cukup meminta API Key melalui AI Router berdasarkan User ID.

---

# Catatan

Pendekatan ini berfokus pada **load balancing berdasarkan jumlah pengguna**, bukan berdasarkan jumlah request.

Dengan asumsi setiap pengguna memiliki pola penggunaan yang relatif mirip, pembagian pengguna secara merata akan membantu mendistribusikan beban API dan mengurangi kemungkinan satu API Key mencapai limit lebih cepat dibanding yang lain.