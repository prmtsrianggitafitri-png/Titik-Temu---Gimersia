# ==============================================================================
# KONFIGURASI MINI-GAME TANTANGAN 1 (JALAN DI PULAU + BERLAYAR HINDARI RINTANGAN)
# ==============================================================================
init python:
    import math
    import random

    # --- Pengaturan Layar & Map Jalan di Pulau ---
    LAYAR_W = 1920.0               # Lebar resolusi layar utama game
    LAYAR_H = 1080.0               # Tinggi resolusi layar utama game
    MAP_ZOOM = 2.4                 # Faktor pembesaran map; makin besar makin dekat/sempit area terlihat
    MAP_W = LAYAR_W * MAP_ZOOM     # Lebar dunia map setelah di-zoom
    MAP_H = LAYAR_H * MAP_ZOOM     # Tinggi dunia map setelah di-zoom

    pemain_x = 760.0               # Koordinat X awal nelayan di dalam dunia map
    pemain_y = 1480.0              # Koordinat Y awal nelayan di dalam dunia map
    kecepatan_gerak = 6.5          # Kecepatan jalan nelayan per tick (~60x/detik)
    arah_hadapan = "kanan"         # Arah sprite aktif: "kanan", "kiri", "depan", "belakang"

    # Pemetaan 4 gambar karakter sesuai arah hadapan
    sprite_arah = {
        "kanan":    "nelayan_kanan.png",
        "kiri":     "nelayan_kiri.png",
        "depan":    "nelayan_depan.png",
        "belakang": "nelayan_belakang.png",
    }

    perahu_x = 3280.0              # Koordinat X target perahu di dunia map (dekat ujung dermaga)
    perahu_y = 1300.0              # Koordinat Y target perahu di dunia map
    jarak_sampai = 110.0           # Batas jarak (piksel) dianggap sudah sampai ke perahu

    kamera_x = pemain_x            # Posisi pusat kamera X di dunia map
    kamera_y = pemain_y            # Posisi pusat kamera Y di dunia map

    # Status tombol WASD / Panah pada mode jalan di pulau
    gerak_kiri = False
    gerak_kanan = False
    gerak_atas = False
    gerak_bawah = False

    # --- Pengaturan Mini-Game Berlayar Setelah Naik Perahu (Target ~90 Detik) ---
    ketahanan_perahu = 100         # Nyawa/ketahanan perahu (0 = gagal, >0 = aman)
    jarak_ditempuh = 0.0           # Jarak berlayar yang sudah ditempuh
    target_jarak_laut = 3600.0     # Target jarak sampai selesai berlayar
    kecepatan_maju_laut = 1.92     # Kecepatan maju progres (~40/detik -> ~90 detik hingga 100%)
    kecepatan_scroll_laut = 7.5    # Kecepatan visual scrolling tilemap laut ke bawah
    kecepatan_belok = 9.0          # Kecepatan geser kiri/kanan saat menghindari rintangan

    jumlah_kena_obstacle1 = 0      # Hitungan kena obstacle (tiap 3x mengurangi 1 hati)

    kapal_x = 960.0                # Posisi X perahu pemain di layar laut
    kapal_y = 790.0                # Posisi Y perahu pemain di layar laut
    batas_kiri_laut = 360.0        # Batas gerak kiri di area laut
    batas_kanan_laut = 1560.0      # Batas gerak kanan di area laut

    bg_laut_offset_y = 0.0         # Offset animasi tilemap laut bergerak ke bawah
    rintangan_laut = []            # List rintangan aktif: [x, y, radius, cooldown_tabrak]
    spawn_cooldown = 0.0           # Timer jeda kemunculan rintangan baru

    # Status tombol WASD / Panah pada mode berlayar
    layar_kiri = False
    layar_kanan = False
    layar_atas = False
    layar_bawah = False

    def clamp(val, lo, hi):
        # Membatasi nilai `val` agar selalu berada di antara `lo` dan `hi`
        return max(lo, min(hi, val))

    def reset_rpg_pulau():
        # Mengembalikan posisi nelayan, arah hadapan, status tombol, dan kamera ke awal
        global pemain_x, pemain_y, arah_hadapan
        global gerak_kiri, gerak_kanan, gerak_atas, gerak_bawah

        pemain_x = 760.0
        pemain_y = 1480.0
        arah_hadapan = "kanan"
        gerak_kiri = False
        gerak_kanan = False
        gerak_atas = False
        gerak_bawah = False
        sinkron_kamera()

    def sinkron_kamera():
        # Menyelaraskan posisi kamera dengan pemain namun tetap terkunci di tepi dunia map
        global kamera_x, kamera_y

        if MAP_W <= LAYAR_W:
            kamera_x = MAP_W / 2.0
        else:
            min_cam_x = LAYAR_W / 2.0
            max_cam_x = MAP_W - (LAYAR_W / 2.0)
            kamera_x = clamp(pemain_x, min_cam_x, max_cam_x)

        if MAP_H <= LAYAR_H:
            kamera_y = MAP_H / 2.0
        else:
            min_cam_y = LAYAR_H / 2.0
            max_cam_y = MAP_H - (LAYAR_H / 2.0)
            kamera_y = clamp(pemain_y, min_cam_y, max_cam_y)

    def update_posisi_tantangan1():
        # Dijalankan tiap ~0.016 detik untuk menggerakkan nelayan, update arah, kamera, & cek target
        global pemain_x, pemain_y, arah_hadapan

        dx = 0.0
        dy = 0.0

        if gerak_kiri:
            dx -= 1.0
        if gerak_kanan:
            dx += 1.0
        if gerak_atas:
            dy -= 1.0
        if gerak_bawah:
            dy += 1.0

        # Prioritas arah sprite sesuai input yang ditekan
        if gerak_kanan:
            arah_hadapan = "kanan"
        elif gerak_kiri:
            arah_hadapan = "kiri"
        elif gerak_bawah:
            arah_hadapan = "depan"
        elif gerak_atas:
            arah_hadapan = "belakang"

        # Menormalkan kecepatan gerak diagonal agar tidak lebih cepat saat menekan 2 tombol
        if dx != 0.0 and dy != 0.0:
            faktor = 1.0 / math.sqrt(2.0)
            dx *= faktor
            dy *= faktor

        pemain_x += dx * kecepatan_gerak
        pemain_y += dy * kecepatan_gerak

        # Menjaga nelayan agar tidak keluar dari area map
        pemain_x = clamp(pemain_x, 60.0, MAP_W - 60.0)
        pemain_y = clamp(pemain_y, 60.0, MAP_H - 60.0)

        sinkron_kamera()

        # Jika jarak ke perahu sudah dalam radius `jarak_sampai`, tutup screen dan lanjut naik perahu
        jarak = math.hypot(pemain_x - perahu_x, pemain_y - perahu_y)
        if jarak <= jarak_sampai:
            renpy.hide_screen("rpg_tantangan1")
            renpy.jump("tantangan1_sampai_perahu")

    def reset_mini_game_laut():
        # Mereset seluruh state mini-game berlayar saat mulai atau mengulang
        global ketahanan_perahu, jarak_ditempuh, kapal_x, kapal_y
        global bg_laut_offset_y, rintangan_laut, spawn_cooldown
        global layar_kiri, layar_kanan, layar_atas, layar_bawah
        global jumlah_kena_obstacle1

        ketahanan_perahu = 100
        jarak_ditempuh = 0.0
        kapal_x = 960.0
        kapal_y = 790.0
        bg_laut_offset_y = 0.0
        rintangan_laut = []
        spawn_cooldown = 0.0
        layar_kiri = False
        layar_kanan = False
        layar_atas = False
        layar_bawah = False
        jumlah_kena_obstacle1 = 0

    def update_berlayar_tantangan1():
        # Loop logika berlayar: gerak kapal, scrolling ombak, spawn rintangan, & deteksi tabrakan
        global ketahanan_perahu, jarak_ditempuh, kapal_x, kapal_y
        global bg_laut_offset_y, rintangan_laut, spawn_cooldown
        global jumlah_kena_obstacle1

        dx = 0.0
        dy = 0.0
        if layar_kiri:
            dx -= 1.0
        if layar_kanan:
            dx += 1.0
        if layar_atas:
            dy -= 0.6
        if layar_bawah:
            dy += 0.6

        kapal_x = clamp(kapal_x + (dx * kecepatan_belok), batas_kiri_laut, batas_kanan_laut)
        kapal_y = clamp(kapal_y + (dy * kecepatan_belok), 220.0, 920.0)

        # Progres berlayar ~90 detik menuju 100%, sementara tilemap laut tetap melaju mulus
        jarak_ditempuh += kecepatan_maju_laut
        bg_laut_offset_y = (bg_laut_offset_y + kecepatan_scroll_laut * 1.4) % 920.0

        # Memunculkan rintangan baru secara berkala dari atas jalur laut
        spawn_cooldown -= 0.016
        if spawn_cooldown <= 0.0:
            spawn_cooldown = 0.85
            rx = random.uniform(batas_kiri_laut + 60.0, batas_kanan_laut - 60.0)
            ry = -80.0
            radius = random.uniform(48.0, 72.0)
            rintangan_laut.append([rx, ry, radius, 0.0])

        sisa_rintangan = []
        for r in rintangan_laut:
            r[1] += kecepatan_scroll_laut * 1.35
            if r[3] > 0.0:
                r[3] = max(0.0, r[3] - 0.016)

            # Mengecek tabrakan antara kapal dan rintangan dengan cooldown agar tidak langsung habis 1 frame
            jarak_tabrak = math.hypot(kapal_x - r[0], kapal_y - r[1])
            if jarak_tabrak <= (r[2] + 42.0) and r[3] <= 0.0:
                ketahanan_perahu = max(0, ketahanan_perahu - 25)
                r[3] = 0.8
                # Tiap kena obstacle kurangi ikan 1; tiap 3x kena obstacle kurangi hati 1
                ubah_ikan_dan_cek_hati(1)
                jumlah_kena_obstacle1 += 1
                if jumlah_kena_obstacle1 % 3 == 0:
                    kurangi_hati_aman(1)
                    if hati <= 0:
                        renpy.hide_screen("berlayar_tantangan1")
                        renpy.jump("ending")
                        return

            if r[1] < 1180.0:
                sisa_rintangan.append(r)

        rintangan_laut = sisa_rintangan

        if ketahanan_perahu <= 0:
            renpy.hide_screen("berlayar_tantangan1")
            renpy.jump("tantangan1_kapal_gagal")
        elif jarak_ditempuh >= target_jarak_laut:
            tambah_makanan_aman(1)
            renpy.hide_screen("berlayar_tantangan1")
            renpy.jump("tantangan1_berhasil_berlayar")


