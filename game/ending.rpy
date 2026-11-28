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
    hide screen hud_resource_nelayan
    $ skor_akhir, status_happy = hitung_hasil_ending()

    scene bg_adegan2a
    show overlay_gelap
    with dissolve

    narator "Perjalanan panjang [nama_nelayan] melewati laut, puzzle budaya, dan hutan telah berakhir."
    narator "Rekap akhir — Hati: [hati] (x25 = [hati * 25]), Makanan: [makanan] (x20 = [makanan * 20]), Ikan: [ikan] (x10 = [ikan * 10]). Total Skor: [skor_akhir]."

    if status_happy:
        jump happy_ending
    else:
        jump bad_ending


label happy_ending:
    scene bg_adegan2a
    show overlay_gelap
    with dissolve

    show nelayan:
        xalign 0.95
        yalign 0.95
        zoom 1.0
    with dissolve

    nelayan "Akhirnya aku bisa pulang dengan selamat membawa [makanan] bekal makanan dan [ikan] ikan untuk keluarga di rumah!"
    narator "HAPPY ENDING — [nama_nelayan] berhasil melewati seluruh tantangan dengan selamat dan membawa pulang harapan."

    menu:
        "Main lagi dari awal":
            jump start
        "Kembali ke menu utama":
            return


label bad_ending:
    scene bg_adegan2a
    show overlay_gelap
    with dissolve

    show nelayan_khawatir:
        xalign 0.95
        yalign 0.95
        zoom 1.0
    with dissolve

    nelayan "Perjalanan ini menguras banyak tenaga... bekal dan kondisi belum cukup untuk pulang dengan tenang."
    narator "BAD ENDING — [nama_nelayan] harus menanggung akibat dari perjalanan yang berat (Skor Akhir: [skor_akhir])."

    menu:
        "Coba lagi dari awal":
            jump start
        "Kembali ke menu utama":
            return