# ==============================================================================
# KONFIGURASI PUZZLE DRAG & DROP 4x4 TANTANGAN 2 (BUDAYA JAWA BARAT)
# ==============================================================================
init python:
    import random

    DATA_PUZZLE_JABAR = {
        "wayang": {
            "gambar": "wayang",
            "judul": "Wayang Golek",
            "pesan_menang": "Kamu, telah berhasil menemukan wayang ini adalah salah satu kebudayaan yang ada di jawa barat. Silahkan lanjutkan ke perjalanan berikutnya."
        },
        "rumah_adat": {
            "gambar": "rumah_adat",
            "judul": "Rumah Adat Sunda",
            "pesan_menang": "Kamu, telah berhasil menemukan rumah ini adalah salah satu rumah adat yang ada di jawa barat. Silahkan lanjutkan ke perjalanan berikutnya."
        },
        "angklung": {
            "gambar": "angklung",
            "judul": "Angklung",
            "pesan_menang": "Kamu, telah berhasil menemukan angklung ini adalah salah satu alat musik yang ada di jawa barat. Silahkan lanjutkan ke perjalanan berikutnya."
        }
    }

    puzzle_terpilih = "wayang"
    waktu_sisa_p2 = 90
    pesan_status_p2 = ""
    ukuran_tile_layar = 145
    crop_w_asli = 150
    crop_h_asli = 150
    jumlah_loop_p2 = 0

    POSISI_ASAL_P2 = []
    POSISI_TARGET_P2 = []

    for baris in range(4):
        for kolom in range(4):
            # Panel kiri (area keping acak)
            POSISI_ASAL_P2.append((250 + kolom * (ukuran_tile_layar + 8), 260 + baris * (ukuran_tile_layar + 8)))
            # Panel kanan (papan susun 4x4)
            POSISI_TARGET_P2.append((1060 + kolom * (ukuran_tile_layar + 4), 265 + baris * (ukuran_tile_layar + 4)))

    lokasi_keping_p2 = {}
    isi_slot_target_p2 = [None] * 16
    isi_slot_asal_p2 = [None] * 16

    def catat_loop_puzzle_p2():
        global jumlah_loop_p2
        ubah_ikan_dan_cek_hati(1)
        jumlah_loop_p2 += 1
        if jumlah_loop_p2 % 3 == 0:
            kurangi_hati_aman(1)

    def pilih_dan_siapkan_puzzle_p2(kunci):
        global puzzle_terpilih, waktu_sisa_p2, pesan_status_p2
        global crop_w_asli, crop_h_asli
        global lokasi_keping_p2, isi_slot_target_p2, isi_slot_asal_p2

        puzzle_terpilih = kunci
        waktu_sisa_p2 = 90
        pesan_status_p2 = "Seret kepingan ke papan 4x4 lalu klik Selesai jika sudah pas."

        nama_gbr = DATA_PUZZLE_JABAR[kunci]["gambar"]
        try:
            lebar_asli, tinggi_asli = renpy.image_size(nama_gbr)
            crop_w_asli = max(1, int(lebar_asli // 4))
            crop_h_asli = max(1, int(tinggi_asli // 4))
        except Exception:
            crop_w_asli = 150
            crop_h_asli = 150

        urutan_acak = list(range(16))
        random.shuffle(urutan_acak)

        lokasi_keping_p2 = {}
        isi_slot_target_p2 = [None] * 16
        isi_slot_asal_p2 = [None] * 16

        for slot_idx, keping_id in enumerate(urutan_acak):
            lokasi_keping_p2[keping_id] = ("asal", slot_idx)
            isi_slot_asal_p2[slot_idx] = keping_id

    def get_koordinat_keping_p2(keping_id):
        jenis, idx = lokasi_keping_p2[keping_id]
        if jenis == "asal":
            return POSISI_ASAL_P2[idx]
        return POSISI_TARGET_P2[idx]

    def puzzle_sudah_benar_p2():
        return all(isi_slot_target_p2[i] == i for i in range(16))

    def proses_drop_puzzle_p2(drags, drop):
        global pesan_status_p2

        drag_aktif = drags[0]
        try:
            keping_id = int(drag_aktif.drag_name.split("_")[-1])
        except Exception:
            return

        if not drop:
            tx, ty = get_koordinat_keping_p2(keping_id)
            drag_aktif.snap(tx, ty)
            return

        try:
            bagian_drop = drop.drag_name.split("_")
            jenis_tujuan = bagian_drop[2]
            idx_tujuan = int(bagian_drop[3])
        except Exception:
            tx, ty = get_koordinat_keping_p2(keping_id)
            drag_aktif.snap(tx, ty)
            return

        jenis_asal, idx_asal = lokasi_keping_p2[keping_id]

        if jenis_tujuan == "target":
            keping_penghuni = isi_slot_target_p2[idx_tujuan]
        else:
            keping_penghuni = isi_slot_asal_p2[idx_tujuan]

        if jenis_asal == "target":
            isi_slot_target_p2[idx_asal] = None
        else:
            isi_slot_asal_p2[idx_asal] = None

        if keping_penghuni is not None and keping_penghuni != keping_id:
            lokasi_keping_p2[keping_penghuni] = (jenis_asal, idx_asal)
            if jenis_asal == "target":
                isi_slot_target_p2[idx_asal] = keping_penghuni
            else:
                isi_slot_asal_p2[idx_asal] = keping_penghuni

        lokasi_keping_p2[keping_id] = (jenis_tujuan, idx_tujuan)
        if jenis_tujuan == "target":
            isi_slot_target_p2[idx_tujuan] = keping_id
        else:
            isi_slot_asal_p2[idx_tujuan] = keping_id

        tx_baru, ty_baru = get_koordinat_keping_p2(keping_id)
        drag_aktif.snap(tx_baru, ty_baru)

        jumlah_pas = sum(1 for i in range(16) if isi_slot_target_p2[i] == i)
        pesan_status_p2 = "Kepingan di posisi tepat: " + str(jumlah_pas) + "/16"

        if puzzle_sudah_benar_p2():
            tambah_makanan_aman(1)
            renpy.hide_screen("dragdrop_tantangan2")
            renpy.jump("tantangan2_berhasil")

    def klik_tombol_selesai_p2():
        global pesan_status_p2

        if puzzle_sudah_benar_p2():
            tambah_makanan_aman(1)
            renpy.hide_screen("dragdrop_tantangan2")
            renpy.jump("tantangan2_berhasil")
        else:
            catat_loop_puzzle_p2()
            if hati <= 0:
                renpy.hide_screen("dragdrop_tantangan2")
                renpy.jump("ending")
                return
            jumlah_pas = sum(1 for i in range(16) if isi_slot_target_p2[i] == i)
            pesan_status_p2 = "Belum tepat (" + str(jumlah_pas) + "/16 pas). Ikan -1 (tiap 3x ulang Hati -1)."

    def tick_timer_puzzle_p2():
        global waktu_sisa_p2

        if waktu_sisa_p2 > 0:
            waktu_sisa_p2 -= 1

        if waktu_sisa_p2 <= 0:
            renpy.hide_screen("dragdrop_tantangan2")
            renpy.jump("tantangan2_gagal_waktu")


# ==============================================================================
# POP-UP PILIHAN & INFO OBJEK SEBELUM MULAI DRAG & DROP
# ==============================================================================
screen popup_pilih_puzzle_p2():
    modal True

    add "#080b12cc"

    frame:
        xalign 0.5
        yalign 0.5
        xsize 1280
        ypadding 40
        xpadding 48
        background "#151a24"

        has vbox
        spacing 24

        text "PILIH OBJEK YANG AKAN DISUSUN" size 32 color "#fbbf24" bold True xalign 0.5
        text "Pilih salah satu gambar di bawah ini, lalu susun 16 kepingannya dalam waktu 90 detik." size 22 color "#e2e8f0" xalign 0.5

        hbox:
            xalign 0.5
            spacing 32

            for kunci in ["wayang", "rumah_adat", "angklung"]:
                $ info = DATA_PUZZLE_JABAR[kunci]
                frame:
                    xsize 360
                    ypadding 22
                    xpadding 22
                    background "#1e2533"

                    has vbox
                    spacing 14

                    add info["gambar"]:
                        xysize (260, 260)
                        xalign 0.5

                    text info["judul"] size 23 color "#ffffff" bold True xalign 0.5 text_align 0.5

                    textbutton "Pilih & Mulai":
                        xalign 0.5
                        xpadding 28
                        ypadding 12
                        background "#d97706"
                        hover_background "#b45309"
                        text_size 21
                        text_color "#ffffff"
                        action [
                            Function(pilih_dan_siapkan_puzzle_p2, kunci),
                            Hide("popup_pilih_puzzle_p2"),
                            Jump("tantangan2_mulai_main")
                        ]


# ==============================================================================
# SCREEN MINI-GAME DRAG & DROP 4x4 (90 DETIK + TOMBOL SELESAI)
# ==============================================================================
screen dragdrop_tantangan2():
    modal True

    $ info_aktif = DATA_PUZZLE_JABAR[puzzle_terpilih]
    $ nama_gambar_aktif = info_aktif["gambar"]

    add "bg_puzzzle"
    add "#0a0e17e6"

    frame:
        background "#141a26f2"
        xsize 1640
        xpadding 28
        ypadding 14
        xalign 0.5
        ypos 90

        hbox:
            xfill True
            spacing 20

            vbox:
                spacing 4
                text "Susun Gambar: [info_aktif['judul']]" size 25 color "#fbbf24" bold True
                text "[pesan_status_p2]" size 19 color "#cbd5e1"

            hbox:
                xalign 1.0
                yalign 0.5
                spacing 16

                frame:
                    background ("#991b1b" if waktu_sisa_p2 <= 15 else "#1e293b")
                    xpadding 20
                    ypadding 10
                    text "Waktu: [waktu_sisa_p2] detik" size 24 color "#ffffff" bold True

                textbutton "Selesai":
                    xpadding 24
                    ypadding 10
                    background "#16a34a"
                    hover_background "#15803d"
                    text_size 24
                    text_bold True
                    text_color "#ffffff"
                    action Function(klik_tombol_selesai_p2)

    text "KEPINGAN ACAK" size 22 color "#94a3b8" bold True xpos 470 ypos 215
    text "PAPAN SUSUN (4x4)" size 22 color "#fbbf24" bold True xpos 1245 ypos 215

    add Solid("#1e293b", xsize=(ukuran_tile_layar * 4 + 28), ysize=(ukuran_tile_layar * 4 + 28)):
        xpos 1052
        ypos 257

    frame:
        background "#141a26ee"
        xpadding 12
        ypadding 12
        xpos 1695
        ypos 760
        has vbox
        spacing 6
        text "Petunjuk" size 16 color "#94a3b8" xalign 0.5
        add nama_gambar_aktif:
            xysize (150, 150)

    draggroup:
        for idx in range(16):
            $ ax, ay = POSISI_ASAL_P2[idx]
            drag:
                drag_name "p2_drop_asal_" + str(idx)
                draggable False
                droppable True
                xpos ax
                ypos ay
                add Solid("#ffffff12", xsize=ukuran_tile_layar, ysize=ukuran_tile_layar)

        for idx in range(16):
            $ tx, ty = POSISI_TARGET_P2[idx]
            drag:
                drag_name "p2_drop_target_" + str(idx)
                draggable False
                droppable True
                xpos tx
                ypos ty
                add Solid("#ffffff22", xsize=ukuran_tile_layar, ysize=ukuran_tile_layar)

        for keping_id in range(16):
            $ baris_k = keping_id // 4
            $ kolom_k = keping_id % 4
            $ kx, ky = get_koordinat_keping_p2(keping_id)

            drag:
                drag_name "p2_keping_" + str(keping_id)
                draggable True
                droppable False
                drag_raise True
                dragged proses_drop_puzzle_p2
                xpos kx
                ypos ky

                fixed:
                    xysize (ukuran_tile_layar, ukuran_tile_layar)
                    add Crop(
                        (kolom_k * crop_w_asli, baris_k * crop_h_asli, crop_w_asli, crop_h_asli),
                        nama_gambar_aktif
                    ):
                        xysize (ukuran_tile_layar, ukuran_tile_layar)

    timer 1.0 repeat True action Function(tick_timer_puzzle_p2)


# ==============================================================================
# ALUR CERITA TANTANGAN 2
# ==============================================================================
label tantangan2:
    scene bg_adegan2a
    show overlay_gelap
    with dissolve

    play music "audio/puzzle.mp3"

    show nelayan _kuyup:
        xalign 0.95
        yalign 1.0
        zoom 1.5
    with dissolve

    nelayan "Akhirnya sampai.. Aku harus segera pulang sekarang."
    nelayan "Perasaanku sudah tidak enak, tapi semoga ini hanya perasaanku saja"

    hide nelayan_khawatir

    show siluet:
        xalign 0.03
        yalign 1.0
        zoom 0.3
        xoffset -350
        alpha 0.0
        parallel:
            easein 0.35 xoffset 0
        parallel:
            easein 0.25 alpha 1.0

    narator "Terima kasih karena kamu telah membawa [nama_nelayan] sampai di tepi daratan"
    narator "Sebelum melanjutkan perjalanan, kamu harus menyusun puzzle terlebih dulu untuk menghasilkan suatu gambar."

    call screen popup_pilih_puzzle_p2


label tantangan2_mulai_main:
    call screen dragdrop_tantangan2


label tantangan2_gagal_waktu:
    $ catat_loop_puzzle_p2()
    if hati <= 0:
        jump ending

    scene bg_adegan2a
    show overlay_gelap
    with dissolve

    narator "Waktu 90 detik telah habis dan susunan gambarnya belum tepat. Ikan berkurang 1 (tiap 3x ulang Hati berkurang 1). Ayo susun kembali!"

    $ pilih_dan_siapkan_puzzle_p2(puzzle_terpilih)
    jump tantangan2_mulai_main


label tantangan2_berhasil:
    $ info_menang = DATA_PUZZLE_JABAR[puzzle_terpilih]
    $ teks_kemenangan = info_menang["pesan_menang"]

    scene bg_puzzzle
    show overlay_gelap
    with dissolve

    show expression info_menang["gambar"]:
        xalign 0.5
        yalign 0.38
        xysize (420, 420)
    with dissolve

    narator "[teks_kemenangan]"

    hide expression info_menang["gambar"]
    with dissolve

    stop music fadeout 1.0

    jump tantangan3