# ==============================================================================
# SCREEN 1: JALAN DI PULAU MENUJU PERAHU
# ==============================================================================
screen rpg_tantangan1():
    modal True

    # Mengonversi koordinat kamera dunia menjadi offset posisi map di layar
    $ offset_map_x = int((LAYAR_W / 2.0) - kamera_x)
    $ offset_map_y = int((LAYAR_H / 2.0) - kamera_y)

    # Menghitung posisi layar karakter dan target perahu relatif terhadap map yang bergeser
    $ layar_pemain_x = int(offset_map_x + pemain_x)
    $ layar_pemain_y = int(offset_map_y + pemain_y)
    $ layar_perahu_x = int(offset_map_x + perahu_x)
    $ layar_perahu_y = int(offset_map_y + perahu_y)

    add "#000000"

    # Background tilemap pulau yang di-zoom dan digeser mengikuti kamera
    add "images/bg/ganti_bg_tantangan1a.png":
        at transform:
            matrixcolor BrightnessMatrix(-0.35)
        xysize (int(MAP_W), int(MAP_H))
        xpos offset_map_x
        ypos offset_map_y

    # Target perahu di dalam dunia map
    add "perahu_tujuan":
        xpos layar_perahu_x
        ypos layar_perahu_y
        anchor (0.5, 0.5)
        zoom 0.30

    # Sprite karakter nelayan sesuai arah hadapan saat ini
    add sprite_arah[arah_hadapan]:
        xpos layar_pemain_x
        ypos layar_pemain_y
        anchor (0.5, 0.5)
        zoom 0.130

    # Panel petunjuk kontrol di pojok kiri atas
    frame:
        background "#00000088"
        xpadding 18
        ypadding 10
        xpos 30
        ypos 30
        text "Gunakan Panah / WASD menuju perahu" size 22 color "#ffffff"

    # Listener tekan & lepas tombol WASD / Panah untuk mode jalan
    key "K_LEFT"        action SetVariable("gerak_kiri", True)
    key "K_a"           action SetVariable("gerak_kiri", True)
    key "keyup_K_LEFT"  action SetVariable("gerak_kiri", False)
    key "keyup_K_a"     action SetVariable("gerak_kiri", False)

    key "K_RIGHT"       action SetVariable("gerak_kanan", True)
    key "K_d"           action SetVariable("gerak_kanan", True)
    key "keyup_K_RIGHT" action SetVariable("gerak_kanan", False)
    key "keyup_K_d"     action SetVariable("gerak_kanan", False)

    key "K_UP"          action SetVariable("gerak_atas", True)
    key "K_w"           action SetVariable("gerak_atas", True)
    key "keyup_K_UP"    action SetVariable("gerak_atas", False)
    key "keyup_K_w"     action SetVariable("gerak_atas", False)

    key "K_DOWN"        action SetVariable("gerak_bawah", True)
    key "K_s"           action SetVariable("gerak_bawah", True)
    key "keyup_K_DOWN"  action SetVariable("gerak_bawah", False)
    key "keyup_K_s"     action SetVariable("gerak_bawah", False)

    # Memanggil fungsi update tiap ~16ms (~60 FPS)
    timer 0.016 repeat True action Function(update_posisi_tantangan1)


