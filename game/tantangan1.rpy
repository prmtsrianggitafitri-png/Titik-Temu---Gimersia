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

    # Pemetaan frame jalan untuk tiap arah hadapan (kanan: 3 frame, arah lain: 2 frame)
    SPRITE_JALAN = {
        "kanan":    ("nelayan_kanan1.png",    "nelayan_kanan2.png", "nelayan_kanan3.png"),
        "kiri":     ("nelayan_kiri1.png",     "nelayan_kiri2.png"),
        "depan":    ("nelayan_depan1.png",    "nelayan_depan2.png"),
        "belakang": ("nelayan_belakang1.png", "nelayan_belakang2.png"),
    }

    frame_jalan_idx = 0            # Indeks frame aktif (0, 1, atau 2 sesuai jumlah frame arah)
    timer_anim_jalan = 0.0         # Akumulasi waktu untuk mengganti langkah kaki
    INTERVAL_LANGKAH = 0.16        # Jeda ganti frame (detik) tiap langkah agar natural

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

    # --- Pengaturan Mini-Game Berlayar Setelah Naik Perahu (Target ~30 Detik) ---
    ketahanan_perahu = 100         # Nyawa/ketahanan perahu (0 = gagal, >0 = aman)
    jarak_ditempuh = 0.0           # Jarak berlayar yang sudah ditempuh
    target_jarak_laut = 3600.0     # Target jarak sampai selesai berlayar
    kecepatan_maju_laut = 1.92     # Kecepatan maju progres (~120/detik -> sekitar 30 detik hingga 100%)
    kecepatan_scroll_laut = 7.5    # Kecepatan visual scrolling tilemap laut ke bawah
    kecepatan_belok = 9.0          # Kecepatan geser kiri/kanan saat menghindari rintangan

    jumlah_kena_obstacle1 = 0      # Hitungan kena obstacle (tiap 3x mengurangi 1 hati)

    # Animasi mendayung perahu (depan & belakang: _1 dan _2)
    SPRITE_DAYUNG = ("nelayan_naik_perahu_1.png", "nelayan_naik_perahu_2.png")
    frame_dayung_idx = 0           # 0 = nelayan_naik_perahu_1, 1 = nelayan_naik_perahu_2
    timer_anim_dayung = 0.0        # Akumulasi waktu ayunan dayung
    INTERVAL_DAYUNG = 0.24         # Jeda ganti frame dayung (detik)

    kapal_x = 960.0                # Posisi X perahu pemain di layar laut penuh
    kapal_y = 820.0                # Posisi Y perahu pemain di layar laut penuh
    batas_kiri_laut = 140.0        # Batas gerak kiri di area laut penuh
    batas_kanan_laut = 1780.0      # Batas gerak kanan di area laut penuh

    bg_laut_offset_y = 0.0         # Offset animasi tilemap laut bergerak ke bawah (tinggi layar 1080)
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

    def get_sprite_nelayan_aktif():
        # Mengembalikan sprite arah saat ini sesuai jumlah frame pada tuple arah tersebut
        frames = SPRITE_JALAN[arah_hadapan]
        aman_idx = frame_jalan_idx % len(frames)
        return frames[aman_idx]

    def get_sprite_perahu_aktif():
        # Mengembalikan sprite dayung saat ini (selang-seling nelayan_naik_perahu_1 & _2)
        return SPRITE_DAYUNG[frame_dayung_idx]

    def reset_rpg_pulau():
        # Mengembalikan posisi nelayan, arah hadapan, frame langkah, status tombol, dan kamera ke awal
        global pemain_x, pemain_y, arah_hadapan, frame_jalan_idx, timer_anim_jalan
        global gerak_kiri, gerak_kanan, gerak_atas, gerak_bawah

        pemain_x = 760.0
        pemain_y = 1480.0
        arah_hadapan = "kanan"
        frame_jalan_idx = 0
        timer_anim_jalan = 0.0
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
        # Dijalankan tiap ~0.016 detik untuk menggerakkan nelayan, update arah & animasi jalan, kamera, & cek target
        global pemain_x, pemain_y, arah_hadapan, frame_jalan_idx, timer_anim_jalan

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

        jumlah_frame = len(SPRITE_JALAN[arah_hadapan])
        sedang_jalan = (dx != 0.0 or dy != 0.0)
        if sedang_jalan:
            timer_anim_jalan += 0.016
            if timer_anim_jalan >= INTERVAL_LANGKAH:
                timer_anim_jalan -= INTERVAL_LANGKAH
                frame_jalan_idx = (frame_jalan_idx + 1) % jumlah_frame
        else:
            # Saat berhenti, kembali ke pose 1 agar tidak menggantung di tengah ayunan langkah
            frame_jalan_idx = 0
            timer_anim_jalan = 0.0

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
        global jumlah_kena_obstacle1, frame_dayung_idx, timer_anim_dayung

        ketahanan_perahu = 100
        jarak_ditempuh = 0.0
        kapal_x = 960.0
        kapal_y = 820.0
        bg_laut_offset_y = 0.0
        rintangan_laut = []
        spawn_cooldown = 0.0
        layar_kiri = False
        layar_kanan = False
        layar_atas = False
        layar_bawah = False
        jumlah_kena_obstacle1 = 0
        frame_dayung_idx = 0
        timer_anim_dayung = 0.0

    def update_berlayar_tantangan1():
        # Loop logika berlayar: gerak kapal, animasi dayung, scrolling ombak, spawn rintangan, & deteksi tabrakan
        global ketahanan_perahu, jarak_ditempuh, kapal_x, kapal_y
        global bg_laut_offset_y, rintangan_laut, spawn_cooldown
        global jumlah_kena_obstacle1, frame_dayung_idx, timer_anim_dayung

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
        kapal_y = clamp(kapal_y + (dy * kecepatan_belok), 240.0, 960.0)

        # Animasi mendayung terus bergantian depan/belakang selama perahu melaju
        timer_anim_dayung += 0.016
        if timer_anim_dayung >= INTERVAL_DAYUNG:
            timer_anim_dayung -= INTERVAL_DAYUNG
            frame_dayung_idx = 1 - frame_dayung_idx

        # Progres berlayar ~30 detik menuju 100%, sementara tilemap laut tetap melaju mulus penuh layar
        jarak_ditempuh += kecepatan_maju_laut
        bg_laut_offset_y = (bg_laut_offset_y + kecepatan_scroll_laut * 1.4) % 1080.0

        # Memunculkan rintangan baru secara berkala dari atas jalur laut
        spawn_cooldown -= 0.016
        if spawn_cooldown <= 0.0:
            spawn_cooldown = 0.85
            rx = random.uniform(batas_kiri_laut + 80.0, batas_kanan_laut - 80.0)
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
    $ sprite_nelayan_saat_ini = get_sprite_nelayan_aktif()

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

    # Sprite karakter nelayan sesuai arah hadapan dan frame langkah kaki saat ini
    add sprite_nelayan_saat_ini:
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
# SCREEN 2: BERLAYAR DI LAUT HINDARI RINTANGAN (FULL LANDSCAPE 1920x1080)
# ==============================================================================
screen berlayar_tantangan1():
    modal True

    # Persentase progres berlayar (0% - 100%)
    $ persen_jarak = int(min(100, (jarak_ditempuh / target_jarak_laut) * 100))
    $ scroll_y = int(bg_laut_offset_y)
    $ sprite_perahu_saat_ini = get_sprite_perahu_aktif()

    add "#0b1926"

    # Tilemap laut penuh layar 1920x1080 bergerak ke bawah secara mulus
    add "tilemap_laut":
        xysize (1920, 1080)
        xpos 0
        ypos (scroll_y - 1080)

    add "tilemap_laut":
        xysize (1920, 1080)
        xpos 0
        ypos scroll_y

    # Render rintangan batu karang yang turun ke arah perahu di seluruh lebar layar
    for r in rintangan_laut:
        $ diam = int(r[2] * 7)
        add "batu_karang":
            xysize (diam, diam)
            xpos int(r[0])
            ypos int(r[1])
            anchor (0.5, 0.5)

    # Sprite nelayan mendayung perahu (bergantian frame _1 dan _2)
    add sprite_perahu_saat_ini:
        xpos int(kapal_x)
        ypos int(kapal_y)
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
    show screen hud_resource_nelayan
    scene black with dissolve
    $ reset_rpg_pulau()

    nelayan "Aku harus segera mencapai perahu sebelum keadaan makin memburuk..."

    call screen rpg_tantangan1


label tantangan1_sampai_perahu:
    scene black with dissolve
    pause 0.2
    $ reset_mini_game_laut()

    # Stop musik sebelumnya, lalu mulai putar laut.ogg pas main obstacle laut
    stop music fadeout 0.8
    play music "audio/laut.ogg"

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
    # Hentikan laut.ogg begitu sesi berlayar obstacle laut beres
    stop music fadeout 1.0
    jump tantangan2

    return