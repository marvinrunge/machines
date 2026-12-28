B=C:/Projekte/machines/renders/hd-parts; W=$B/rad/bild/hand-manta-roh-gang; N=walk-AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7
a=(); for i in 000 005 010 015 020 025 030 035; do a+=("$W-$1/$N-$i.png|0.1|.1|.9|.9"); done; powershell -NoProfile -ExecutionPolicy Bypass -File x.ps1 $B/hand-manta/log/g-$1.png 420 "${a[@]}"
