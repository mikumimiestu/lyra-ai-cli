export const repository = 'https://github.com/mikumimiestu/lyra-ai-cli';
export const version = __AMAGI_CLI_VERSION__;
export const installers = [
  { label: 'macOS / Linux', shell: 'Terminal', command: 'curl -fsSL https://astbyte.my.id/install.sh | bash' },
  { label: 'Windows', shell: 'PowerShell', command: 'iwr -useb https://astbyte.my.id/install.ps1 | iex' },
  { label: 'pip', shell: 'Python', command: `pip install git+https://github.com/mikumimiestu/lyra-ai-cli.git` },
];
export const models = [
  { name: 'Lyra Luma 6.5', id: 'lyra-luma-6-1', reasoning: true, default: false },
  { name: 'Lyra Luma 4 mini', id: 'lyra-luma-4-mini', reasoning: false, default: false },
  { name: 'Lyra Orpheus 6', id: 'lyra-orpheus-6', reasoning: true, default: true },
  { name: 'Lyra Eurydice 6', id: 'lyra-eurydice-6', reasoning: true, default: false },
  { name: 'Lyra Luma Flash', id: 'lyra-luma-flash', reasoning: false, default: false },
];
export const commands = [
  { name: '/undo', group: 'File & project', description: 'Urungkan perubahan file terakhir dari Lyra. Diff ditampilkan dan izin diminta dulu. /undo list menampilkan daftar yang bisa diurungkan.', example: '/undo' },
  { name: '/compact', group: 'Sesi & model', description: 'Ringkas percakapan sebelum permintaan terakhir menjadi satu ringkasan, supaya konteks (ctx di footer) longgar kembali.', example: '/compact fokus ke tes' },
  { name: '/resume', group: 'Sesi & model', description: 'Lanjutkan percakapan yang tersimpan lewat menu panah. /resume hapus menghapus semua riwayat tersimpan.', example: '/resume' },
  { name: '/mode', group: 'Sesi & model', description: 'Atur persetujuan otomatis: ask (tanya dulu), edit (auto-setuju edit file), atau all (tanpa tanya, perintah berbahaya tetap diminta izin). Shift+Tab juga berganti mode.', example: '/mode edit' },
  { name: '/status', group: 'Sesi & model', description: 'Ringkasan sesi: versi, model, direktori, cara masuk, perkiraan konteks, tugas, persetujuan, perubahan yang bisa diurungkan, dan daemon. API key tidak ditampilkan.', example: '/status' },
  { name: '/todos', group: 'Sesi & model', description: 'Lihat daftar tugas yang sedang dikerjakan Lyra pada pekerjaan multi-langkah.', example: '/todos' },
  { name: '/details', group: 'Sesi & model', description: 'Lihat lima aktivitas tool terakhir dari riwayat maksimal 20 aktivitas di memori.', example: '/details' },
  { name: '/model', group: 'Sesi & model', description: 'Buka pilihan model Lyra. Pilihan disimpan untuk sesi berikutnya.', example: '/model' },
  { name: '/reasoning', group: 'Sesi & model', description: 'Pilih tingkat penalaran low atau medium.', example: '/reasoning' },
  { name: '/clear', group: 'Sesi & model', description: 'Bersihkan riwayat percakapan pada sesi aktif.', example: '/clear' },
  { name: '/history', group: 'Sesi & model', description: 'Lihat ringkasan 10 pesan terakhir dari percakapan aktif.', example: '/history' },
  { name: '/memory', group: 'Memori & waktu', description: 'Buka menu memori: catatan tampil bernomor lengkap dengan tanggalnya, lalu tambah atau hapus. Tampilannya hilang dari layar saat menu ditutup.', example: '/memory' },
  { name: '/time', group: 'Memori & waktu', description: 'Tampilkan tanggal, waktu, dan zona waktu komputer.', example: '/time' },
  { name: '/reminder', group: 'Memori & waktu', description: 'Buka menu pengingat: buat, lihat, batalkan, atau cek daemon.', example: '/reminder' },
  { name: '/project', group: 'File & project', description: 'Buka wizard untuk memilih tipe, nama, direktori, dan (untuk React, Vue, Svelte, Next.js, Django, Flask, PHP) pemasangan Tailwind CSS beserta konfigurasinya.', example: '/project' },
  { name: '/init', group: 'File & project', description: 'Minta Lyra mempelajari project dan menulis (atau memperbarui) LYRA.md berisi panduan khusus project. Penulisan tetap lewat diff dan izin.', example: '/init' },
  { name: '/instruksi', group: 'File & project', description: 'Tampilkan file LYRA.md yang sedang dimuat beserta ukurannya.', example: '/instruksi' },
  { name: '/cd', group: 'File & project', description: 'Pindah direktori kerja aktif. Sertakan path direktori tujuan.', example: '/cd ~/projects' },
  { name: '/ls', group: 'File & project', description: 'Lihat isi folder. Path opsional; default ke direktori aktif.', example: '/ls .' },
  { name: '/run', group: 'File & project', description: 'Jalankan perintah terminal dari direktori aktif, melalui konfirmasi eksekusi.', example: '/run git status' },
  { name: '/telegram', group: 'Telegram', description: 'Hubungkan Lyra ke bot Telegram milikmu: setup (tempel token dari @BotFather), pair (kode baru), on, off, putus (lepas chat), hapus (hapus token), dan status. Selama CLI atau gateway berjalan, kamu bisa menyuruh Lyra bekerja dari phone.', example: '/telegram setup' },
  { name: 'amagi gateway', group: 'Telegram', description: 'Jalankan Lyra tanpa layar, hanya mendengarkan Telegram. Jalan di Windows, macOS, dan Linux. Opsi: --cwd FOLDER, lalu status, stop, dan install (agar hidup otomatis saat login).', example: 'amagi gateway --cwd ~/proyek' },
  { name: '/update', group: 'Aplikasi', description: 'Cek versi terbaru di server rilis (astbyte.my.id, cadangan GitHub) dan pilih apakah ingin memperbarui. File diverifikasi dengan SHA256SUMS dan baru ditulis setelah semuanya lengkap.', example: '/update' },
  { name: '/restart', group: 'Aplikasi', description: 'Mulai ulang Lyra, misalnya setelah /update, tanpa mengetik amagi lagi.', example: '/restart' },
  { name: '/version', group: 'Aplikasi', description: 'Tampilkan versi CLI yang terpasang.', example: '/version' },
  { name: '/login', group: 'Akun & kuota', description: 'Masuk dengan akun AstByte. CLI menampilkan kode dan tautan; buka tautan itu di perangkat apa pun (juga bila mesinnya tanpa browser), setujui kodenya, dan terminal ikut masuk. Password tidak pernah diketik di terminal.', example: '/login' },
  { name: '/logout', group: 'Akun & kuota', description: 'Keluar dari akun AstByte di perangkat ini.', example: '/logout' },
  { name: '/kuota', group: 'Akun & kuota', description: 'Lihat sisa token pada jendela 5 jam dan jendela mingguan, tier, waktu reset, dan apakah saldo developer aktif sebagai cadangan.', example: '/kuota' },
  { name: '/reset-key', group: 'Aplikasi', description: 'Hapus key dari konfigurasi dan masukkan API key pengganti.', example: '/reset-key' },
  { name: '/help', group: 'Aplikasi', description: 'Tampilkan bantuan dan daftar perintah di terminal. /help diikuti nama perintah menampilkan detail dan contohnya.', example: '/help project' },
  { name: 'exit', group: 'Aplikasi', description: 'Keluar dari Amagi. Bisa juga menggunakan quit.', example: 'exit' },
];

