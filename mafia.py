#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M A F I A  --  Terminal-Remake des C64-Spiels von Igelsoft (1986)

Chicago, 1925. Ein bis vier Spieler arbeiten sich reihum vom Anfaenger zum
Chef der Unterwelt hoch.

Die Spielregeln, Formeln, Wahrscheinlichkeiten, Preise, der Stadtplan und die
Kampfschauplaetze folgen dem BASIC-Listing des Originals (die Zeilennummern
in den Kommentaren verweisen darauf). Die Bildschirmtexte sind neu
geschrieben. Die Soundeffekte sind die des Originals (nachgebildeter
SID-Chip, Ausgabe ueber pygame); Bilder gibt es nicht.

Start:   python3 mafia.py

Ab 80x25 Zeichen wird das Bild im Querformat gezeichnet (zwei Spalten pro
Zeichen), darunter schmal mit 40x25. Die Groesse des Bildes bestimmt die
Schriftgroesse des Terminals.
Hilfe:   python3 mafia.py --help

Python 3.8 oder neuer, nur Standardbibliothek (curses). Fuer den Ton wird
zusaetzlich pygame gebraucht (pip install pygame); ohne pygame laeuft das
Spiel stumm.
"""
import argparse
import base64
import json
import locale
import os
import random
import re
import sys
import time
import zlib

W, H = 40, 25

# --------------------------------------------------------------------------
# Daten des Originals: Stadtplan, Tueren, Kampfschauplaetze, Gangster
# --------------------------------------------------------------------------
BLOB = """
c-rM%*>2-F7X6jLFa6>INNQ#MN}(TIiIcdK*nypz>8eKm`*0O6$;(BOoo--YDWN6m?xYT>OZl(O+
wOhy^&9QUmNo5G{#WJJl)HX9hVJ3{sD85@NA=I{tQChj6YTus4ck)EYYK#lY8*&2Y#ABN|8C0|kG
Y9+>U+40bCPsWov}8kW~6HbnYQ1uuJNRsc2L*tf*#Sdr4glwRmKtD*@#JpDw5jmHNbd+Bx^^YEZ>
febMRcsm~`-*G`;xWclwm@oYV=SC=b)IPEA2YIVlr$f*g0>#wH)Ghz8t!6||&ukRwK{vOQovZFpY
kG6`tDRJ1H;tXlQR*fr{d@51}3NS+(ffi7A;OFSo9W=}+9m4h*@RfrBizM>F_Pl0R&o~CWdzO)Gl
0J=~FXS}Je%LlBr5I8$oUXp-hY+FlN)TfGw7KoMbZ*Ui4V<f*kWPAQx=-0I0;=OEP7=QL|`rjIJx
Xy1;uV)$n>N9wgoohWmAc25YJw=W9-u=HaXyi3<TkpH7h?<%bW@~r<!K_xk*PvT%{A&o3=$cfg)1
=LXIYR>w*upElh<DrAUB#lO-0eC<YT&ye$rDPHTTAAC1c-#a=H%Umr(j!&x7FAP5P;r9@W-9|2v7
uU#D3rJ8>2yiFB0ctgK@uQ@3{~%`;N>YTzQv4Zf~%!L;FIkZwzU~umEYkCG;H#*L1}jK8mdo*%Cn
EGwy}8H!!S+or&F3m*AKGzLmq~`_ro!Id@z4p>hao%LE)U+f=4oz7^e%`Y`p;Wl@9ZKV9(Am&;PC
=)jHmf2rE+*^q@{V~d#ho~XJUabTrQNkJx!CX>*1;+5H?xqUe-NwKx^fT}0%zTu@DC=+e{WJ}*C-
FC37T3`3rcd9U$B0+o)sD`%nNsabftUSRS>kP>P6|Iy&I~MC0YpyMtxIh`%MV=>3%|`snksGVRC{
i&LHI|&|0Pz|}h91Mjj0iIm$u#Mhf{+Od<0hKoFxApqj5Uk&0R-VmU#x8^<TI*dv>|i6dhM;ZZNu
+5Yb5s7YZ2oS%;lMQrI;tMFti;*K6X$qP!N&?^u4N3?8s7GPJEE~?Uwp2fw?0oS%V{6hQ%vWkxhI
XM%_fJZO`hOSSc{5yG@#cJ~1SWN78M8Wcv!hag6Sph}9#1x7nUD3^jeY4P6QZ0YD*U*J8ca`ld@4
-B1|jL36$f+HQ+`nA%XJUKoeroxlMTX~(k9MSpKTwx0PGGrL-Uh<|3>UGx2qt1m$D!|8OsY`*@rp
^V9gN?R%p(vhe#6Xllls@#Zj-|KQK$|I$!+{rpkBg#x&+qJqZuN?=f%JSNA)W_wuOconey%~rq%j
&~8sIsgshDf5^syb{KRaw?)dR<oHkWQ5qNk$d2m-UCPQDs@54w6o<)#8mRD_%<7UeRf}C=R+x+o`
f*)e==!Rg_kPV%0UHDof3WfvIvY%UstVl;*7}kD|<prpXn3$!pZS`azW?uTEKW)M`ocTvg%nO6e+
P<UxN?UTK;BqAuvn8ReJWTqDKfR5_9wQ!9^2H~qcc?9Th+PCEWYx&PiiQ3UfpsaYyGFF$j@=Z(y`
n$_Wbf~FnrLXqT?Ncj}flSR{+BUO0@t0<L6hqr2<E)s>9K=ssFu<<@^_edHppBc($p)}{dnvM4%^
Lm3YD#Q@8V<{T5q=<<~ElVO~jF{IrBSW1HjBxOhH5OPL2UlU5Qo)Pdz#aDZRV+{&hS-yWQcGBAp(
)z!oN-ZvN`|w$2v{K{iS49jbIkUtK?vl?BA4Cr4wGi%$F96jKAO8ERdZOKh0<HPCFY}#<Io=6I(=
Cqx76hmFI9ERT*W-M4&SQTQT+keb%kv*gZlJEMsmzGl*v|bBn20!gNm8wFYhvvI@~LjEOCsoQCb!
lN{8r?nE&bXLK7Gslh959ziz+{h@G~+rr~i+e#>mJUHq7d3`I~E*g;h11~VP>49zvLPR)b^Ga+F+
jmf%+m*@5h2Ee9<fIs>|!<3>rbV(LL!^>@WFakrP?1IL+xc8z_D|BWT{pI(k%~#6ADB|V29Xu$=*
Sg1ujOt{t;w>*#VWi-(bmCEYaED@qDH+V8?6v{V|22qnsGLAF#ptvL;;^=h#DI_l6T=&pSUccK2q
{MU7_9HzU&Ih8JLMjS^XU2VGSq`vAteKAXefi`=v!hgAP>VK#G^Ls1b18l-Ukt}9*KsrA`?jg|B0
_b<JnMHiN`1Q?ZiIvVUx{0L0iMTC{en%vHqC<GaGCO69KOkAj;dxf~5Z;O0OK|U9lBZh5#SUma0(
ED~>dkIZ@FBdS!&ZzlssSKyb3Gv_MrDUeN*$;{(J^%^ltcS2Q?M#Ky=mM_)};JG`QSKA5TZc{q4&
p;QQn73Q9>hLe$l<OCkc9z#e(+RlO#6z2w1B5=^!4VneYQj4J><$j_)ffAH(C4z?NwAX~)MGnVV6
JHZMx8^_s{*f9`Xo6<eFv?dgM1}r`3!~`W;{#!O+7s0G1C-e!bgmJ4tcLHOAby-X9BqxrH6i!koN
xnzfNp3>C^p3{T`)K*co&a6YCg%9ngZVM6Y!QxS2)<$Oqk5v8SAG#S&z3%;D6Yyi{R@A_^)_5V9w
*TTXRE31_VBj%JB;_LFutK_uO&7m3ISy)F@z<!7OhBKOqL5H^Uj4J2xeb_}%djbgxAJDPzQ!_uk`
y)}rq62sFm?b4RQQYvXVUTZaY4MI}Jp*9Q*pc-KR0N_+oFT8*Qy#?JdHBn`KLTlUkH$}(*_>=J^6
L;P5qnk~}+5sC@kpRgtKXe;{dX_#@{le*bku+0}imRWOS2uKQVq0BoUCRKQuGfD7oVTPR;Bq>mjO
a}Xq-lqzHMtJ|Xh@SWZh3u>|Gy%_|kBJo=FoX~`8vSq}R~gUqNeXkI_tXnq#!)cur8V)uyOX5OxI
8H=0^fNsY~tyOP>(=}UU|aU&VhW2G&h+HM<)~;Xgcd5z&eDhJ<x)?W|Ei(PCQ+~vW_^w*?rVJ5Sl
arsuw-{q39^QW@Mh~BIX{CVE3;dPZoLCpuj86@^QE>2b=rC5ZJWOMfVlgqUevfxozgpG!^fUmB0&
Ul@?%S8Um7jQWSuyr4U14gNy+frM0;*u@N9Qc-+)P{E!3`P8u~?i9L1jAXd^6Dkifs@C2$irqIuj
Xx(&eUWP<GR+%C<RT;%ZQUc6FSIN!7L<pJ1uDFH>>8CKsRuKzO!mlfkF)9T#-R!vzu>y43NjsHSt
$Bmb$3A&;Ks|)3WcG(fz>Fn8B~2c$uNfXU5AT^y$CsZZ&dI>@5y<VYj&QUSxg-RK==M`Z8G+K>wv
f6~CXB*#OSjV*6CIMeQbjqMcMn%UVp%H{bn_GMV3|-wzDnNeDUX%XRcid1!Kiq;il1gx<S;7v4K@
8WNLcX)x;e`8TjjD=Os@Sg*qlpf{`Bz<GuhWB4bFN+&)hZ8Vdm_=Y_}7XqfP{%LkK#q0_2nEi#H|
cwHCp1otZn0Zg`X?WJV4!|9oX0yBolW=`+@`BzF}RvGO$%@Ve&)NP2jv`0d8A;Vi04lL^L@w@8w?
E#vwJ2sy^LhJ(6Y6Wgvo32s(&cMDVEZ~DfH3bEGSV6wC53z9Yq3FI{y=CnRF{8n@OW@<M|qNxV-=
&X4m$GnK;Lqw%2vxzfXkbsVoq^mQ}qlzq=VkfgR&Lg7qW~t^$`7;yQ<ur3t0bqx2F=Ef)ViISsM5
}vKa6Jl{d8;L^*A$D(PpW#AieAW{aKAjgPN;sxn}%+-7hWAn^aFmqcX9srAX5PJ#wlL*u0v*%c;a
nZ_GYWmWlj=F!8_eb0Wx0^0`PC2x!>}3&6HJB##&|m0jysGx=>Oo)0mFP@`MgU*VkH_suCxdOq__
`lng>5HS@mg$%ywzLQof$H~cXJglns>0=OYH#~x#CU-)c?Sn)UnTcI&XlGElzeqaEvO(%Vj=)Ce8
X2nQlCFLRkbWw%Twi}bq^-Q%0#rziD7q)D&i!>jv5#?WZLqSFX{{#xR>)g2a{yUJuf_?l94hy|QX
xIm2iI<R(qG|xX&YZ^bHXuaf=vV+xs_}qUg0jQ<G<aYVqBl6^fRp7N0*j%XERfeyMFu-PNaV>aG@
Woity*VFK{k{jP0*0=u|G{=|4fFB6Fa4aGmmFb5~NGHR2A!cST9f7O9{vF?lJOEh#Yxhf+-jPXpT
L)+>}%ij&p5z^`}7j6Z;q+@4tm}_|q>(ROh7gl{xJ#22^<bc7+<ShDkH6RWnPW?Eiu^$kbC_ni!j
`wGEgN!`=rn|H-{XiE_Wj<YI&uBw_UZF>5A`%gmSPvp9ViWBzFw1-RKik2eheO5O#mxJra&x!Vid
-#l4tJHuo1_Tnt*c;Js4{l7@IX6~QPe!+vck~B<8PNmR88XO`$l6?~noR>_c2?X=}7^hmDP?cC|>
c4)iUc9)JCZ_3gQ|rMag0u_B;-sv9f~KF`p646piFApDyV!!>QhG}8`j<K8Sk{!tC-9)zW^{`Vf_
y5+s6F`OgE;#hOMmxz_yAsC`+F8ggztu9Y`F3isHB)iAd&FsyC1NHZSYWdKKw4Zq~&Y#Ik3x?=|x
J0)0oja@q+JV6U-A4vA@r9jJ{ugK_Gk+4&&%6`0{30o7+<}tBHKS-O@;7hFnA%Gt{@qWITXZ(R!2
Xg+_^6V0OdsF32~@F)+ZGZ|J4=j|+l}uy*)W>Z>wM0$bnV6ufO5=GMsOrpT^RPP|FP%M@4wgOMef
`1@iS?2C64e<evMD5<@a#Qb^u(!4HQDw&|2WQV^ZFG+fqanbk1T!nIFye*|3%|~M%%s2`;VBc=)#
YIi9Wth;)SOXUoNJpo6`n^0^S2T$u4QM>@ksR?>ko#FrYoi0eZ-Kv`c1O`|ecQYoUSId;FMsUrUp
7LPPXEq^=s*b(7ku0NaoTV1etXzm?w$|l<8K=|`c}W**T{mdvwwIvh*}T(^WEkBuov`XHBmuyk@7
w7ov!x%^>ljpdH1$E|J=y8XlhpC`8U<)|NG<oc=_0$k6#|of~2U_%FC&uBYt1N$aC4hKg;V!xlTp
CYsHY4?7zPrjt~2dTEfDWn3nnL?)db0I6etoAJ2!6Uz@F^EOI$|L*a7&EUKN1A>`5&@!J6t@wfe-
hnL+^YNxqtJ6OSl1+@)6&WHP#i#CE1L+aRA@t=>!pN2uBH>1As#N&B)RIbpfOEZs7b)kY#uW=_E<
^&YRyMLB^sXWsuH(J{Z;y;b^3{`WXxadFo<K3gM+>17labBnGZhZWHdXd8I?v-_0bxvw;^m;zM{`
$T@9KT$4Z&JSA@;CN-QchQNjX#ZGzfSj(@b2|dn`_j+W^Bm5A1)uK*ZuL!^ZqCabdqzY;>uX<kNx
B0-9^OIhxCdz%jo2ik#u+eDpWihkB^-)z4gc8O&%Y#w;9(*--ItkpzbdhW6jQJJjL4SeEN9)X)N7
)etZ`!4^Pq^ySE?vSEW{GqTRB6JIFx4`%`KpE^W0+#B#s;zI&0J<xj3lZN%H4I?4I>zyAjg;z!8
"""
DATA = json.loads(zlib.decompress(base64.b85decode("".join(BLOB.split()))))
DOORS = {int(k): tuple(v) for k, v in DATA["doors"].items()}

# DATA-Zeilen 50100-50600
WA = ["haende", "messer", "knueppel", "schlagkette", "wurfsterne",
      "revolver", "gewehr", "maschinenpistole", "handgranaten"]
WP = [0, 50, 100, 500, 3000, 4000, 4500, 8000, 10000]    # Preis
TS = [2, 3, 4, 4, 2, 5, 5, 6, 7]                          # Treffgenauigkeit
TG = [2, 5, 3, 4, 7, 10, 12, 15, 18]                      # Wirkung
RANG = ["", "anfaenger", "schlaeger", "kleiner fisch", "langfinger", "ganove",
        "mafiosi", "bullenschreck", "meuchelmoerder", "gangsterboss",
        "chef der unterwelt"]
TM = ["fuesse", "talbot 90", "chevy roadster", "buick century",
      "auburn mod.120", "citroen t.a."]
TK = [50, 100, 120, 200, 150, 100]                        # Faesser
TR = [25, 35, 40, 40, 60, 35]                             # Schritte
STARTPOS = [122, 81, 161, 120, 42, 202, 40, 200, 1, 241]  # Zeile 50400
TS_TXT = ["", "mies", "ganz gut", "todsicher"]
TG_TXT = ["", "laecherlich", "maessig", "schlimm!", "brutal", "erschreckend!"]
AG_TXT = ["papiere", "falschgeld"]
FRAUEN = (4, 14, 27, 30)

GAN_TXT = [
    "ein hinterlistiger kerl in abgewetzten sachen",
    "ein duenner mann, der duemmer aussieht, als er ist",
    "ein kartenhai mit flinken haenden",
    "eine grobe frau, die keinem streit ausweicht",
    "mit seinen wurfsternen trifft er fast alles",
    "ein schwerer brocken mit teigigem gesicht",
    "ein kauziger alter mit dunkler brille",
    "ein pfiffiger bursche mit schnellen fingern",
    "ein beleibter mann mit schlechter haut",
    "sein gesicht bleibt im schatten eines breiten hutes",
    "er kennt jeden kniff, den es gibt",
    "ein mann im dunklen anzug, den niemand einordnen kann",
    "ein gedrungener kerl mit finsterem blick",
    "eine kraeftige frau mit schwerer kette",
    "ein rauher geselle mit dunklem hut",
    "ein junger gauner ohne erfahrung",
    "ein geborener taschendieb",
    "er laesst sich nie in die karten sehen",
    "ein hinkender alter, der staendig zwinkert",
    "was er wirklich kann, weiss keiner",
    "er lebt am spieltisch, taugt aber auch sonst",
    "kein grosser denker, aber gefuerchtet mit der kanone",
    "er sieht aus wie eine figur aus dem witzblatt",
    "ein meister der verkleidung",
    "ein bauer, der den hof gegen die stadt getauscht hat",
    "ein mann voller geheimnisse",
    "eine lange, undurchsichtige frau",
    "ein rundlicher, freundlicher mann der kirche",
    "ein mann ganz in schwarz",
    "ihr ruf als gnadenlose chefin eilt ihr voraus",
]

# Orte: Titel, Rahmen, Hintergrund, Schrift, Begruessung, Menue
LOC = {
    1: ("schlupfwinkel", 9, 8, 0, "'kundschaft! was soll es sein?'",
        ["ein zimmer mieten", "die miete bezahlen", "wieder gehen"]),
    2: ("kneipe", 0, 9, 7, "der wirt wischt ein glas aus und mustert dich.",
        ["nach alkohol fragen", "leute fuer die gang suchen",
         "nach einem tip fragen", "nach einem job fragen",
         "die kneipe verlassen"]),
    3: ("waffenladen", 11, 12, 0, "'tag. suchst du etwas bestimmtes?'",
        ["waffen ansehen", "gangster ausbilden lassen", "wieder gehen"]),
    4: ("autohaendler", 6, 14, 0, "auf dem hof stehen blank geputzte wagen.",
        ["wagen kaufen", "auto 'organisieren'", "wieder gehen"]),
    5: ("kredit-hai", 5, 13, 0, "'guten tag! womit kann ich dienen?'",
        ["geld leihen", "schulden abzahlen", "laden kaufen bzw. verkaufen",
         "kapital im eigenen laden aendern",
         "ueberfaellige schulden eintreiben", "wieder gehen"]),
    6: ("spielhoelle", 2, 10, 0, "'na, lust auf ein spielchen?'",
        ["ein spiel wagen", "wieder gehen"]),
    7: ("laden", 4, 4, 1, "'guten tag. was darf es sein?'",
        ["mit gewalt drohen", "fuer die kranke mutter betteln",
         "schutz gegen bezahlung anbieten",
         "als polizist falschgeld beschlagnahmen", "heute nicht kassieren"]),
    8: ("u-bahn-station", 11, 11, 15, "auf dem bahnsteig draengen sich die leute.",
        ["auf dem bahnsteig taschen leeren", "in der bahn taschen leeren",
         "zurueck nach oben"]),
    9: ("bahnhof", 9, 8, 0, "du stehst in der grossen bahnhofshalle.",
        ["bahnhofskneipe aufsuchen", "taschendiebstahl",
         "postzug ueberfallen", "verschwinden"]),
    10: ("bank / postamt", 8, 7, 0, "'guten tag! was wuenschen sie?'",
         ["ueberfall am schalter", "nachts den tresor knacken", "wieder gehen"]),
    11: ("polizeipraesidium", 6, 14, 0, "'was wollen sie hier? raus!'",
         ["sich stellen", "polizeichef bestechen", "gefangenen befreien",
          "lieber nichts tun"]),
    12: ("blueten-eddie", 5, 5, 0, "'na, junge, wo drueckt der schuh?'",
         ["neue paesse bestellen", "blueten kaufen", "wieder gehen"]),
}
DOOR_CH = {1: "M", 2: "P", 3: "W", 4: "A", 5: "K", 6: "C", 7: "S", 8: "U",
           9: "R", 10: "$", 11: "#", 12: "B"}
LEGENDE = [("M", "schlupfwinkel (motel)"), ("P", "kneipe"), ("W", "waffenladen"),
           ("A", "autohaendler"), ("K", "kredit-hai"), ("C", "spielhoelle"),
           ("S", "laden (schutzgeld)"), ("U", "u-bahn-station"),
           ("R", "bahnhof"), ("$", "bank / postamt"),
           ("#", "polizeipraesidium"), ("B", "blueten-eddie")]

# C64-Bildschirmcodes 64..127 (Grafikzeichen), so gut es Unicode hergibt
GFX = ("─♠│──▔─▏▕╮╰╯└╲╱┌┐●▁♥▏╭╳○♣▕♦┼▒│π◥"
       " ▌▄▔▁▏▒▕▒◤▕├▗└┐▂┌┴┬┤▎▍▕▔▔▃┘▖▝┘▘▚")
LOW = "@abcdefghijklmnopqrstuvwxyz[£]^<"
# Zeichen, die in der breiten Darstellung verdoppelt statt gesperrt werden
STRETCH = set("─▔▁▄▃▂▒#┼┬┴+")

# C64-Farben -> xterm-256 bzw. 8 Grundfarben (+ fett)
C256 = [16, 231, 88, 80, 97, 71, 19, 228, 130, 58, 174, 239, 244, 157, 105, 249]
C8 = [(0, 0), (7, 1), (1, 0), (6, 0), (5, 0), (2, 0), (4, 0), (3, 1),
      (3, 0), (3, 0), (1, 1), (0, 1), (7, 0), (2, 1), (4, 1), (7, 0)]

# --------------------------------------------------------------------------
# Sound: die Effekte des Originals
#
# Das Original spielt seine elf Effekte mit kleinen Maschinenroutinen
# (Datei MF-SOUNDS), die direkt in die Register des SID-Soundchips schreiben.
# SND_BLOB enthaelt fuer jeden im Spiel benutzten Effekt genau diese
# Registerzugriffe mit ihrem Zeitpunkt (in Prozessortakten). Ein kleiner
# SID-Nachbau (Dreieck, Saegezahn, Rauschen, Huellkurven, Lautstaerke)
# macht daraus beim Start Samples, die pygame abspielt.
#   9 Zugbeginn   7/8 Tresor-Klicks   6 Alarm   0-4, 10 Waffen
# --------------------------------------------------------------------------
SND_BLOB = """
c-rmVO>!ewl11UYXv_iK&-<;d$Z92Rz4rz|W)k;Qwe_HLPy?Dw$pDFP1cUK-07&}uUw^&-^^d=6_
IW>VfA`ybdw*Mxzk0ks|9pI6y^Xi(`&Rq$wPL;Pw|cAlHplb!$=i?p@^<U?&~42dnm09XYTnemsd
-cLmgX(ZTbj2tZ)x7vysdd#^S0(~%{!WRH1BBM(Y&L1SM#psUCq0icXM99zw37E_R#I6+nQIJSDI
IvSDIIv*P7Rw*P7Rw*P4gsp?PSY)<<i7wAM#!eYDm`YkjoVM{9kw)<?grkMp?wdGE(b`uu9#8gXm
ItrNE@$5hU#--A{?mrQ;&N41V9M|B=k=cvw6<S23!If@)bjv6^?=tSkHk)uYAnmKCbsF|Z?j+!}Y
<*1dTmVSOYYUQY%qjrwkIcn#qouf{UIyvg(sH4j&N8KECbJWdIH%DDxqPj-kb&<Xg-PUFLu6e%Ze
bJZZ`Lfq_U+p!ddAjsV*M8~ZFJ1km%fEE}mli;21(cRR4KH%d(<&$}gVH)EErilaC@qE3S|}}s(r
PFzhthf|Er`;JC@qQ7nkX%b(yAyei_*F%EsQ$;HK}=88>PijS{<e3QP;nB^@~^QqqRO->!Y<kTI-
{=K3eOewLaQi_?Iwfp3~qqXnnNSM{9kw)<<i7wAM#!ee`g-G*9cJwLV(wqqRQzWqrJaydvZkA+HE
|MaU~dUK#SrkXMGhGUSyZuMBx*$SXr$8S=`ISBAVY<dq?>40&b9D??rx^2(4`hP*Q5l_9STd1c5e
LtYv3%8*xvyfWmKA+HR1WymW-UK#SrkXMGhGUSyZuMBx*$SXr$8S=`ISBAVY<fV|8LS71aDdeS)m
qK0&c`4+jke5PU3VA8yrI43GUJ7|B<fV|8LS71aDdeS)mqK0&c`4+jke5PU3VA8yrI43GUJ7|B<f
V|8LS71aDdeS)mqK0&c`4+jke5PU3VA8yrI43GUJ7|B<fV|8LS71aDdeS)mqK0&c`4+jke5PU3VA
8yrI43GUJ7|B<fV|8LS71aDdeS)mqK0&c`4+jke5PU3VA8yrI43GUJ>$+kavW<Bjg<+?+kfo$U8&
c8S>7McZR$(<eee!40&hBJ44<X^3ITVhP*T6ogwcGd1uHwL*5zk&X9M8yffsTA@2-%XUIE4-Wl@F
kavc>Gvu8i?+kfo$U8&c8S>7McZR$(<eee!40&hBJ44<X^3IUALf#5_E99+^w?f_uc`M|tkhenK3
VAE!t&q1u-U@ju<gJjmLf#5_E99+^w?f_uc`M|tkhenK3VAE!t&q1u-U@ju<gJjmLf#5_E99+^w?
f_uc`M|tkhenK3VAE!t&q1u-U@ju<gJjmLf#5_E99+^w?f_uc`M|tkhenK3VAE!t&q1u-U@ju<gJ
jmLf#5_E99+^w?f_uc`M|tkhenK3VAE!t&q1u-U@j~$cc~>Atypkgq#dH8FDh@WXQ>olOZQVPKKN
eIT>;?<YdUnkdq-NLr#XA3^^HcGUQ~)$&iyFCqqt#oD4Y`ax&y($jOkCAtyslhMWvJ8FDh@WXQ>o
lOZQVPKKNeIT>;?<YdUnkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^Jk
fV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^Jkf
V^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkfV^JkP{&v5%Lis9})
5qAs-p?ks%)$@{u7Q8S;@K9~ttIAs-p?ks%)$@{u7Q8S;@K9~ttIAs-p?ks%)$@{u7Q8S;@K9~tt
IAs-p?ks%)$@{u7Q8S;@K9~ttIAs-p?ks%)$@{u7Q8S;@K9~ttIAs-p?ks%)$@{u7Q8S<f!4~2Xv
<U=7J3i(jTheAFS@}ZCqg?uRFLm?ju`B2D*LOvAop^y)Sd?@5YAs-6)P{@ZuJ{0nykPn4?DC9#S9
}4+U$cI8c6!M{v4~2Xv<U=7J3i(jTheAFS@}ZCqg?uRFLm?ju`B2D*LOvAop^y)Sd?@5YAs-6)P{
@ZuJ{0nykPn4?DC9#S9}4+U$cI8c6!M{v4~2Xv<U=7J3i(jTheAFS@}ZCqg?uRFLm?ju`B2D5gnU
NGXM}u4$Y+FnX2@rTd}hdJhJ0qoXNG)c$Y+LpX2@rTd}hdJhJ0qoXNG)c$Y+LpX2@rTd}hdJhJ0q
oXNG)c$Y+LpX2@rTd}hdJhJ0qoXNG)c$Y+LpX2@rTd}hdJhJ0qoXNG)c$Y+LpX2@rTd}hdJhJ0qo
r$Rmz@~Mzdg?uXHQz4%U`BccKLOvDpsgO^Fd@AHqA)gBQRLG}7J{9t*kWYntD&$ikp9=X@$frU+7
4oT&PlbFc<WnJ^3i(vXr$Rmz@~Mzdg?uXHQz4%U`BccKLOvDpsgO^Fd@AHqA)gBQRLG}7J{9t*kW
YntD&$ikp9=X@$frU+74oT&PlbFc<WnJ^3i(vXr$Rmz@~Mzdg?uXHQz4%U`BccKLOvDpsgO^Fd@A
HqA)gWQ6(L^{@)aRp5%QHGUm5b1AzvBtl_6gl@|7W98S<4OUm5b1AzvBtl_6gl@|7W98S<4OUm5b
1AzvBtl_6gl@|7W98S<4OUm5b1AzvBtl_6gl@|7W98S<4OUm5b1AzvBtl_6gl@|7W98S<4OUm5b1
AzvBtl_6gW`BKQ2LcSF8rI0U$d@1BhAzuplQplG=z7+DMkS~RNDdbBbUkdqB$d^LC6!N8zFNJ(5<
Vzu63i(pVmqNZ2@}-b3g?uUGOCeth`BKQ2LcSF8rI0U$d@1BhAzuplQplG=z7+DMkS~RNDdbBbUk
dqB$d^LC6!N8zFNJ(5<Vzu63i(pVmqNZ2@}-b3g?uUGOCeth`BKQ2LcSF8rI0U$d@1BhAzuplQpl
G=z7+DMkS~RNMaXxAd`HN4gnUQHcZPgt$ajW(XUKPkd}qjahJ0tpcZPgt$ajW(XUKPkd}qjahJ0t
pcZPgt$ajW(XUKPkd}qjahJ0tpcZPgt$ajW(XUKPkd}qjahJ0tpcZPgt$ajW(XUKPkd}qjahJ0tp
cZPgt$ajW(XUKPkd@JNzA>Ru5R>-$Pz7_JVkZ*;2E96@t-wOFw$hShi74of+Z-sm-<Xa)%3i(#Zw
?e)Z@~x0>g?uaITOr>H`BuocLcSI9t&nepd@JNzA>Ru5R>-$Pz7_JVkZ*;2E96@t-wOFw$hShi74
of+Z-sm-<Xa)%3i(#Zw?e)Z@~x0>g?uaITOr>H`BuocLcSI9t&nepd@JNzA>Ru5R>-$Pz7_JVkZ*
;2E96@t-wOFw$hShi74jV+KN0d1AwLoF6Cpnt@{=Jy8S;}MKN<3qAwL=NlOaDD@{=Jy8S;}MKN<3
qAwL=NlOaDD@{=Jy8S;}MKN<3qAwL=NlOaDD@{=Jy8S;}MKN<3qAwL=NlOaDD@{=Jy8S;}MKN<3q
AwL=NlOaDD@{=Jy8S;}MKN<3)kROHoDC9>WKMMI#$d5vP6!N2xABFrV<VPVt3i(mUk3xPF@}rO+h
5RVwM<G87`BBJ^LVgtTqmUnk{3zr{AwLTFQOJ)%eiZVfkROHoDC9>WKMMI#$d5vP6!N2xABFrV<V
PVt3i(mUk3xPF@}rO+h5RVwM<G87`BBJ^LVgtTqmUnk{3zr{AwLTFQOJ)%eiZVfkROHoDC9>WKMM
I#$d5vP6!N2xABFrV<VPVt3i(mUPlWtN$Zv%FM#yi3{AS2+hWuv8Z-)G4$Zv-HX2@@b{AS2+hWuv
8Z-)G4$Zv-HX2@@b{AS2+hWuv8Z-)G4$Zv-HX2@@b{AS2+hWuv8Z-)G4$Zv-HX2@@b{AS2+hWuv8
Z-)G4$Zv-HX2@@b{AS2+hWuv8Z-)G4$ge_v74oZ)UxoZC<X0iT3i(yYuR?wm@~e<vh5RbyS0TR&`
BliTLVgwUtB^}}Ysqdc*{vnJwPd%J?ADUqTC!V9c5BIQE!nLlyR~Gumh9G&-CD9+OLl9?ZY|lZCA
+m`x0dYIlHFReTT6Cp$!;y#ttGp)WVe>=){@;?vRg}bYsqdc*{vnJwPd%J?ADUqTC!V9c5BIQE!n
LlyR~Gumh9G&-CD9+OLl9?ZY|lZCA+m`x0dYIlHFReTT6Cp$!;y#twVMrWH&-~BV;#1b|YmsQg$O
{H&S*ZWj9iGBV{*Ib|YmsQg$O{H&S*ZWj9iGBV{*Ib|YmsQg$O{H&S*ZWj9iGBV{*Ib|YmsQg$O{
H&S*ZWj9iGBV{*Ib|YmsQg$O{H&S*ZWj9iGBV{*Ib|YmsQg$O{H&S*ZWj7?dA=wSdZb)`RvKx}!k
nDzJHzd0u*$v5VNOnWA8<O3S?1p4FB)cKm4asguc0;lolHHK(hGaJ+yCK;P$!<t?L$Vu^-H_~tWH
%(cA=wSdZb)`RvKx}!knDzJHzd0u*$v5VNOnWA8<O3S?1p4FB)cKm4asguc0;lolHHK(hGaJ+yCK
;P$!<t?L$Vu^-H_~tWH%(cA=wSdZb)`RvKx}!knDzJHzd0u*$v5VNOnWA8<O1!*^Q9h2-%I0-3Zx
@l-)?#jg;L;*^QLlNZE~)-ALJul-)?#jg;L;*^QLlNZE~)-ALJul-)?#jg;L;*^QLlNZE~)-ALJu
l-)?#jg;L;*^QLlNZE~)-ALJul-)?#jg;L;*^QLlNZE~)-ALJul-)?#jg;L;*^QLlknDzJHzd0u*
$v5VNOnWA8<O3S?1p4FB)cKm4asguc0;lolHHK(hGaJ+yCK;P$!<t?L$Vu^-H_~tWH%(cA=wSdZb
)`RvKx}!knDzJHzd0u*$v5VNOnWA8<O3S?1p4FB)cKm4asguc0;lolHHK(hGaJ+yCK;P$!<t?L$V
u^-H_~tWH%(cA=wSdZb)`RvKx}!knDzJHzd0u*$v5VNOnWA8<O3S?1p4FB)cKm4asgub|YjrLUto
$H$rwJWH(ZFBV{*Ib|YmsQg$O{H&S*ZWj9iGBV{*Ib|YmsQg$O{H&S*ZWj9iGBV{*Ib|YmsQg$O{
H&S*ZWj9iGBV{*Ib|YmsQg$O{H&S*ZWj9iGBV{*Ib|YmsQg$O{H&S*ZWj9iGBV{*Ib|YmsQg%bK8
<O3S?1p4FB)cKm4asguc0;lolHHK(hGaJ+yCK;P$!<t?L$Vu^-H_~tWH%(cA=wSdZb)`RvKx}!kn
DzJHzd0u*$v5VNOnWA8<O3S?1p4FB)cKm4asguc0;lolHHK(hGaJ+yCK;P$!<t?L$Vu^-H_~tWH%
(cA=wSdZb)`RvKx}!knDzJHzd0u*$v5VNOnWA8<O3S?1p4FB)cKm4asguc0;lolHHK(hGaJ+yCK<
)klhH`jgZ|4*^Q9hNZE~)-ALJul-)?#jg;L;*^QLlNZE~)-ALJul-)?#jg;L;*^QLlNZE~)-ALJu
l-)?#jg;L;*^QLlNZE~)-ALJul-)?#jg;L;*^QLlNZE~)-ALJul-)?#jg;L;*^QLlNZE~)-ALJul
-)?#4asguc0;lolHHK(hGaJ+yCK;P$!<t?L$Vu^-H_~tWH%(cA=wSdZb)`RvKx}!knDzJHzd0u*$
v5VNOnWA8<O3S?1p4FB)cKm4asguc0;lolHHK(hGaJ+yCK;P$!<t?L$Vu^-H_~tWH%(cA=wSdZb)
`RvKx}!knDzJHzd0u*$v5VNOnWA8<O3S?1p4FB)cKm4asguc0;lolHHK(hGaJ+yCK;P$!<t?L$Vu
^-H_~tWH&-~BV;#1b|YjrLUto%H&S*ZWj9iGBV{*Ib|YmsQg$O{H&S*ZWj9iGBV{*Ib|YmsQg$O{
H&S*ZWj9iGBV{*Ib|YmsQg$O{H&S*ZWj9iGBV{*Ib|YmsQg$O{H&S*ZWj9iGBV{*Ib|YmsQg$O{H
&S*ZWj9iGBV{)vyCK;P$!<t?L$Vu^-H_~tWH%(cA=wSdZb)`RvKx}!knDzJHzd0u*$v5VNOnWA8<
O3S?1p4FB)cKm4asguc0;lolHHK(hGaJ+yCK;P$!<t?L$Vu^-H_~tWH%(cA=wSdZb)`RvKx}!knD
zJHzd0u*$v5VNOnWA8<O3S?1p4FB)cKm4asguc0;lolHHK(hGaJ+yCK;P$!<t?L$Vu^-H_~tWH%(
cA=wSdZb)`RvKx}!2-%I0-3Zx@klhH`jg;L;*^QLlNZE~)-ALJul-)?#jg;L;*^QLlNZE~)-ALJu
l-)?#jg;L;*^QLlNZE~)-ALJul-)?#jg;L;*^QLlNZE~)-ALJul-)?#jg;L;*^QLlNZE~)-ALJul
-)?#jg;L;*^QLlNZE~)-H_~tWH%(cA=wSdZb)`RvKx}!knDzJHzd0u*$v5VNOnWA8<O3S?1p4FB)
cKm4asguc0;lolHHK(hGaJ+yCK;P$!<t?L$Vu^-H_~tWH%(cA=wSdZb)`RvKx}!knDzJHzd0u*$v
5VNOnWA8<O3S?1p4FB)cKm4asguc0;lolHHK(hGaJ+yCK;P$!<t?L$Vu^-H_~tWH%(cA=wSdZb)`
RvKx}!knDzJHzd0u*$v5VNOmJ+H$rwJWH&-~BV;#Hb|YmsQg$O{H&S*ZWj9iGBV{*Ib|YmsQg$O{
H&S*ZWj9iGBV{*Ib|YmsQg$O{H&S*ZWj9iGBV{*Ib|YmsQg$O{H&S*ZWj9iGBV{*Ib|YmsQg$O{H
&S*ZWj9iGBV{*Ib|YmsQg$O{H&S*(vKx}!knDzJHzd0u*$v5VNOnWA8<O3S?1p4FB)cKm4asguc0
;lolHHK(hGaJ+yCK;P$!<t?L$Vu^-H_~tWH%(cA=wSdZb)`RvKx}!knDzJHzd0u*$v5VNOnWA8<O
3S?1p4FB)cKm4asguc0;lolHHK(hGaJ+yCK;P$!<t?L$Vu^-H_~tWH%(cA=wSdZb)`RvKx}!knDz
JHzd0u*$v5VNOnWA8<O3S?1p4FB)cKmjgZ|4*^Q9h2-%I0-ALJul-)?#jg;L;*^QLlNZE~)-ALJu
l-)?#jg;L;*^QLlNZE~)-ALJul-)?#jg;L;*^QLlNZE~)-ALJul-)?#jg;L;*^QLlNZE~)-ALJul
-)?#jg;L;*^QLlNZE~)-ALJul-)?#jg;L;*$v5VNOnWA8<O3S?1p4FB)cKm4asguc0;lolHHK(hG
aJ+yCK;P$!<t?L$Vu^-H_~tWH%(cA=wSdZb)`RvKx}!knDzJHzd0u*$v5VNOnWA8<O3S?1p4FB)c
Km4asguc0;lolHHK(hGaJ+yCK;P$!<t?L$Vu^-H_~tWH%(cA=wSdZb)`RvKx}!knDzJHzd0u*$v5
VNOnWA8<O3S?1p4FB)cKm4asguc0;lolHHK(hGaKFb|YjrLUto$H$rwJWj9iGBV{*Ib|YmsQg$O{
H&S*ZWj9iGBV{*Ib|YmsQg$O{H&S*ZWj9iGBV{*Ib|YmsQg$O{H&S*ZWj9iGBV{*Ib|YmsQg$O{H
&S*ZWj9iGBV{*Ib|YmsQg$O{H&S*ZWj9iGBV{*Ib|YmsB)cKm4asguc0;lolHHK(hGaJ+yCK;P$!
<t?L$Vu^-H_~tWH%(cA=wSdZb)`RvKx}!knDzJHzd0u*$v5VNOnWA8<O3S?1p4FB)cKm4asguc0;
lolHHK(hGaJ+yCK;P$!<t?L$Vu^-H_~tWH%(cA=wSdZb)`RvKx}!knDzJHzd0u*$v5VNOnWA8<O3
S?1p4FB)cKm4asguc0;lolHHK(hGaJ+yCK;P$!<t?L$Vu^-3Zx@klhH`jgZ|4*^QLlNZE~)-5xg|
i>p5;fBsqZ`Qbc2JpR|J@6RthKlgP2AAf#+xxV(9Z}0#7=i6WP*FXNQOFjOzy}$c|xOp7md>-d|J
jmmp$A8@S;oj8qF&}$9e%0;gQ-K;U+q`V|%XYnNzkhGv@6GeQxxY8p_vXt(zC7Z~1HL}qbF=>3>F
LMm;r;B#PvCia=JWK_{5n7P-=ClPa(?E^`I#^0XTF@D`Eq{d_xYLM=VyMOpZR@$=J)xT-{)t3pP%
`Ce)#<A$KT`QlYi<A@o@n?*7y74SK7Z`LG%4z&(IppuQT+$&C7PbY}d>7`}g+!-aOx%`+IYJZ@xU
_%Ok!#;OFE0Izv3p*5kt;J454fhQ{1Izn0hs>GZP3&hyXbH}`d>)?-dTf5gu_Jx<NX@3-}NwcO92
V0|6zuWRU!AN6`1_1d#Pp2|EA`+0!p<H`8*PUF{iF+Pv;@!`IFPvi5jpWod3*LCo<Kt2xr^JLf8$
MgJeaYjGCt49hxztmq}dj51C-}ld6KYRV`^|RN{UO#*N?DezP&t5-!{eSl2_MPv4?iurbJY(*;A0
*A^OT~YEn*X@(emoc6@6TuN>tm<$wbQTHm-F$;=KtL3K6g5|A8(62cAFpX>VNL=@-%yWzJ>d7;Nv
;w<E)&0*VpOz7`eXQtBE^3-u$ay=WIUSiTt?J<DG!<_44<5AK;v?`+S_@fBRtT@v`viKAg$dr+>Y
(@I2Lzw;n!T*nGZl>-zjh5Z|A;|3P;-U*E|eew|hCA1|Ppb39&)e!hU7|J!>o`|D>rKi)t6d;$G?
lkd&`-mLG<_urfM_tyEnwSRA|-&@}g^!+&B5A*UUAMdZi&%ym1+|R-N9Nf>r{T$rS!TlWEf5O4_`
cu!;{`-Fb`wuP*
"""
WS = [1, 0, 1, 4, 0, 2, 2, 10, 3]        # Zeile 50100: Sound je Waffe
SID_CLOCK = 985248                       # PAL-C64
SID_RATE = [9, 32, 63, 95, 149, 220, 267, 313, 392, 977, 1954, 3126, 3907,
            11720, 19532, 31251]         # Takte pro Huellkurvenschritt


def sid_render(events, cycles, sr=22050):
    """Registerzugriffe [(takt, register, wert), ...] -> 16-Bit-Samples."""
    from array import array
    cps = SID_CLOCK / sr
    reg = [0] * 25
    reg[24] = 15                          # BASIC setzt die Lautstaerke vorab
    acc = [0.0, 0.0, 0.0]
    lfsr = [0x7FFFF8] * 3
    noise = [0, 0, 0]
    env = [0, 0, 0]
    state = [2, 2, 2]                     # 0 Attack, 1 Decay/Sustain, 2 Release
    ecnt = [0.0, 0.0, 0.0]
    out = array("h")
    i, n_ev, t = 0, len(events), 0.0
    limit = cycles + 0.6 * SID_CLOCK
    while t < limit:
        while i < n_ev and events[i][0] <= t:
            _, r, v = events[i]
            i += 1
            if r in (4, 11, 18):
                vo = r // 7
                if v & 1 and not reg[r] & 1:
                    state[vo] = 0
                elif reg[r] & 1 and not v & 1:
                    state[vo] = 2
            if r < 25:
                reg[r] = v
        mix = 0
        busy = False
        for vo in (0, 1, 2):
            b = vo * 7
            ctrl = reg[b + 4]
            st, e = state[vo], env[vo]
            if st == 2 and e == 0 and not ctrl & 0xF0:
                continue
            if ctrl & 0xF0 and e:
                busy = True
            c = ecnt[vo] + cps            # Huellkurve
            while True:
                if st == 0:
                    p = SID_RATE[reg[b + 5] >> 4]
                    if c < p:
                        break
                    c -= p
                    e += 1
                    if e >= 255:
                        e, st = 255, 1
                else:
                    if st == 1:
                        if e <= (reg[b + 6] >> 4) * 17:
                            c = 0.0
                            break
                        p = SID_RATE[reg[b + 5] & 15]
                    else:
                        if e == 0:
                            c = 0.0
                            break
                        p = SID_RATE[reg[b + 6] & 15]
                    p *= 1 if e > 93 else 2 if e > 54 else 4 if e > 26 else 8 if e > 14 else 16 if e > 6 else 30
                    if c < p:
                        break
                    c -= p
                    e -= 1
            ecnt[vo], state[vo], env[vo] = c, st, e
            old = acc[vo]                 # Oszillator
            new = old + (reg[b] | reg[b + 1] << 8) * cps
            if ctrl & 0x80:
                l = lfsr[vo]
                k = int(new) // 1048576 - int(old) // 1048576
                if k:
                    for _ in range(k):
                        l = ((l << 1) | (((l >> 22) ^ (l >> 17)) & 1)) & 0x7FFFFF
                    lfsr[vo] = l
                    noise[vo] = ((l >> 20 & 1) << 11 | (l >> 18 & 1) << 10 | (l >> 14 & 1) << 9
                                 | (l >> 11 & 1) << 8 | (l >> 9 & 1) << 7 | (l >> 5 & 1) << 6
                                 | (l >> 2 & 1) << 5 | (l & 1) << 4)
                w = noise[vo]
            elif ctrl & 0x20:
                w = int(new) >> 12 & 0xFFF
            elif ctrl & 0x10:
                a = int(new) & 0xFFFFFF
                w = ((a ^ 0xFFFFFF) if a & 0x800000 else a) >> 11 & 0xFFF
            else:
                w = 2048
            if new >= 16777216.0:
                new -= 16777216.0
            acc[vo] = new
            mix += (w - 2048) * e
        v = int(mix * (reg[24] & 15) * 0.0013)
        out.append(32767 if v > 32767 else -32767 if v < -32767 else v)
        t += cps
        if t > cycles and not busy:
            break
    return out


def snd_daten():
    data = json.loads(zlib.decompress(base64.b85decode("".join(SND_BLOB.split()))))
    logs = {}
    for n, (cycles, flat) in data.items():
        ev, t = [], 0
        for j in range(0, len(flat), 3):
            t += flat[j]
            ev.append((t, flat[j + 1], flat[j + 2]))
        logs[int(n)] = (ev, cycles)
    return logs


class Sound:
    """Spielt die Effekte ueber pygame; ohne pygame oder Soundkarte bleibt es still."""

    def __init__(self):
        self.ok = False
        self.fehler = ""
        self.snd = {}
        self.dur = {}
        try:
            os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
            import pygame.mixer as mixer
            try:                         # Format nicht vom Geraet aendern lassen
                mixer.init(22050, -16, 1, 512, allowedchanges=0)
            except TypeError:
                mixer.init(22050, -16, 1, 512)
            self.mixer = mixer
            self.channel = mixer.Channel(0)
            # was das Geraet wirklich bekommen hat (Windows liefert gern Stereo)
            self.rate, fmt, self.kanaele = mixer.get_init()
            if fmt != -16:
                raise RuntimeError("Audioformat %s wird nicht unterstuetzt" % fmt)
        except Exception as e:           # kein pygame, kein Audiogeraet, ...
            self.fehler = "%s: %s" % (type(e).__name__, e)
            return
        self.ok = True
        self.logs = snd_daten()
        import threading
        threading.Thread(target=self._render_all, daemon=True).start()

    def _render_all(self):
        for n in (9, 7, 8, 1, 0, 2, 4, 10, 3, 6):
            try:
                ev, cycles = self.logs[n]
                pcm = sid_render(ev, cycles, self.rate)
                if self.kanaele > 1:     # Mono auf alle Kanaele verteilen
                    from array import array
                    pcm = array("h", [v for v in pcm for _ in range(self.kanaele)])
                self.snd[n] = self.mixer.Sound(buffer=pcm.tobytes())
                self.dur[n] = cycles / SID_CLOCK
            except Exception as e:
                self.fehler = "%s: %s" % (type(e).__name__, e)

    def play(self, n):
        """Effekt starten; Rueckgabe: Dauer der Originalroutine in Sekunden (0 = stumm)."""
        if not self.ok or n not in self.snd:
            return 0
        try:
            self.channel.play(self.snd[n])   # ein Kanal: der SID spielt nur einen Effekt
        except Exception:
            return 0
        return self.dur[n]

    def stop(self):
        if self.ok:
            try:
                self.channel.stop()
            except Exception:
                pass


class Abbruch(Exception):
    """Spiel beenden."""


class Zurueck(Exception):
    """Netzspiel: zurueck ins Servermenue."""


def glyph(code, ascii_only=False):
    """Zeichen und Invers-Flag fuer einen C64-Bildschirmcode."""
    inv = code >= 128
    c = code & 127
    if code == 156:                 # Strasse / Mauer: eigenes Zeichen im Original
        ch = " "
    elif code == 193:               # Figur als Kulisse
        ch = "▒"
    elif c < 32:
        ch = LOW[c].upper()
    elif c < 64:
        ch = chr(c)
    else:
        ch = GFX[c - 64]
    if ascii_only and ord(ch) > 126:
        ch = "+" if c != 96 else " "
    return ch, inv


# --------------------------------------------------------------------------
# Bildschirm: 40x25 Zeichen, Rahmen- und Hintergrundfarbe wie beim C64
# --------------------------------------------------------------------------
class Screen:
    def __init__(self, backend):
        self.be = backend
        self.border, self.bg, self.ink = 9, 9, 0
        self.cells = [[(" ", 0, 9)] * W for _ in range(H)]
        self.row = self.col = 0
        self.status_text = ""
        self.info_text = ""
        self.sound = None

    def cls(self, border=None, bg=None, ink=None):
        if border is not None:
            self.border = border
        if bg is not None:
            self.bg = bg
        if ink is not None:
            self.ink = ink
        self.cells = [[(" ", self.ink, self.bg)] * W for _ in range(H)]
        self.row = self.col = 0
        self.status_text = ""

    def at(self, row, col=0):
        self.row, self.col = row, col

    def put(self, row, col, ch, fg, bg=None):
        if 0 <= row < H and 0 <= col < W:
            self.cells[row][col] = (ch, fg, self.bg if bg is None else bg)

    def _nl(self):
        self.col = 0
        self.row += 1
        if self.row >= H:
            self.cells.pop(0)
            self.cells.append([(" ", self.ink, self.bg)] * W)
            self.row = H - 1

    def write(self, text, rev=False, ink=None):
        ink = self.ink if ink is None else ink
        for ch in str(text).upper():
            if ch == "\n":
                self._nl()
                continue
            if self.col >= W:
                self._nl()
            self.cells[self.row][self.col] = (ch, self.bg, ink) if rev else (ch, ink, self.bg)
            self.col += 1

    def wrap(self, text, rev=False, ink=None):
        """Text mit Wortumbruch ab der Cursorposition, ohne Zeilenende."""
        line = ""
        for word in str(text).split(" "):
            if len(line) + len(word) + (1 if line else 0) > W - self.col:
                self.write(line, rev, ink)
                self._nl()
                line = word
            else:
                line = line + " " + word if line else word
        self.write(line, rev, ink)

    def say(self, text="", gap=1, rev=False, ink=None):
        """Absatz mit Wortumbruch; davor `gap` Leerzeilen (wie {down})."""
        for _ in range(gap):
            self._nl()
        self.wrap(text, rev, ink)
        self._nl()

    def flush(self):
        self.be.render(self)

    def sleep(self, sec):
        self.flush()
        self.be.sleep(sec)

    def key(self, timeout=None, auto="\n"):
        """Taste lesen. `auto` ist die Antwort, die im Netzspiel fuer einen
        Spieler gegeben wird, dessen Zeit abgelaufen ist oder der fehlt."""
        self.flush()
        return self.be.read(timeout, auto)

    def keys(self, valid, auto=None):
        if auto is None:                  # nein / nichts / letzter Menuepunkt
            auto = "n" if "n" in valid else "0" if "0" in valid else valid[-1]
        while True:
            k = self.key(None, auto)
            if k and len(k) == 1 and k in valid:
                return k

    def pause(self, gap=1):
        self.say("taste druecken!", gap)
        self.key()

    def yesno(self, question="ok (j/n)?"):
        self.write(question)
        self._nl()
        return self.keys("jn") == "j"

    def input(self, maxlen=20):
        """Eingabezeile ab Cursorposition."""
        text = ""
        r, c = self.row, self.col
        while True:
            for i in range(maxlen + 1):
                if c + i < W:
                    self.cells[r][c + i] = (" ", self.ink, self.bg)
            for i, ch in enumerate(text.upper()):
                if c + i < W:
                    self.cells[r][c + i] = (ch, self.ink, self.bg)
            if c + len(text) < W:
                self.cells[r][c + len(text)] = (" ", self.bg, self.ink)
            k = self.key()
            if k == "\n":
                break
            if k == "BACK":
                text = text[:-1]
            elif k and len(k) == 1 and k.isprintable() and len(text) < maxlen:
                text += k
        if c + len(text) < W:
            self.cells[r][c + len(text)] = (" ", self.ink, self.bg)
        self.at(r, 0)
        self._nl()
        return text


class CursesBackend:
    def __init__(self, stdscr, ascii_only=False, wide=True):
        import curses
        self.c = curses
        self.scr = stdscr
        self.ascii = ascii_only
        self.wide = wide
        curses.curs_set(0)
        stdscr.keypad(True)
        self.pairs = {}
        self.mode = 0
        if curses.has_colors():
            curses.start_color()
            self.mode = 256 if curses.COLORS >= 256 else 8
        self.last = None

    def attr(self, fg, bg):
        c = self.c
        if self.mode == 0:
            return c.A_REVERSE if bg in (0, 2, 6, 9, 11) and fg != bg else 0
        if self.mode == 256:
            f, b, bold = C256[fg], C256[bg], 0
        else:
            (f, fb), (b, _) = C8[fg], C8[bg]
            bold = c.A_BOLD if fb else 0
            if f == b:
                f = 7 if b == 0 else 0
        if (f, b) not in self.pairs:
            n = len(self.pairs) + 1
            if n >= c.COLOR_PAIRS:
                return bold
            c.init_pair(n, f, b)
            self.pairs[(f, b)] = n
        return c.color_pair(self.pairs[(f, b)]) | bold

    def render(self, s):
        scr = self.scr
        rows, cols = scr.getmaxyx()
        scr.erase()
        if rows < H or cols < W:
            try:
                scr.addstr(0, 0, "Terminal zu klein!"[:cols - 1])
                if rows > 1:
                    scr.addstr(1, 0, ("Mindestens %dx%d." % (W, H))[:cols - 1])
            except self.c.error:
                pass
            scr.refresh()
            return
        scr.bkgd(" ", self.attr(s.border, s.border))
        # Terminalzellen sind etwa doppelt so hoch wie breit: jede Spielzelle
        # wird zwei Spalten breit gezeichnet, damit das Bild wie beim C64
        # im Querformat erscheint.
        sx = 2 if (self.wide and cols >= 2 * W) else 1
        oy, ox = (rows - H) // 2, (cols - W * sx) // 2
        for y in range(H):
            for x in range(W):
                ch, fg, bg = s.cells[y][x]
                if self.ascii and ord(ch) > 126:
                    ch = "+"
                if sx == 2:
                    ch += ch if ch in STRETCH else " "
                try:
                    scr.addstr(oy + y, ox + x * sx, ch, self.attr(fg, bg))
                except self.c.error:
                    pass
        if s.status_text and oy + H < rows:
            text = s.status_text.upper()[:W]
            if sx == 2:
                text = " ".join(text)
            try:
                scr.addstr(oy + H, ox, text,
                           self.attr(1 if s.border != 1 else 0, s.border))
            except self.c.error:
                pass
        breite = min(cols - ox - 1, W * sx)
        info = s.info_zeile(breite) if hasattr(s, "info_zeile") else getattr(s, "info_text", "")
        if info:                          # Netzspiel: Verbindungen und Zeit
            row = oy + H + 1 if oy + H + 1 < rows else 0 if oy > 0 else -1
            if row >= 0:
                try:
                    scr.addstr(row, ox, info.upper()[:breite],
                               self.attr(7 if s.border != 7 else 0, s.border))
                except self.c.error:
                    pass
        scr.refresh()

    def sleep(self, sec):
        self.c.napms(int(sec * 1000))
        self.c.flushinp()

    def read(self, timeout=None, auto=None):
        c = self.c
        self.scr.timeout(-1 if timeout is None else int(timeout * 1000))
        try:
            k = self.scr.get_wch()
        except c.error:
            return None
        except KeyboardInterrupt:
            raise Abbruch()
        if k == c.KEY_RESIZE:
            return "RESIZE"
        if isinstance(k, int):
            return {c.KEY_UP: "UP", c.KEY_DOWN: "DOWN", c.KEY_LEFT: "LEFT",
                    c.KEY_RIGHT: "RIGHT", c.KEY_BACKSPACE: "BACK",
                    c.KEY_ENTER: "\n", c.KEY_F1: "F1", c.KEY_F3: "F3",
                    c.KEY_F5: "F5", c.KEY_DC: "BACK"}.get(k, "")
        if k in ("\r", "\n"):
            return "\n"
        if k in ("\x7f", "\x08"):
            return "BACK"
        if k == "\x03":
            raise Abbruch()
        return k.lower()


# --------------------------------------------------------------------------
# Spielzustand
# --------------------------------------------------------------------------
class Gangster:
    def __init__(self, name, w=0, en=5, kr=0, in_=0, bt=0):
        self.name, self.w, self.en, self.kr, self.in_, self.bt = name, w, en, kr, in_, bt


class Player:
    def __init__(self, name="", gang_name=""):
        self.name = name          # sp$
        self.bn = gang_name       # bn$
        self.gang = []            # gn$/gw/ge$, Boss an erster Stelle
        self.po = 18              # Position auf dem Stadtplan
        self.ra = 1               # Rang
        self.nr = 1               # neuer Rang (wird zu Zugbeginn uebernommen)
        self.ka = 0               # Kapital
        self.gf = 0               # Punkte
        self.tm = 0               # Transportmittel
        self.ta = 0               # Alkohol (Faesser)
        self.ag = 0               # Gegenstaende: 1 Papiere, 2 Falschgeld
        self.pl = 0               # Schmiergeld-Monate
        self.um = 0               # bezahlte Miete (Monate)
        self.tp = 0               # Tip
        self.jo = self.jd = self.jl = 0   # Job, Dauer, Lohn
        self.gs = 0               # Knast-Monate
        self.kr = self.kz = 0     # Schulden, Restmonate
        self.kg = self.kk = 0     # eigenes Kreditgeschaeft, Kapital darin
        self.s9 = 0               # Bonus aus der Safeknacker-Anleitung
        self.ll = 0               # zuletzt besuchter Ort
        self.x5 = self.x6 = 0     # Geldtransport / Buergermeister erledigt
        self.raus = False         # Netzspiel: aus dem Spiel entfernt
        self.skips = 0            # Netzspiel: in Folge ausgesetzte Zuege


def val(text):
    """Wie VAL() beim C64: fuehrende Zahl, sonst 0."""
    m = re.match(r"\s*[-+]?\d*\.?\d*", text or "")
    try:
        return float(m.group(0))
    except (ValueError, AttributeError):
        return 0.0


def fmt(x):
    """Zahl wie auf dem C64 ausgeben (ohne ueberfluessige Nachkommastellen)."""
    if isinstance(x, float):
        if x == int(x):
            return str(int(x))
        return ("%.2f" % x).rstrip("0").rstrip(".")
    return str(x)


class Game:
    def __init__(self, scr, rng=None, savefile="mafia.sav"):
        self.s = scr
        self.rng = rng or random.Random()
        self.savefile = savefile
        self.players = [None]
        self.sz = 0
        self.sp = 0
        self.month = 0            # Monate seit 1/1925
        self.x9 = 1930            # Spielende
        self.x8 = 1.0             # Punktewertigkeit
        self.uk = [0] * 6         # Schlupfwinkel belegt von Spieler
        self.sg = [0] * 31        # Gangster schon vergeben
        self.ms = 0               # Schritte im laufenden Zug
        self.p = 0                # BASIC-Variable p (wird an einer Stelle "alt" benutzt)
        self.w = 0                # BASIC-Variable w (Menuewahl bzw. Waffe)
        self.la = self.ln = 0
        self.kf = "ks"            # Kampfschauplatz
        self.win = 0              # Sieger des letzten Kampfes
        self.neg_ok = True        # negative Eingaben wie im Original zulassen
        self.gleich = 0           # 0 jeder wuerfelt, 1 einmal wuerfeln, 2 fest, 3 eingegeben
        self.werte = None         # gemeinsame Kraft, Intelligenz, Brutalitaet
        self.startkap = None      # gemeinsames Startkapital
        self.netz = None          # NetBackend im Netzspiel
        self.spiele_dir = "."     # Netzspiel: Verzeichnis der gespeicherten Spiele

    # ---- Hilfen -----------------------------------------------------------
    @property
    def P(self):
        return self.players[self.sp]

    def R(self, n):
        """int(rnd(1)*n)"""
        return int(self.rng.random() * n)

    def ton(self, n):
        """sys so,n - Rueckgabe: Dauer in Sekunden, 0 ohne Ton."""
        snd = self.s.sound
        return snd.play(n) if snd else 0

    def frage(self, i):
        """Netzspiel: Spieler i (0 = irgendeiner) ist jetzt mit Eingaben dran."""
        if self.netz:
            self.netz.frage(self.players[i].name if i else None)

    def aktive(self):
        return [i for i in range(1, self.sz + 1) if not self.players[i].raus]

    def datum(self):
        return "%d-%d" % (1925 + self.month // 12, self.month % 12 + 1)

    def score(self, x, who=None):
        """Zeile 1160: Punkte aendern, neuen Rang vormerken."""
        P = who or self.P
        P.gf = P.gf + x * self.x8
        if P.gf > 100:
            P.gf = 100
        if P.gf < 0:
            P.gf = 0
        P.nr = int(P.gf / 11.1) + 1

    def num(self, prompt, gap=1):
        s = self.s
        for _ in range(gap):
            s._nl()
        s.wrap(prompt)
        if s.col > W - 9:
            s._nl()
        else:
            s.write(" ")
        return int(val(s.input(8)))

    def zu_wenig(self):
        self.s.say("du hast zu wenig kies!")
        self.s.pause()

    def gline(self, g):
        return "e%02d k%02d i%02d b%02d %s" % (g.en, g.kr, g.in_, g.bt, WA[g.w])

    def pick(self, frage):
        """Zeile 1130: Gangster auswaehlen (None = Abbruch)."""
        s, P = self.s, self.P
        s.cls()
        s.say(frage)
        s._nl()
        for i, g in enumerate(P.gang, 1):
            s.write("%2d %s\n" % (i, g.name))
            s.write("   %s\n" % self.gline(g))
        while True:
            s.at(min(H - 2, 3 + 2 * len(P.gang)), 0)
            y = self.num("nummer (0=keiner):", 0)
            if y <= len(P.gang):
                break
        return P.gang[y - 1] if y > 0 else None

    # ---- Spielstart -------------------------------------------------------
    def titel(self):
        s = self.s
        self.draw_map(None)
        for row, col, text in ((2, 13, "  m a f i a  "),
                               (4, 3, " terminal-remake nach igelsoft 1986 "),
                               (20, 10, " chicago, 1925... "),
                               (22, 3, " n neues spiel  l laden  q beenden ")):
            s.at(row, col)
            s.write(text, rev=True, ink=0)
        while True:
            k = s.keys("nlq")
            if k == "q":
                raise Abbruch()
            if k == "n":
                self.neues_spiel()
                return False
            if self.laden():
                return True
            s.at(23, 3)
            s.write(" kein spielstand gefunden!         ", rev=True, ink=2)

    def neues_spiel(self):
        s = self.s
        self.__init__(s, self.rng, self.savefile)
        self.regeln()
        while True:                                   # 205
            s.cls(9, 9, 0)
            self.sz = self.num("spieleranzahl:")
            if 1 <= self.sz <= 4:
                break
        for i in range(1, self.sz + 1):               # 210
            self.spieler_anlegen(i)

    def regeln(self):
        s = self.s
        while True:                                   # 170
            s.cls(9, 9, 0)
            self.x9 = self.num("spielende (1928-1978):")
            if 1928 <= self.x9 <= 1978:
                break
        while True:                                   # 175
            s.cls(9, 9, 0)
            s._nl()
            s.write("punktewertigkeit (0.1 - 2): ")
            self.x8 = val(s.input(6))
            if 0.1 <= self.x8 <= 2:
                break
        s.cls(9, 9, 0)                                # Zusatz: gleiche Startwerte
        s.say("eigenschaften der spieler:")
        s.say("1 jeder wuerfelt selbst (original)", 2)
        s.say("2 einer wuerfelt, alle bekommen dieselben werte")
        s.say("3 alle bekommen 30 / 30 / 30")
        s.say("4 werte eingeben, fuer alle gleich")
        s.say("bei 2 bis 4 ist auch das startkapital fuer alle gleich.", 2)
        self.gleich = int(s.keys("1234", "1")) - 1
        if self.gleich == 2:
            self.werte = [30, 30, 30]
        elif self.gleich == 3:
            self.werte = []
            for label in ("kraft", "intelligenz", "brutalitaet"):
                while True:
                    x = self.num("%s (10-99):" % label)
                    if 10 <= x <= 99:
                        break
                self.werte.append(x)

    def spieler_anlegen(self, i, name=None):
        s = self.s
        s.cls(9, 9, 0)
        s.at(6, 0)
        if name is None:
            name = self.name_in(" name spieler %d: " % i)
        else:
            s.write(" spieler %d: %s\n" % (i, name))
        s._nl()
        gang = self.name_in(" bandenname: ")
        P = Player(name, gang)
        self.players.append(P)
        s.cls()                                       # 300
        s.say("eigenschaften:")
        if self.werte:                                # fuer alle gleich
            kr, in_, bt = self.werte
            s.say("kraft: %d" % kr)
            s.say("intelligenz: %d" % in_)
            s.say("brutalitaet: %d" % bt)
        else:
            kr = self.wuerfeln("kraft:")
            in_ = self.wuerfeln("intelligenz:") | 30  # Zeile 311: "x or 30"
            bt = self.wuerfeln("brutalitaet:")
            if self.gleich == 1:                      # der erste wuerfelt fuer alle
                self.werte = [kr, in_, bt]
        s.say("energie: 5")
        P.gang = [Gangster(name, 0, 5, kr, in_, bt)]
        P.ka = self.R(5) * 500 + 5000
        if self.gleich:
            if self.startkap is None:
                self.startkap = P.ka
            P.ka = self.startkap
        s.say("kapital: %d $" % P.ka)
        s.pause()

    # ---- Netzspiel: Servermenue ---------------------------------------------
    def spiele_liste(self):
        """Gespeicherte Spiele: (name, pfad, daten) nach Namen sortiert."""
        liste = []
        try:
            dateien = sorted(os.listdir(self.spiele_dir))
        except OSError:
            dateien = []
        for d in dateien:
            if not d.endswith(".sav"):
                continue
            pfad = os.path.join(self.spiele_dir, d)
            try:
                with open(pfad, encoding="utf-8") as f:
                    daten = json.load(f)
                daten["players"][1]["name"]
            except (OSError, ValueError, KeyError, IndexError, TypeError):
                continue
            liste.append((d[:-4].replace("_", " "), pfad, daten))
        return liste[:9]

    def spiele_zeigen(self, titel):
        s = self.s
        liste = self.spiele_liste()
        s.cls(6, 6, 15)
        s.say(" %s " % titel, 0, rev=True)
        if not liste:
            s.say("es gibt keine gespeicherten spiele.", 2)
        for i, (name, pfad, d) in enumerate(liste, 1):
            m = d.get("month", 0)
            s._nl()
            s.write("%d %-16s" % (i, name), ink=7)
            s.at(s.row, 26)
            s.write("jahr %d-%d\n" % (1925 + m // 12, m % 12 + 1))
            s.wrap("  " + ", ".join("%s %s" % (p["name"], fmt(p.get("gf", 0)))
                                   for p in d["players"][1:]) + " p.")
            s._nl()
        return liste

    def servermenue(self):
        """Der erste verbundene Spieler waehlt, was gespielt wird.
        Rueckgabe: True = geladenes Spiel fortsetzen, False = neues Spiel."""
        s, be = self.s, self.netz
        laufend = self.savefile if os.path.exists(self.savefile) else None
        be.neu()
        s.cls(6, 6, 15)
        s.at(11, 8)
        s.write("warte auf spieler...")
        s.flush()
        be.chef = be.warte_erster()
        be.zug(be.chef)
        while True:
            s.cls(6, 6, 15)
            s.say(" servermenue ", rev=True)
            s.say("%s, was soll geschehen:" % be.chef, 2)
            s.say("1 spiele auflisten", 2)
            s.say("2 neues spiel")
            s.say("3 spiel fortsetzen")
            s.say("4 spiel loeschen")
            if laufend:
                s.say("5 zurueck zum spiel")
            k = s.keys("12345" if laufend else "1234")
            if k == "1":
                self.spiele_zeigen("gespeicherte spiele")
                s.pause(2)
            elif k == "2":
                if self.neues_netzspiel():
                    return False
            elif k == "3":
                liste = self.spiele_zeigen("welches spiel fortsetzen?")
                if liste:
                    s.say("nummer (0 = zurueck):", 2)
                    n = int(s.keys("0123456789"[:len(liste) + 1]))
                    if n and self.spiel_laden(liste[n - 1][1]):
                        return True
                else:
                    s.pause(2)
            elif k == "4":
                liste = self.spiele_zeigen("welches spiel loeschen?")
                if liste:
                    s.say("nummer (0 = zurueck):", 2)
                    n = int(s.keys("0123456789"[:len(liste) + 1]))
                    if n:
                        s.say("'%s' wirklich loeschen?" % liste[n - 1][0])
                        if s.yesno("(j/n)"):
                            try:
                                os.unlink(liste[n - 1][1])
                                log("Spiel geloescht: " + liste[n - 1][0])
                            except OSError:
                                pass
                            if liste[n - 1][1] == laufend:
                                laufend = None
                else:
                    s.pause(2)
            elif self.spiel_laden(laufend):
                return True

    def spiel_laden(self, pfad):
        be, chef = self.netz, self.netz.chef
        self.savefile = pfad
        if not self.laden():
            self.s.say("der spielstand ist nicht lesbar!")
            self.s.pause()
            return False
        self.netz = be
        self.savefile = pfad
        be.spieler = [P.name for P in self.players[1:]]
        be.raus = {P.name for P in self.players[1:] if P.raus}
        be.chef = chef
        be.timer = True
        return True

    def neues_netzspiel(self):
        s, be = self.s, self.netz
        liste = self.spiele_liste()
        if len(liste) >= 9:
            s.cls(6, 6, 15)
            s.say("es gibt schon 9 spiele. loesche erst eines!")
            s.pause()
            return False
        while True:
            s.cls(6, 6, 15)
            s.say("name des neuen spiels (leer = zurueck):")
            name = re.sub(r"[^a-z0-9 _-]", "", s.input(16).lower()).strip()
            if not name:
                return False
            pfad = os.path.join(self.spiele_dir, name.replace(" ", "_") + ".sav")
            if not os.path.exists(pfad):
                break
            s.say("den namen gibt es schon!")
            s.pause()
        verz, chef = self.spiele_dir, be.chef
        self.__init__(s, self.rng, pfad)
        self.netz, self.spiele_dir = be, verz
        self.regeln()
        s.cls(9, 9, 0)
        s.say("negative zahlen bei alkohol und schmiergeld zulassen wie im "
              "original (ein schlupfloch)?")
        self.neg_ok = s.yesno("(j/n)")
        while True:                                   # Lobby
            namen = be.namen()[:4]
            s.cls(9, 9, 0)
            s.say(" mitspieler ", rev=True)
            for n in namen:
                s.say(n)
            s.say("%s: enter startet das spiel." % chef, 2)
            if s.key(0.5) == "\n" and namen:
                break
        self.sz = len(namen)
        be.spieler = list(namen)
        be.timer = True
        for i, n in enumerate(namen, 1):
            be.zug(n)
            self.spieler_anlegen(i, n)
        be.chef = chef
        self.speichern()
        return True

    def name_in(self, prompt):
        s = self.s
        while True:
            r = s.row
            s.at(r, 0)
            s.write(prompt)
            x = s.input(13).strip()
            if x:
                return x
            if self.netz and self.netz.ist_auto():
                return "namenlose"
            s.at(r, 0)

    def wuerfeln(self, label):
        """Zeile 350: der Wert laeuft, bis eine Taste gedrueckt wird."""
        s = self.s
        s._nl()
        s.write(label + " ")
        col = s.col
        while True:
            x = self.R(9) * 5 + 10
            s.at(s.row, col)
            s.write("%-3d" % x)
            if s.key(0.07) not in (None, "RESIZE"):
                s._nl()
                return x

    # ---- Speichern / Laden --------------------------------------------------
    def speichern(self):
        d = {k: v for k, v in self.__dict__.items() if k not in ("s", "rng", "players", "savefile", "netz", "spiele_dir")}
        d["players"] = [None] + [dict(p.__dict__, gang=[g.__dict__ for g in p.gang])
                                 for p in self.players[1:]]
        tmp = self.savefile + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f)
        os.replace(tmp, self.savefile)

    def laden(self):
        try:
            with open(self.savefile, encoding="utf-8") as f:
                d = json.load(f)
            players = [None]
            for pd in d.pop("players")[1:]:
                P = Player()
                gang = pd.pop("gang")
                P.__dict__.update(pd)
                P.gang = []
                for gd in gang:
                    g = Gangster("")
                    g.__dict__.update(gd)
                    P.gang.append(g)
                players.append(P)
            self.__dict__.update(d)
            self.players = players
            return True
        except (OSError, ValueError, KeyError, TypeError, IndexError):
            return False

    # ---- Hauptschleife ------------------------------------------------------
    def run(self, resume=False):
        if self.sp == 0:                  # gespeichert, bevor der erste Zug begann
            resume = False
        while True:
            if resume:
                resume = False
                if self.netz:
                    self.netz.zug(self.P.name, self.P.skips > 0)
                self.zugmenue()
            else:
                self.sp += 1                              # 1010
                if self.sp == self.sz + 1:
                    self.sp = 1
                    self.frage(0)
                    self.spielstand()
                    self.month += 1
                    if 1925 + self.month // 12 == self.x9:
                        return self.ende()
                if self.netz:
                    if not self.aktive():
                        return self.ende()
                    if self.P.raus:
                        continue
                    self.netz.zug(self.P.name, self.P.skips > 0)
                if self.zug() == "sieg":
                    return self.ende()
            if self.netz:
                self.zug_ende()

    def zug(self):
        s = self.s
        self.zugbeginn()                                  # 4000
        P = self.P
        if P.ra == 10 and P.x5 > 0 and P.x6 > 0:          # 1011
            s.cls(0, 0, 7)
            s.at(8, 0)
            s.say("ganz chicago gehoert dir!", 0, rev=True)
            s.say("%s ist der chef der unterwelt. der geldtransport ist "
                  "gepluendert, der buergermeister tot." % P.name)
            s.pause()
            return "sieg"
        self.ms = TR[P.tm]                                # 1012
        P.nr = P.ra
        P.ll = 0
        if P.jo:
            return self.job()
        P.gf = int(P.gf * 100) / 100                      # 1013
        if P.gs:
            P.gs -= 1                                     # 1500
            s.cls(0, 6, 15)
            s.say("du sitzt im knast. %d monat(e) hast du noch vor dir..." % (P.gs + 1))
            return s.pause()
        if self.netz:                                     # Netzspiel: jeden Zug sichern
            try:
                self.speichern()
            except OSError:
                pass
        self.zugmenue()

    def zug_ende(self):
        """Netzspiel: fehlende Spieler setzen aus und fliegen nach 10 Zuegen."""
        s, P = self.s, self.P
        if not self.netz.abwesend(P.name):
            P.skips = 0
            return
        P.skips += 1
        if P.skips < 10:
            return
        P.raus = True
        P.kg = P.gs = 0
        self.uk = [0 if u == self.sp else u for u in self.uk]
        self.netz.raus.add(P.name)
        self.frage(0)
        s.cls(0, 0, 15)
        s.say("%s hat zehn zuege gefehlt und ist aus dem spiel." % P.name)
        s.pause()

    def zugmenue(self):
        s = self.s
        while True:                                       # 1015
            P = self.P
            s.cls(0, 0, 15)
            s.say(" %s - %s " % (P.name, P.bn), rev=True, ink=2)
            s._nl()
            s.write("kapital: %s" % fmt(P.ka))
            s.at(s.row, 25)
            s.write("jahr: " + self.datum())
            s._nl()
            s.say("was willst du tun:", 2)
            s.say("1 - uebersicht", 2)
            s.say("2 - durch die stadt gehen")
            s.say("3 - bandenkrieg")
            s.say("4 - naechster spieler")
            chef = self.netz and P.name == self.netz.chef_im_spiel()
            if not self.netz:
                s.say("5 - spiel speichern", 2, ink=2)
                s.say("6 - spiel beenden", ink=2)
            elif chef:
                s.say("5 - servermenue", 2, ink=2)
            k = s.keys("12345" if chef else "1234" if self.netz else "123456", "4")
            if k == "5" and chef:                         # Spiel sichern und verlassen
                self.speichern()
                raise Zurueck()
            if k == "4":
                return
            if k == "5":
                try:
                    self.speichern()
                    s.say("gespeichert: " + os.path.basename(self.savefile))
                except OSError as e:
                    s.say("speichern fehlgeschlagen: %s" % e.strerror)
                s.pause()
                continue
            if k == "6":
                s.say("wirklich beenden? ", 1)
                if s.yesno("(j/n)"):
                    raise Abbruch()
                continue
            if k == "1":
                self.uebersicht()
            elif k == "2":
                self.stadt()
            else:
                self.bandenkrieg()
            if self.ms <= 0:                              # 1045
                return

    def uebersicht(self):                                 # 1200
        s, P = self.s, self.P
        s.cls()
        s.say("uebersicht fuer %s:" % P.name, rev=True)
        s.say("punkte: %s" % fmt(P.gf), 2)
        s.say("rang: %s" % RANG[P.ra])
        s.say("transportmittel: %s %ds" % (TM[P.tm], self.ms))
        s.say("alkohol: %d faesser" % P.ta)
        if P.ag:
            s.say("gegenstaende: " + ", ".join(AG_TXT[i] for i in (0, 1) if P.ag & (1 << i)))
        s.say("schmiergelder: %d mon." % P.pl)
        s.say("bezahlte miete: %d mon." % P.um)
        if P.kr:
            s.say("schulden: %d $" % P.kr)
        s.pause(2)
        s.cls()
        s.say("gangster:")
        s._nl()
        for g in P.gang:
            s.write(g.name + "\n")
            s.write("   %s\n" % self.gline(g))
        s.pause()

    def spielstand(self):                                 # 4500
        s = self.s
        s.cls(2, 2, 0)
        s.say(" spielstand %s " % self.datum(), rev=True)
        s.say("spieler:        kapital: punkte:")
        for P in self.players[1:]:
            s._nl()
            s.write(("(" + P.name + ")") if P.raus else P.name)
            s.at(s.row, 15)
            s.write("%s $" % fmt(P.ka))
            s.at(s.row, 27)
            s.write(fmt(P.gf))
            s._nl()
        s.pause(2)

    def ende(self):                                       # 40100
        s = self.s
        self.spielstand()
        self.frage(0)
        ps = [P for P in self.players[1:] if not P.raus] or self.players[1:]
        best = max(P.gf for P in ps)
        sieger = [P for P in ps if P.gf == best]
        s.cls(1, 1, 6)
        s.at(8, 0)
        if len(sieger) == 1:
            s.say("%s hat gewonnen!" % sieger[0].name)
            s.say("kein anderer war so brutal, so gemein und so gerissen!")
        else:
            s.say("diesmal liegen mehrere gleichauf:")
            for P in sieger:
                s.say(P.name)
            s.say("einer so fies wie der andere!")
        s.key()
        s.key()

    # ---- Zugbeginn ------------------------------------------------------------
    def zugbeginn(self):                                  # 4000
        s, P = self.s, self.P
        s.cls(8, 8, 0)
        s.at(10, max(0, 12 - len(P.name) // 2))
        s.write("spieler " + P.name)
        s.at(12, 10)
        s.write("ist an der reihe...")
        s.sleep(max(1.2, self.ton(9)))                    # 4010
        for g in P.gang:                                  # 4015
            g.en += g.kr // 10 + 1
            g.en = min(g.en, 2 + g.kr // 4 + g.bt // 4)
        if P.ra != P.nr:                                  # 4030
            P.ra = P.nr
            self.steckbrief()
        if P.kr and P.gs == 0:                            # 4040
            self.mahnung()
        if P.kg != 0 and P.kk != 0:                       # 4041
            s.cls(11, 11, 13)
            if self.R(3) == 0:
                s.say("in deinem kreditgeschaeft ist diesen monat nichts los.")
            else:
                p = self.p = int(self.rng.random() * P.kk / 20 + P.kk / 10)
                P.ka += p
                s.say("dein kreditgeschaeft laeuft gut: %d $ einnahmen." % p)
            s.pause()
        if P.um != 0:                                     # 4045
            P.um -= 1
            if P.um == 0:
                P.um = 1
                self.miete_faellig()
        if P.pl > 0:                                      # 4050
            P.pl -= 1
        if self.R(8) == 0:                                # 4055
            P.ag &= 254
        if self.R(8) == 0:
            P.ag &= 253
        if P.tp == 4:                                     # 4060 -> 31000
            P.tp = 0
            s.cls(8, 8, 0)
            if self.R(5) == 0:
                s.say("die waffenschieber, denen du 5000 $ gegeben hast, sind aufgeflogen!")
            else:
                p = self.p = self.R(9500) + 5500
                P.ka += p
                s.say("dein geld hat im waffenhandel gearbeitet: du bekommst %d $ zurueck!" % p)
            s.pause()

    def steckbrief(self):                                 # 4200
        s, P = self.s, self.P
        s.cls(0, 15, 0)
        s.at(3, 14)
        s.write(" w a n t e d ", rev=True)
        s.at(8, max(0, 20 - len(P.bn) // 2))
        s.write(P.bn, rev=True)
        s.at(11, 12)
        s.write("gesucht wird:")
        s.at(15, max(0, 20 - len(P.name) // 2))
        s.write(P.name, rev=True)
        s.at(18, max(0, 20 - len(RANG[P.ra]) // 2))
        s.write(RANG[P.ra], rev=True)
        s.at(20, 16)
        s.write("%s p." % fmt(P.gf), rev=True)
        s.key()

    def mahnung(self):                                    # 4300
        s, P = self.s, self.P
        s.cls(11, 11, 7)
        s.say(" %s! " % P.name, rev=True)
        if P.kz > 0:
            P.kz -= 1
        if P.kz != 0:
            s.say("du hast %d $ schulden. dir bleiben noch %d monat(e), sie "
                  "abzuzahlen!" % (P.kr, P.kz + 1))
            s.pause()
            return
        s.say("der kredithai schickt dir seine eintreiber auf den hals...")
        s.pause()
        if self.cpu_kampf("eintreiber", 5, 3, 30, "ks") == 1:
            return
        s.cls()
        s.say("die kerle nehmen dein ganzes geld mit und verschwinden...")
        P.ka = P.kr = P.kz = 0
        s.pause()

    def miete_faellig(self):                              # 4600
        s, P = self.s, self.P
        s.cls(2, 2, 15)
        p = self.R(100) + 200
        if p > P.ka:
            p = P.ka
        self.p = p
        if p == 0:
            s.say("deine wohnung wird dir gekuendigt! deine gangster suchen "
                  "sich einen anderen boss...")
            del P.gang[1:]
        else:
            s.say("du hast deine miete nicht puenktlich gezahlt. man pfaendet "
                  "dir moebel im wert von %d $!" % p)
            P.ka -= p
        s.pause()

    # ---- Stadtplan ---------------------------------------------------------------
    def draw_map(self, P):
        s = self.s
        s.cls(9, 15, 0)
        for i, code in enumerate(DATA["map"]):
            col = DATA["mapcol"][i] & 15
            if i in DOORS:
                s.cells[i // W][i % W] = (DOOR_CH[DOORS[i][0]], 15 if col not in (1, 7, 13, 15) else 0, col)
            elif code == 156:
                s.cells[i // W][i % W] = (" ", 12, 12)
            else:
                ch, inv = glyph(code)
                s.cells[i // W][i % W] = (ch, 15, col) if inv else (ch, col, 15)
        if P:
            if P.tp == 3:                                 # 2002
                s.put(569 // W, 569 % W, "G", 1, 6)
            if P.tp == 5:                                 # 2003
                s.put(861 // W, 861 % W, "B", 1, 2)

    def legende(self):
        s = self.s
        s.cls(9, 15, 0)
        s.say(" zeichen auf dem stadtplan ", rev=True)
        s._nl()
        for ch, text in LEGENDE:
            s.write(" %s  %s\n" % (ch, text))
        s._nl()
        s.write(" G  geldtransport (nach einem tip)\n")
        s.write(" B  buergermeister (nach einem tip)\n")
        s.say("w a s d oder pfeiltasten: gehen", 1)
        s.say("m: zurueck zum menue", 0)
        s.pause()

    def stadt(self):                                      # 2000
        s = self.s
        P = self.P
        MOVE = {"w": -40, "s": 40, "a": -1, "d": 1,
                "UP": -40, "DOWN": 40, "LEFT": -1, "RIGHT": 1}
        while True:
            self.draw_map(P)
            if self.ms <= 0:                              # 2005
                return
            blink = True
            while True:
                s.status_text = "schritte: %d   m=menue  l=legende" % self.ms
                under = s.cells[P.po // W][P.po % W]
                s.put(P.po // W, P.po % W, "☻", 2 if blink else 1, 12)
                k = s.key(0.35, "m")
                s.cells[P.po // W][P.po % W] = under
                if k is None:
                    blink = not blink
                    continue
                if k == "m":                              # 2019
                    return
                if k == "l":
                    self.legende()
                    break
                if k not in MOVE:
                    continue
                x = MOVE[k]
                p = P.po + x
                if p < 0 or p > 999:                      # 2030
                    continue
                code = DATA["map"][p]
                marker = (p == 569 and P.tp == 3) or (p == 861 and P.tp == 5)
                if code == 156 and not marker:            # 2035
                    P.po = p
                    self.ms -= 1
                    if self.ms % 20 == 0 and self.R(5) == 0 and P.ra > 3:   # 2041
                        self.strassensperre()
                        self.ms -= 5
                        break
                    if self.ms <= 0:
                        return
                    blink = True
                    continue
                if p == 569 and P.tp == 3:                # 2045
                    self.la, self.ln = 13, 1
                    self.geldtransport()
                elif p == 861 and P.tp == 5:              # 2046
                    self.la, self.ln = 14, 1
                    self.buergermeister()
                elif p in DOORS:                          # 2050
                    self.la, self.ln = DOORS[p]
                    self.ort()
                    P.ll = 20 * self.la + self.ln         # 2055
                else:
                    continue
                self.ms -= 5                              # 2060
                break

    def strassensperre(self):                             # 6000
        s, P = self.s, self.P
        s.cls(14, 14, 0)
        s.say(" strassensperre!!! ", rev=True)
        s.say("ausweiskontrolle! ein polizist will deine papiere sehen!")
        s.sleep(1.2)
        if self.R(3) == 0 or (not P.ag & 2 and not P.ta and P.ag & 1):
            s.say("er hat nichts zu beanstanden.")
            s.pause()
            return
        if P.ag & 2:
            s.say("deine blueten fliegen auf!")
        elif P.ta:
            s.say("er findet deine alkoholfaesser! das war's...")
            P.ta = 0
        else:
            s.say("er hat einen steckbrief von dir dabei!")
        s.pause()
        self.gefasst()

    # ---- Orte -----------------------------------------------------------------------
    def ort(self):                                        # 3000
        s = self.s
        titel, rf, hf, cf, text, opts = LOC[self.la]
        s.cls(rf, hf, cf)
        s.say(" %s: " % titel, rev=True)
        s.say(text, 2)
        s._nl()
        for i, o in enumerate(opts, 1):
            s.say("%d %s" % (i, o))
        self.w = int(s.keys("123456"[:len(opts)]))
        if self.w == len(opts):                           # 3045
            self.ms -= 5
            return
        s.cls()
        s._nl()
        getattr(self, "ort%d" % self.la)(self.w)

    # -- Schlupfwinkel (10000)
    def ort1(self, w):
        s, P, ln = self.s, self.P, self.ln
        if w == 1:
            if self.uk[ln] != 0:
                s.say("'nichts mehr frei!'", 0)
                return s.pause()
        elif self.uk[ln] != self.sp:
            s.say("du wohnst hier nicht!", 0)
            return s.pause()
        p = self.p = 150 if ln == 1 else 100 if ln in (3, 4) else 50   # fnm(ln)
        s.say("'gut. das macht %d $ miete im monat.'" % p, 0)
        x = self.num("wieviele monate willst du mieten?")
        if x <= 0:
            return
        if P.ka < x * p:
            return self.zu_wenig()
        P.ka -= x * p
        self.uk[ln] = self.sp
        P.um += x
        s.say("'schoenen tag noch, der herr!'")
        s.pause()

    # -- Kneipe (12000)
    def ort2(self, w):
        s, P, ln = self.s, self.P, self.ln
        if w == 1:                                        # Alkohol
            if ln in (4, 5):
                x = self.R(200) + 100
                p = self.p = self.R(5) + 5
                s.say("'ich habe %d faesser, das fass fuer %d $.'" % (x, p), 0)
                q = TK[P.tm] - P.ta
                if q < x:
                    x = q
                if x < 0 and (self.netz or not self.neg_ok):
                    x = 0
                while True:
                    y = self.num("wieviele willst du (0-%d)?" % x)
                    if y <= x and (y >= 0 or self.neg_ok):
                        break
                if y == 0:
                    return
                if P.ka < y * p:
                    return self.zu_wenig()
                P.ta += y
                P.ka -= p * y
                self.score(2)
                return
            if self.R(2) != 0:
                s.say("'alkohol? der ist doch verboten!'", 0)
                return s.pause()
            x = self.R(20) + 10
            s.say("'nein. aber vielleicht hast du etwas fuer mich? ich zahle "
                  "%d $ pro fass!'" % x, 0)
            while True:
                y = self.num("wieviel gibst du ab (0-%d)?" % P.ta)
                if y <= P.ta and (y >= 0 or self.neg_ok):
                    break
            if y == 0:
                return
            s.say("'bring mir mehr davon!'")
            P.ka += y * x
            P.ta -= y
            return s.pause()
        if w == 2:                                        # 12100 Gangster anwerben
            if P.ra <= 4:
                s.say("als %s kannst du noch keine eigenen leute haben!" % RANG[P.ra], 0)
                return s.pause()
            if self.sp not in self.uk[1:6]:
                s.say("du brauchst eine unterkunft fuer die gangster!", 0)
                return s.pause()
            if len(P.gang) == 10:
                s.say("maximal 10 gangster!", 0)
                return s.pause()
            y = min(3, sum(1 for i in range(1, 31) if not self.sg[i]))
            x = self.R(y + 1)
            if x == 0 or ln == 3:
                s.say("es ist niemand da.", 0)
                return s.pause()
            gewaehlt = []
            for _ in range(x):
                while True:
                    g = self.R(30) + 1
                    if not self.sg[g] and g not in gewaehlt:
                        break
                gewaehlt.append(g)
                frau = g in FRAUEN
                name, gw, kr, in_, bt, p = DATA["gan"][g - 1]
                self.p = p
                s.cls()
                if frau:
                    s.say("eine dame interessiert sich offenbar fuer deine gang...")
                else:
                    s.say("ein gangster kommt, um mit dir zu sprechen...")
                er = "sie" if frau else "er"
                s.say("%s wird %s genannt." % (er, name))
                s.say(GAN_TXT[g - 1] + ".")
                s.say("%s verlangt %d $ vorschuss, wenn %s sich dir anschliessen "
                      "soll." % (er, p, er))
                s._nl()
                if not s.yesno():
                    continue
                if P.ka < p:
                    self.zu_wenig()
                    continue
                if len(P.gang) == 10:                     # 12145
                    s.say("maximal 10 gangster!")
                    return s.pause()
                P.ka -= p
                P.gang.append(Gangster(name, gw, 5, kr, in_, bt))
                self.sg[g] = 1
                s.say("nun hast du %d gangster!" % len(P.gang))
                s.pause()
            return
        if w == 3:                                        # 12200 Tip
            if P.ra <= 3:
                s.say("'dafuer bist du noch zu gruen!'", 0)
                return s.pause()
            if self.R(3):
                s.say("'tut mir leid, ich weiss nichts fuer dich!'", 0)
                return s.pause()
            p = self.p = 1000 + self.R(3) * 500
            s.say("'mir ist da etwas zu ohren gekommen... das kostet dich "
                  "aber %d $.'" % p)
            if not s.yesno():
                return
            if P.ka < p:
                return self.zu_wenig()
            P.ka -= p
            P.tp = self.R(5) + 1
            s.cls()
            if P.tp == 1:
                s.say("'der postzug bringt bald eine grosse ladung diamanten!'")
            elif P.tp == 2:
                s.say("'die bank an der hauptstrasse bekommt demnaechst 500 kg "
                      "goldbarren!'")
            elif P.tp == 3:
                s.say("'ein geldtransport faehrt durch die stadt. ein blauer "
                      "wagen - du erkennst ihn!'")
            elif P.tp == 4:
                s.say("'mit 5000 $ kannst du bei einem grossen waffenschmuggel "
                      "einsteigen!'")
                s._nl()
                if not s.yesno():
                    P.tp = 0
                    return
                if P.ka < 5000:
                    P.tp = 0
                    return self.zu_wenig()
                P.ka -= 5000
                s.say("'du wirst es nicht bereuen...'")
            else:
                s.say("'psst... ein heikler auftrag: der buergermeister soll "
                      "weg. er hat allerdings leibwaechter!'")
            return s.pause()
        # 12300 Job
        if P.ra >= 4:
            s.say("als '%s' findest du etwas besseres!" % RANG[P.ra], 0)
            return s.pause()
        if self.R(5) == 0:
            s.say("niemand hat einen job fuer dich.", 0)
            return s.pause()
        x = self.R(4) + 1
        if x == 1:
            s.say("der wirt der bahnhofskneipe sucht fuer 3 monate einen "
                  "rausschmeisser.", 0)
            P.jd = 3
            p = self.R(1000) + 2000
        elif x == 2:
            s.say("in georges spielhoelle wird fuer 2 monate ein croupier "
                  "gebraucht.", 0)
            P.jd = 2
            p = self.R(500) + 1000
        elif x == 3:
            s.say("das hotel 'le roi' sucht fuer 2 monate einen tuersteher.", 0)
            P.jd = 2
            p = self.R(500) + 2000
        else:
            s.say("man gibt dir das foto eines mannes, der im 'red house' "
                  "wohnt. du sollst ihn umlegen!", 0)
            P.jd = 1
            p = self.R(500) + 2000
        self.p = p
        s.say("du bekommst dafuer %d $." % p)
        if not s.yesno():
            return
        s.say("du hast den job!")
        P.jo, P.jl, self.ms = x, p, 0
        s.pause()

    # -- Waffenladen (13000)
    def waffe_zeigen(self, x):                            # 13500
        s = self.s
        s.cls()
        s.say(" waffe: %s " % WA[x], rev=True)
        s.say("preis: %d $" % WP[x], 2)
        s.say("treffgenauigkeit: " + TS_TXT[TS[x] // 2])
        s.say("wirkung: " + TG_TXT[TG[x] // 4 + 1])
        s.pause(2)

    def ort3(self, w):
        s, P, ln = self.s, self.P, self.ln
        if w == 2:
            return self.training()
        while True:                                       # 13010
            s.cls()
            s.say("ok, wir haben folgendes:")
            s._nl()
            if ln == 1:
                a, b = 3, 7
                if self.R(3) == 0 and P.ra > 5:
                    s.say("...ganz frisch! eben ist eine kiste army-handgranaten "
                          "angekommen!", 0)
                    s._nl()
                    b = 8
            elif ln == 2:
                a, b = 1, 5
            else:
                a, b = 1, 4
            for i in range(a, b + 1):
                s.write("%d - %s %d $\n" % (i, WA[i], WP[i]))
            while True:
                x = self.num("ihre wahl (0=ende):")
                if x == 0:
                    return
                if a <= x <= b:
                    break
            if P.ka < WP[x]:
                self.zu_wenig()
                continue
            self.waffe_zeigen(x)
            g = None
            while True:                                   # 13035
                g = self.pick("fuer welchen gangster:")
                if not g:
                    break
                if g.in_ < 40 and x > 5:
                    s.say("zu wenig intelligenz!")
                elif g.kr < 20 and x in (2, 3):
                    s.say("zu wenig kraft!")
                elif g.bt < 40 and (x == 3 or x > 6):
                    s.say("nicht brutal genug!")
                else:
                    break
                s.pause()
            if not g:
                continue
            if g.w == 0:                                  # 13065
                q = 0
                if P.gf < 100:
                    P.gf += self.x8
            else:
                q = int(WP[g.w] / 1.5)
                s.cls()
                s.say("der haendler bietet dir %d $ fuer deine alte waffe." % q)
                if not s.yesno():
                    continue
                if x > g.w:
                    if P.gf < 100:
                        P.gf += self.x8
                elif P.gf > 0:
                    P.gf -= self.x8 * 2
            P.ka += q - WP[x]
            g.w = x
            s.say("du hast nun die neue waffe!")
            return s.pause()

    def training(self):                                   # 13100
        s, P, ln = self.s, self.P, self.ln
        g = self.pick("wen soll ich trainieren:")
        if not g:
            return
        camp = False
        if P.ra >= 5:
            s.say("(s)chiessstand oder (t)rainingscamp ?")
            camp = s.keys("st") == "t"
        if not camp:
            p = self.p = 800 + 200 * P.ra
            s.say("das kostet dich %d $." % p)
            if not s.yesno():
                return
            if P.ka < p:
                return self.zu_wenig()
            s.cls()
            s.say("'dein gangster uebt jetzt an meinem schiessstand...'")
            P.ka -= p
            g.kr = min(99, g.kr + 5)
            g.in_ = min(99, g.in_ + (5 if ln == 1 else 3))
            g.bt = min(99, g.bt + (5 if ln == 2 else 2))
            self.score(1)
            return s.pause()
        p = self.p = 2500 + 500 * P.ra                    # 13150
        s.say("das kostet dich %d $." % p)
        if not s.yesno():
            return
        if P.ka < p:
            return self.zu_wenig()
        s.cls()
        s.say("%s ist im trainingscamp..." % g.name)
        s.sleep(1.2)
        P.ka -= p
        g.in_ = min(99, g.in_ + self.R(8) + 8)
        g.bt = min(99, g.bt + self.R(8) + 8)
        g.kr = min(99, g.kr + self.R(8) + 8)
        self.score(2)
        s.say("...und wieder zurueck!")
        s.pause()

    # -- Autohaendler (14000)
    def ort4(self, w):
        s, P, ln = self.s, self.P, self.ln
        if w == 1:
            while True:                                   # 14006
                s.cls()
                s.say("der verkaeufer zeigt dir seine modelle. zum kauf die "
                      "nummer druecken (0 = ende)!")
                n = 4 if ln == 2 else 3
                for i in range(1, n + 1):
                    s.say("%d %s" % (i, TM[i]), 2)
                    s.say("  %d $   %d schritte, %d faesser" % (2000 + 1000 * i, TR[i], TK[i]), 0)
                y = int(s.keys("01234"[:n + 1]))
                if y == 0:
                    return
                s.cls()
                p = self.p = 3000 + 1000 * (y - 1)
                if P.ka < p:
                    self.zu_wenig()
                    continue
                q = 0
                if P.tm != 0:                             # 14045
                    q = 1000 if P.tm == 5 else 1000 + 1000 * P.tm
                    s.say("man bietet dir %d $ fuer deine alte schaukel." % q)
                    if not s.yesno():
                        continue
                P.ka += q - p
                self.ms = TR[y] - TR[P.tm] + self.ms
                P.tm = y
                s.cls()
                s.say("der verkaeufer gibt dir schluessel und papiere.")
                return s.pause()
        if ln != 4 and self.R(3) != 0:                    # 14100
            s.say("hier sind zu viele leute!", 0)
            return s.pause()
        g = self.pick("wer soll den wagen aufbrechen:")
        if not g:
            return
        s.cls()
        if self.R(g.in_ / 40 + g.kr / 30) != 0:           # 14110
            if P.tm == 0:
                s.say("yeah! die karre ist offen! du machst dich damit aus dem "
                      "staub.")
            else:
                s.say("yeah! die karre ist offen! du machst dich damit aus dem "
                      "staub und musst deinen alten wagen leider stehen lassen.")
            P.tm = 5
            return s.pause()
        s.say("pech - der besitzer der karre erwischt dich!")
        s.pause()
        if self.cpu_kampf("wagenbesitzer", 1, 5, 30, "ks") == 2:
            return self.gefasst()
        s.cls()
        s.say("nach dem mord am besitzer musst du verschwinden und den wagen "
              "stehen lassen!")
        s.pause()

    # -- Kredit-Hai (15000)
    def ort5(self, w):
        s, P, ln = self.s, self.P, self.ln
        if w == 1:
            if P.kr:
                s.say("zahl erst einmal deine alten schulden ab!", 0)
                return s.pause()
            while True:
                x = self.num("wieviel geld willst du leihen (0-5000 $)?", 0)
                if x == 0:
                    return
                if 0 <= x <= 5000:
                    break
                s.cls()
            s.say("du hast 6 monate zeit, die schulden zurueckzuzahlen!")
            P.kr += x
            P.ka += x
            P.kz = 6
            return s.pause()
        if w == 2:                                        # 15050
            while True:
                x = self.num("wieviel willst du zurueckzahlen (0-%d)?" % P.kr, 0)
                if x == 0:
                    return
                if 0 <= x <= P.kr:
                    break
                s.cls()
            if P.ka < x:
                return self.zu_wenig()
            P.kr -= x
            P.ka -= x
            if P.kr == 0:
                P.kz = 0
                s.say("du hast die schulden zurueckgezahlt!")
            else:
                s.say("ok, jetzt hast du noch %d $ schulden!" % P.kr)
            return s.pause()
        if w == 3:                                        # 15100
            if P.kg == ln:
                p = self.p = self.R(11) * 100 + 4500
                s.say("ein kaeufer bietet dir %d $ fuer den laden. willst du "
                      "verkaufen?" % p, 0)
                if s.yesno("(j/n)"):
                    P.ka += p
                    P.kg = 0
                return
            if P.kg:
                s.say("du hast schon ein kreditgeschaeft!", 0)
                return s.pause()
            if P.kr:
                s.say("zahl erst einmal deine eigenen schulden!", 0)
                return s.pause()
            for Q in self.players[1:]:
                if Q.kg == ln:
                    s.say("der laden gehoert %s!" % Q.name, 0)
                    return s.pause()
            p = self.p = self.R(11) * 100 + 5000
            s.say("der jetzige besitzer verlangt %d $." % p, 0)
            s._nl()
            if not s.yesno():
                return
            if P.ka < p:
                return self.zu_wenig()
            P.ka -= p
            P.kg = ln
            s.say("der laden gehoert nun dir!")
            s.pause()
            w = 4
        if P.kg != ln:                                    # 15200 / 15300
            s.say("dieser laden gehoert dir nicht!", 0)
            return s.pause()
        if w == 4:
            while True:
                s.cls()
                s.say("du hast %d $ im kreditgeschaeft (maximal 5000 $)." % P.kk)
                x = self.num("um wieviel dollar (- oder +) willst du das "
                             "kapital aendern?")
                if x == 0:
                    return
                if 0 <= P.kk + x <= 5000:
                    break
            if P.ka < x:
                return self.zu_wenig()
            P.ka -= x
            P.kk += x
            return
        if self.R(3) == 0 or P.kk == 0:                   # 15305
            s.say("alle schuldner haben puenktlich gezahlt!", 0)
            return s.pause()
        s.cls()
        s.say("einer deiner kunden hat doch noch geld. als du kassieren "
              "willst, lauert er dir mit einem gewehr auf!")
        s.pause()
        if self.cpu_kampf("schuldner", 1, 6, 35) == 2:    # Schauplatz: der zuletzt benutzte
            return
        p = self.p = self.R(1000) + 500
        s.cls(11, 11, 7)
        s.say("er hatte noch %d $ bei sich!" % p)
        P.ka += p
        self.score(2)
        s.pause()

    # -- Spielhoelle (16000)
    def ort6(self, w):
        s, P = self.s, self.P
        s.say("such dir etwas aus, mein freund:", 0)
        s.say("1 - poker")
        s.say("2 - black jack", 0)
        s.say("3 - roulette", 0)
        while True:
            x = self.num("was soll's sein (0=nichts):")
            if x == 0:
                return
            if 1 <= x <= 3:
                break
        s.say("du hast %s $." % fmt(P.ka))
        p = self.p = self.num("dein einsatz:", 0)
        if p <= 0:
            return
        if p > P.ka:
            return self.zu_wenig()
        P.ka -= p
        s.say("du setzt dich an den spieltisch...")
        s.sleep(0.8)
        if self.R(1 + x) == 0:
            p = self.p = int(p * (.5 + x))
            s.say("du hast %d $ gewonnen!" % p)
            P.ka += p
        else:
            s.say("leider verloren!")
        s.pause()

    # -- Laden / Schutzgeld (17000)
    def polizei_wartet(self):                             # 17008
        s = self.s
        s.cls()
        s.say("vor dem laden wartet schon die polizei auf dich!")
        s.pause()
        self.polizeikampf("ks")

    def ort7(self, w):
        s, P, ln = self.s, self.P, self.ln
        if P.ra <= 1:
            s.say("'hau ab, du milchgesicht!'", 0)
            return s.pause()
        if P.ll == 20 * self.la + ln:
            return self.polizei_wartet()
        boss = P.gang[0]
        if w == 1:
            s.cls()
            if boss.bt < 30:
                s.say("du machst keinen eindruck...")
            if boss.bt < 30 or ln not in (1, 7, 9):
                s.say("der kerl ruft die polizei!!!")
                s.pause()
                return self.polizeikampf("ks")
        elif w == 2:
            if ln not in (1, 4, 5):
                s.cls()
                s.say("'kuemmere dich gefaelligst selbst um deine alte!'")
                return s.pause()
        elif w == 3:
            if ln not in (2, 3, 8):
                s.cls()
                s.say("'das wird narben-jack aber gar nicht gefallen!'")
                s.pause()
                n = 5 if len(P.gang) > 5 else 3
                if self.cpu_kampf("jack's gang", n, 7, 30, "ksgl") == 2:
                    return
                s.cls(4, 4)
                s.say("jack verzieht sich fuers erste aus dieser gegend...")
                s.pause()
        else:
            if not (ln in (1, 3, 6) and boss.in_ >= 30):
                s.cls()
                s.say("'die alte bullen-nummer! darauf faellt hier keiner mehr "
                      "herein!'")
                return s.pause()
        self.score(2)                                     # 17500
        s.cls()
        w = self.w                                        # nach einem Kampf: Waffe des letzten Schuetzen
        if self.R(3) == 0:
            p = self.R(100) + 100
            s.say("'ich habe leider nur %d $!'" % p)
        else:
            p = (self.R(200) + 800 + (300 if ln == 2 else 0) + (200 if ln == 7 else 0)
                 + (200 if ln == 9 else 0) - (600 if w == 2 else 0))
            if w == 2:
                s.say("'deine arme mutter (schnief)! bring ihr diese %d $!'" % p)
            elif w == 3:
                s.say("'ich habe %d dollar, genuegt das?'" % p)
            elif w == 4:
                s.say("'verflucht! wer hat mir bloss blueten fuer %d $ "
                      "untergeschoben...?'" % p)
            else:
                s.say("'i..i..ich z..zahle ja! hi..hier sind %d $!'" % p)
        self.p = p
        P.ka += p                                         # 17550
        s.say("was machst du:", 2)
        s.say("1 angebotenes geld nehmen")
        s.say("2 laden demolieren")
        s.say("3 besitzer fertigmachen")
        k = s.keys("123", "1")
        if k == "1":
            return
        if k == "2":
            if ln in (2, 6, 7, 8):
                s.cls()
                s.say("'gesindel! das werdet ihr bereuen!' (der mann winkt ein "
                      "paar schlaeger heran!)")
                s.pause()
                if self.cpu_kampf("schlaeger", 5, 3, 20, "ksgl") == 2:
                    return
            p = self.p = self.R(100) + 300
            s.cls(4, 4, 0)
            s.say("vom laden ist nur kleinholz uebrig. in der kasse waren %d $!" % p)
        else:
            if ln in (1, 4):
                s.cls()
                s.say("er verspricht dir einen schoenen grabstein und laedt "
                      "seine %s!" % WA[7])
                s.pause()
                if self.cpu_kampf("ladenbesitzer", 1, 7, 30, "ksgl") == 2:
                    return
            p = self.p = self.R(100) + 200
            s.cls(4, 4, 0)
            s.say("der aufmuepfige kerl ist erledigt. %d $ hatte er in der "
                  "tasche!" % p)
            self.score(1)
        P.ka += p                                         # 17578
        self.score(1)
        s.pause()

    # -- U-Bahn (18000) und Taschendiebstahl
    def ort8(self, w):
        s, P = self.s, self.P
        if w == 2:
            s.say("ein u-bahn-ticket kostet dich 50 $.", 0)
            if not s.yesno():
                return
            if P.ka < 50:
                return self.zu_wenig()
            P.ka -= 50
        self.taschendieb()

    def taschendieb(self):                                # 18035
        s, P = self.s, self.P
        g = self.pick("wen setzt du als dieb ein:")
        if not g:
            return
        self.score(1)
        s.cls()
        s.say("du stiehlst...")
        s.sleep(0.5)
        if self.R(15) == 10:
            s.say("...eine anleitung 'der safeknacker' ??!")
            P.s9 = 5
            return s.pause()
        if not self.R(g.in_ / 10):
            s.say("...nichts! du wirst naemlich erwischt!")
            s.pause()
            return self.gefasst()
        i = self.R(4) + (1 if self.w == 2 else 0) + (1 if self.la != 9 else 0)
        text, geld = [("...eine handtasche - nichts wertvolles!", 0),
                      ("...einen fotoapparat! er bringt 50 $.", 50),
                      ("...eine falsche perlenkette!", 0),
                      ("...eine armbanduhr fuer 100 $!", 100),
                      ("...eine brieftasche mit 500 $!", 500),
                      ("...einen diamanten! der ist 800 $ wert!", 800)][i]
        s.say(text)
        P.ka += geld
        s.pause()

    # -- Bahnhof (19000)
    def ort9(self, w):
        s, P = self.s, self.P
        if w == 1:
            self.la, self.ln = 2, 5                       # Bahnhofskneipe
            return self.ort()
        if w == 2:
            self.w = 1
            return self.taschendieb()
        if P.tp != 1:
            s.say("kein postzug zu sehen...", 0)
            return s.pause()
        if len(P.gang) < 3:
            s.say("du hast zu wenig gangster!", 0)
            P.tp = 0
            return s.pause()
        s.cls(11, 8, 0)
        s.say("du stuermst in den panzerwaggon und faengst gerade an "
              "einzupacken, als dir drei herren auffallen...")
        s.pause()
        if self.cpu_kampf("wachen", 3, 7, 30, "kpzug") == 2:
            return self.gefasst()
        self.beute()

    # -- Bank / Postamt (20000)
    def ort10(self, w):
        s, P, ln = self.s, self.P, self.ln
        if P.ra < 3:
            s.say("werde erst '%s'!" % RANG[3], 0)
            return s.pause()
        if P.ll == 20 * self.la + ln:
            return self.polizei_wartet()
        if w == 1:
            if len(P.gang) == 1:
                s.say("du brauchst einen begleiter!", 0)
                return s.pause()
            if self.R(3) != 0:
                s.say("leider hast du die drei wachmaenner am eingang "
                      "uebersehen...", 0)
                s.pause()
                if self.cpu_kampf("wachmaenner", 4 if ln == 1 else 3, 6, 30, "kb") == 2:
                    return self.gefasst()
            return self.beute()
        boss = P.gang[0]                                  # 20100
        if not (boss.in_ >= 40 and boss.kr >= 15 and boss.bt >= 20):
            s.cls(ink=15)
            s.say("du musst noch trainieren!")
            return s.pause()
        s.cls(0, 0, 15)
        g = self.pick("wer soll den kasten knacken:")
        if not g:
            return
        s.cls()
        s.say("'hm. mal sehen. ich versuche es mit dem stethoskop...'")
        s.say("(die drei coderaeder drehst du mit den tasten 1, 2 und 3. "
              "hoer genau hin!)")
        s.pause()
        rd = [1, 2, 3]
        cd = [self.R(10) for _ in range(3)]
        y = 20 + g.in_ // 10 - (3 if ln == 1 else 0) + P.s9   # 20111
        P.s9 = max(0, P.s9 - 1)
        s.cls(0, 0, 15)
        s.at(3, 14)
        s.write(" t r e s o r ", rev=True)
        s.at(11, 14)
        s.write("1  2  3", ink=12)
        ton = ""
        while True:
            for i in range(3):
                s.at(7, 15 + 3 * i)
                s.write(str(rd[i]), rev=True, ink=1)
            s.at(15, 0)
            s.write("%-40s" % ton, ink=7)
            k = s.key(None, "1")
            x = {"1": 0, "2": 1, "3": 2, "F1": 0, "F3": 1, "F5": 2}.get(k)
            if x is None:
                continue
            rd[x] = (rd[x] + 1) % 10
            if self.R(g.in_ / 8) == 0 or rd[x] != cd[x]:  # 20125
                ton = "             ...klick..."
                self.ton(7)
            else:
                ton = "             ...KLACK!"
                self.ton(8)
                if rd == cd:
                    break
            y -= 1
            if y <= 0:
                self.ton(6)                               # 20140: Alarm
                s.cls(0, 0, 11)
                s.say("'verdammt...! das ging daneben! da kommt jemand!'")
                s.pause()
                return self.polizeikampf("kb")
        for i in range(3):
            s.at(7, 15 + 3 * i)
            s.write(str(rd[i]), rev=True, ink=5)
        s.at(15, 0)
        s.write("       der tresor ist offen!           ", ink=7)
        s.key()
        self.score(-1)                                    # 20150
        self.beute()

    def beute(self):                                      # 20050
        s, P, la, ln = self.s, self.P, self.la, self.ln
        p = self.R(3000) + 4000 + (500 if la == 10 and ln == 1 else 0)
        x = P.tp
        if (x == 1 and la == 9) or (x == 2 and la == 10 and ln == 2) or (x == 3 and la == 13):
            P.tp = 0
            p += 3000
        self.p = p
        s.cls(8, 8, 0)
        s.say("du hast es geschafft! deine beute betraegt %d $!" % p)
        P.ka += p
        self.score(4)
        s.pause()

    # -- Polizeipraesidium (21000)
    def ort11(self, w):
        s, P = self.s, self.P
        if w == 1:
            return self.knast()
        if w == 2:
            s.say("'so, so! einen monat nichtstun lasse ich mir mit 1000 $ "
                  "bezahlen.'", 0)
            x = self.num("wieviele monate:")
            p = self.p = 1000 * x
            if x == 0 or (x < 0 and not self.neg_ok):
                return
            if P.ka < p:
                s.say("'sie sind ja gar nicht fluessig!'")
                return s.pause()
            P.ka -= p
            P.pl += x + 1
            self.score(2)
            s.say("'besten dank! nehmen sie bitte den hinterausgang!'")
            P.po = 911
            return s.pause()
        liste = [i for i in self.aktive() if self.players[i].gs]          # 21100
        if self.R(3) == 0 and P.ra > 4:
            liste.append(0)
        if not liste:
            s.say("es ist niemand inhaftiert.", 0)
            return s.pause()
        s.say("wen willst du befreien (0=niemand):", 0)
        for n, i in enumerate(liste, 1):
            s.say("%d %s" % (n, self.players[i].name if i else "irgendjemanden"))
        g = int(s.keys("0123456789"[:len(liste) + 1]))
        if g == 0:
            return
        p = self.p = 500 * self.R(5) + 3000
        s.cls()
        s.say("du brauchst %d $, um die waerter zu bestechen." % p)
        if not s.yesno():
            return
        if P.ka < p:
            return self.zu_wenig()
        P.ka -= p
        s.cls()
        s.say("du konntest den gefangenen befreien!")
        s.pause()
        i = liste[g - 1]
        if i == 0:                                        # 21205
            if len(P.gang) == 10:
                s.say("er bedankt sich und verschwindet...")
                return s.pause()
            P.gang.append(Gangster("knasti", 0, 5, 10, 5, 40))
            return
        Q = self.players[i]                               # 21250
        self.frage(i)
        while True:
            s.cls()
            s.say(" %s! " % Q.name, rev=True)
            s.say("%s hat dich aus dem knast geholt." % P.name)
            y = self.num("wieviel zahlst du zum dank (0-%s)?" % fmt(Q.ka))
            if 0 <= y <= Q.ka:
                break
        self.frage(self.sp)
        Q.ka -= y
        P.ka += y
        Q.gs = 0
        self.score(2)

    # -- Blueten-Eddie (22000)
    def ort12(self, w):
        s, P = self.s, self.P
        if w == 1:
            x = len(P.gang)
            p = self.p = 1000 * x
            s.say("'gern, mein sohn. %s kostet %d $.'"
                  % ("ein pass" if x == 1 else "%d paesse" % x, p), 0)
            if not s.yesno():
                return
            if P.ka < p:
                return self.zu_wenig()
            s.say("'hier, die farbe ist noch feucht, he, he!'")
            P.ka -= p
            P.ag |= 1
            self.score(1)
            return s.pause()
        s.say("'hmm... ungern! wieviel dollar willst du anlegen?'", 0)
        while True:
            q = self.num("betrag (0-5000):")
            if q <= 0:
                return
            if q <= 5000 and q <= P.ka:
                break
        p = self.p = int(self.rng.random() * q / 2) + q + 100
        s.say("'dafuer bekommst du %d $ in blueten.'" % p)
        s._nl()
        if not s.yesno():
            return
        P.ka += p - q
        P.ag |= 2
        self.score(1)

    # -- Sonderauftraege (23000, 24000)
    def geldtransport(self):
        s, P = self.s, self.P
        s.cls(0, 6, 0)
        s.say(" ueberfall auf den geldtransport ", rev=True)
        if len(P.gang) < 3:
            s.say("du hast zu wenig gangster!")
            P.tp = 0
            return s.pause()
        s.say("zu dumm: eine polizeieskorte begleitet den geldtransport!")
        s.pause()
        if self.cpu_kampf("eskorte", 10, 7, 50, "kgtp") == 2:
            return self.gefasst()
        self.score(4)
        P.x5 = 1
        self.beute()

    def buergermeister(self):
        s, P = self.s, self.P
        if self.cpu_kampf("leibwaechter", 5, 7, 20, "ks") == 2:
            return self.gefasst()
        if self.cpu_kampf("buergermeister", 1, 1, 30, "ks") == 2:
            return self.gefasst()
        s.cls(0, 6, 0)
        s.say(" mord!!! ", rev=True)
        s.say("fuer diese ruchlose tat bekommst du obendrein 7000 $ und einen "
              "neuen pass!", 2)
        P.ka += 7000
        P.ag |= 1
        P.tp = 0
        P.x6 = 1
        s.pause()

    # -- Jobs (25000)
    def job(self):
        s, P = self.s, self.P
        s.cls(9, 9, 0)
        s._nl()
        s.write(" %s: job als " % P.name, rev=True)
        s._nl()
        s._nl()
        if P.jo in (1, 3):
            s.write(" rausschmeisser ", rev=True)
            s._nl()
            s.say("du wartest auf den wink deines chefs, einen laestigen gast "
                  "vor die tuer zu setzen...")
            s.sleep(1.2)
            if self.R(2) == 0:
                s.say("heute blieb alles ruhig!")
                s.pause()
                return self.job_weiter()
            s.say("ein bursche faengt an zu randalieren! unternimm etwas!")
            s.pause()
            name, w, e = [("wurstfinger-fred", 0, 30), ("affenface-alf", 1, 20),
                          ("der schlachter", 3, 20)][self.R(3)]
            self.cpu_kampf(name, 1, w, e, "kp")
        elif P.jo == 2:
            s.write(" croupier ", rev=True)
            s._nl()
            s.say("als croupier spielst du natuerlich falsch. welchen trick "
                  "wendest du an:")
            s.say("1 trickspiegel")
            s.say("2 gezinkte karten")
            s.say("3 bremse am roulette")
            x = int(s.keys("123"))
            if self.R(6 - x) != 0:
                p = self.p = self.R(100 * x) + 300
                s.say("das haus macht gewinn und du bekommst %d $ bonus." % p)
                P.ka += p
                s.pause()
                return self.job_weiter()
            s.say("ein gast hat deinen trick durchschaut und zieht ein messer!")
            s.pause()
            self.cpu_kampf("spieler", 1, 1, 10, "kp")
        else:
            s.write(" killer ", rev=True)
            s._nl()
            s.say("du hast den mann vom foto gefunden und lockst ihn in eine "
                  "seitenstrasse...")
            s.pause()
            self.cpu_kampf("opfer", 1, 0, 20, "km")
        if self.win == 1:                                 # 25500
            return self.job_weiter()
        s.cls(9, 9, 0)
        s.say("du hast deinen auftrag nicht erledigt!")
        self.score(-2)
        P.jo = 0
        s.pause()

    def job_weiter(self):                                 # 25550
        s, P = self.s, self.P
        P.jd -= 1
        if P.jd != 0:
            return
        s.cls(9, 9, 0)
        s.say("dein job ist erledigt, du bekommst deinen lohn: %d $!" % P.jl)
        P.ka += P.jl
        self.score(0 if P.jo == 2 else 3)
        P.jo = 0
        s.pause()

    # -- Polizei (26000)
    def polizeikampf(self, kf):
        P = self.P
        n = 5 + self.R(P.ra / 2)
        w = 7 if P.ra > 5 else 5
        e = 20 + 2 * (P.ra - 1) - self.R(21)
        if self.cpu_kampf("die polizei", n, w, e, kf) == 1:
            self.score(2)
            return
        self.gefasst()

    def gefasst(self):                                    # 26020
        s, P = self.s, self.P
        s.cls(6, 6, 15)
        s.say("die polizei hat dich gefasst.")
        if P.pl and self.R(2) != 0:
            p = self.p                                    # 26037 mit dem alten p (wie im Original)
        else:
            s.say("was nun:")
            s.say("1 polizisten bestechen")
            s.say("2 fluchtversuch")
            s.say("3 ergeben")
            k = s.keys("123")
            if k == "2":                                  # 26040: tr(sp) - Index ist die Spielernummer
                s.cls()
                if self.R(TR[self.sp] / 11) == 0:
                    self.score(-5)
                    s.say("die polizisten schnappen dich. du musst dich ergeben!")
                    s.pause()
                    return self.knast()
                s.say("du bist gerade noch einmal entkommen!")
                self.score(2)
                return s.pause()
            if k == "3":
                return self.knast()
            p = self.p = 500 + 500 * P.ra                 # 26035
            s.cls()
            s.say("sie verlangen %d $." % p)
            if not s.yesno():
                self.score(2)
                return self.knast()
        if P.ka < p:                                      # 26037
            self.zu_wenig()
            return self.knast()
        P.ka -= p
        if self.R(5) == 0:
            return self.knast()
        s.say("die bullen lassen dich laufen!")
        s.pause()

    def knast(self):                                      # 26045
        s, P = self.s, self.P
        P.tp = 0
        self.score(2)
        P.gs = int(P.ra / 2 + .5)
        s.cls()
        s.say("deine gerichtsverhandlung...")
        anwalt = False
        if P.ra >= 5:
            s.say("willst du einen anwalt?")
            if s.yesno("(j/n)"):
                while True:
                    x = self.num("wieviel legst du an (0-10000 $)?")
                    if 0 <= x <= P.ka:
                        break
                if x != 0:
                    P.ka -= x
                    P.gs = max(0, P.gs - (self.R(x / 1000 + 1) + 1))
                    if P.gs == 0:
                        s.say("du wirst freigesprochen!")
                        self.ms = 0
                        return s.pause()
                    s.say("dein anwalt handelt die strafe auf nur %d monat(e) "
                          "herunter." % P.gs)
                    anwalt = True
        if not anwalt:
            s.say("du wanderst fuer %d monat(e) hinter gitter!" % P.gs)
        self.ms = 0                                       # 26080
        P.jo = 0
        self.score(-10)
        P.po = 911
        s.pause()

    # -- Bandenkrieg (27000)
    def bandenkrieg(self):
        s, P = self.s, self.P
        s.cls()
        if len(self.aktive()) == 1:
            s.say("im solo-spiel nicht moeglich!")
            return s.pause()
        if self.month < 4:
            s.say("erst ab 4/1925 moeglich!")
            return s.pause()
        s.cls(2, 0, 1)
        s.at(4, 13)
        s.write("bandenkrieg!")
        s.at(7, 0)
        s.say(" mit wem willst du dich anlegen:", 0)
        for i in self.aktive():
            if i != self.sp:
                Q = self.players[i]
                s._nl()
                s.write(" %d %s %s $  %s\n" % (i, Q.bn, fmt(Q.ka), "☻" * len(Q.gang)))
        s.say(" (0 = lieber nicht)")
        while True:
            us = int(s.keys("01234"))
            if us == 0:
                return
            if us in self.aktive() and us != self.sp:
                break
        U = self.players[us]
        if U.gs:
            return self.knastschlaegerei(us)
        self.kf = "ks"                                    # 27020
        win = self.kampf(us, self.sp)
        a, b = (us, self.sp) if win == 1 else (self.sp, us)
        A, B = self.players[a], self.players[b]
        p = self.p = int(self.rng.random() * B.ka / 6) + int(B.ka / 4)
        s.cls(2, 0, 1)
        s.say("%s, beim pluendern deines gegners findest du %d $. dazu "
              "erbeutest du seinen alkoholvorrat." % (A.name, p))
        if B.tm != 0:
            self.frage(a)
            s.say("willst du auch noch den %s mitnehmen?" % TM[B.tm])
            if s.yesno("(j/n)"):
                A.tm, B.tm = B.tm, 0
            self.frage(self.sp)
        A.ka += p
        B.ka -= p
        A.ag |= B.ag & 1
        B.ag &= 254
        x = TK[A.tm] - A.ta
        if x > B.ta:
            x = B.ta
        A.ta += x
        B.ta -= x
        self.score(3)                                     # geht an den Angreifer (wie im Original)
        self.score(-1, B)
        self.ms -= 10
        s.pause()

    def knastschlaegerei(self, us):                       # 27100
        s, P, U = self.s, self.P, self.players[us]
        s.cls()
        s.say("%s sitzt im knast. ein mitgefangener wuerde ihn fuer dich "
              "'aufmischen'. er will dafuer 3000 $." % U.name)
        if not s.yesno():
            return
        if P.ka < 3000:
            return self.zu_wenig()
        P.ka -= 3000
        s.say("wehr dich, %s!" % U.name)
        s.pause()
        boss = U.gang[0]
        alte_waffe, rest = boss.w, U.gang[1:]
        boss.w = 0
        del U.gang[1:]
        self.kf = "kg"
        win = self.kampf(us, 0, {"name": "mr.bonebreaker", "n": 1, "w": 3, "e": 50})
        boss.w = alte_waffe
        U.gang.extend(rest)
        if win == 2:
            P.gang[0].en = 0                              # 27146 trifft den Boss des Angreifers
        else:
            x = self.R(2) + 1
            s.cls()
            s.say("%s! wegen dieser schlaegerei wird deine strafe um %d "
                  "monat(e) verlaengert!" % (U.name, x))
            U.gs += x
        self.ms -= 10
        self.score(2)
        s.pause()

    # ---- Kampf (30000) --------------------------------------------------------------
    def cpu_kampf(self, name, n, w, e, kf=None):          # 5000
        if kf:
            self.kf = kf
        self.w = w
        return self.kampf(self.sp, 0, {"name": name, "n": n, "w": w, "e": e})

    def kampf(self, p1, p2, cpu=None):
        """Seite 1 (links, rot) ist immer ein Spieler; Seite 2 ein Spieler
        oder (p2 == 0) der Computer. Rueckgabe: Siegerseite 1 oder 2."""
        s = self.s
        A = DATA["arena"][self.kf if self.kf in DATA["arena"] else "ks"]
        cells, cols, bg = list(A["c"]), A["f"], A["bg"]
        namen = [None, self.players[p1].bn, cpu["name"] if cpu else self.players[p2].bn]
        teams = [None, [], []]
        for side, pl in ((1, p1), (2, p2)):
            if pl:
                gang = self.players[pl].gang
            else:
                gang = [Gangster(cpu["name"], cpu["w"], cpu["e"], 30, 0, 30) for _ in range(cpu["n"])]
            for j, g in enumerate(gang):
                pos = 129 + (18 if side == 2 else 0) + STARTPOS[j]
                teams[side].append({"g": g, "pos": pos, "ri": -1})
                cells[pos] = 32
        verluste = [0, 0, 0]
        msg = ["der kampf beginnt..."]

        def occupied(q):
            for side in (1, 2):
                for f in teams[side]:
                    if f["pos"] == q:
                        return side, f
            return None

        def draw(active=None, blink=True, shot=None, target=None):
            s.cls(0, bg, 0)
            for i in range(521):
                c = cells[i]
                if c in (32, 96):
                    continue
                ch, inv = glyph(c)
                col = cols[i] & 15
                s.cells[i // W][i % W] = (ch, bg, col) if inv else (ch, col, bg)
            for side in (1, 2):
                for f in teams[side]:
                    if f["pos"] >= 0:
                        col = 2 if side == 1 else 6
                        if f is active:
                            col = col if blink else 1
                        if f is target:
                            s.put(f["pos"] // W, f["pos"] % W, "*", 0, 7)
                        else:
                            s.put(f["pos"] // W, f["pos"] % W, "☻", col, bg)
            if shot is not None:
                s.put(shot // W, shot % W, "*", 0, bg)
            for i in range(W):
                s.cells[13][i] = (" ", 0, 0)
            s.at(14, 0)
            s.write("%-40s" % msg[0], rev=True, ink=1)
            for r in range(15, H):
                for i in range(W):
                    s.cells[r][i] = (" ", 15, 0)
            s.at(16, 0)
            s.write(namen[1][:19], ink=10)
            s.at(16, 20)
            s.write(namen[2][:19], ink=14)
            if active:
                side = 1 if active in teams[1] else 2
                x = 0 if side == 1 else 20
                g = active["g"]
                s.at(18, x)
                s.write("spieler %d" % (teams[side].index(active) + 1), rev=True, ink=15)
                if (side == 1) or p2:
                    s.at(20, x)
                    s.write(g.name[:19], ink=15)
                    s.at(21, x)
                    s.write("e%02d k%02d i%02d b%02d" % (g.en, g.kr, g.in_, g.bt), ink=15)
                    s.at(22, x)
                    s.write(("w:" + WA[g.w])[:19], ink=15)
            s.status_text = "wasd=gehen  enter=schiessen  leer=passen  q=aufgeben"

        def meldung(text, sec=1.0, **kw):
            msg[0] = text
            draw(**kw)
            s.sleep(sec)
            msg[0] = ""

        def schuss(side, f, x):                           # 30215
            g = f["g"]
            w = self.w = g.w
            r = 15 if w > 3 else 2
            if w in (6, 7):
                r = 20
            p = f["pos"]
            hit = None
            while True:
                p += x
                r -= 1
                if p < 0 or p > 520 or cells[p] in (160, 156) or r == 0:
                    break
                o = occupied(p)
                if o and o[0] != side:
                    hit = o[1]
                    break
                draw(f, shot=p)
                s.sleep(0.03)
            if hit is None:
                return meldung("verfehlt!", 0.7)
            draw(f, target=hit)
            for _ in range(2 if w == 4 else 1):           # 30240
                s.sleep(max(0.25, self.ton(WS[w])))
            kr, bt = (30, 30) if (side == 2 and not p2) else (g.kr, g.bt)
            if self.R(TS[w]) == 0 or self.R(kr / 10 + 1) == 0:      # 30247
                return meldung("verfehlt!", 0.7)
            y = int(self.rng.random() * TG[w] + bt / 10) + 1
            t = hit["g"]
            t.en = max(0, t.en - y)
            other = 3 - side
            if t.en == 0:                                 # 30300
                nr = teams[other].index(hit) + 1
                hit["pos"] = -1
                verluste[other] += 1
                if other == 2 and not p2:
                    return meldung("der gegner ist tot!", 1.2)
                return meldung("treffer! spieler %d ist am ende!" % nr, 1.2)
            meldung("treffer! energie -%d!" % y, 1.2)

        def versuch(f, p):                                # 30490
            q = f["pos"] + p
            if q < 0 or q > 520 or cells[q] not in (32, 96) or occupied(q):
                return False
            f["pos"] = q
            cells[q] = 32
            f["ri"] = p
            return True

        def computer(f):                                  # 30400
            best = None
            oy, ox = divmod(f["pos"], W)
            for t in teams[1]:                            # Maschinenroutine "cr"
                if t["pos"] < 0:
                    continue
                ty, tx = divmod(t["pos"], W)
                d = abs(ty - oy) * 40 + abs(tx - ox)
                if best is None or d < best[0]:
                    best = (d, tx - ox, ty - oy)
            if best is None:
                return
            _, dx, dy = best
            x = (dx > 0) - (dx < 0)
            y = 40 * ((dy > 0) - (dy < 0))
            draw(f)
            s.sleep(0.25)
            ri = f["ri"]
            if abs(dx) == 1 or abs(dy) == 1 or not (self.R(2) == 0 or f["g"].w < 4):
                if x == 0:                                # 30420
                    return schuss(2, f, y)
                if y == 0:
                    return schuss(2, f, x)
            if x != 0 and ri != -x and versuch(f, x):     # 30450
                return
            if y != 0 and ri != 40 and versuch(f, y):
                return
            if not (x != 0 and ri != -x):                 # 30455
                if ri != -1 and versuch(f, 1):
                    return
                if ri != 1 and versuch(f, -1):
                    return
                return
            if y != 0 and ri != 40:                       # 30460
                return
            if ri != -40 and versuch(f, 40):
                return
            if ri != 40:
                versuch(f, -40)

        def mensch(side, f):                              # 30115
            MOVE = {"w": -40, "s": 40, "a": -1, "d": 1,
                    "UP": -40, "DOWN": 40, "LEFT": -1, "RIGHT": 1}
            blink = True
            self.frage(p1 if side == 1 else p2)
            while True:
                draw(f, blink)
                k = s.key(0.3, "q")
                if k is None:
                    blink = not blink
                    continue
                if k in MOVE:
                    q = f["pos"] + MOVE[k]
                    if 0 <= q <= 520 and cells[q] in (32, 96) and not occupied(q):
                        f["pos"] = q
                        cells[q] = 32
                        return None
                elif k == "\n":                           # 30200
                    msg[0] = "schiessen - in welche richtung?"
                    while True:
                        draw(f, False)
                        k = s.key(None, "w")
                        if k in MOVE:
                            break
                    msg[0] = ""
                    schuss(side, f, MOVE[k])
                    return None
                elif k == " ":
                    return None
                elif k == "q":
                    msg[0] = "wirklich aufgeben (j/n)?"
                    draw(f)
                    if s.keys("jn", "j") == "j":
                        return "aufgabe"
                    msg[0] = ""

        draw()
        s.sleep(1.2)
        msg[0] = ""
        side, f = 1, 0                                    # 30100
        while True:
            f += 1
            other = 3 - side
            if all(t["pos"] < 0 for t in teams[other]):   # 30106
                win = side
                break
            if f == len(teams[side]) + 1:                 # 30107
                side, f = other, 1
            ft = teams[side][f - 1]
            if ft["pos"] < 0:
                continue
            if side == 2 and not p2:
                computer(ft)
            elif mensch(side, ft) == "aufgabe":
                win = 3 - side
                break
        self.win = win
        self.frage(self.sp)
        s.cls(0, 0, 15)                                   # 30500
        s.say(" sieger: %s!!! " % namen[win], rev=True)
        s.say("verluste der spieler:", 2)
        s.say("%s: %d" % (namen[1], verluste[1]))
        s.say("%s: %d" % (namen[2], verluste[2]))
        s.pause(2)
        return win

# --------------------------------------------------------------------------
# Netzspiel
#
# Ein Rechner laeuft als Gastgeber (--server) und fuehrt das Spiel. Die
# Mitspieler melden sich per SSH an; der SSH-Schluessel legt ueber ein
# erzwungenes Kommando (--client NAME) fest, wer sie sind. Der Gastgeber
# schickt jedem das Bild, Tasten nimmt er nur von dem Spieler an, der gerade
# gefragt ist. Protokoll: eine JSON-Nachricht pro Zeile ueber einen
# Unix-Socket.
#   Gastgeber -> Spieler:  {"t":"f",...} Bild   {"t":"i","x":...} Infozeile
#                          {"t":"s","n":9} Sound
#   Spieler -> Gastgeber:  {"name":...} zur Anmeldung, dann {"t":"k","k":"w"}
# --------------------------------------------------------------------------
def log(text):
    print(time.strftime("%H:%M:%S ") + text, flush=True)


class Verbindung:
    def __init__(self, sock, name):
        import queue
        import threading
        self.sock, self.name = sock, name
        self.keys = queue.Queue()
        self.lock = threading.Lock()
        self.offen = True
        self.bild = -1                    # zuletzt gesendetes Bild
        self.info = None

    def send(self, msg):
        data = (json.dumps(msg, separators=(",", ":")) + "\n").encode()
        try:
            with self.lock:
                self.sock.sendall(data)
        except OSError:
            self.schliessen()

    def schliessen(self):
        import socket
        self.offen = False
        try:
            self.sock.shutdown(socket.SHUT_RDWR)   # weckt auch den Lese-Thread
        except OSError:
            pass


class NetBackend:
    """Bildschirm-Backend des Gastgebers: verteilt das Bild an alle und
    liest Tasten nur vom gefragten Spieler."""

    def __init__(self, path, zeit=30, warte=120):
        import socket
        import threading
        self.zeit, self.warte = zeit, warte
        self.lock = threading.RLock()
        self.conns = []
        self.frame, self.frame_id = None, 0
        self.chef = None                  # wer das Servermenue bedient
        self.neu()
        probe = socket.socket(socket.AF_UNIX)
        try:
            probe.connect(path)
            raise SystemExit("Unter %s laeuft schon ein Gastgeber." % path)
        except OSError:
            pass
        finally:
            probe.close()
        if os.path.exists(path):
            os.unlink(path)
        srv = socket.socket(socket.AF_UNIX)
        srv.bind(path)
        os.chmod(path, 0o600)
        srv.listen(8)
        threading.Thread(target=self._accept, args=(srv,), daemon=True).start()

    def neu(self):
        self.spieler = []                 # Namen der Mitspieler in Zugfolge
        self.raus = set()
        self.asked = self.aktiv = None
        self.auto, self.abw, self.sofort = set(), set(), set()
        self.idle = self.fehlt = 0.0
        self.timer = False
        self.extra = ""

    # ---- Verbindungen
    def _accept(self, srv):
        import threading
        while True:
            try:
                sock, _ = srv.accept()
            except OSError:
                return
            threading.Thread(target=self._client, args=(sock,), daemon=True).start()

    def _client(self, sock):
        import socket
        import struct
        conn = None
        try:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDTIMEO, struct.pack("ll", 5, 0))
            f = sock.makefile("rb")
            name = json.loads(f.readline(4096)).get("name")
            if not (isinstance(name, str) and 1 <= len(name) <= 13 and name.isprintable()):
                return
            name = name.lower()
            conn = Verbindung(sock, name)
            with self.lock:
                for c in self.conns:
                    if c.name == name:    # gleicher Schluessel noch einmal: alte Sitzung endet
                        c.schliessen()
                self.conns = [c for c in self.conns if c.offen] + [conn]
            log("verbunden: " + name)
            while conn.offen:
                line = f.readline(4096)
                if not line:
                    break
                msg = json.loads(line)
                k = msg.get("k")
                if msg.get("t") == "k" and isinstance(k, str) and 1 <= len(k) <= 6:
                    conn.keys.put(k)
        except (OSError, ValueError, AttributeError):
            pass
        finally:
            if conn:
                conn.offen = False
                log("getrennt: " + conn.name)
            try:
                sock.close()
            except OSError:
                pass

    def offene(self):
        with self.lock:
            self.conns = [c for c in self.conns if c.offen]
            return list(self.conns)

    def conn(self, name):
        for c in self.offene():
            if c.name == name:
                return c
        return None

    def namen(self):
        return [c.name for c in self.offene()]

    def warte_erster(self):
        while True:
            self.pump()
            namen = self.namen()
            if namen:
                return namen[0]
            time.sleep(0.2)

    # ---- Wer ist gefragt
    def zug(self, name, sofort=False):
        """Neuer Zug: `name` ist am Zug. sofort: fehlt er, wird nicht gewartet."""
        self.auto.clear()
        self.abw.clear()
        self.sofort = {name} if sofort else set()
        self.aktiv = self.asked = name
        self.idle = self.fehlt = 0.0
        self.extra = ""

    def frage(self, name):
        if name == self.asked:
            return
        if self.asked and self.asked != self.aktiv:
            self.auto.discard(self.asked)
        self.asked = name
        self.idle = self.fehlt = 0.0
        self.extra = ""

    def chef_im_spiel(self):
        """Der Spieler, der im laufenden Spiel das Servermenue oeffnen darf."""
        if self.chef in self.spieler and self.chef not in self.raus:
            return self.chef
        for n in self.spieler:
            if n not in self.raus:
                return n
        return None

    def ist_auto(self):
        return self.asked in self.auto

    def abwesend(self, name):
        return name in self.abw

    # ---- Ausgabe
    def info_teile(self):
        teile = []
        for n in self.spieler or self.namen():
            z = "x" if n in self.raus else "+" if self.conn(n) else "-"
            teile.append([(">" if n == self.asked else " ") + z, n])
        return [teile, self.extra]

    def pump(self):
        info = self.info_teile()
        for c in self.offene():
            if c.bild != self.frame_id and self.frame:
                c.bild = self.frame_id
                c.send(self.frame)
            if c.info != info:
                c.info = info
                c.send({"t": "i", "p": info[0], "e": info[1]})

    def render(self, s):
        frame = {"t": "f", "b": s.border, "s": s.status_text,
                 "c": "".join(c[0] for row in s.cells for c in row),
                 "f": "".join("%x" % c[1] for row in s.cells for c in row),
                 "g": "".join("%x" % c[2] for row in s.cells for c in row)}
        if frame != self.frame:
            self.frame = frame
            self.frame_id += 1
        self.pump()

    def sound(self, n):
        for c in self.offene():
            c.send({"t": "s", "n": n})

    def sleep(self, sec):
        end = time.time() + sec
        while time.time() < end:
            self.pump()
            time.sleep(min(0.05, max(0.0, end - time.time())))
        for c in self.offene():           # wie curses.flushinp()
            while not c.keys.empty():
                c.keys.get_nowait()

    # ---- Eingabe
    def jemand_da(self):
        da = self.namen()
        if not self.spieler:
            return bool(da)
        return any(n in da for n in self.spieler if n not in self.raus)

    def pause(self):
        """Ist kein Mitspieler verbunden, steht das Spiel: keine Wartezeit
        laeuft, niemand setzt aus, kein Monat vergeht."""
        if self.jemand_da():
            return False
        log("niemand verbunden - Spiel pausiert")
        self.extra = "pause - niemand verbunden"
        while not self.jemand_da():
            self.pump()
            time.sleep(0.2)
        self.extra = ""
        log("Spiel geht weiter")
        return True

    def read(self, timeout=None, auto="\n"):
        import queue
        name = self.asked
        self.pause()
        t0 = last = time.time()
        if name is None:                  # irgendein Mitspieler; nach 10 s geht es weiter
            while True:
                self.pump()
                for c in self.offene():
                    if not self.spieler or (c.name in self.spieler and c.name not in self.raus):
                        try:
                            return c.keys.get_nowait()
                        except queue.Empty:
                            pass
                if self.pause():
                    t0 = time.time()
                dt = time.time() - t0
                if timeout is not None and dt >= timeout:
                    return None
                if timeout is None and dt >= 10:
                    return auto
                time.sleep(0.05)
        if name in self.auto:
            if timeout is None:
                self.sleep(0.6)           # damit die anderen mitlesen koennen
            return auto
        while True:
            now = time.time()
            dt, last = min(now - last, 0.5), now
            c = self.conn(name)
            if c is None and self.pause():
                last = time.time()
                continue
            if c is None and not self.timer:
                raise Zurueck()           # im Menue / bei der Einrichtung: der naechste uebernimmt
            if c is None:                 # Spieler fehlt: warten, dann setzt er aus
                self.fehlt += dt
                if self.timer and (name in self.sofort or self.fehlt >= self.warte):
                    self.auto.add(name)
                    self.abw.add(name)
                    self.extra = ""
                    return auto
                self.extra = "warte auf %s" % name
                if self.timer:
                    self.extra += " %d" % max(0, self.warte - self.fehlt + 0.99)
                self.pump()
                time.sleep(0.1)
            else:
                self.fehlt = 0.0
                try:
                    k = c.keys.get(timeout=0.05)
                    self.idle = 0.0
                    self.extra = ""
                    return k
                except queue.Empty:
                    pass
                if self.timer:            # die Zeit laeuft nur, waehrend auf ihn gewartet wird
                    self.idle += dt
                    rest = self.zeit - self.idle
                    if rest <= 0:
                        self.auto.add(name)
                        self.extra = ""
                        return auto
                    self.extra = "zeit %d" % (rest + 0.99)
                self.pump()
            if timeout is not None and now - t0 >= timeout:
                return None


class NetSound:
    """Gastgeber: schickt die Soundnummer an alle Mitspieler."""

    def __init__(self, be):
        self.be = be
        self.dur = {n: cyc / SID_CLOCK for n, (_, cyc) in snd_daten().items()}

    def play(self, n):
        self.be.sound(n)
        return self.dur.get(n, 0)


class Fernbild:
    """Das vom Gastgeber empfangene Bild, wie ein Screen fuer CursesBackend."""

    def __init__(self):
        self.border = 9
        self.cells = [[(" ", 0, 9)] * W for _ in range(H)]
        self.status_text = ""
        self.teile, self.extra = [], ""

    def info_zeile(self, breite):
        """Namen ausgeschrieben, wenn Platz ist; sonst so weit gekuerzt wie noetig."""
        text = ""
        for n in range(13, 0, -1):
            text = " ".join(z + name[:n] for z, name in self.teile)
            if self.extra:
                text += "   " + self.extra
            if len(text) <= breite:
                break
        return text

    def frame(self, m):
        c, f, g = m["c"], m["f"], m["g"]
        if not (len(c) == len(f) == len(g) == W * H):
            return
        self.border = int(m["b"]) & 15
        self.status_text = str(m["s"])[:W]
        self.cells = [[(c[y * W + x], int(f[y * W + x], 16), int(g[y * W + x], 16))
                       for x in range(W)] for y in range(H)]


def client(stdscr, lese, schreibe, args, sound):
    """Mitspieler: Bild anzeigen, Tasten schicken."""
    import threading
    be = CursesBackend(stdscr, args.ascii, not args.schmal)
    bild = Fernbild()
    lage = {"neu": True, "ende": False}

    def empfang():
        try:
            while True:
                line = lese.readline()
                if not line:
                    break
                m = json.loads(line)
                if m.get("t") == "f":
                    bild.frame(m)
                elif m.get("t") == "i":
                    bild.teile = [(str(z)[:2], str(n)[:13]) for z, n in m.get("p", [])][:8]
                    bild.extra = str(m.get("e", ""))[:40]
                elif m.get("t") == "s" and sound:
                    sound.play(int(m.get("n", -1)))
                lage["neu"] = True
        except (OSError, ValueError, KeyError, TypeError):
            pass
        lage["ende"] = True

    threading.Thread(target=empfang, daemon=True).start()
    while not lage["ende"]:
        k = be.read(0.05)
        if k == "RESIZE":
            lage["neu"] = True
        elif k:
            try:
                schreibe((json.dumps({"t": "k", "k": k}) + "\n").encode())
            except OSError:
                break
        if lage["neu"]:
            lage["neu"] = False
            be.render(bild)


def socket_pfad(args):
    return os.path.expanduser(args.socket)


def client_main(args):
    """Erzwungenes SSH-Kommando auf dem Gastgeber-Rechner."""
    import curses
    import socket
    import threading
    sock = socket.socket(socket.AF_UNIX)
    try:
        sock.connect(socket_pfad(args))
    except OSError:
        raise SystemExit("Der Gastgeber laeuft nicht (%s)." % socket_pfad(args))
    sock.sendall((json.dumps({"name": args.client}) + "\n").encode())
    if os.environ.get("SSH_ORIGINAL_COMMAND", "").strip() == "proto":
        # der Mitspieler benutzt "mafia.py --connect": Daten nur durchreichen
        def hin():
            try:
                while True:
                    data = os.read(0, 4096)
                    if not data:
                        break
                    sock.sendall(data)
            except OSError:
                pass
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
        threading.Thread(target=hin, daemon=True).start()
        try:
            while True:
                data = sock.recv(65536)
                if not data:
                    break
                os.write(1, data)
        except OSError:
            pass
        return
    try:
        curses.wrapper(client, sock.makefile("rb"), sock.sendall, args, None)
    except (KeyboardInterrupt, Abbruch):
        pass
    print("Verbindung beendet.")


def connect_main(args):
    """Mitspieler mit lokalem Programm (und Ton): SSH als Leitung."""
    import curses
    import shlex
    import subprocess
    cmd = shlex.split(args.ssh) + ["-T"]
    if args.schluessel:
        cmd += ["-i", args.schluessel]
    if args.port:
        cmd += ["-p", str(args.port)]
    proc = subprocess.Popen(cmd + [args.connect, "proto"], stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, bufsize=0)
    sound = None if args.kein_ton else Sound()

    def schreibe(data):
        proc.stdin.write(data)
        proc.stdin.flush()

    try:
        curses.wrapper(client, proc.stdout, schreibe, args, sound)
    except (KeyboardInterrupt, Abbruch):
        pass
    proc.terminate()
    print("Verbindung beendet.")


def server_main(args):
    verz = os.path.abspath(os.path.expanduser(args.spiele))
    os.makedirs(verz, exist_ok=True)
    if os.path.isfile(args.save):             # Spielstand aus der Zeit vor dem Servermenue
        ziel = os.path.join(verz, "altes_spiel.sav")
        if not os.path.exists(ziel):
            os.replace(args.save, ziel)
    be = NetBackend(socket_pfad(args), args.zeit, args.wartezeit)
    scr = Screen(be)
    scr.sound = NetSound(be)
    rng = random.Random(args.seed) if args.seed is not None else random.Random()
    game = Game(scr, rng, os.path.join(verz, ".keins"))
    game.netz, game.spiele_dir = be, verz
    log("Gastgeber laeuft, Socket %s, Spiele in %s" % (socket_pfad(args), verz))
    try:
        while True:
            try:
                resume = game.servermenue()
                log("Spiel '%s' %s: %s" % (os.path.basename(game.savefile)[:-4],
                                           "fortgesetzt" if resume else "gestartet",
                                           ", ".join(be.spieler)))
                game.run(resume)
                log("Spiel beendet")
                try:
                    os.unlink(game.savefile)
                except OSError:
                    pass
            except Zurueck:
                log("Servermenue")
    except (KeyboardInterrupt, Abbruch):
        log("Gastgeber beendet")


def tontest():
    """--tontest: sagt, ob und warum (nicht) Ton kommt, und spielt die Effekte."""
    print("Python", sys.version.split()[0], "-", sys.executable)
    snd = Sound()
    if not snd.ok:
        print("Kein Ton:", snd.fehler)
        if "No module named" in snd.fehler:
            print("pygame fehlt in diesem Python. Installieren mit:")
            print("  %s -m pip install pygame-ce" % sys.executable)
        return
    print("Audio bereit:", snd.mixer.get_init())
    try:
        import pygame
        print("pygame", pygame.version.ver, "- Treiber:", os.environ.get("SDL_AUDIODRIVER", "Standard"))
    except Exception:
        pass
    for n, name in ((9, "Zugbeginn"), (2, "Revolver"), (7, "Tresor-Klick"), (8, "Tresor-Klack")):
        t = time.time()
        while n not in snd.snd and time.time() - t < 10 and not snd.fehler:
            time.sleep(0.05)
        if n not in snd.snd:
            print("Effekt %d konnte nicht erzeugt werden: %s" % (n, snd.fehler))
            return
        print("spiele Effekt %d (%s)" % (n, name))
        time.sleep(snd.play(n) + 0.6)
    print("Fertig. War nichts zu hoeren, liegt es an Lautstaerke oder Ausgabegeraet.")


def spiel(scr, args):
    rng = random.Random(args.seed) if args.seed is not None else random.Random()
    game = Game(scr, rng, args.save)
    try:
        while True:
            resume = game.titel()
            game.run(resume)
    except Abbruch:
        pass


def main():
    ap = argparse.ArgumentParser(
        description="MAFIA - Terminal-Remake des C64-Spiels von Igelsoft (1986)")
    ap.add_argument("--save", default="mafia.sav", metavar="DATEI",
                    help="Spielstand-Datei (Standard: mafia.sav)")
    ap.add_argument("--seed", type=int, default=None, help="Startwert fuer den Zufall")
    ap.add_argument("--ascii", action="store_true",
                    help="nur ASCII-Zeichen verwenden (fuer Terminals ohne Unicode)")
    ap.add_argument("--schmal", action="store_true",
                    help="eine Spalte pro Zeichen (40x25) statt der breiten "
                         "Darstellung im Querformat (80x25)")
    ap.add_argument("--kein-ton", action="store_true", help="Sound abschalten")
    ap.add_argument("--tontest", action="store_true",
                    help="Ton pruefen: zeigt Fehler an und spielt einige Effekte")
    net = ap.add_argument_group("Netzspiel")
    net.add_argument("--server", action="store_true",
                     help="als Gastgeber laufen (ohne eigenes Bild)")
    net.add_argument("--client", metavar="NAME",
                     help="Mitspieler NAME; als erzwungenes Kommando in authorized_keys")
    net.add_argument("--connect", metavar="ZIEL",
                     help="per SSH mit dem Gastgeber verbinden, z.B. mafia@rechner")
    net.add_argument("--schluessel", metavar="DATEI", help="privater SSH-Schluessel fuer --connect")
    net.add_argument("--port", type=int, help="SSH-Port fuer --connect")
    net.add_argument("--ssh", default="ssh", help=argparse.SUPPRESS)
    net.add_argument("--socket", default="~/.mafia.sock", metavar="PFAD",
                     help="Unix-Socket des Gastgebers (Standard: ~/.mafia.sock)")
    net.add_argument("--spiele", default="spiele", metavar="VERZ",
                     help="Verzeichnis des Gastgebers fuer die gespeicherten Spiele "
                          "(Standard: spiele)")
    net.add_argument("--zeit", type=int, default=30, metavar="SEK",
                     help="Sekunden ohne Eingabe, nach denen der Zug endet (Standard: 30)")
    net.add_argument("--wartezeit", type=int, default=120, metavar="SEK",
                     help="Sekunden, die auf einen getrennten Spieler gewartet wird, "
                          "bevor er aussetzt (Standard: 120)")
    args = ap.parse_args()
    locale.setlocale(locale.LC_ALL, "")
    if args.tontest:
        return tontest()
    if args.server:
        return server_main(args)
    if args.client:
        return client_main(args)
    if args.connect:
        return connect_main(args)
    import curses
    os.environ.setdefault("ESCDELAY", "25")

    sound = None if args.kein_ton else Sound()   # vor curses, falls die Audio-Bibliothek etwas ausgibt

    def wrapped(stdscr):
        scr = Screen(CursesBackend(stdscr, args.ascii, not args.schmal))
        scr.sound = sound
        spiel(scr, args)

    try:
        curses.wrapper(wrapped)
    except KeyboardInterrupt:
        pass
    print("Bis zum naechsten Mal in Chicago.")


if __name__ == "__main__":
    main()
