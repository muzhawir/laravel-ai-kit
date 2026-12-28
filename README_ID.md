# Laravel AI Kit

Kumpulan guideline dan skill untuk agent AI (Claude Code, OpenCode, Zed, dan lainnya) di proyek Laravel dan Filament.

Baca versi bahasa Inggris di sini: [README.md](README.md).

## Kebutuhan

Kit ini membutuhkan **Laravel Boost**. Pelajari cara kerja dan cara memasangnya di sini: https://laravel.com/php/docs/boost

## Cara kerjanya

1. Repo ini di-clone ke folder `.ai` di dalam proyek Laravel.
2. Laravel Boost membaca `.ai`, lalu membuat `CLAUDE.md`, `AGENTS.md`, `.claude/`, dan `.agents/`.
3. Agent AI membaca hasil buatan Boost itu.

Jadi yang diedit selalu isi `.ai`. Boost menimpa bagian buatannya di `CLAUDE.md` dan `AGENTS.md` setiap kali diperbarui.

## Pasang

Jalankan dari root proyek.

**1. Tambahkan baris ini ke `.gitignore` proyek**, supaya kit dan hasil generate-nya tidak masuk ke history proyek:

```gitignore
/.ai
/.agents
/.claude
/AGENTS.md
/CLAUDE.md
```

**2. Clone kit:**

```bash
git clone https://github.com/muzhawir/laravel-ai-kit.git .ai
```

