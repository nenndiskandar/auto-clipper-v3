# DESIGN.md — Auto Clipper v3 (opus-black)

## Identity
Auto Clipper v3 — creator tool untuk kreator TikTok/Reels/Shorts (bukan landing, bukan infra). Python engine + Node webjs + PWA hitam pekat seperti referensi Opus. Dipakai harian untuk upload long-form, render 9:16, monitor session dan tasks. Karakter: kerja cepat dan tenang, panel padat yang langsung kebaca, bukan neon cinematic.

## Palette (R-01, R-29)
- Dark-only single `:root` — page #000000, surface #141414, surface-2 #1E1E1E, inset #0A0A0A, border #2A2A2A, border-hover #3F3F46. Text #FFFFFF primary, #D4D4D8 secondary, #9B9B9B muted. Tanpa cabang light, tanpa `html.dark`.
- Accent SATU: putih #FFFFFF (hover #E7E7E7, accent-text #000000) untuk CTA pill + nav aktif + focus ring; skor virality lime #C8FF2E hanya di badge skor.
- Tombol global ala YouTube web desktop: pil 36px 14px/500, chip sekunder #272727 (hover #3D3D3D, active #535353), primer putih (hover #D9D9D9), divider segmented rgba(255,255,255,0.2); filter chip 32px aktif putih/hitam; ikon header lingkaran 36px transparan; Hapus fungsional #E11D48. Input/select/textarea tetap charcoal #2B2B2B, bukan pil YouTube (alasan: kolom form 36px penuh menutup teks, bedakan kontrol aksi vs kolom isi).
- Dashboard sesi ramping: kartu Facebook Upload + panel Skor Viral Tertinggi dihapus (alasan: user minta hilangkan dari halaman sesi; grid dashboard 4 jadi 2 kolom berisi Total Sesi + Total Klip). Skor per-klip di tabel detail tetap ada (dipakai pilih momen render).
- Sidebar ramping: tombol X (btn-sidebar-close) + blok Engine Status desktop/mobile (FFmpeg, yt-dlp, Deno, AI Proxy) + widget disk (24.8/456.4 GB) + inline checkEngineStatus + tag engine_status.js dihapus dari 8 halaman (alasan: user minta hilangkan; status engine tetap terpantau di halaman Dependencies via /api/binaries; tutup sidebar mobile tetap bisa via overlay + Escape).
- Fungsional dibatasi: toast success/error/info versi dark-only + status render (amber pulse, emerald done, red error) hanya di badge/dot dan log, bukan palet baru per halaman.
- Chart dan log tidak menambah warna inti, reuse accent + muted.
- R-29: 2 netral + 1 accent, fungsional hanya untuk status yang butuh beda tanpa label panjang.

## Typography (R-06)
- Body dan heading: ui-sans-serif system stack (`ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto`), mono hanya untuk log/timecode (`ui-monospace, SFMono-Regular, Menlo, Consolas`), bukan headline (alasan: dense panel + angka tabular terbaca di 11-13px tanpa download font, tanpa FOUC).
- Tidak ada Outfit/Jakarta, tidak ada @import Google Fonts, tidak ada uppercase tracking ekstrem, tidak ada monospace besar sebagai dekor.
- Ukuran: judul xs semibold uppercase tracking-wide, angka/body sm, label 10-11px, semua dengan line-height 1.5 agar panel rapat tetap lega.

## Layout (R-05)
- App shell: `body flex` + `#portal-sidebar` collapse 240 ke 64 (desktop) / drawer 280 (mobile) + `#portal-main flex-1 flex flex-col min-w-0` + header portal `mb-2 border-b border-border pb-2` (alasan: ops kreator butuh nav persisten seperti portal, bukan top sub-nav per halaman).
- Sidebar header 57px: brand "I" + label "Auto Clipper", toggle collapse 240/64 + overlay `bg-base/60 backdrop-blur-sm lg:hidden` + mobile close. Nav 5 tab `role=tablist` (sesi/campaign/task/dependencies/settings) pakai SVG stroke 1.8, active `bg-text text-base border-text shadow-sm`, inactive `text-muted hover:text-text hover:bg-base border-transparent`.
- Urutan mengikuti alur kreator: Sesi -> Campaign -> Task -> Dependencies -> Settings. Deep-link `#sesi|#campaign|#task|#dependencies|#settings` via hash + `localStorage[clipperViewTab]`, lazy refresh per tab.
- Grid: library dan tasks pakai card list 1 kolom mobile / 2 kolom tablet, bukan bento mosaic. Variasi ritme dari konten (thumbnail 9:16 vs progress bar vs log), bukan dari ukuran kartu acak.
- Panel: `.card-panel` bg surface border + `shadow-card` ringan, hover hanya `border-color var(--border-hover)` + accent di active, tanpa shadow besar. Input/select/textarea `bg-surface border` dengan `min-h 44px` untuk tap target.

