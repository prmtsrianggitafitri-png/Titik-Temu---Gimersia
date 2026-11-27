label tantangan2:
    scene bg_adegan2a
    show overlay_gelap
    with dissolve

    show nelayan_khawatir:
        xalign 0.95
        yalign 0.95
        zoom 0.5
    with dissolve

    nelayan "Akhirnya sampai.. Aku harus segera pulang sekarang."
    nelayan "Perasaanku sudah tidak enak, tapi semoga ini hanya perasaanku saja"

    hide nelayan

    show ganti_kenalan:
        xalign 0.05
        yalign 0.95
        zoom 1.1
        xoffset -350
        alpha 0.0
        parallel:
            easein 0.35 xoffset 0
        parallel:
            easein 0.25 alpha 1.0


    siluet "Terima kasih karena kamu telah membawa nelayan sampai di tepi daratan"
    siluet "Sebelum melanjutkan perjalanan, kamu harus menyusun puzzle terlebih dulu untuk menghasilkan suatu gambar.""
    
    


   