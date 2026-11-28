# ==============================================================================
# TANTANGAN 3: KEJAR-KEJARAN MONYET & ORANG UTAN LANGSUNG DI PETA HUTAN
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

    # Sprite karakter 4 arah tengok (sesuaikan dengan nama file di folder images/)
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
    jarak_dekat_buah3 = 130.0

    # --- State Panen & Hewan Pengejar di Dalam Peta Hutan ---
    sedang_panen3 = False
    progres_panen3 = 0.0
    nyawa_pemain3 = 100.0
    cooldown_f3 = 0.0
    status_hutan3 = "WASD/Panah: Kelilingi hutan & dekati buah. Tekan SPASI untuk panen, tekan F untuk usir hewan!"

    # Hewan yang mengejar di koordinat dunia map hutan:
    # tiap elemen: {"jenis": "monyet"/"orang_utan", "x": ..., "y": ..., "cd_serang": 0.0}
    hewan_di_hutan3 = []

    def clamp3(val, lo, hi):
        return max(lo, min(hi, val))

    def reset_hutan_tantangan3():
        global pemain3_x, pemain3_y, arah3, kam3_x, kam3_y
        global t3_kiri, t3_kanan, t3_atas, t3_bawah
        global buah_target3, sedang_panen3, progres_panen3, nyawa_pemain3
        global cooldown_f3, hewan_di_hutan3, status_hutan3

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
        sedang_panen3 = False
        progres_panen3 = 0.0
        nyawa_pemain3 = 100.0
        cooldown_f3 = 0.0
        hewan_di_hutan3 = []
        status_hutan3 = "WASD/Panah: Kelilingi hutan & dekati buah. Tekan SPASI untuk panen, tekan F untuk usir hewan!"

        sinkron_kamera3()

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
                "cd_serang": 0.0,
            },
            {
                "jenis": "orang_utan",
                "x": clamp3(bx + random.choice([-340.0, 340.0]), 120.0, MAP3_W - 120.0),
                "y": clamp3(by + 160.0, 120.0, MAP3_H - 120.0),
                "cd_serang": 0.0,
            },
        ]

    def aksi_spasi_hutan3():
        global sedang_panen3, progres_panen3, buah_target3, status_hutan3, hewan_di_hutan3

        terdekat = None
        jarak_terdekat = 999999.0
        for b in BUAH3_TITIK:
            if not b["diambil"]:
                d = math.hypot(pemain3_x - b["x"], pemain3_y - b["y"])
                if d <= jarak_dekat_buah3 and d < jarak_terdekat:
                    jarak_terdekat = d
                    terdekat = b

        if terdekat is None:
            status_hutan3 = "Dekati dulu salah satu buah di hutan lalu tekan SPASI!"
            return

        if not sedang_panen3 or buah_target3 is not terdekat:
            buah_target3 = terdekat
            sedang_panen3 = True
            progres_panen3 = 0.0
            munculkan_hewan_di_hutan3(terdekat["x"], terdekat["y"])
            status_hutan3 = "Monyet & Orang Utan mengejar di hutan! Terus tekan SPASI untuk ambil " + terdekat["nama"] + " & tekan F untuk mengusirnya!"

        ada_hewan_mepet = any(
            math.hypot(pemain3_x - h["x"], pemain3_y - h["y"]) <= 85.0
            for h in hewan_di_hutan3
        )

        tambahan = 4.0 if ada_hewan_mepet else 8.0
        progres_panen3 = min(100.0, progres_panen3 + tambahan)

        if progres_panen3 >= 100.0:
            terdekat["diambil"] = True
            sedang_panen3 = False
            hewan_di_hutan3 = []
            renpy.hide_screen("rpg_hutan_tantangan3")
            renpy.jump("tantangan3_buah_didapat")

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
                h["x"] = clamp3(h["x"] + (vx / dist) * 150.0, 80.0, MAP3_W - 80.0)
                h["y"] = clamp3(h["y"] + (vy / dist) * 150.0, 80.0, MAP3_H - 80.0)
                h["cd_serang"] = 0.45
                terdorong += 1

        if terdorong > 0:
            status_hutan3 = "Hewan terdorong mundur di hutan! Cepat tekan SPASI untuk memanen!"

    def update_hutan_realtime3():
        global pemain3_x, pemain3_y, arah3, buah_target3
        global sedang_panen3, progres_panen3, nyawa_pemain3, cooldown_f3, status_hutan3, hewan_di_hutan3

        dt = 0.016
        if cooldown_f3 > 0.0:
            cooldown_f3 = max(0.0, cooldown_f3 - dt)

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

        if buah_target3 is not None and not sedang_panen3:
            status_hutan3 = "Di dekat " + buah_target3["nama"] + "! Tekan SPASI cepat untuk panen (awasi monyet & orang utan)!"
        elif buah_target3 is None and not sedang_panen3:
            status_hutan3 = "Kelilingi hutan (WASD / Panah) & dekati titik buah yang tersedia."

        # --- 3. Monyet & Orang Utan Mengejar Langsung di Dalam Peta Hutan ---
        if sedang_panen3 and hewan_di_hutan3:
            for h in hewan_di_hutan3:
                if h["cd_serang"] > 0.0:
                    h["cd_serang"] = max(0.0, h["cd_serang"] - dt)

                vx = pemain3_x - h["x"]
                vy = pemain3_y - h["y"]
                dist = math.hypot(vx, vy)
                kec_hewan = 115.0 if h["jenis"] == "monyet" else 92.0

                if dist > 45.0:
                    h["x"] = clamp3(h["x"] + (vx / dist) * kec_hewan * dt, 80.0, MAP3_W - 80.0)
                    h["y"] = clamp3(h["y"] + (vy / dist) * kec_hewan * dt, 80.0, MAP3_H - 80.0)
                elif h["cd_serang"] <= 0.0:
                    nyawa_pemain3 = max(0.0, nyawa_pemain3 - 14.0)
                    progres_panen3 = max(0.0, progres_panen3 - 5.0)
                    h["cd_serang"] = 0.65
                    label_hewan = "Monyet" if h["jenis"] == "monyet" else "Orang Utan"
                    status_hutan3 = label_hewan + " menyerang! Tekan F untuk mengusirnya!"

            progres_panen3 = max(0.0, progres_panen3 - 2.5 * dt)

            if nyawa_pemain3 <= 0.0:
                sedang_panen3 = False
                hewan_di_hutan3 = []
                renpy.hide_screen("rpg_hutan_tantangan3")
                renpy.jump("tantangan3_gagal_hewan")