export const shortcuts = [
  { keys: 'Enter', action: 'Kirim pesan. Saat Lyra bekerja, pesan masuk antrean' },
  { keys: 'Alt+Enter / Ctrl+J', action: 'Tambah baris' },
  { keys: 'Tab / ↑ ↓', action: 'Pilih saran perintah atau file' },
  { keys: 'Shift+Tab', action: 'Ganti mode persetujuan' },
  { keys: 'Esc', action: 'Hentikan jawaban yang sedang mengalir' },
  { keys: 'Ctrl+C', action: 'Hentikan proses, atau kosongkan draft' },
  { keys: 'Ctrl+D', action: 'Keluar saat input kosong' },
];

export const releases = [
  { version: '2.12.21', title: 'Lyra Luma 6.5.', changes: [
    'Lyra Luma 6.5 menggantikan nama Lyra Luma 6.1 di pilihan model, bilah status, dan dokumentasi. Modelnya sama dan id-nya tetap lyra-luma-6-1, jadi pilihan yang sudah tersimpan tidak berubah.',
    'Nama lama lyra-luma-6.1 tetap diterima, ditambah lyra-luma-6.5 dan lyra-luma-6-5 sebagai alias.',
    'Situs ini memakai logo baru Amagi (gerbang).',
  ], commit: '' },
  { version: '2.12.12', title: 'Gateway tanpa layar dan lebih banyak perintah Telegram.', changes: [
    'amagi gateway menjalankan Lyra tanpa tampilan terminal, hanya mendengarkan Telegram, dengan otak yang sama. Jalan di Windows, macOS, dan Linux, dan tetap hidup setelah terminal ditutup. Ada gateway status, stop, dan install (file launchd, systemd, atau perintah schtasks agar hidup otomatis saat login).',
    'Perintah baru di Telegram: /new, /kuota, /model, /reasoning, /todos, /undo, /compact, /cd, /pwd, /ls, /memori, /ingat, /waktu, dan /versi, selain /status, /stop, dan /help.',
    'Windows dan terminal klasik kini bisa memasangkan chat lewat /telegram setup, lalu menjalankan amagi gateway. Yang sudah dipasangkan tidak perlu pairing ulang.',
    'Jaringan lebih ramah: kegagalan setup dicoba ulang tiga kali dengan pesan yang benar, dan Lyra memberi tahu sekali bila Telegram tidak terjangkau serta saat tersambung kembali.',
  ], commit: 'ba19cea' },
  { version: '2.12.11', title: 'Kendalikan Lyra dari Telegram.', changes: [
    '/telegram menghubungkan Lyra ke bot Telegram milikmu. Selama CLI terbuka, pesan dari phone diteruskan ke Lyra dan jawaban akhirnya dikirim balik beserta ringkasan langkah.',
    'Aman bawaan: hanya satu chat pribadi yang dilayani dan yang lain tidak dibalas sama sekali, kode pairing sekali pakai dan terkunci setelah lima tebakan salah, dan pesan yang dikirim saat CLI tertutup diabaikan.',
    'Setiap penulisan file atau perintah dari Telegram meminta izin lewat tombol Izinkan/Tolak, tidak pernah otomatis, dan ditolak bila tidak dijawab. Perintah berbahaya langsung ditolak dan hanya bisa disetujui di terminal.',
    'File konfigurasi yang berisi API key dan token bot kini disimpan dengan izin hanya-pengguna (0600). deploy/publish.sh mengunggah isi commit terakhir.',
  ], commit: '6811e2e' },
  { version: '2.12.10', title: 'Dokumen Office dan pemeriksaan sintaks.', changes: [
    'read_file dan @file membaca .docx, .xlsx, .pptx, dan .pdf sebagai teks terstruktur: judul dan tabel Word, sel Excel lengkap dengan alamat dan rumus, slide PowerPoint beserta catatan, dan halaman PDF.',
    'edit_document mengubah Word, Excel, dan PowerPoint lewat daftar operasi, dengan preview diff teks, cadangan otomatis ke ~/.amagi_backups, dan /undo. create_document membuat dokumen baru, dan fill_template mengisi penanda {{kunci}} (juga menjadi banyak dokumen dari baris data, maksimal 50).',
    'Workbook berisi grafik, gambar, atau pivot hanya diubah sebagai salinan karena menyimpan ulang menghilangkannya. write_file dan edit_file menolak dokumen supaya tidak merusaknya.',
    'Setelah mengubah file kode, Lyra memeriksa sintaks (Python, JSON, XML, CSS, HTML, dan PHP, JavaScript, shell bila alatnya terpasang) dan memperbaiki sendiri bila ada kesalahan.',
  ], commit: '78a8073' },
  { version: '2.12.9', title: 'Server rilis sendiri dan verifikasi checksum.', changes: [
    'Installer dan /update kini mengambil file dari astbyte.my.id, dengan GitHub sebagai cadangan otomatis bila server itu tidak terjangkau.',
    'Setiap file diperiksa dengan SHA256SUMS. File yang tidak cocok atau tidak terdaftar ditolak, dan update ditulis hanya setelah semua file lengkap sehingga tidak ada campuran versi lama dan baru.',
    'deploy/setup-vps.sh dan deploy/publish.sh menyiapkan server dan mengunggah rilis dengan checksum.',
  ], commit: 'cf83f11' },
  { version: '2.12.8', title: 'Kuota 5 jam dan mingguan.', changes: [
    'Kuota harian diganti jendela 5 jam (dimulai saat pesan pertama) dan batas mingguan. /kuota menampilkan keduanya, dan footer memakai jendela yang paling ketat.',
    'Tetap aman bila backend masih mengirim format lama: bagian mingguan disembunyikan, tidak error.',
  ], commit: '78b1e0c' },
  { version: '2.12.7', title: 'Tailwind di /project, tampilan rapi, dan Python otomatis.', changes: [
    '/project menanyakan Tailwind CSS lalu mengatur konfigurasinya: plugin Vite dan import CSS untuk React, Vue, dan Svelte; flag untuk Next.js; Tailwind CLI untuk Django, Flask, dan PHP.',
    '/memory tampil bernomor dan rapi di dalam menu. /status, /todos, /time, /kuota, dan /instruksi hilang dari layar saat ditutup.',
    'Dialog izin meringkas isi file panjang pada perintah cat <<EOF; ketik v untuk melihat semuanya.',
    'Installer menawarkan memasang Python bila belum ada: apt, dnf, pacman, Homebrew, winget, atau installer python.org sesuai sistem.',
  ], commit: 'c2cfbb8' },
  { version: '2.12.6', title: 'Pembuatan project yang aman dan jujur.', changes: [
    'Perintah framework dijalankan tanpa shell dan nama project divalidasi, sehingga nama berbahaya ditolak sebelum apa pun berjalan.',
    'Satu konfirmasi yang menampilkan perintah persis. Flag Next.js dan alur Django dibetulkan, installer tidak menunggu input, dan Esc menghentikan langkah yang berjalan.',
    'Kegagalan dilaporkan dengan ujung lognya, hasil diperiksa sebelum dinyatakan berhasil, dan alat yang belum terpasang diberi petunjuk. Svelte, Flask, dan Flutter ditambahkan.',
  ], commit: '13411bb' },
  { version: '2.12.5', title: 'Kepala Nexara, Windows, dan editor yang hilang.', changes: [
    'Maskot di awal kini hanya kepala Nexara. Windows Terminal, VS Code, dan ConEmu dikenali sebagai warna penuh sehingga maskot tampil.',
    'Tanpa prompt_toolkit, input tidak lagi tampil sebagai garis putus-putus. Lyra menawarkan memasangnya, dan /update ikut memasang paket yang hilang.',
  ], commit: 'db411a4' },
  { version: '2.12.4', title: 'LYRA.md, markdown lengkap, dan CI.', changes: [
    'LYRA.md berisi panduan khusus project yang dibaca otomatis. /init meminta Lyra menulisnya dan /instruksi menampilkan file yang dimuat. Maksimal 20 KB per file dan 40 KB total, tanpa symlink keluar project.',
    'Markdown lebih lengkap: tautan, gambar, coretan, kotak centang, kutipan bersarang, dan daftar bersarang lebih dalam.',
    'GitHub Actions menjalankan tes di macOS, Linux, dan Windows serta menguji installer.',
  ], commit: 'd82dc85' },
  { version: '2.12.3', title: 'Judul markdown level 4 sampai 6.', changes: [
    'Judul dengan #### sampai ###### tampil sebagai judul, tidak lagi sebagai teks mentah berawalan pagar.',
  ], commit: '46392ba' },
  { version: '2.12.2', title: 'Maskot Nexara dan jawaban yang rapi.', changes: [
    'Logo ASCII di awal sesi diganti maskot Nexara dari pixel art, bersebelahan dengan empat baris info. Terminal sempit atau tanpa warna memakai header teks.',
    'Jawaban panjang dibungkus per kata dengan indentasi menggantung, tidak lagi terpotong di tengah kata.',
    'Dialog izin lebih ringkas: perintah di samping bar dan satu baris info.',
  ], commit: '65d282c' },
  { version: '2.12.1', title: 'Bantuan per perintah dan mode satu kali tanya.', changes: [
    '/help diikuti nama perintah menampilkan detailnya, lengkap dengan alias dan saran bila salah ketik.',
    'amagi -p "pertanyaan" menjawab sekali ke stdout lalu keluar, memakai tool baca-saja. Juga tersedia --version dan --help.',
    'Footer menampilkan sisa kuota dan jumlah pesan dalam antrean.',
  ], commit: 'a1bdd8b' },
  { version: '2.12.0', title: 'Edit presisi, urungkan, ringkas, lanjutkan.', changes: [
    'edit_file mengganti hanya potongan teks yang tepat. Teks yang ambigu atau tidak ditemukan ditolak dengan petunjuk, dan akhir baris Windows dipertahankan.',
    'search mencari dengan regex atau glob dan melewati folder sampah serta file biner. Langkah baca-saja dilipat menjadi satu baris.',
    '/undo mengembalikan perubahan file terakhir dari Lyra setelah menampilkan diff. /compact meringkas percakapan lama. Percakapan tersimpan otomatis dan bisa dilanjutkan dengan /resume atau amagi --continue.',
  ], commit: 'a8296fa' },
  { version: '2.11.0', title: 'Login akun AstByte dan kuota harian.', changes: [
    'Pilih Login dengan akun AstByte atau API key saat pertama kali. Login memakai kode perangkat di browser, tanpa mengetik password di CLI.',
    'Kuota token harian per tier (Free sampai Ultimate), direset tengah malam. /kuota menampilkan sisa token dan waktu reset.',
    'Setelah kuota habis, saldo developer dipakai bila diaktifkan, dengan satu pemberitahuan per sesi. /login dan /logout mengelola akses perangkat.',
  ], commit: '764e082' },
  { version: '2.10.2', title: 'Perbaikan terminal ASCII.', changes: [
    'Memperbaiki crash pada terminal tanpa UTF-8 (misalnya locale C di Linux atau SSH). Tampilan beralih ke karakter ASCII otomatis.',
  ], commit: 'a0f73ea' },
  { version: '2.10.1', title: 'Keluar dengan layar bersih.', changes: [
    'Ketik exit, quit, atau Ctrl+D: layar dibersihkan dan hanya satu baris pamit yang tersisa. Scrollback terminal tidak dihapus.',
  ], commit: 'fa43b61' },
  { version: '2.10.0', title: 'Input tetap di bawah.', changes: [
    'Kotak input, footer, dan status tetap di bawah layar selama Lyra menjawab. Baris yang selesai tergulung ke scrollback seperti biasa.',
    'Mengetik saat Lyra bekerja memasukkan pesan ke antrean. Esc atau Ctrl+C membatalkan jawaban seketika.',
    'Aktif di macOS dan Linux. Windows dan terminal non-interaktif memakai prompt klasik; LYRA_CLASSIC=1 memaksanya.',
  ], commit: '2bc2d18' },
  { version: '2.9.1', title: 'Menu dengan tombol panah.', changes: [
    '/model, /reasoning, /memory, /reminder, dan /project kini menu yang digerakkan dengan panah atas/bawah, Enter, atau angka. Tanpa terminal interaktif, kembali ke input angka.',
  ], commit: '6c89ef0' },
  { version: '2.9.0', title: 'Tampilan ala Claude Code dan mode persetujuan.', changes: [
    'Pesan jadi pita abu penuh lebar, composer di antara dua garis, footer dua baris, status hidup dengan perkiraan token, dan langkah baca-saja dilipat.',
    'Tiga mode persetujuan lewat Shift+Tab atau /mode: tanya dulu, auto-setuju edit file, dan AUTO SEMUA dengan peringatan merah. Perintah berbahaya tetap meminta izin.',
    '/update diikuti /restart memulai ulang Lyra tanpa mengetik amagi lagi.',
  ], commit: '783a752' },
  { version: '2.8.0', title: 'Daftar model diperbarui.', changes: [
    'Lima model: Orpheus 6, Eurydice 6, Luma 6.5, Luma 4 mini, dan Luma Flash. Pilihan lama dialihkan otomatis.',
    'Memperbaiki installer Windows yang gagal karena koma ganda di install.ps1.',
  ], commit: '3465ca1' },
  { version: '2.7.0', title: 'Streaming halus, Esc, dan daftar tugas.', changes: [
    'Jawaban mengalir per token dengan gaya tebal, miring, dan kode. Tekan Esc untuk membatalkan saat Lyra menjawab.',
    'Daftar tugas untuk pekerjaan multi-langkah, dapat dilihat lewat /todos.',
    '/status merangkum sesi. Footer menampilkan perkiraan konteks terpakai dan menguning saat hampir penuh.',
  ], commit: '3e65ad5' },
  { version: '2.6.0', title: 'Tampilan ala agent CLI.', changes: [
    'Logo Lyra tetap sama. Kartu sambutan berbingkai bulat menampilkan versi, model, reasoning, dan direktori kerja.',
    'Composer berbingkai bulat dengan footer satu baris: model, reasoning, direktori, branch Git, dan petunjuk tombol.',
    'Jawaban diawali penanda ●. Aktivitas tool tampil per langkah, misalnya ● Baca(app.py) lalu ⎿ Membaca 120 baris, lengkap dengan status exit dan cuplikan output perintah.',
    'Preview perubahan file memakai nomor baris dan bar merah/hijau. Dialog izin menampilkan seluruh perintah sebelum disetujui.',
  ], commit: '98c69da' },
  { version: '2.5.0', title: 'Thinking yang ringkas.', changes: [
    'Indikator satu baris dengan durasi nyata dan metadata model. Penalaran panjang disembunyikan dari percakapan.',
    'Spinner dibersihkan sebelum jawaban ditampilkan, saat error, atau ketika proses dibatalkan.',
    'Ringkasan selesai memakai durasi seluruh tugas dan jumlah file unik yang berhasil dibaca lewat tool.',
  ], commit: '648b0d384c808e236068e7ded6c676661e502974' },
  { version: '2.4.1', title: 'Perbaikan ukuran bingkai.', changes: [
    'Memperbaiki pesan “Window too small” yang muncul keliru di terminal besar.',
    'Ruang autocomplete ikut dihitung. Bingkai dan status disembunyikan sementara saat terminal sangat kecil.',
  ], commit: '5477433d2972556f2b463b246d531d7112c64a9d' },
  { version: '2.4.0', title: 'Lyra Console.', changes: [
    'Bingkai input adaptif, status direktori dan branch Git, serta referensi file lewat @.',
    'Kelompok aktivitas, /details, dan preview diff sebelum konfirmasi penulisan file.',
    'Fallback ASCII, palet terang, dan mode tanpa warna.',
  ], commit: '38a1553' },
  { version: '2.3.1', title: 'Logo Lyra kembali.', changes: [
    'Logo ASCII gradasi biru–ungu–pink dipertahankan. Terminal sempit memakai wordmark sederhana.',
  ], commit: '32faa1f' },
  { version: '2.3.0', title: 'Editor interaktif.', changes: [
    'Autocomplete perintah, input beberapa baris, dan paste kode sebagai satu pesan.',
    'Riwayat input selama sesi, pembatalan draft dengan Ctrl+C, dan keluar lewat Ctrl+D.',
  ], commit: 'b8688010e70f6978e4a3def238434572ea568276' },
];

export const phoneCommands = [
  { name: 'Pesan biasa', note: 'Dikirim ke Lyra seperti mengetik di terminal' },
  { name: '/status', note: 'Ringkasan sesi: model, folder, antrean' },
  { name: '/stop', note: 'Hentikan pekerjaan yang berjalan' },
  { name: '/new', note: 'Mulai percakapan baru' },
  { name: '/kuota', note: 'Sisa token (5 jam dan mingguan)' },
  { name: '/model [nomor]', note: 'Lihat atau ganti model' },
  { name: '/reasoning low|medium', note: 'Tingkat penalaran' },
  { name: '/todos', note: 'Daftar tugas yang sedang dikerjakan' },
  { name: '/undo', note: 'Urungkan perubahan file terakhir (lewat tombol izin)' },
  { name: '/compact', note: 'Ringkas percakapan agar konteks longgar' },
  { name: '/cd, /pwd, /ls', note: 'Atur dan lihat folder kerja' },
  { name: '/memori, /ingat catatan', note: 'Lihat dan tambah memori' },
  { name: '/waktu, /versi, /help', note: 'Info singkat dan bantuan' },
];
