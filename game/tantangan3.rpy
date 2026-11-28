# ==============================================================================
# TANTANGAN 3: ARENA HUTAN 150 DETIK, PANEN BANYAK BUAH & TANGKAPAN HEWAN
# ==============================================================================
init python:
    import math
    import random

    # --- Pengaturan Layar & Map Hutan ---
    LAYAR3_W = 1920.0
    LAYAR3_H = 1080.0
    MAP3_ZOOM = 2.0
    MAP3_W = LAYAR3_W * MAP3_ZOOM
    MAP3_H = LAYAR3_H * MAP3_ZOOM

    pemain3_x = 800.0
    pemain3_y = 1350.0
    kec_jalan3 = 6.8
    arah3 = "kanan"

    SPRITE_ARAH3 = {
        "kanan":    "nelayan_kanan.png",
        "kiri":     "nelayan_kiri.png",
        "depan":    "nelayan_depan.png",
        "belakang": "nelayan_belakang.png",
    }

    kam3_x = pemain3_x
    kam3_y = pemain3_y

    t3_kiri = False
    t3_kanan = False
    t3_atas = False
    t3_bawah = False

    # Beberapa titik buah yang tersebar di hutan
    BUAH3_TITIK = [
        {"id": "pisang", "nama": "Buah Pisang", "gambar": "pisang", "x": 1400.0, "y": 1100.0, "diambil": False},
        {"id": "apel",   "nama": "Buah Apel",   "gambar": "apel",   "x": 2150.0, "y": 950.0,  "diambil": False},
        {"id": "berry",  "nama": "Buah Berry",  "gambar": "berry",  "x": 2850.0, "y": 1350.0, "diambil": False},
        {"id": "pisang", "nama": "Buah Pisang", "gambar": "pisang", "x": 1250.0, "y": 1750.0, "diambil": False},
        {"id": "apel",   "nama": "Buah Apel",   "gambar": "apel",   "x": 3100.0, "y": 1700.0, "diambil": False},
        {"id": "berry",  "nama": "Buah Berry",  "gambar": "berry",  "x": 2550.0, "y": 1850.0, "diambil": False},
    ]

    buah_target3 = None
    buah_terakhir3 = None
    jarak_dekat_buah3 = 130.0

    # --- State Arena 150 Detik, Panen & Hewan Pengejar ---
    waktu_hutan3 = 150.0
    sedang_panen3 = False
    progres_panen3 = 0.0
    cooldown_f3 = 0.0
    hewan_penangkap3 = "monyet"
    status_hutan3 = "Waktu 150 detik! Kelilingi hutan (WASD/Panah), tekan SPASI panen buah, tekan F usir hewan!"

    # tiap elemen: {"jenis": "monyet"/"orang_utan", "x": ..., "y": ..., "cd_serudug": 0.0}
    hewan_di_hutan3 = []

    def clamp3(val, lo, hi):
        return max(lo, min(hi, val))

    def reset_hutan_tantangan3():
        global pemain3_x, pemain3_y, arah3, kam3_x, kam3_y
        global t3_kiri, t3_kanan, t3_atas, t3_bawah
        global buah_target3, buah_terakhir3, waktu_hutan3
        global sedang_panen3, progres_panen3, cooldown_f3, hewan_penangkap3, hewan_di_hutan3, status_hutan3

        pemain3_x = 800.0
        pemain3_y = 1350.0
        arah3 = "kanan"
        t3_kiri = False
        t3_kanan = False
        t3_atas = False
        t3_bawah = False

        for b in BUAH3_TITIK:
            b["diambil"] = False

        buah_target3 = None
        buah_terakhir3 = None
        waktu_hutan3 = 150.0
        sedang_panen3 = False
        progres_panen3 = 0.0
        cooldown_f3 = 0.0
        hewan_penangkap3 = "monyet"
        hewan_di_hutan3 = []
        status_hutan3 = "Waktu 150 detik! Kelilingi hutan (WASD/Panah), tekan SPASI panen buah, tekan F usir hewan!"

        sinkron_kamera3()

    def siapkan_ulang_ronde_hutan3():
        global t3_kiri, t3_kanan, t3_atas, t3_bawah
        global sedang_panen3, progres_panen3, cooldown_f3, hewan_di_hutan3, status_hutan3

        t3_kiri = False
        t3_kanan = False
        t3_atas = False
        t3_bawah = False
        sedang_panen3 = False
        progres_panen3 = 0.0
        cooldown_f3 = 0.0
        hewan_di_hutan3 = []
        status_hutan3 = "Awas monyet & gorila/orang utan! Tekan SPASI untuk panen buah & tekan F untuk mengusir!"

    def sinkron_kamera3():
        global kam3_x, kam3_y

        if MAP3_W <= LAYAR3_W:
            kam3_x = MAP3_W / 2.0
        else:
            kam3_x = clamp3(pemain3_x, LAYAR3_W / 2.0, MAP3_W - (LAYAR3_W / 2.0))

        if MAP3_H <= LAYAR3_H:
            kam3_y = MAP3_H / 2.0
        else:
            kam3_y = clamp3(pemain3_y, LAYAR3_H / 2.0, MAP3_H - (LAYAR3_H / 2.0))

    def munculkan_hewan_di_hutan3(bx, by):
        global hewan_di_hutan3

        hewan_di_hutan3 = [
            {
                "jenis": "monyet",
                "x": clamp3(bx + random.choice([-280.0, 280.0]), 120.0, MAP3_W - 120.0),
                "y": clamp3(by - 140.0, 120.0, MAP3_H - 120.0),
                "cd_serudug": 0.0,
            },
            {
                "jenis": "orang_utan",
                "x": clamp3(bx + random.choice([-340.0, 340.0]), 120.0, MAP3_W - 120.0),
                "y": clamp3(by + 160.0, 120.0, MAP3_H - 120.0),
                "cd_serudug": 0.0,
            },
        ]

    def aksi_spasi_hutan3():
        global sedang_panen3, progres_panen3, buah_target3, buah_terakhir3, status_hutan3, hewan_di_hutan3

        terdekat = None
        jarak_terdekat = 999999.0
        for b in BUAH3_TITIK:
            if not b["diambil"]:
                d = math.hypot(pemain3_x - b["x"], pemain3_y - b["y"])
                if d <= jarak_dekat_buah3 and d < jarak_terdekat:
                    jarak_terdekat = d
                    terdekat = b

        if terdekat is None:
            status_hutan3 = "Dekati dulu salah satu buah yang belum diambil lalu tekan SPASI!"
            return

        if not sedang_panen3 or buah_target3 is not terdekat:
            buah_target3 = terdekat
            sedang_panen3 = True
            progres_panen3 = 0.0
            munculkan_hewan_di_hutan3(terdekat["x"], terdekat["y"])
            status_hutan3 = "Hewan mengejar! Tekan SPASI untuk panen " + terdekat["nama"] + " & tekan F untuk mengusirnya!"

        ada_hewan_mepet = any(
            math.hypot(pemain3_x - h["x"], pemain3_y - h["y"]) <= 85.0
            for h in hewan_di_hutan3
        )

        tambahan = 4.5 if ada_hewan_mepet else 8.5
        progres_panen3 = min(100.0, progres_panen3 + tambahan)

        # Dapat 1 buah -> tambah makanan, hapus buah ini, tapi lanjut di arena hutan untuk ambil buah lain
        if progres_panen3 >= 100.0:
            terdekat["diambil"] = True
            buah_terakhir3 = terdekat
            tambah_makanan_aman(1)
            sedang_panen3 = False
            progres_panen3 = 0.0
            hewan_di_hutan3 = []
            buah_target3 = None

            sisa_buah = sum(1 for b in BUAH3_TITIK if not b["diambil"])
            if sisa_buah <= 0:
                renpy.hide_screen("rpg_hutan_tantangan3")
                renpy.jump("ending")
            else:
                status_hutan3 = "Dapat " + terdekat["nama"] + " (+1 Makanan)! Sisa " + str(sisa_buah) + " titik buah lagi, lanjut kelilingi hutan!"

    def aksi_bertarung_f_hutan3():
        global cooldown_f3, status_hutan3, hewan_di_hutan3

        if cooldown_f3 > 0.0 or not hewan_di_hutan3:
            return

        cooldown_f3 = 0.22
        terdorong = 0
        for h in hewan_di_hutan3:
            vx = h["x"] - pemain3_x
            vy = h["y"] - pemain3_y
            dist = math.hypot(vx, vy)
            if dist <= 260.0:
                if dist < 1.0:
                    vx, vy, dist = 1.0, 0.0, 1.0
                h["x"] = clamp3(h["x"] + (vx / dist) * 155.0, 80.0, MAP3_W - 80.0)
                h["y"] = clamp3(h["y"] + (vy / dist) * 155.0, 80.0, MAP3_H - 80.0)
                h["cd_serudug"] = 0.50
                terdorong += 1

        if terdorong > 0:
            status_hutan3 = "Hewan terdorong mundur! Cepat tekan SPASI lagi untuk panen buah!"

    def update_hutan_realtime3():
        global pemain3_x, pemain3_y, arah3, buah_target3, waktu_hutan3
        global sedang_panen3, progres_panen3, cooldown_f3, hewan_penangkap3, status_hutan3, hewan_di_hutan3

        dt = 0.016
        if cooldown_f3 > 0.0:
            cooldown_f3 = max(0.0, cooldown_f3 - dt)

        # Timer arena hutan 150 detik (2,5 menit)
        waktu_hutan3 = max(0.0, waktu_hutan3 - dt)
        if waktu_hutan3 <= 0.0:
            sedang_panen3 = False
            hewan_di_hutan3 = []
            renpy.hide_screen("rpg_hutan_tantangan3")
            renpy.jump("ending")
            return

        # --- 1. Jalan & Tengok 4 Arah di Peta Hutan ---
        dx = 0.0
        dy = 0.0
        if t3_kiri:
            dx -= 1.0
        if t3_kanan:
            dx += 1.0
        if t3_atas:
            dy -= 1.0
        if t3_bawah:
            dy += 1.0

        if t3_kanan:
            arah3 = "kanan"
        elif t3_kiri:
            arah3 = "kiri"
        elif t3_bawah:
            arah3 = "depan"
        elif t3_atas:
            arah3 = "belakang"

        if dx != 0.0 and dy != 0.0:
            faktor = 1.0 / math.sqrt(2.0)
            dx *= faktor
            dy *= faktor

        pemain3_x = clamp3(pemain3_x + dx * kec_jalan3, 80.0, MAP3_W - 80.0)
        pemain3_y = clamp3(pemain3_y + dy * kec_jalan3, 80.0, MAP3_H - 80.0)

        sinkron_kamera3()

        # --- 2. Cek Buah Terdekat ---
        buah_ditemukan = None
        for b in BUAH3_TITIK:
            if not b["diambil"]:
                if math.hypot(pemain3_x - b["x"], pemain3_y - b["y"]) <= jarak_dekat_buah3:
                    buah_ditemukan = b
                    break

        buah_target3 = buah_ditemukan

        # --- 3. Monyet & Orang Utan Mengejar & Menangkap di Peta Hutan ---
        if sedang_panen3 and hewan_di_hutan3:
            for h in hewan_di_hutan3:
                if h["cd_serudug"] > 0.0:
                    h["cd_serudug"] = max(0.0, h["cd_serudug"] - dt)

                vx = pemain3_x - h["x"]
                vy = pemain3_y - h["y"]
                dist = math.hypot(vx, vy)
                kec_hewan = 115.0 if h["jenis"] == "monyet" else 92.0

                if dist > 45.0:
                    h["x"] = clamp3(h["x"] + (vx / dist) * kec_hewan * dt, 80.0, MAP3_W - 80.0)
                    h["y"] = clamp3(h["y"] + (vy / dist) * kec_hewan * dt, 80.0, MAP3_H - 80.0)
                elif h["cd_serudug"] <= 0.0:
                    hewan_penangkap3 = h["jenis"]
                    kurangi_hati_aman(1)
                    sedang_panen3 = False
                    progres_panen3 = 0.0
                    hewan_di_hutan3 = []
                    renpy.hide_screen("rpg_hutan_tantangan3")
                    renpy.jump("tantangan3_ketangkap_hewan")
                    return

            progres_panen3 = max(0.0, progres_panen3 - 2.5 * dt)