# ==============================================================================
# SCREEN 2: BERLAYAR DI LAUT HINDARI RINTANGAN
# ==============================================================================
screen berlayar_tantangan1():
    modal True

    # Persentase progres berlayar (0% - 100%)
    $ persen_jarak = int(min(100, (jarak_ditempuh / target_jarak_laut) * 100))
    $ scroll_y = int(bg_laut_offset_y)

    add "#071019"

    # Area jalur berlayar di tengah layar
    frame:
        xalign 0.5
        yalign 0.5
        xsize 1320
        ysize 920
        background "#0b1926"

        # Tilemap laut bergerak ke bawah secara mulus agar perahu terasa melaju ke atas
        add "tilemap_laut":
            xysize (1320, 920)
            xpos 0
            ypos (scroll_y - 920)

        add "tilemap_laut":
            xysize (1320, 920)
            xpos 0
            ypos scroll_y

        # Render rintangan batu karang (baru_karang) yang turun ke arah perahu
        for r in rintangan_laut:
            $ diam = int(r[2] * 7)
            add "batu_karang":
                xysize (diam, diam)
                xpos int(r[0] - 300)
                ypos int(r[1] - 80)
                anchor (0.5, 0.5)

        # Sprite nelayan yang sudah naik perahu
        add "nelayan_naik_perahu":
            xpos int(kapal_x - 300)
            ypos int(kapal_y - 80)
            anchor (0.5, 0.5)
            zoom 0.22

    # HUD ketahanan perahu & progres jarak berlayar (ditampilkan dalam persentase)
    frame:
        background "#0d131aee"
        xpadding 22
        ypadding 16
        xpos 40
        ypos 80
        has vbox
        spacing 10

        text "Ketahanan Perahu: [ketahanan_perahu]%" size 24 color "#ffffff" bold True
        bar:
            value AnimatedValue(float(ketahanan_perahu), 100.0, 0.2)
            xsize 280
            ysize 18

        text "Progres Berlayar: [persen_jarak]%" size 24 color "#8be9fd" bold True
        bar:
            value AnimatedValue(float(persen_jarak), 100.0, 0.2)
            xsize 280
            ysize 18

        text "Arahkan Kiri/Kanan (WASD / Panah) hindari rintangan" size 18 color "#cbd5e1"

    # Listener tekan & lepas tombol WASD / Panah untuk mode berlayar
    key "K_LEFT"        action SetVariable("layar_kiri", True)
    key "K_a"           action SetVariable("layar_kiri", True)
    key "keyup_K_LEFT"  action SetVariable("layar_kiri", False)
    key "keyup_K_a"     action SetVariable("layar_kiri", False)

    key "K_RIGHT"       action SetVariable("layar_kanan", True)
    key "K_d"           action SetVariable("layar_kanan", True)
    key "keyup_K_RIGHT" action SetVariable("layar_kanan", False)
    key "keyup_K_d"     action SetVariable("layar_kanan", False)

    key "K_UP"          action SetVariable("layar_atas", True)
    key "K_w"           action SetVariable("layar_atas", True)
    key "keyup_K_UP"    action SetVariable("layar_atas", False)
    key "keyup_K_w"     action SetVariable("layar_atas", False)

    key "K_DOWN"        action SetVariable("layar_bawah", True)
    key "K_s"           action SetVariable("layar_bawah", True)
    key "keyup_K_DOWN"  action SetVariable("layar_bawah", False)
    key "keyup_K_s"     action SetVariable("layar_bawah", False)

    # Memanggil fungsi update mini-game berlayar tiap ~16ms
    timer 0.016 repeat True action Function(update_berlayar_tantangan1)


# ==============================================================================
# ALUR CERITA TANTANGAN 1
# ==============================================================================
label tantangan1:
    scene black with dissolve
    $ reset_rpg_pulau()

    nelayan "Aku harus segera mencapai perahu sebelum keadaan makin memburuk..."

    call screen rpg_tantangan1


label tantangan1_sampai_perahu:
    scene black with dissolve
    pause 0.2
    $ reset_mini_game_laut()

    nelayan "Perahunya sudah siap! Aku harus segera mengemudikannya melewati perairan berbahaya ini."

    call screen berlayar_tantangan1


label tantangan1_kapal_gagal:
    scene bg_adegan2a
    show overlay_gelap
    with dissolve

    show nelayan_khawatir:
        xalign 0.95
        yalign 0.95
        zoom 1.0
    with dissolve

    nelayan "Sial... perahunya terlalu banyak menghantam rintangan. Aku harus coba lagi!"

    menu:
        "Coba berlayar lagi":
            jump tantangan1_sampai_perahu


label tantangan1_berhasil_berlayar:
    jump tantangan2

    return