## Motion & Decoration (R-10, R-13, R-19)
- Latar flat #000000, aurora dimatikan (`.portal-bg{display:none}`) biar hemat dan mirip referensi Opus; konten tetap hover saja.
- Hover: `transition border-color 0.2s` dan `bg-surface-2` pada nav/card, collapse `transition width .28s + transform .28s`, tanpa scale/bounce.
- Dose cap: backdrop-blur hanya di sidebar surface/60 + overlay mobile + modal backdrop (tidak simultan di desktop), shadow hanya `shadow-card` dan `shadow-modal`, glow tidak dipakai di card/button/badge sekaligus (R-10/R-13 PASS).
- `prefers-reduced-motion: reduce` melambatkan aurora ke 12s + matikan shimmer/pulse. Nonaktifkan total: `body.portal-off .portal-bg{display:none}`.

## Dials (Part 3)
Dial: ENERGY 2 / RHYTHM 2 / MOTION 1
- ENERGY 2: balanced (Stripe/Vercel) — alat kreator harian, tidak berteriak seperti agency, tidak mati seperti form admin.
- RHYTHM 2: konsisten dengan break — grid library vs form campaign vs task list vs dependencies table vs settings grouped, variasi dari kebutuhan konten bukan mosaic.
- MOTION 1: hover + sidebar collapse transition, tanpa aurora. Tidak ada scroll-reveal cinematic di konten.

Reading: creator tool untuk kreator TikTok/Reels, dalam bahasa hitam Opus, dial ENERGY 2 / RHYTHM 2 / MOTION 1.

## Liveliness Levers
- Focal: satu accent teal per layar (CTA Buat Campaign/Simpan + active nav), sisanya netral.
- Hierarchical contrast: judul xs uppercase muted, angka/title sm semibold primary, label 10px muted, dibedakan sengaja bukan seragam.
- Whitespace structural: p-1.5/p-2 sebagai scale padat portal, gap-1/1.5 konsisten, bukan sisa.
- Identity motif: dot status h-2 w-2 + border tipis kategori, diulang di sesi list, task, dependencies.
- Accent sengaja sparing: tidak dipakai di icon dekor, hanya di aksi yang mengubah state.

## R-31 — One-line Reasons
- Dark-only portal (bukan light-first + toggle): satu ground #09090b, kreator dan ops portal berbagi bahasa visual, tidak ada cabang tema ganda yang harus diverifikasi dua kali.
- Accent teal #14b8a6 single: satu warna aksi yang kontras di base tanpa ganti hue, mudah diingat kreator.
- System sans (bukan Outfit/Jakarta): tanpa download font, panel dense tetap terbaca, tanpa FOUC.
- Sidebar collapse 240/64 + drawer: nav persisten di desktop, hemat ruang saat render list panjang, tetap reachable di mobile.
- Card-panel dengan border-hover accent: feedback tanpa shadow berat yang menaikkan noise visual.
- Min-h 44px di button/input: tap target aman di HP saat upload di lapangan.
- Toast dan modal pakai token var: warna status konsisten tanpa duplikasi CSS.
- Flat black tanpa dekor global; satu-satunya aksen adalah CTA putih + skor lime.

## Pages Pipeline (8 standalone pages, OpusClip-style)
- Sidebar memakai link antar halaman + 6 `a[data-view-tab]`: `campaign` / `create` / `dependencies` / `sesi` / `settings` / `task` (A-Z), masing-masing ke `section#{id}-section` (hidden toggle via `initClipperTabs()` mirror `initPortalViewTabs()` + `clipperViewTab`/`clipperSidebarCollapsed` di localStorage). Tiap tab = 1 file (`/`, `/campaign.html`, `/task.html`, `/dependencies.html`, `/settings.html`, `/create.html`, `/session.html?id=`), lazy refresh: `task` ke `refreshTasks()`, `dependencies` ke `refreshDeps()`, `settings` ke `loadSettings()`. Collapse + overlay + `Escape` + `resize` identik portal.
- Sidebar portal dipertahankan: `hidden lg:flex` desktop, nav `p-2 space-y-0.5`, tombol `gap-2.5 min-h-[44px] lg:min-h-[40px] px-3 rounded-md text-sm`. Active `bg-text text-base border-text shadow-sm`, bukan gaya lama `rounded-lg min-h-28`.
- R-01/R-19 aurora note: `.portal-bg` 3x`<i>` radial blur(60px) teal/sky/rose drift alternate 6s/7s/8s (`portal-drift-a/b/c`), `fixed inset-0 z-0 pointer-events-none`, konten `z-1` di atasnya. `prefers-reduced-motion` ke 12s; `body.portal-off` mematikan total.

