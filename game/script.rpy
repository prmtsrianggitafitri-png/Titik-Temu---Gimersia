define nelayan = Character("Nelayan", color="#ff8c00")
define narator = Character("narator", color="#6360ae")

image overlay_gelap = "#0000004d"

    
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


# desain tombol otw perahu
screen tombol_otw_perahu():
    modal True

    imagebutton:
        at transform:
            zoom 0.4
        idle "ganti_button_otw_perahu.png"
        hover "ganti_button_otw_perahu_hover.png"
        xalign 0.1
        yalign 0.4
        action Jump("tantangan1")

# mulai
label start:

    ##Masukin video prolog di script adaegan 1
    ### ------ ####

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
    pause 8.0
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