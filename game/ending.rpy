# ==============================================================================
# PERHITUNGAN & ALUR ENDING (HAPPY ENDING / BAD ENDING)
# ==============================================================================
init python:
    def hitung_hasil_ending():
        # Rumus: (Hati * 25) + (Makanan * 20) + (Ikan * 10)
        skor = (hati * 25) + (makanan * 20) + (ikan * 10)
        is_happy = (hati > 0) and (makanan >= 2) and (skor >= 90)
        return skor, is_happy


label ending:
    stop music fadeout 0.8
    $ skor_akhir, status_happy = hitung_hasil_ending()

    if status_happy:
        jump happy_ending
    else:
        jump bad_ending


label happy_ending:
    play music "audio/happyend.mp3"

    scene bg_ending

    show nelayan:
        xalign 0.95
        yalign 0.95
        zoom 2.0
    with dissolve

    nelayan "Setelah perjalanan panjang ini akhirnya aku tiba di rumah juga"
    nelayan "Syukurlah apa yang aku khawatirkan tidak terjadi"
    
    hide nelayan
    hide overlay_gelap
    with dissolve

    stop music fadeout 5.0

    show expression Movie(play="images/video/happy.webm", size=(1920, 1080)) as bg_vid
    pause 15.0
    hide bg_vid with dissolve

    # scene bg_adegan2a
    # show overlay_gelap
    # with dissolve

    # show nelayan:
    #     xalign 0.95
    #     yalign 0.95
    #     zoom 1.0
    # with dissolve

    # nelayan "Akhirnya aku bisa pulang dengan selamat membawa [makanan] bekal makanan dan [ikan] ikan untuk keluarga di rumah!"
    # narator "[nama_nelayan] berhasil melewati seluruh tantangan dengan selamat dan membawa pulang harapan."

    menu:
        "Main lagi dari awal":
            stop music fadeout 0.8
            jump start
        "Kembali ke menu utama":
            stop music fadeout 0.8
            return


label bad_ending:
    play music "audio/badend.mp3"

    scene bg_ending

    show nelayan:
        xalign 0.95
        yalign 0.95
        zoom 2.0
    with dissolve

    nelayan "Dimana keluargaku?"
    nelayan "Apakah mimpiku benar-benar nyata?"

    narator "?????"
    
    hide nelayan
    hide overlay_gelap
    with dissolve

    show expression Movie(play="images/video/sad.webm", size=(1920, 1080)) as bg_vid
    pause 9.0
    hide bg_vid with dissolve

    scene bg_adegan2a
    show overlay_gelap
    with dissolve

    menu:
        "Coba lagi dari awal":
            stop music fadeout 0.8
            jump start
        "Kembali ke menu utama":
            stop music fadeout 0.8
            return