## Portal Alignment — why total CSS rewrite
- Satu bahasa visual: v3 sekarang memakai tailwind.config + token + sidebar + header + aurora identik portal, jadi tidak ada dua design system yang harus diingat.
- Satu perilaku nav: collapse 240/64 + drawer + overlay + persist localStorage sama persis, kreator yang biasa portal langsung paham v3.
- Satu maintenance: dark-only tanpa cabang light, tanpa Google Fonts, tanpa darkmode toggle; verifikasi kontras dan click-through cukup sekali.

## Notes
Dark-only keputusan produk (samakan portal ops malam), bukan "dark looks tech" (R-21). Tidak ada light toggle karena tool internal kreator yang dipadankan portal. Tidak ada landing hero, bento, atau fake terminal di app shell. Dekorasi hanya yang melayani monitoring: aurora belakang + hover + collapse transition.
- Tab AI-scrape eksternal + API + cookies dihapus total (user minta hilangkan; 7 halaman sisa).
- Tab Create kini sidebar tab penuh (sejajar sesi/campaign/task/dependencies/settings; bukan lagi halaman tersembunyi via tombol header). Fallback sidebarActive hanya untuk session/detail.
- Hamburger header (btn-sidebar-open) hanya mobile: display none paksa di >=1024px via app.css; di mobile tetap buka drawer via openSidebar + overlay + Escape.
- Dependencies dilebur ke Settings: section + refreshDeps pindah ke bawah settings-section (div#dep-merged, setelah blok Save; border-t) di 6 halaman; dependencies.html dihapus (redirect 302 ke /settings.html); API /api/dependencies + /api/binaries tetap.
- Auto-load Dependencies di Settings: applyView panggil refreshDeps langsung + retry 800ms (loader didefinisikan setelah tab-init, panggilan langsung saja lewat).
- Kolom Python Packages dihapus dari Dependencies (user minta hilangkan; loader loadDepPackages + API /api/python/packages tidak lagi dipakai frontend).
- Info akun + Logout pindah dari footer sidebar (hidden di mobile) ke header kanan setelah tombol Buat (selalu terlihat; whoami max 110px + divider sm+).
- Search + Buat Klip Baru hanya di header index (list sesi); 5 halaman lain header kanan tinggal akun+Logout. Guard JS search non-index (getElementById null-check) agar render tidak throw.
- Header: tulisan akun (whoami) dihapus + JS diguard null-check; Logout sejajar judul paling kanan (index: order swap mobile/desktop; halaman lain single-row justify-between).
- Non-YouTube di Create = download mentahan saja 100% (POST /api/create/raw via redownload_source.py, tanpa highlight/AI). Efek Intro Hook/Cover Thumbnail/Watermark Logo/Credit Channel/Bakar Subtitle di-skip (5 checkbox label dihapus, render raw tanpa ADD_HOOK/ADD_CAPS/efek). Thumbnail index fallback ke /raw-thumb/:session (frame @3s dari _temp/root, cached raw_thumb.jpg); badge raw_ready mentahan cyan.

## Integrasi Konten.com
- Sumber API publik: `GET https://konten.com/api/campaigns` (list 108 campaign, filter client-side) + `GET https://konten.com/api/campaigns/:slug` (detail + `brief_detail.materi` = sumber video).
- Field penting: `slug`, `title/brand`, `reward/fee`, `brief_detail.materi[]` (`{type: youtube|gdrive|luma, url}`), `thumbnail/poster`, `deadline/status`.
- Endpoint backend v3 (mirror campaign, prefix konten): `GET /api/konten-campaigns` (list), `GET /api/konten-campaign-detail/:slug` (detail), `POST /api/konten/process/:slug` (buat sesi + job), `POST /api/konten/auto/:slug` (auto mode), plus status/cancel via `KONTEN_JOBS` (mirror `CAMPAIGN_JOBS`).
- Alur sesi: setup via `webjs/phase1_konten.py` -> `output/sessions/kc_<slug>/campaign_brief.json` (`source:'konten'`, `source_links` dari materi) -> pipeline clip/analisis/render sama seperti campaign TernakKlip.
- Frontend: switch `TernakKlip|Konten.com` paling atas campaign-section (6 HTML, `.chip` YouTube 32px tanpa ikon, `role=tab` + `aria-selected`, panah kiri/kanan pindah fokus) + `public/konten.js` (`switchSrc()` toggle sumber + sinkron `aria-selected`, `loadKonten()` list+filter, `showKtDetail()` detail) + CSS `kt-*`; sw.js v49.
- Kontrak ID: `#ktWrap` (container tab), `#ktGrid` (grid kartu), `#ktStatus` (status/loading), `#ktPag` (pagination), fungsi `switchSrc` wajib global (dipakai onclick inline HTML).
- Materi sumber video: `brief_detail.materi[].url` bertipe youtube/gdrive/luma dipakai sebagai `source_links` sesi (mentahan diunduh dari sini, bukan dari URL campaign).
- Batasan: tanpa login, publik saja — hanya campaign publik konten.com yang terekspos API; tidak ada auth/cookies/private brief; rate-limit ikut sisi konten.com.