# ==============================================================================
# SCREEN 1 FRAME: PETA HUTAN (150 DETIK, PANEN SPASI & TANGKAPAN HEWAN)
# ==============================================================================
screen rpg_hutan_tantangan3():
    modal True

    $ off_x = int((LAYAR3_W / 2.0) - kam3_x)
    $ off_y = int((LAYAR3_H / 2.0) - kam3_y)

    $ p_layar_x = int(off_x + pemain3_x)
    $ p_layar_y = int(off_y + pemain3_y)

    $ p_panen = int(progres_panen3)
    $ sisa_detik3 = int(math.ceil(waktu_hutan3))

    add "#09170d"

    # Peta hutan utama
    add "images/bg/tilemap_hutan.png":
        xysize (int(MAP3_W), int(MAP3_H))
        xpos off_x
        ypos off_y

    # Titik-titik buah di dalam peta hutan
    for b in BUAH3_TITIK:
        if not b["diambil"]:
            $ bx = int(off_x + b["x"])
            $ by = int(off_y + b["y"])
            add b["gambar"]:
                xpos bx
                ypos by
                anchor (0.5, 0.5)
                xysize (95, 95)

    # Monyet & Orang Utan yang mengejar langsung di koordinat peta hutan
    for h in hewan_di_hutan3:
        $ hx = int(off_x + h["x"])
        $ hy = int(off_y + h["y"])
        add h["jenis"]:
            xpos hx
            ypos hy
            anchor (0.5, 0.5)
            xysize (135, 135)

    # Karakter utama (tengok kiri / kanan / depan / belakang)
    add SPRITE_ARAH3[arah3]:
        xpos p_layar_x
        ypos p_layar_y
        anchor (0.5, 0.5)
        zoom 0.130

    # HUD status, timer 150 detik & bar panen
    frame:
        background "#000000bb"
        xpadding 22
        ypadding 14
        xpos 360
        ypos 25
        xsize 1120

        has vbox
        spacing 8

        hbox:
            xfill True
            text "[status_hutan3]" size 19 color "#ffffff" yalign 0.5
            text "Sisa Waktu: [sisa_detik3]d" size 21 color "#fbbf24" bold True xalign 1.0 yalign 0.5

        if sedang_panen3 or progres_panen3 > 0.0:
            vbox:
                spacing 4
                text "Panen [buah_target3['nama'] if buah_target3 else 'Buah'] (SPASI): [p_panen]%" size 19 color "#a3e635" bold True
                bar:
                    value AnimatedValue(float(p_panen), 100.0, 0.1)
                    xsize 420
                    ysize 18

    # Kontrol gerak WASD / Panah
    key "K_LEFT"        action SetVariable("t3_kiri", True)
    key "K_a"           action SetVariable("t3_kiri", True)
    key "keyup_K_LEFT"  action SetVariable("t3_kiri", False)
    key "keyup_K_a"     action SetVariable("t3_kiri", False)

    key "K_RIGHT"       action SetVariable("t3_kanan", True)
    key "K_d"           action SetVariable("t3_kanan", True)
    key "keyup_K_RIGHT" action SetVariable("t3_kanan", False)
    key "keyup_K_d"     action SetVariable("t3_kanan", False)

    key "K_UP"          action SetVariable("t3_atas", True)
    key "K_w"           action SetVariable("t3_atas", True)
    key "keyup_K_UP"    action SetVariable("t3_atas", False)
    key "keyup_K_w"     action SetVariable("t3_atas", False)

    key "K_DOWN"        action SetVariable("t3_bawah", True)
    key "K_s"           action SetVariable("t3_bawah", True)
    key "keyup_K_DOWN"  action SetVariable("t3_bawah", False)
    key "keyup_K_s"     action SetVariable("t3_bawah", False)

    # Kontrol panen (SPASI) dan usir/bertarung (F)
    key "K_SPACE" action Function(aksi_spasi_hutan3)
    key "K_f"     action Function(aksi_bertarung_f_hutan3)

    timer 0.016 repeat True action Function(update_hutan_realtime3)


