# ==============================================================================
# LAYAR CREDITS + VIDEO KREDIT + TOMBOL BACK
# ==============================================================================
screen credits():
    tag menu

    # Latar belakang dasar agar tidak tembus ke menu di bawahnya
    add "#070b12"

    # Video kredit layar penuh (1920x1080)
    add Movie(play="images/video/credits.webm", size=(1920, 1080), loop=False)

    # Tombol Back di pojok kiri atas untuk kembali langsung ke menu sebelumnya
    textbutton "← BACK":
        xpos 40
        ypos 36
        xpadding 26
        ypadding 14
        background "#121824cc"
        hover_background "#d97706"
        text_size 24
        text_bold True
        text_color "#f8fafc"
        text_hover_color "#ffffff"
        action Return()

    # Shortcut keyboard ESC / klik kanan juga otomatis kembali lewat Return()
    key "game_menu" action Return()