default nama_nelayan = "Nelayan"
default temp_nama_nelayan = ""

# Resource utama cerita & tantangan
default hati = 3
default ikan = 6
default makanan = 0

define nelayan = Character("[nama_nelayan]", color="#ff8c00")
define narator = Character("narator", color="#6360ae")

image overlay_gelap = "#0000004d"


init python:
    def reset_resource_cerita():
        global hati, ikan, makanan
        hati = 3
        ikan = 6
        makanan = 0

    def ubah_ikan_dan_cek_hati(jumlah_kurang=1):
        global ikan, hati
        ikan = max(0, ikan - jumlah_kurang)

    def kurangi_hati_aman(jumlah=1):
        global hati
        hati = max(0, hati - jumlah)

    def tambah_makanan_aman(jumlah=1):
        global makanan
        makanan += jumlah


style window:
    background "#0b0c10e6"
    xalign 0.5
    yalign 0.96
    xsize 1680
    ysize 210
    padding (36, 22)

style say_label:
    size 28
    bold True
    outlines [(2, "#000000", 0, 0)]

style say_dialogue:
    size 24
    color "#f2ece4"
    outlines [(1, "#000000", 0, 0)]


# HUD status Hati, Ikan, dan Makanan
screen hud_resource_nelayan():
    tag hud_resource
    zorder 100
    frame:
        background "#0d131ad9"
        xpadding 18
        ypadding 10
        xalign 0.98
        ypos 22

        hbox:
            spacing 22

            hbox:
                spacing 8
                yalign 0.5
                if renpy.has_image("hati"):
                    add "hati":
                        xysize (32, 32)
                        yalign 0.5
                text "Hati: [hati]" size 20 color "#f87171" bold True yalign 0.5

            hbox:
                spacing 8
                yalign 0.5
                if renpy.has_image("ikan"):
                    add "ikan":
                        xysize (32, 32)
                        yalign 0.5
                text "Ikan: [ikan]" size 20 color "#38bdf8" bold True yalign 0.5

            hbox:
                spacing 8
                yalign 0.5
                if renpy.has_image("makanan"):
                    add "makanan":
                        xysize (32, 32)
                        yalign 0.5
                text "Makanan: [makanan]" size 20 color "#a3e635" bold True yalign 0.5
                
# screen input nama karakter
screen input_nama_nelayan():
    modal True

    add "latar_nama":
        xysize (1920, 1080)

    add "#00000055"

    frame:
        xalign 0.5
        yalign 0.5
        xsize 900
        padding (48, 42)
        background "#121824e6"

        vbox:
            xalign 0.5
            yalign 0.5
            spacing 24

            text "MASUKKAN NAMA KARAKTER":
                size 32
                color "#fbbf24"
                bold True
                xalign 0.5
                text_align 0.5

            text "Siapa nama karakter nelayan yang ingin kamu mainkan?":
                size 24
                color "#f8fafc"
                xalign 0.5
                text_align 0.5

            frame:
                xalign 0.5
                xsize 680
                ysize 68
                padding (20, 14)
                background "#1e293b"

                input:
                    value VariableInputValue("temp_nama_nelayan", default=True)
                    length 24
                    color "#ffffff"
                    size 28
                    xalign 0.5
                    yalign 0.5
                    text_align 0.5

            textbutton "Lanjutkan":
                xalign 0.5
                xpadding 40
                ypadding 14
                background "#d97706"
                hover_background "#b45309"
                text_size 24
                text_bold True
                text_color "#ffffff"
                action Return(temp_nama_nelayan)

    key "K_RETURN" action Return(temp_nama_nelayan)
    key "KP_ENTER" action Return(temp_nama_nelayan)


# desain tombol otw perahu
screen tombol_otw_perahu():
    modal True

    imagebutton:
        at transform:
            zoom 0.3
        idle "button_otw_perahu.png"
        hover "button_otw_perahu_hover.png"
        xalign 0.1
        yalign 0.4
        action Jump("tantangan1")

# mulai
label start:
    $ reset_resource_cerita()
    $ temp_nama_nelayan = nama_nelayan if nama_nelayan != "Nelayan" else ""
    call screen input_nama_nelayan
    $ hasil_input_nama = (_return or "").strip()
    if hasil_input_nama:
        $ nama_nelayan = hasil_input_nama
    else:
        $ nama_nelayan = "Nelayan"

    show screen hud_resource_nelayan

    ##Masukin video prolog di script adaegan 1
    show expression Movie(play="images/video/5.webm", size=(1920, 1080)) as bg_vid
    pause 3.0
    hide bg_vid with dissolve

    scene bg_laut1a
    show overlay_gelap
    with dissolve

    show nelayan _kuyup:
        xalign 0.95
        yalign 0.95
        zoom 0.5
    with dissolve

    nelayan "Lumayan hasil tangkapan ikan untuk hari ini. Semoga cukup untuk mereka di rumah."
    nelayan "Rasanya aku ingin menepi sebentar untuk beristirahat"

    hide nelayan
    hide overlay_gelap
    with dissolve

    show expression Movie(play="images/video/adegan1_video2.webm", size=(1920, 1080)) as bg_vid
    pause 8.0
    hide bg_vid with dissolve

    # adegan 2
    scene bg_adegan2a
    show overlay_gelap
    with dissolve

    show nelayan:
        xalign 0.95
        yalign 0.95
        zoom 1.0
    with dissolve

    nelayan "Aku akan beristirahat untuk sementara waktu"

    hide nelayan
    hide overlay_gelap
    with dissolve

    show expression Movie(play="images/video/ganti_adegan2video1.webm", size=(1920, 1080)) as bg_vid
    pause 15.0
    hide bg_vid with dissolve

    #adegan 3
    scene bg_adegan2a:
        xoffset -24
        yoffset 6
        pause 0.1
        xoffset 28
        yoffset -8
        pause 0.04
        xoffset -16
        yoffset 10
        pause 0.04
        xoffset 12
        yoffset -3
        pause 0.05
        xoffset 0
        yoffset 0

    show overlay_gelap
    with dissolve

    show nelayan_khawatir:
        xalign 0.95
        yalign 0.95
        zoom 1.0
        alpha 0.2
        xoffset 20
        pause 0.04
        alpha 1.0
        xoffset -15
        pause 0.04
        xoffset 8
        pause 0.04
        xoffset 0
    with dissolve

    nelayan "Kemapa aku bisa mimpi buruk seperti itu?"
    nelayan "Sebaiknya aku harus segera pulang"

    call screen tombol_otw_perahu

    hide nelayan
    hide overlay_gelap
    with dissolve

    return