# ==============================================================================
# ALUR CERITA TANTANGAN 3
# ==============================================================================
label tantangan3:
    show screen hud_resource_nelayan
    scene black with dissolve
    $ reset_hutan_tantangan3()

    nelayan "Aku masuk ke area hutan... waktuku 150 detik. Ada beberapa titik buah, tapi monyet dan gorila/orang utan juga mengintai."
    nelayan "Kelilingi hutan dengan WASD/Panah, tekan SPASI untuk panen buah, dan tekan F untuk mengusir hewan yang mengejar!"

    call screen rpg_hutan_tantangan3

    jump ending


label tantangan3_ketangkap_hewan:
    $ label_hewan3 = "monyet" if hewan_penangkap3 == "monyet" else "gorila/orang utan"

    scene bg_adegan2a
    show overlay_gelap
    with dissolve

    show nelayan_khawatir:
        xalign 0.95
        yalign 0.95
        zoom 1.0
    with dissolve

    nelayan "Aduh! Aku ketangkap [label_hewan3]... hatiku berkurang 1!"

    if hati > 0:
        menu:
            "Ulangi di hutan (Sisa Hati: [hati])":
                $ siapkan_ulang_ronde_hutan3()
                call screen rpg_hutan_tantangan3
                jump ending
    else:
        nelayan "Hatiku sudah habis... tapi setidaknya perjalanan ini membawaku sampai di akhir cerita."
        jump happy_ending