**3. Biarkan Boost membacanya.** Kalau Boost belum terpasang di proyek, ikuti [dokumentasi Boost](https://laravel.com/php/docs/boost). Kalau sudah, jalankan:

```bash
php artisan boost:update
```

## Versi

| Tag | Laravel | Filament |
| --- | --- | --- |
| `1.0.0` | 13 | 5 |

Branch `main` selalu berisi versi terbaru. Untuk proyek yang masih memakai Laravel atau Filament lama, pilih tag yang cocok setelah clone:

```bash
cd .ai
git checkout 1.0.0
cd ..
php artisan boost:update
```

## Memperbarui

Mengambil versi terbaru:

```bash
cd .ai
git pull
cd ..
php artisan boost:update
```

Setelah mengedit sendiri file di `.ai`, jalankan perintah `boost:update` yang sama. Folder `.ai` adalah repo git sendiri, jadi commit perubahannya dari dalam folder itu.

## Guideline

Aturan yang dimuat agent di setiap sesi. Klik namanya untuk membaca dokumen lengkapnya (dalam bahasa Inggris).

| Guideline | Isinya |
| --- | --- |
| [engineering-principles](guidelines/engineering-principles/guidelines.md) | Dasar semua aturan lain: keamanan tindakan, bukti, kebenaran data, keamanan aplikasi, performa, desain, dan verifikasi |
| [laravel](guidelines/laravel/core.blade.php) | Cara membuat file, model, dan API di Laravel |
| [modern-php](guidelines/modern-php/guidelines.md) | Strict types dan gaya penulisan sesuai versi PHP yang dipakai aplikasi |
| [enforce-tests](guidelines/enforce-tests.blade.php) | Setiap perilaku wajib punya tes |
| [test-design](guidelines/test-design/guidelines.md) | Cara merancang tes yang benar, cepat, dan rapi |
| [test-conventions](guidelines/test-conventions/guidelines.md) | Letak berkas tes dan alat tes yang dipakai proyek |
| [test-runs](guidelines/test-runs/guidelines.md) | Perintah tes mana yang dijalankan, kapan, dan cara membaca hasilnya |
| [test-impact-analysis](guidelines/test-impact-analysis/guidelines.md) | Cara Pest menjalankan ulang hanya tes yang terdampak (Tia), dan batasannya |
| [pest](guidelines/pest/core.blade.php) | Menulis dan menjalankan tes Pest, serta membuat data tes |
| [pest-plugin-agent](guidelines/pestphp/pest-plugin-agent/core.blade.php) | Pemeriksaan cepat sekali jalan tanpa berkas tes |
| [static-analysis](guidelines/static-analysis/guidelines.md) | PHPStan dan type coverage |
| [duster](guidelines/tightenco/duster/core.blade.php) | Memformat PHP dengan Duster, hanya di file yang diubah |
| [pint](guidelines/pint/core.blade.php) | Pint hanya dijalankan lewat Duster |
| [ddev](guidelines/ddev/guidelines.md) | Untuk proyek yang berjalan di DDEV: perintah mana yang berjalan di container, dan cara menjaga databasenya |
| [debugbar](guidelines/debugbar/guidelines.md) | Baca dulu request yang terekam sebelum menebak penyebab bug |
| [generated-files](guidelines/generated-files/guidelines.md) | File yang tidak boleh diedit manual |
| [sub-agents](guidelines/sub-agents/guidelines.md) | Kapan dan bagaimana membagi pekerjaan ke sub-agent |
| [wrap-up](guidelines/wrap-up/guidelines.md) | Kapan menawarkan skill `wrap-up` |

## Skill

Instruksi yang dimuat agent hanya saat tugasnya membutuhkan.

| Skill | Kapan dipakai |
| --- | --- |
| [commit](skills/commit/SKILL.md) | Menulis pesan commit bergaya kernel Linux dan membuat commit-nya |
| [squash-commit](skills/squash-commit/SKILL.md) | Merangkum satu branch menjadi satu pesan squash merge |
| [wrap-up](skills/wrap-up/SKILL.md) | Meninjau diff dan menjalankan semua pemeriksaan kualitas sebelum tugas ditutup |
| [filament-toolkit](skills/filament-toolkit/SKILL.md) | Menulis, meninjau, atau merapikan kode Filament v5 |
| [filament-toolkit-upgrade](skills/filament-toolkit-upgrade/SKILL.md) | Memperbarui `filament-toolkit` mengikuti rilis Filament (butuh Python 3.15 dan Node.js) |
| [laravel-best-practices](skills/laravel-best-practices/SKILL.md) | Menulis, meninjau, atau merapikan kode Laravel |
| [testing-best-practices](skills/testing-best-practices/SKILL.md) | Merancang dan meninjau tes |
| [debug-using-debugbar](skills/debug-using-debugbar/SKILL.md) | Menyelidiki error dan halaman lambat dari request yang direkam Laravel Debugbar |
| [laravel-backup](skills/laravel-backup/SKILL.md) | Mengatur backup dengan `spatie/laravel-backup` |

## Sebelum dipakai

Boost memasang semua file di `guidelines/`, tidak bisa dipilih sebagian. Isinya mengasumsikan Pest, Duster, dan PHPStan, dan sebagian masih menggambarkan proyek asalnya. Tinjau dulu bagian berikut, lalu edit atau hapus yang tidak cocok:

- `guidelines/ddev`: hapus kalau proyek tidak memakai DDEV
- `guidelines/debugbar`
- `guidelines/generated-files`
- `guidelines/test-conventions`
- `guidelines/test-runs`
- bagian `Project Conventions` di `skills/filament-toolkit/rules`

## Lisensi dan kredit

Dirilis dengan [Lisensi MIT](LICENSE). Skill berikut adalah versi modifikasi dari skill proyek lain, juga berlisensi MIT ([rincian](THIRD_PARTY_LICENSES.md)):

- `laravel-best-practices` dan `testing-best-practices`: [laravel/boost](https://github.com/laravel/boost), Copyright (c) Taylor Otwell
- `debug-using-debugbar`: [barryvdh/laravel-debugbar](https://github.com/barryvdh/laravel-debugbar), Copyright (C) 2013-present Barry vd. Heuvel
- `laravel-backup`: [spatie/laravel-backup](https://github.com/spatie/laravel-backup), Copyright (c) Spatie bvba
