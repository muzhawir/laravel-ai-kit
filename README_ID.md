# Laravel AI Kit

> Baca versi bahasa Inggris [di sini](README.md).

## Pendahuluan

Laravel AI Kit adalah kumpulan guideline dan skill yang membantu AI coding agent menulis aplikasi Laravel dan Filament secara konsisten, aman, dan teruji. Kit ini dibangun di atas [Laravel Boost](https://laravel.com/php/docs/boost) dan mendukung semua agent yang membaca `CLAUDE.md` atau `AGENTS.md`.

## Instalasi dan Pembaruan

Sebelum memasang kit ini, pastikan [Laravel Boost](https://laravel.com/php/docs/boost) telah terpasang di aplikasi kamu. Selanjutnya, jalankan perintah berikut dari direktori root proyek:

```bash
curl -fsSL https://raw.githubusercontent.com/muzhawir/laravel-ai-kit/main/install.sh | bash
```

Untuk memperbarui kit, jalankan kembali perintah yang sama. Installer memerlukan Git dan lingkungan berbasis Unix. Pengguna Windows perlu menjalankannya melalui WSL.

### Memasang Versi Tertentu

Secara default, installer memasang versi terbaru. Untuk memasang versi yang sesuai dengan rilis Laravel dan Filament kamu, sertakan tag versi tersebut:

```bash
curl -fsSL https://raw.githubusercontent.com/muzhawir/laravel-ai-kit/main/install.sh | bash -s -- 2.0.0
```

| Versi | Laravel | Filament |
| --- | --- | --- |
| `2.0.0` | 13 | 5 |
| `1.0.0` | 13 | 5 |

Kit akan tetap menggunakan versi yang dipilih saat diperbarui. Untuk beralih ke versi terbaru, gunakan `main` sebagai versi.

### Instalasi Manual

Untuk memasang kit tanpa installer, tambahkan entri berikut ke file `.gitignore` proyek:

```gitignore
/.ai-kit
/.ai/guidelines
/.ai/skills
/.agents
/.claude
/AGENTS.md
/CLAUDE.md
```

Selanjutnya, clone repositori, buat symbolic link, lalu perbarui file yang dihasilkan Boost:

```bash
git clone https://github.com/muzhawir/laravel-ai-kit.git .ai-kit
mkdir -p .ai
ln -s ../.ai-kit/guidelines .ai/guidelines
ln -s ../.ai-kit/skills .ai/skills
php artisan boost:update
```

## Konfigurasi Agent

Bergantung pada tool yang digunakan aplikasi kamu, ukuran file `CLAUDE.md` dan `AGENTS.md` yang dihasilkan dapat melebihi 90 KB. Beberapa agent membatasi seberapa banyak isi file yang dibaca, dan guideline yang melewati batas tersebut akan diabaikan. Gunakan perintah berikut untuk memeriksa ukuran file:

```bash
wc -c AGENTS.md
```

| Agent | Batas | Dapat Diubah | Dokumentasi |
| --- | --- | --- | --- |
| Claude Code | Tidak ada di bawah 4 MiB; peringatan muncul mulai 40.000 karakter pada context window 200K | Tidak diperlukan | [Memory](https://code.claude.com/docs/en/memory#my-claude-md-is-too-large) |
| OpenAI Codex | 32 KiB untuk gabungan semua file `AGENTS.md` proyek | Ya | [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) |
| Google Antigravity | 24.000 byte per file, dan 20.000 token untuk semua aturan yang aktif | Tidak | [Rules](https://antigravity.google/docs/rules#size-limits-and-token-budgets) |

### OpenAI Codex

Untuk menaikkan batas menjadi 128 KiB, tambahkan opsi berikut di bagian paling atas file `~/.codex/config.toml`, sebelum judul `[table]` mana pun:

```toml
project_doc_max_bytes = 131072
```

Selanjutnya, mulai sesi Codex baru untuk menerapkan perubahan tersebut.

### Google Antigravity

Antigravity tidak menyediakan opsi untuk menaikkan batasnya. Sebagai gantinya, buat file `GEMINI.md` di direktori root proyek yang menginstruksikan agent untuk membaca seluruh isi file:

```markdown
Before starting any task, read `AGENTS.md` in full, in several parts if necessary, and follow every rule it contains.
```

## Cara Kerja

Kit di-clone ke direktori `.ai-kit`, kemudian dihubungkan ke direktori `.ai`, tempat Laravel Boost mencari guideline dan skill kustom. Selanjutnya, Boost menghasilkan file yang dibaca oleh agent:

```mermaid
flowchart TD
    kit[".ai-kit"] -->|dihubungkan ke| ai[".ai/guidelines dan .ai/skills"]
    ai -->|dibaca oleh| boost["Laravel Boost"]
    boost -->|menghasilkan| out["CLAUDE.md, AGENTS.md, .claude, .agents"]
    out -->|dibaca oleh| agent["AI agent"]
```

Installer memperbarui file `.gitignore` sehingga hanya aturan milik proyek yang masuk ke dalam commit:

| Path | Deskripsi | Masuk Commit |
| --- | --- | --- |
| `.ai-kit` | Repositori Laravel AI Kit | Tidak |
| `.ai/guidelines`, `.ai/skills` | Symbolic link ke kit | Tidak |
| `.ai/rules` | Aturan proyek yang dikelola Laravel Boost | Ya |
| `CLAUDE.md`, `AGENTS.md`, `.claude`, `.agents` | File yang dihasilkan Laravel Boost | Tidak |

## Kustomisasi

Untuk menyesuaikan guideline atau skill, ubah file terkait di direktori `.ai-kit`, lalu perbarui file yang dihasilkan Boost:

```bash
php artisan boost:update
```

Hindari mengubah `CLAUDE.md` atau `AGENTS.md` secara langsung karena Boost akan menimpa bagian yang dikelolanya di kedua file tersebut.

Direktori `.ai-kit` merupakan repositori Git yang berdiri sendiri. Lakukan commit atas perubahan kamu di dalam direktori tersebut sebelum memperbarui kit. Installer akan menerapkannya kembali di atas versi terbaru.

### Konten Khusus Proyek

Beberapa file memuat konvensi dari proyek tempat kit ini pertama kali dikembangkan. Tinjau file berikut dan sesuaikan dengan aplikasi kamu:

- `guidelines/ddev`
- `guidelines/test-runs`
- `skills/debug-using-debugbar`
- `skills/filament-toolkit/rules` (bagian "Project Conventions")
- `skills/testing-best-practices/rules` (`performance.md`, `test-conventions.md`, dan `test-runs.md`)
- `skills/wrap-up` (memerlukan Duster, PHPStan, dan Pest)

## Daftar Guideline

Guideline dimuat pada awal setiap sesi. Guideline untuk tool yang tidak digunakan oleh aplikasi kamu dikecualikan secara otomatis. Seluruh dokumen ditulis dalam bahasa Inggris.

| Guideline | Deskripsi | Disertakan Jika |
| --- | --- | --- |
| [engineering-principles](guidelines/engineering-principles/guidelines.md) | Prinsip dasar mengenai keamanan tindakan, pembuktian, integritas data, keamanan aplikasi, performa, desain, dan verifikasi | Selalu |
| [skill-routing](guidelines/skill-routing/guidelines.blade.php) | Skill yang diperlukan untuk setiap jenis tugas | Selalu |
| [laravel](guidelines/laravel/core.blade.php) | Konvensi pembuatan file, model, dan API | Selalu |
| [modern-php](guidelines/modern-php/guidelines.md) | Strict typing dan idiom sesuai versi PHP yang terpasang | Selalu |
| [enforce-tests](guidelines/enforce-tests.blade.php) | Kewajiban cakupan pengujian untuk setiap perilaku | Selalu |
| [sub-agents](guidelines/sub-agents/guidelines.md) | Kriteria pendelegasian pekerjaan kepada sub-agent | Selalu |
| [wrap-up](guidelines/wrap-up/guidelines.md) | Waktu yang tepat untuk menawarkan skill `wrap-up` | Selalu |
| [pest](guidelines/pest/core.blade.php) | Penulisan dan eksekusi pengujian Pest, termasuk data uji | Pest terpasang |
| [pest-plugin-agent](guidelines/pestphp/pest-plugin-agent/core.blade.php) | Verifikasi perilaku tanpa membuat file pengujian | `pestphp/pest-plugin-agent` terpasang |
| [test-runs](guidelines/test-runs/guidelines.blade.php) | Perintah pengujian, aturan eksekusi, dan interpretasi hasil | `tests/Pest.php` memuat `TIA_OFF` |
| [test-impact-analysis](guidelines/test-impact-analysis/guidelines.blade.php) | Pemeliharaan state test impact analysis milik Pest | Test impact analysis aktif di `tests/Pest.php` |
| [static-analysis](guidelines/static-analysis/guidelines.blade.php) | Ketentuan PHPStan dan type coverage | PHPStan terpasang |
| [duster](guidelines/tightenco/duster/core.blade.php) | Pemformatan dan linting kode dengan Duster | Duster terpasang |
| [pint](guidelines/pint/core.blade.php) | Pemformatan kode dengan Pint, atau melalui Duster jika tersedia | Pint atau Duster terpasang |
| [ddev](guidelines/ddev/guidelines.blade.php) | Eksekusi perintah di DDEV dan perlindungan database | `.ddev/config.yaml` tersedia |
| [debugbar](guidelines/debugbar/guidelines.blade.php) | Diagnosis masalah berdasarkan request yang terekam | Laravel Debugbar terpasang |
| [generated-files](guidelines/generated-files/guidelines.blade.php) | File yang tidak boleh diubah secara manual | Filament Shield terpasang |

## Daftar Skill

Skill dimuat sesuai kebutuhan, yaitu ketika relevan dengan tugas yang sedang dikerjakan.

| Skill | Deskripsi |
| --- | --- |
| [laravel-best-practices](skills/laravel-best-practices/SKILL.md) | Penulisan, peninjauan, dan refactoring kode Laravel |
| [filament-toolkit](skills/filament-toolkit/SKILL.md) | Penulisan, peninjauan, dan refactoring kode Filament v5 |
| [filament-toolkit-upgrade](skills/filament-toolkit-upgrade/SKILL.md) | Sinkronisasi `filament-toolkit` dengan rilis Filament terbaru (memerlukan Python 3.15 dan Node.js) |
| [testing-best-practices](skills/testing-best-practices/SKILL.md) | Perancangan, peninjauan, dan optimasi pengujian |
| [debug-using-debugbar](skills/debug-using-debugbar/SKILL.md) | Investigasi error dan request lambat yang direkam Laravel Debugbar |
| [laravel-backup](skills/laravel-backup/SKILL.md) | Konfigurasi backup dengan `spatie/laravel-backup` |
| [dispatch-sub-agents](skills/dispatch-sub-agents/SKILL.md) | Pendelegasian pekerjaan kepada sub-agent dan verifikasi hasilnya |
| [commit](skills/commit/SKILL.md) | Penulisan pesan commit dengan gaya kernel Linux |
| [squash-commit](skills/squash-commit/SKILL.md) | Perangkuman satu branch menjadi satu pesan squash merge |
| [wrap-up](skills/wrap-up/SKILL.md) | Peninjauan perubahan dan eksekusi seluruh pemeriksaan kualitas sebelum tugas diselesaikan |

## Penghapusan

Untuk menghapus kit dari proyek, jalankan installer dengan opsi `--uninstall`:

```bash
curl -fsSL https://raw.githubusercontent.com/muzhawir/laravel-ai-kit/main/install.sh | bash -s -- --uninstall
```

Aturan proyek di `.ai/rules` tetap dipertahankan. Jika `.ai-kit` memuat perubahan yang belum di-push, installer akan berhenti tanpa menghapus apa pun.

## Kredit

Skill berikut merupakan versi modifikasi dari skill milik proyek open source lain. Lihat [Third-Party Licenses](THIRD_PARTY_LICENSES.md) untuk informasi selengkapnya.

- `laravel-best-practices` dan `testing-best-practices`: [laravel/boost](https://github.com/laravel/boost), Copyright (c) Taylor Otwell
- `debug-using-debugbar`: [barryvdh/laravel-debugbar](https://github.com/barryvdh/laravel-debugbar), Copyright (C) 2013-present Barry vd. Heuvel
- `laravel-backup`: [spatie/laravel-backup](https://github.com/spatie/laravel-backup), Copyright (c) Spatie bvba

## Lisensi

Dilisensikan di bawah [lisensi MIT](LICENSE).