# ==============================================================================
# SCREEN 1 FRAME: PETA HUTAN (JALAN, PANEN SPASI & DIKEJAR MONYET/ORANG UTAN)
# ==============================================================================
screen rpg_hutan_tantangan3():
    modal True

    $ off_x = int((LAYAR3_W / 2.0) - kam3_x)
    $ off_y = int((LAYAR3_H / 2.0) - kam3_y)

    $ p_layar_x = int(off_x + pemain3_x)
    $ p_layar_y = int(off_y + pemain3_y)

    $ p_panen = int(progres_panen3)
    $ p_nyawa = int(nyawa_pemain3)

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

    # HUD status & bar aksi
    frame:
        background "#000000bb"
        xpadding 22
        ypadding 14
        xpos 360
        ypos 25
        xsize 1180

        has vbox
        spacing 8

        text "[status_hutan3]" size 20 color "#ffffff"

        if sedang_panen3 or progres_panen3 > 0.0:
            hbox:
                spacing 28

                vbox:
                    spacing 4
                    text "Panen [buah_target3['nama'] if buah_target3 else 'Buah'] (SPASI): [p_panen]%" size 19 color "#a3e635" bold True
                    bar:
                        value AnimatedValue(float(p_panen), 100.0, 0.1)
                        xsize 340
                        ysize 18

                vbox:
                    spacing 4
                    text "Nyawa (Tekan F Usir Hewan): [p_nyawa]%" size 19 color "#f87171" bold True
                    bar:
                        value AnimatedValue(float(p_nyawa), 100.0, 0.1)
                        xsize 340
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
    scene black with dissolve
    $ reset_hutan_tantangan3()

    nelayan "Aku masuk ke area hutan... ada beberapa titik buah di sekitar sini, tapi monyet dan orang utan juga mengintai."
    nelayan "Kelilingi hutan dengan WASD/Panah, lalu tekan SPASI cepat di dekat buah sambil tekan F untuk mengusir hewan yang mengejar!"

    call screen rpg_hutan_tantangan3


label tantangan3_gagal_hewan:
    scene bg_adegan2a
    show overlay_gelap
    with dissolve

    show nelayan_khawatir:
        xalign 0.95
        yalign 0.95
        zoom 0.5
    with dissolve

    nelayan "Aduh, monyet dan orang utannya terlalu agresif! Aku harus tekan F untuk mengusirnya sambil ngebut tekan SPASI!"

    menu:
        "Coba lagi di hutan":
            $ nyawa_pemain3 = 100.0
            $ progres_panen3 = 0.0
            $ sedang_panen3 = False
            $ hewan_di_hutan3 = []
            call screen rpg_hutan_tantangan3


label tantangan3_buah_didapat:
    $ nama_buah_dapat = buah_target3["nama"] if buah_target3 else "Buah"
    $ gbr_buah_dapat = buah_target3["gambar"] if buah_target3 else "pisang"

    scene bg_adegan2a
    show overlay_gelap
    with dissolve

    show expression gbr_buah_dapat:
        xalign 0.5
        yalign 0.42
        xysize (260, 260)
    with dissolve

    nelayan "Berhasil dapat [nama_buah_dapat]! Sekarang aku bisa melanjutkan perjalanan."

    hide expression gbr_buah_dapat
    with dissolve

    return