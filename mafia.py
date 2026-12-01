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

# --------------------------------------------------------------------------
# Bilder des Originals
#
# PIC_BLOB enthaelt die Bilddateien der Originaldiskette (lauflaengenkodiert,
# Escape-Byte $BF: $BF, Wert, Anzahl-1): 8000 Byte Bitmap, 1000 Byte
# Bildschirmfarben, 1000 Byte Farb-RAM, Rahmen- und Hintergrundfarbe - ein
# Mehrfarbenbild mit 160x200 Punkten. Gezeigt werden sie mit echten Pixeln,
# wenn das Terminal Sixel- oder Kitty-Grafik kann, sonst aus Viertelblock-
# Zeichen (160x50 bzw. 80x50 Punkte, zwei Farben je Zeichen).
# --------------------------------------------------------------------------
PIC_BLOB = """
c-q{(4|p8Kl`q<V=8s0*)`&mGF(S)g2e38%Y^}Z7B(|<+@Wz0VSWLp;1t-|cTO6?SAp7m*k{fRD#
JL39Qi8*~4zcBZnTW_pGsaTFg&>XN8mya*ZRsIxzBRd6{27!FF`BV8ZRwM(nI2ES->K@+A7cX{+&
}MqJ=4`)Rb73~sj5>|r_MR8{?j)ftBNtx%`7)F+)Pq+Ns`!UexG);qMIcsHi1~ZLL9xzKH1T@q+x
!;yzMwF%Nm?m+PDPa;>N{aTv{j=USmuOJiX*;+&3;BF~t!d5ywdU;~l3^$n^h(5U{M9<vD8N-0q%
CAqu#noCMAq5J1gZ1qtxwqpgyZPSc$v6>&$zNF<n~|GDHS9fwu|Z4jn$F(=2!i_0vlu&7~v<4Era
2(z+i7W-c7d#(FIY%fKGJ)3ZB{^{m7x8ksR10SCVR-lYYjsTEz;{O@^T`CYIY@Ir8Y>cfx7vlz0@
u8Ky!0(j+YH0~?7(l*Ze(g$~hpgKTRLqs$3iVQzUAp+`W^n+~KqJ-p2N2F?vuVrPJ};loM=6X(qp
^axx2$>mo`>!2?Uprv`@GU~z<n0}P8C(}lO(kO;?T)y(O<!xRl31-*<}AH%-_yi`SwA8Gta&*HrQ
7aOG>GSO8G|Za6SmL^p(M*^BQ?CczV&(OX6ck2agUm%<lnN#sbJ=5eD7eV`F2M)yE|Fg<a*s;~#d
5!zNAOgXH<7hgzW40(w-|;Ey&^sZ+1`1dQToj()@9zCe6g&mSA+6OqvVYa441^#)dcaTFx55`~^W
au#9L7=<hm0xz=q`nq{Yow7!^J}xnALVRkZ5FN#-^0q*Y!J@ND>;upR5FqqYke9s7a!M@aN=$XAk
0g|69gWmFMkkiOvJ~BAe#4TdmvxMd1!`ALfIt?t;Q4)7Fbv$4o-4J)5?wZN-tYiFZwh_+vKiq$o9
?+dof<E~Nk1{AEJrb&#+mvW%U5<qqqxnNWpT%3^g!ZBDKKHTUeS0_+Hj1lql3K3fK|M*6xZkzuPl
u(J7gWI?e12+-hwqcF$$X0js+T)SjEE93G1lc>n<#>M4P>v#L>Gf<?mf~YQFgQE+e{Jf;ON_<EPn
*ELV{Rp?scMY8r(Tf3k`(i-+J*6i__BD#nnj$j=}c4cZCyl0A=@h+rh*m>heE{|3;{3P({k<#>^r
F5(2^If}+s_@j7sJHLBnap~E&&f&0n$2i%d#5P}BDpEd@aGz@DE3&A%J0yV)(WoSb><AC(7GXLX=
3z8SU6RfY<RI2%AVN`iTl;uq+fKc1<twATr%?Q&#zjZ}NEI|ON=%Cm;@ULFDLn@szU1j8jf+JuM8
6!fk4vBea-lc!{>Vd+i-(^+znWD8nt*S+@V|;Cci>;2xfB^Jd&sg3!Kp3DSYq)|GVD+ip<x|bNhA
8vfMf}jYpFFYBO)}8G%oHPIXXyf2&4ZbDR`@~TTbu%8RTDa5#T>{Qm7z7g-wdN0ffZB6(up*E*d}
a6z^#<<DJjvyQ33Di_b66RcK;|<IuABGLU0wi5Rbm=a!zju%s17MfltS5x&^?p~Mh8(n?d?`Lbn&
?EC0N!(!p^6fv9z2J|^#0V7W8G12{)8>Q1jEUj9xrWk%(_<F$o=T3fU3JA<;+{*U-vFDF`{2JurS
m4EFFV+xMK(W!n7!Io-C}Z_~NQoCTmP=5ECcooTlix#!#WBT#-BN-XG^_El5qC7!6^%u^qUqsu`i
<fD(y`}3fu`rzaT+)hpL|KgCwudsUIHe;dsNRKdpN@Y`b*I_vJ`>@7D%x2(8@y=Cj$u4w~QZSANx
(8m<+5y)lA(YJ93(hsHd&Az0sEFo;GXfy*J)CG4#6i{FWwa5}&L+lxDn7FQX}6k3COmn16H-Gu^S
?*ZThW^cb-a5Q0W>jOAnKOEmj642uqH8I~(XjWs#lQXRcw)>R5HLH6pp-Wx#s@#@}-kYId#>(&$F
<Kr~{#~{Mj18FQ0=pH9f1byR!R4JqN(8$Q?5&E}}#M`aIG$^M}4yRA1(<lD}E4pS7<wqa8Q_ui{`
YsJO7;Ki%Sp3SUUhzdRk3K#S^#Q+$LD6z1K}$HT1gmix7Uy58o7%5l2DJ5yqyBMf-$AvHMt=IVz%
@oww0O2?0?G6cPC)dDKdt&jB{wWSgtebNSaK{U1PfS9I2|R%2r8iMe_*o45{~Y^BN%SVMn-60p?S
Yih!EBVRj_WSjtP<E(7lB}2X`-!9<ea6neB%&p%94xfUy;jSkZxb1xvWl4n8i{VmVhjo?dbYQwVC
<jl|^mdKbJPYZXh}-~%vsyVD%oxWh15hm%Ry>Yub~)k1f`Vg<FfP$<~LzfR@-iKvjIhMFe+eDw-6
0>ral8AWefd5G32gERa3(*~V?Xvog)?(XkD7kjP+=$LrEopk^$^r_2L%-mH}ZlYk+)Lt4xCsqvOj
;+*Z9cfxc(3&giOj{qs*6Edab>5H=-FDW;?UG{VhK4z4udS$I;^NS<7nkuFI3~+|G=F^B5K;oy^6
FX;QstO9Y6~FjHC$$L2{cgaywIp!I0{Ac;<GD$`7{@kwdX07a4Hn1^>)c!Tg!B`gPLhLU3{f9uc2
0)6VjoTV4ff^uCY*OwSX1Cf3c=E5cq;+jnv?_qfmGgjsH?WfAUF|+dHj`x(u&<k+A1mZqb9qfa-<
3ML=xB>cIa#T3{<Qw|v?gpcQrUXd=N8_#Xi6@4VgsWDCqH>t=?trsjXlO9EbER0ZpJIZZ;1)B+}5
p?ketghI0&8pNojh+9Oc_A<Pn+ND?@{T7rmN4071>>UH)9Voyn%BI`DOz=$J;Z!PBmP#Tx1?dDk<
rqq`A!jO;Os41<Mnc)Jo$O|()S+Z@XlQ8THz#u-zRXTbAu&0$F`G)Uq?4u8Q+Nv3r)H&iiYqI!(%
->Ox$Ib$n)U9x@1_Q+B$b_VrcMnpmnw3zcb#cUp;Fw)zcHJ2l~UY1{?w@yJ@ZYG!cv}UHt0Gfp75
YRmkW_sh}%>)o67P#8&@8IKaeS7Ni3+H-~RTuQ&Xu(Kz=n@MwlYfPITgpcvC6bfrp;r34|3-;DtH
9oqB3VDIO1$Pd!jd;P?UudgD~;PoEl|mYSN8S}x)psZ)hMJAuEfe5y2}4$;4yV~w=34dW~|o4-X%
W`WWCES+zl(|So-Q=bd2@vW&37V7J-sn_e1!Jrfjx{_!t!C-RD8fi^%O;VC})O(~{(4z(G^;7lrm
|}&KQbcmO5WE=<N}gPJhqOj&%Xu{En)-%)x}+ECuhI2IjaY}{=eo)zz3G#D!=5#5b3K&@!qT@OT}
_08Nd&<Noe)H%{?~_Y-WLvrv6xTp3I>fzslHMV)<;mDUVlpWQDOa3B?{c{YD5r81|wi^SEp~=TwQ
*3`lKG*x9EVLOh}Q+N_}HkKcp92js3x0c!MEz1k*eB=JVw@RhJJ)i};?0p+@QpM!_)Z&ldWbQFap
Z!P{6~Erbh*EPxRdjISBSsk68<Dsg)zpRc|RnMTcEq2ObNUXLNwaEFl@PnZSMFpUD9NMb>Of0-1-
MbIb=P--rhGmS=Mtf$fqJYJs5-IL1=8+giG$a1Pl#k?t!gJ9e!I=9Bi8EXKkIrkh2fB>W5G}anng
Q#RAK)6W9+#Qt*6FCqksdu({7Pe_pL0_cTg9U()yFe!3`o==f8xMI5RK}YN-8r`>9$~seB1%iTkE
A6*{Cyse<dNF&kbYq9Qy%xiDygwi2i?OpASltFh>mA?zPX%Rd)&v|o(w8T--kxyTMJ$mkv7I96S+
M(WZQ$HbuFw*D-6wd2#tc?)~^#_QdoPseWMg+9w*9*Xp*M;^#<tx-btAvlGX>_7}mmGytU1<=Sv>
KARLoo{jq{672ZTUNyc`Wl9p`fcm(aVF6>K69lNCPt|ahDN|iyMlt5EWB8Okv64b((<j?SoCI!P1
vLts!!lsl-#v~JQT2kvUeLYDn(G%PfG{T9X7V#yK6E6*hwSF^UCL4Tam>)s2BbJOu%p}sJCcGmUN
l3|XILV=rVknPF)}(k)lQQ9|qzU}i(>r{4#2|=JPhl-sm#m7IYh%f(U|nz^VeT@6TCgfvS7{o4sZ
Ih^>bD-ff6mV_VqQv?R0z;v)!NexX+{`G*h2}E<d3+(dcwY7lJX&8z!0H5Tv4p`!I0)k6!P0;rI2
s8J$6Y<Y6UKKNf^vzwRB-EyZ8lmX+$W7#ux3dbiYisL#s3mv)?^=|4D~)!sKtLG!im$h?IbUOtFj
_15*g4z;q14-Vd+1!pD+q9bKB<xqZ`*uVf)*!_j4C0rPr9#}_pm_|-)p7@KyK?*AN21D8UAQ03_A
?oR>L-Lu!td3N2iA)x2&W9MXcUbedXtgRaguR%0~b>fF2dLh#Pn<Kj+w0q98*Z=2vX1-u__Z6&cd
v~JH7qI^OSN@J47r}KV&VSyFG;jf~kQ$M!sq~Id7uQMpGU*Gyp@r7`w*B{FIroc}*0xsGuJ8pTvn
ZU8%BMZj0`^8^@z%bA{kECR%$m-Kh<&NOw3n?0_(Cm^5NGKUbvjl6^x$TnBA$H~mv(R&&dmX=Mx*
I`5&I2FJ7PLmSjHt{*_ezCu|5`%Y27Y1;6HG}e1jvyR5?M9C1euW%X}5+{?wXjZK0Oa(a}ez0PT2
lLaMRvtIV1ONTozKfHevh>yufp+(*mnsM@-XRm&_YN6J~NOq(lZfRpJm*dBrFpgX>dlL=H^W;HS@
f@i@ckm0DfKRr}x=^)UZhR|kkGq1t|DhWVn#|$I~{9d_FC7R=M%!%g3t3VCZ%Ivr5XgS(r^>OJC3
0~SAM0$XEWID*6No1tzNEir)BlDR<re>DL$(sj7*ji<4nne{!H&GtYEW|)B8VwLCBrs^FT$00Rj}
o-)v^@Th;r(M$pjI5xjB2391DS-PexIpmcseV{TviAQjH!?b3G~@(GRrG0Efais#ROe2(ahpR4G(
BKX%VRwqf;o#U!_gBwU4sR&in3VdqK)25Xi(11LJn&P-93|+GC((hQ-tmU}yK|fFTiP)QvG6r3UB
)CCWbvN4t4VRZBS`5s<OEwp@kov0n5ng{t+pv#*-X?o!&i*nT<2S`~mkJpL$%@K;yf%j-fWbX0XE
>dS#E7qjL7<d@iPc`yF&fd=dmrTr0V5FlC9g_?5^Y7UavL|af^dp^3Gg=CKJy?2MGpx6^cg^77Yf
eEm+So_3+?F)7+pk4(L2Y6EguU`7mSk6|9)F;zXc9(paoNFV>-=(lC<geE41U%;Ed+}!a6L(=-QM
Fr9oeKabTAGtUY#|tUeH>0xBSe(Iv<$uW7pz4d-#r^MirK60WTA??Ze6wZD|fD*9r^%Ys};wzZp!
zWF1sU7=UafgeAktCU7M#?uM&CC8vuZHZIo@6zq9q7ajTuh<o0*AGV3xVOoNDD(#b)$I;U@eC>J|
~{r)IFLr=%nmpQ)t_)^*zx{HMzC$6s!qpX_%zx%GxU0<#Lr;h=4mNeWztEki38aj{GvThuNj1@_m
n8(XqX<pA4G~{WpI(fPS)ca+$4Hd6%-oQdm)bjneuDbOrA9oNO_NV-(<{x+tbQ2Mw^{M4RZh7O22
cA1M|J3}CfeN~7vFg^VZ@n7CN(;3k00yNaLS+fFyc|y#;O}w*`dQQ@+D8eEQOYR`n#PKPvaeqGUu
N&dfx@bHMyR2MptBNk+;!9J&|0=y29?#1i`{|e#8J9GzFZuH7!Lo(K(29#I4-FHU~eBq^J0G*0H?
Vqm31lc!o1eWmLtv|6tG`-9A7R}8G!cgpQA5)^{#ba`)d9FF@?m3AFnNKd{G=1BAr52A6;?bzILC
%Q3kWS>Eoh&siR;Yf9i9uEfq%z@Q{69Z{LeLyhv?*SUJ-smmK|-qsq}0JzqS|b}D@&*Ii2tP~clo
ZH(LhS7FTWNb+yvOI1b3M@;by{#>4wqwf}IjHOZ1Nuw&J7Tp-@HZ1ytlH*T`SgEaDsw1YRr(?_o5
>y$YN_6Jsdxtb%bFyxksZO!kwNC$EgGTja7g;6<EMs2~a<q0#-mvG(r)8k>9J<vNR;$pps`7XzGv
pHFNS7{HH+@>5^Ho4!?Gz=!Yikd&S_cub)(sNU?AC^64)$Fz2b%{Jm~=nwgY*VeE|lk?Vz0$)VGJ
bo7YAk<Jxc8kJ9(_u#Wfd*3Ob)j_mQaIY1Jb2ub6>)^c9eaOZ>l3%Y)Zh>Yj!SOMR|k$5ROAH~e%
#1KsWHVi|>{e3>qcEh(0fS?XGrak6)Daed3xY2;NfBl=bIuUNDCt7ev}K#UB@vdrF-@yL6uS^gCp
#ibJ&SgP_=`?c3y&YCf^RM@q08p-S#m1j!LqMOT==605L;Bu65J>x)8X%b=oN}=Sm%JNh$YxWF3J
ItPy?c~8`_8s|o<UomzG=I$T?C`Vi+sVJ8vQqLOYj!<@r*Q3fKgHfJJsl%xnrV*$i7H9X-<M}5JE
J7$N6fSG`_s|^NXj#njJK-qQ&}m!6iE>9+<-jgjZTjp6whB?iX7xm(r}B+Q6eneUqe$1y4Wl=Xz@
%;8;CPa&NTU%rut({bHpGJtQyc*gIuLa1CkbQ@@owy^5Cz;HRhKaaMOdEDug5%t;$G<)%;qM7DiN
6Q-fy4wDMQ*7-h-$HM1e6`F)y!hc;@lD!=x)U(%ZVRa%wSb6a)!cI1l30D*#{RlFZp_`C3TvvQSb
9(v`B__FdnOh!ss)dksQ<$L%uQvrlBGiAvPLiC!^!drU$W~K)sRdYbATHo;MyJwgzpQ$T%uJ>!1C
e6H2Be|;CB;lbdv(6mwnHny&fvTI%$Y<XD@l7r7{not2A3NuM>Xzr3TR!*f@6KuQ0kf*fOvZpAUU
%lYAM-+g?0oW;8=pFN%k!&7kIZAMWXk<Jf1MfE%q^8B$O63C8TlspjJM_79QU@-!6U1bU!Oy^IXA
9*>RcTN7K31xXs$hb?kV@V@@U{I^L{@#y7c*Tzy95vb?4mgv*+c}=2dmZmI#EthRNK@IrlT8&6kf
dMZWx&IZvH?ik)+;Vxvw)lk5Y<GbkpyW%}PJLI+damm_vsCKV+xcNtT>Q;~|w+)l)AYu+|bnfH5K
Eu}j=cx0Z^5Ej{DxP1oE^AxsCCNS=2ienU+<Yy2yPgWjtYf=Mc^*1yt^LYPL<Yr`0>4YweJN!p~5
7>N~v_;a46;f4@UOx~2ZA$aDXT)nA&%322H=84CK3-s$1L?%x+$uJxu=iCn=?<F7bMHfjo@`2*IM
|>{Y4|&k!HJmn@n8QwrDc+4B|<jnd<N<A=-~Ueyl+bH^Bg$B_y_qF$>#@A*89qlLG;2~-cM$D0k?
>ZIQ$}G&`i|XF~~=k;`Vow8A;N=K54&Qnv9LqCEqpPquf(*5-(7aKCeFZ_nR*JJd++_HEzD}rV+^
!D}HO{!r%JHz-dJ<apK|vYuX=tehV#rEj}WUkpd~2UrSJ^WU+wdp+!uVf+z(iXkmagc}O7@s1F1@
8Q_Kl)E5RK8Os9!>4gC$M=^;8tZ5fkeNirC!E%dh4c(z?)tEOya^y#JHjgfBK{z89GjxT8@dPnXC
1t}eaf2ij5tG?EEZ!lvaPZX*R{K%aKIZ{=h*tLZeuvhdc@bSCN&wvp&o(&B@=(!OByqhyFUb;!_U
Z>}Vu?TI*XAQZf&|GRSOM`ExSJ)nTi$#cAm=CeI6n>Km=nOpo(H&GT4E`*h-6u1%RL0D<t%mqOy&
FuQ7N3dSf0t7c`BE}h>P9)f}vMEB->F${Yiw}Q%FEKr1ER&1~13R;u1DlE>DvfHIT4ayJ|t8i1?x
cQCvcaU==%)(k|XKoNb{Jp<EgKtx2*$CyC#>@+9xM$h)rrp}eX$K=fr&F=Mf!Y(tH6n=+ikkX~f>
I@YsCL@c3)G{7Tc$CWqVFimJCfnqA8!_ax3l_w(tJaaILDn`pvEZ){O%d0`g8DxveyX`B?AE=?&W
IK=9%SLwZG*X5z_D(hnL0SyIG$?-%x2sf|agxBStcWV_kzd1oxwit)WT}uMZ;_7xAqR<g32}EAXe
Et_!o)O`s6BKiejCEhyroFtXzT&(b|`9;7V$U{IC3!-%?p&M6_R*@ukmrs)fP!o0XqOu7b1bG<l2
jYjp|?lr$rsYgyf4QNuZ~CHLnKnmjtL06#=jo$NNlP9}cus$_XT}A|Uyi+lKwOZuSTFTK099^ey(
N)8cZJ0Ba-awTouCf!)VRx(+nv$gHEviOSU8xu6QzP%J@DqQ@w2|CSQ9(MxlzWx`O-TNlNL%lgz*
VWM#Auw`;~7vN$U2<t4bX_=z6foNF>{d(lS?;oL5$lPcGK8cE)AkLFbvxgL!H@tgP-oM$S4krX4u
Fwf~UMZgEyhR~+6rlDtyH6n*VT_AVIo(T4juYUb@Inl&suF1HN}w&EVVFhUlI8a7Vcz<|9zwGp4Y
8Zl?*f_-v4yuDeQO+2)~~E*8%XHiS|qG}N`%u<Qp221yPa)hKEkDcF~}}uBKEos-$kCUvVWD?okU
J$LulOw!G!{BwoC{Vl_%~iVR6wmGshxnD(8lBXkF;*;J){bfA@Tz#M+OtaplB$D}#8p4yj)Ux4-+
|(4*`z`O%Yj&v&;H@zKmN1cV&p=K<Wh(0A93fA{OWadAdKNY4Q(uKhSU_ijEx^te+YY?Oyuc86Mc
<DV^Gb@klcX=_WYiLF<`0<IvLm&IZZj21C^Bu$OU$=a#nFNVjpUt%7ar1K;UW-FC^u|1n1QFl~Gy
DyJ%x{~%CgnO1_16~{BBqiWTcrEB_eSt!P${E_t*$`ScJ$biEFw?--g4PPzQTh^)+{miIU#}IV@>
g(KEXf}2*HITC*)osDVizqce?c~Jy_j$&D<B72rR7Kqnzo@`ahfpK#oqr}60CFaGpj}ityV|`9CM
=4LQaS*H|D3qQo6Dzbi}O5I7dDUuB%w$r4GE%NkkF1DhJBG&bP6gV>dfNwD|x)(*|Wp5s($^eXrS
^P-LS@GYGmO@a~ua8P(X~u7luP8370A@E0uSzQ}+WouoZ4C|$a+zCni0){Ou%k0Bgg80<Uk%o-&3
h2{;!qyS4c`Z)hn^}Yb9da4#TJPe%(NCmzZhuKs>BHhLXtlCL4n;EY`v)f|7X2MM~Lob1tE{+i=V
qoO~2cOh9+smf_vUAeT4HZZhVumvrp}b4v#k8AMJbaLLxQsk4^odV;MGHqMl5CfD%e2zA(4dUwPb
;o0=l5u9n6V^f7Lmge4QWecEE3BV-kX?YutT&z$tRSwVI<8ds@&$4Nq&XDOR+CyF(l)Xw@zXw_Iq
8J#Qi-@g0Wz+^a9a1B{pj`8skX|SOZ+540>rbA4BDd6o#iStmN+_gd8+^d9IxAo2t0LJDh>%_*-T
bQ`G2EVb1R9Ifb7c_-|79^cd}=8UQEx&TAvdURE|!p_BQnX}`r-w6oz^EH#%sg9|Lf%Y|kjmK_VR
MDb$@lNu(KJ`#;Mr>DujK|fol`fx=#^cUD^MI=6hhj4{Rjh&X+3-amIX%Z?7%1K%cEmTM};Ddlb8
K(E0R>h<0;0+7$sGEx^QXa&mPN%4VRN2rCg9}NHGRRX<m`s13<`{f<D0zbq=_zG6#fDY>sEQrQdo
Y+_==UWD*^ta(PSFch{!+|{)~Y7~8w4Oq(pSMTlas^LLQ*nid0{Qo3L_|hv<}%Wr-;^A(o5t>s=J
cn*2!;Yv0XB!(<zzXlg1=JE4xw`#OtK>xQj!oV62`Io#gc)^S5et#4MI^q)L(Q$w*TF1U>|}YDa2
GsG?#yL2)i5;jyHH1BoXu<LCb@7N_<SxdBblC-yt#U1A!FrMJHlf1b|D6+0KDgnd#!+9+LO^IL{k
2Fqv2JM!gMmy?hN|2>jtF2<iX{3K_=Kc<8|3(;78G_3YOt<8@P-WA1ay3Q95w@G{EuIb!EqKeoGG
qz2_qm>=LD$S>b<JU7MxPdZTK=P2U&C^E096y%ngS09Sx6OslrtEKsWcqhAr}Ct;#rY%w;oCt&V5
inFK;`<mFvcUJJ4g^9Y0f86?(P;R6;CBY$5AHTMTywMD0+WRP6iFI4Z~c`#$_iPcbUe3!OqGzbFD
ZkCv4P6#v2|3Xlc-IdvDzNz_|0b&d~MF41^y^=?3Fp!Uo=%GdvQsH9K=shfxQVollNCXRq<hsyx5
OvoN<u2}YzEqtcV}_;PKYVPl6UXh<1Tic90anRVN5=AK`84287q$aS)uf~$veo;5)#7OIGIrHzJW
Rzkb)ft{H0&)wm<2PwmpivJFjm)qmPrLu+qA--;AAbMJ#$a!|G*>h}7&hsCEsb_c%%V|U&*#2{o7
BL;q)tq3s(q!HsreZX^U7(gFkGQIAV;=XUXoibtz`;D;h0No)Alj)B>+@V@LW&Y6NlIl?KfR+t9;
oxLFeCn;w8O)W$#aK2_Z-`SH?A4>_!C-X4>Sksq=tkB5w50WG&2G1!UX2QG7)HauIJc7%B<}&eN_
-lRE6t&>&;lA4vL7Gh(8hU=#gSlCLwu_&D9cqDV7+J>LLxvDlYxWkg{TgloU0@n_(@Xt<{1J$gf5
4nzieBE(m|1+z1dL{D4G~LVnhQ{0e6+QJ3g3GB}%&o<s(Rndk{;hDr94N%U+)%rQH@tn4QB?;rj5
SD%4l0t6f`{)h4>&2m9JgkBnR<{=uMI2_f`0fs6usTKRmr7~!+mN!SM%NFd!z%6aBjzpu8Rt2h~V
MUS_NM*1a!oyLF&tUfw4GPtC#x)9a?W8|O9=f;R{X}&M2FyjuDL?-6pp8nV#oO`HC|-{1o!caZfP
m#OSi#N(%~G>O(}sCSZ;eD3gv+2I!k-`@_|sgcmF$;D_XA-qbfASF0e4B5gZpxIO0d&dE%=bDjFf
pvzgFUy05^^WDP$=8Qbpm_5+OlXlD&*}kevZ|nx^sr?lCfxbCPq90AI*QqX!Sa_8Q;(j+2@6L6w`
;w9_eT2^9hg$TqHPWCU|Rgs|VwQwR$|5-4?zP>wFl%3WlTjwRz-nhQvmVdy8*9!y^N>Wj<70%~dZ
W=S*}Z->>LG%|89hR_?2$4BV?;6Z*bz4+pb{QfW^D8%bT_K_|gW-^B<?CR>Wi^<dSnO}8fsldb8j
Ce3c3)KW>GhYY<0syGsB;9Y-L1&BWfqVJ2!38P?W;YtZ4bXB8cW}E=^6pUK6*Y7jt-;&9UW?p^w8
Ib@>H*vkJxzW_5aN6|Ju^ObnBpk{Aw{?Ie9#_2*iHtBC=U`EAaOxP3h8|aLZJ=$vj{ij_wL<`#*;
{-(_HOH*gs-2gon%VNE(=8W(MVS%c;;b`yeL8SU9^P5iD(0zDS9>D3XnF+#p3Db$Gh;ssReZAb0e
jDAk@`^65Xz(`*|e2$;cVGTbn#D1uU0EKWtsA4s+G;&HnSt7uZW?`+tx0oY+3tln2VyFaw<i8R}*
es`EX<YfEZY_A)Zc-@6UcQ0yGU)HS~2y41~Yr7F|^z|9txbN0$x@#%j81vQ~JZJ@a^+2z<*OyWLK
5vbkZ%qH6^&DB1T5WA@Gs0*owEw8h8R7o@`!5>O^RZZr{v&LE1<1k<y9Ip=?5KD5S_up9tgW>qf~
^*wQix^-!T@O2=e4BnUIGjE99nU&<GxUf3}co=v>nqg`J8G$m-z7KiYxeYeInn7y^j^=aM6vInRD
2AH;E+RmubHv_QFehn|}7|Kdf7~ZW71i)Zp>QB1|F^DX)}(U56@hdtiQs|0W4GvBVW!f0&KlP~8T
{3dkGXdqGI?usMj58<Z<6D^I@j&#&*<8VqhGzbKSGJp?<=bq=+?w_>C#GZODghr?ld50glc#$QZ(
u;l?7>Wf}37y?EfW>%10FwmLA>m@f^r*3%c4}TCi?cLkdv~S<OjwC4%fJQVfSP5<^CrM(dS>UKD<
#|gQzJAjK4~(C;is>#=C?qjg7D6R;gqy5Kqo#$$ox?nwwaAz}2Z>C`F%sRocMqBsSZVZL{1LJ?he
@J}{0m=)xQG}I3#uE|uI27)R0$lCjP2;HR>D9<Nm4BVgB2H=ALV|DI0H&hH*emIjfHpKX74!n!zN
Q5&+jKr724b;0&(|HTW)xmc0{q|fQ<^%{p;Vbmz-=JwOur9wB-W_IuZ#fgoC@4K%I&Z9wkt_3CV)
o+LEXhaj2xCN3yD`qx*M1U=_zho1(vdi#srBkBxL~5^KpU$!LrDd^(c>2aTKYp%Y-%u?#s{$<i9U
STs#DJ2FCUSK#u1xLY*(05~96CfTP-8qtAQuc!tZAd2pnIQ|fWr)^=MaIA&uKCH4hHXTfr%&U;FM
bx+R*S}u3;l3xnlZOu9Lyj$5wsh?7pz)WNYkA>KqoyW7Sc!L0bir=hguUm6%mQ$1CKXz@xBvWmPm
a&t9|yeK%eKS2O6*{)I!f}Q?3R=N;jO5kK^*$VgmpguA70;zh=1O+e^V$F8Xph+Vcmue0{L`$cz@
gewic8TO}9o`NA|$y!_I9x_dhc5os*BR|2wqrjT?V9upodA6hITOIMow8B%2?g>0&Qo-A^M6jTLE
kmc&ki5_}9heE4wImPBz%ocO~Z20$F}bhO5%Z+`P1zZD8mQ3XlZuhViLZz8pbKHif9pa2diEU4YQ
F)Ub+Ua+9LynID<x_U*g-dkQC#cx3?DW^*1$V-{_Y&yZi-Eo?48In0dWx=%yxjT_WXh}a=wMtPG@
S-EdBi*q7N*Z}13H*Q2&LV0!Tn70dbw^$&2~q#5z#N!ZTv`rHFC%<sRJ#!T5WZgCtx?meB-*kyEw
pRjzU?FHXZv0^co-;f;Bl=eM0Tk!8m;Cj?GZ`z0bYg|y{0B0IG>fU>|SF@W1O%F`(C0hJ$a3Pbz0
%YM@ehj84%oNGJ_GIE(dZJ5^xwp(^T74Ae%!7PpjRE$=coj{PPFUiC;>HiEea8zo8(&XSx*Wwc9x
-t<fz!skt!4a`lmlF{Psgc&R#-h1Xa6sl-qy+Gp`F6eXU0cPP|`=ljA>KSI<)c6y03VDVa(xZgf-
5AjAXZ%j2)b!mGHAm?3)Db#Z6*|Xz$UX$Q$3^Qw*`ZCBq(btDvTQI!^vm!iEs|k)H93`l{rvgn;&
jo2({fZz#<WKMoIgAoi6}%}?#fuEfC_{msRbErJZ{PmP_SP*AN=jLo&&QqgsJdQLGx9b+-r2Ql*D
rqYi|2m<;Jd|KlnjbpeWVdx%U@$J99#iX$ls6c6<U;FbezpL;~XlTc>;OA;JDB<S&~8*hHThz9_J
Vyk*P6b-W-xRUy?Yh5`z@+Yhv0oco7;T$n{bh5Z$KwRrPuG+JO->doXU1Q>gU8m{la_P*ISU?z>{
8_#!qv9)0K0br$zl2F7BC>9-!k5shY>zJUX-FaUV5*p8NV1oq&?Cjd(gx*AxNW!Eymt5tc}n-KT9
R6_%rU0<SM<6mY?TYQxohj(%%c42K!HEHh5O{EU(rE=||sTPT27`_7beV<qKK0{Sj7W3uh_uh7|a
JJP>dp7GZOu4Yx<D!AvMXrKuM`;+Ots76%<ehT?>fhuf5o?v2Wrgl;FZ!ofw}+8hLM%Z|o~wNoY=
3l4%jO2WT5QayJ8*^|csiXf3=5XcdkUPfS{#1MYvW^03+a{JeF8tCE4YqfKL{6F@awQR-j&*E6}#
G=dh!Rdm5sgq*jwNDIw7BpJ-qkfCLuX)M=M}O*x44qjbH!6>YG;g8{_$tv_sU6g=0n0D(2Jaw*8$
n0p7Id8@u5lA$IT29(#k&zuF@Y{@qWBT@k;)?9%|FuH`+k8}$NcYB>SP5g&zKgCI@t37c?$RmM$S
_{__aga<!9BH6sc>Ge*dCm*BjW-sPtg%XLorEWg`ObGvo)JP~d-kty@XzO5SS(!9TmgPV|;L1l_j
69tq@q;Z`mZi-nenvnRw{BSX*11_~k#^4HrcI&jAKtO7@l7F+fhd5c;fP~cE2{a<Q-$|B-+O8N->
#f(Sr`&AG-6n<rg8Dyx&P<YZth0`E)!~MsL9vbBLR`B7EPc)GiO>kevoNV&}R>+Q~!cw^H0u}E;6
tYA11y#t({0-JA~mDFTx&7X=s<YBS$RBEk4yVcr%o2=1tj-C@aC=B<p+IFiA;Q7bCmSJg`b^j~oa
eDokc02E;odA!JVxOJTugiBw0JL6nzcL=7y){0So}pFWT^Gcf~~*KWn$8HnjdLa;W=_W6MV%e)_;
7g2;luNZwMsZy9eTyvg-I`Ncx<FctyLNKcm(ReSl5*LzJgobFHUO~G{B@=1Hh-l3$`l6vR1J0S?e
qI+UC9Y{Qs*1q0dywR+Y3#E?otaj0u%=$LnNeXpbIFmWaA=g6<gsFLr;CwY@?L73EtJNf$;F`h0q
hgg8wT$UBC|0wvpSi1vh|3Ui*b9Z&Ur>d%#9^638B`=XHOSYeL)O2mz9<jQeZ|y<p>#EQH&-*qIx
a616qNZco6?8W2x(~SyKg%7mn(|WU`rVl)?01I_+z2Zm#wXveakNgU#jXR5FrGr_l1#wCj|??v^W
^tWGNFNcCVEekpv&0$&l7P&SCGL0@`sP#MHN5oNFF?98N6;x{v3$#T}|WSOg2=d4U;CvB_@VedEP
$Ye4o&e1X4fM@YTRD@MSmr;$Ru`Qz_8FC{{ot8lzteysXHD&7T?Ce1KA`2p#s|79zfy)rV(U}>>k
wJzA)=5q`nw1D4rc`jml;)Y4G8&cSO5VS5<6yOtt_G1d`UZyxd54`NLm9ARMCdu-<%Giva7!f+uu
jAdxg*I_@P$%J?&Qfts?^|M+BaB@!d(?g#lz*NhEAQLY^>8U41AEmmrieSy^P7^#)=A8#SIyrenq
-Dy*QaXyyb95hn9g*^YH!OMD*opY%aOfio=niijK_Tii(OM)XSBLMaNw)cWkUkKK$^|;);rwlY@i
Y$wzXdiy($y6b^bAekJP2w}b()I}fMb!6!nU<Tp0@VnMA2g8u%xjhfM9^kB=N$%uDo#z4o!E2-9r
?FhDSG^9#;CPrQijCdpyslw(!Q!-=3j97CjubjO6E76D%G4l8N28?*HZmm{nN-<-7P}^wk+7hnoj
~k<DY1K2UM&}JS)G6CWN2M(Z6K*adMkQQf7#+T_kr*)iVbd6VCVbMIH<&SdG*gQXZqp)WM>4sqAG
3>O2lkV~hCgEZpbs1yFyrwiXfK;}Jp*ga_^!HLVe*@Sjie4}!kYlt+=yj<kY7O$*Tha%*?QB=K-3
$Cca9|Y&cO^VNd7h^3?s*kinYRfhs1JaYl1n%p+r+dF{8|M+=g%!3NnrLEaySm+MJO@scM6fAI*=
B<_#kpgjS<kmoqj}an78NO2DIAjM34h(D`+&8Xe7`1Qbo4J#t7zKI|=<YAin5RlaKU<h;?}-=9BT
-GptM9Y#$!=j(jqp5U%w59$+2%JG<)i9lVsZu4k7Zc4v5n;M$x9@>#x*cQxn=7Pb6djM};Ra2d*L
7TeA%$N<P+2A+*TcG#dmV0R78sEa)a5AzcBAIm{p4O8Y@Hd&UxLGxTN2*BU+U$G-J7$S{cI1-5T}
BL)HvOjAgYycr=rYYMcucFS%a}%o6!dlU8^Mi|VaDnPw$v35zg>LoFN$Z+E<RiFgF16Pa>llpet+
G1zX{#xDor!%V!;3G-DivJtlO2T15Q<2GArT$7{JCJ_tznhzo+it|2=Yc{|}6pht3Y&;5tjyof$A
=q<+1=4h8fe7oe)!uNgy&f3hjzGlquFcErxUUIzv8o(yoq4{rr}C=Pj{2R;BSxcc}FRHe`!uQRup
W>Z}(gZxO#Xmv4UYa&8GcN}@P)KSaXSl4d`{lWEB&<~fI)@$baO3<{?9Dsg#5E|ov%N$tm_h;6FQ
n7f?db2JQYciWwH1YSKtU45glF+6b2DCb4>(O*|%RfALMK|A>SpyAJG8MMiauGy7I)ECK^f`reL?
pSq8Y)c(Nl}cas$rqqd9|0(a4b}Nc|e(X7`MZi9kyR0%-Ug^hh)lo2dUO9chkN=p7sTzLN{Y(0Am
G(gr3s1<zy!g1(ECJ!-)R_w8o(2SG2|-4Yk^8Sod-xnF_KhXI&6C2<6=o75SB}5ooI+gru{GO>|t
ONjnkghaIH+kvH>`I;6HfDZRA>BP13mT5}6f2n<bCNpJ1#VjizPflckx&<KNe+_x1rq1g610Hq6x
#DE3bjh8GAO2Ml2@A`x?OnY?igJdX5inX?8O{pX(+jIfe&k9x8Z00bB)73@N+ICauiC+3GvvjV`Y
mShnlsOX5VkP-@;myL^{6R-;teub#kY#%kPD_V|Z&*lrOIfq{_}h4-8!sE-e+Z|c0$JhiB5+7)E1
wk#XYkK$V#|+og9xxH0p2u-6t+TP%LxscGyriSRDdMM<Qe<r(7IN%7^%j@vArIn<?)KZihzll8<9
&Mp}R&p(>R7ZQ?KB<s}}wQppmThb&o;yQeFO~<zLF@@;S;f)Hc+Xj?*y`OGZ+!q>!DH6Em_dnPeK
DD2PF24BF(<ETQU6ZULm4+Fk_kZy+t1Rs)xF^?8}vag;Xy@5ZjgrsvfP@5&V;(@?T~i6f$mFyc7!
qofh#CXDDHjP~!@zh@*yN4mM>qn;hZ_QL7kWI2?iNg5+fR?=xyVq6%_RYc<icAQ7XW8z|3)U+oiu
Xr|#*Q49Ek0YgCN5C4Z;jY6I)ZA+ooiya8w>+22{rti9!;g>5thugKBpEhGR;;9BWCr?=TckFfSB
h^FzQbwA`<1;SDLyh7N%8{=UH@XOTq`{qN+*mCBVj~o*8ee1a7HT479RAt0lkA8E=~u1N{XXZc<D
Ge31;?C;ShZvB+EZ_!4oUc1WM^cQ5;?A_;4q$!Z-;h4l5RIrJTl7r%U;GOT+=)SjAg0MTX=nDZ(*
K8t}3_OS*DSHSMi{O^?JMe*Bx_f>sly^TUrnEFy7y*o9LbfA1w6+@4VGFn|R37)LqJKVLHSU&mr-
swzEqF#hoR5@-qIP?i@3CBTZlVtlGjdH15mXy0c@SNHs{;o}`0u+*CQK`5s|o)x@8MG;*ih~x@=b
9vFT{@n@za!BDHX8HEUjzm~^YVg(?3Ey*YLE(7(;g9uIm(zsuOCi{u#|ifTbKQNy0m|C{dYT%jJ^
tLdj@|8|R#gtIrfH88;3QUww~#tC_DMkPspRP$b~5rH4v+%pDRNMaVjG-u0=dE)u#vayWb2h=M`A
ZZQV116^sUD%+2wYvo0jWRVdrTPt_8h*jd1;aoHo{PPIHtk;eDjT;BI|wd_`Y2S3;v4ZEv{c#O{`
tPIsb!JMRjuzVqR#zg>UtavRm?{yiMcEOxo5sv$YbK^Zr6(`x5k4{y1b-A&r~q7H#2XbRPg3Sm;C
#6%#BZ9e>*wzG1T-%ICHNv(p^KD^|;238cyp^GkDz>tN5q<&}+LqPn?y<(-Pyi9u*s`IZz?z|6o#
Ee8^?KEwMimFZXai+wJ@49pKe;G!bW;e@!v7RVIoG+mmL|#5f$K2L5+aNjG#-1lK$kEO0q>`SD=Y
~wegG5(JIfinzu%9XI!g7IaCe3h}v`$F3m-|Y#B_V%Zl8gXqZuy%gW)xp3II4gcFqe8Ku3_oAO&+
<Ro#Gtb&caHT^BZ-#^!h$l;j-<ereQ-+8+4K;PhLt%^K^D$-f3rd8kXQFcoP8REOQ!=VvysEnCgU
3z?_4Qw~4QJaN=Goh)aql2DdWz@;x$6JYl{9yNQ>SmJqcRP!2W&oN#5FaNiJodfIDwg9Y0`TbPkF
(j~^2<SR4ZDMkvs)<L6rn!D~`au-)WzX-;$Qk8w+&4TUoH^aKyTS3UrjGuh1#tI6#1h|Uy&k0$_6
tcXbSS4hsxx~oM%ro<)G*h5s+DmD$!7);rMDXDz!qu85Ukv3Xh2sl`40~I`c8Mr>h26%c6)c_yS5
+OvB;qvrJ5BRT9H)3GpJNqpLbY6g7{g4Wpino)h?_=4T1=^g3DO0B^erg3b;uWavt3OQLep;blc)
-aZe+_<asY_62KNg@pe&-V5ztNaV+S21Z`&+h9;oIok6L5=<(QkVUA|%^84?hOEUXRP1qE@11?9>
sg=bt+w)f(D5M#m)io38P8@hm(tE(&UFBX7%I?Sbri-DKGyEcCkKBpkwrnx2366AFojy}jh-y(Ue
Asp|{rs+C&QS};2E#!V<Ra*o4R5^F&nsjiNt{xGG^@RHr#V1KU`xMvO_9%8zYG#t-$9vx`r9ib@P
0dK9mB}wrbuV{7IT~38=>>z+vZRtjFJDC&T%;y0py4TrBsm9GQamAXYC1%E0#V5!O-{W`SrY72+2
mtGNnYZRMp>vx098iT`L6(r&p?=ll2rX)hG@k!q;$A=NrZZtl0sib?$0P?B+>$A^cuEb8OlJ=NP6
P0$PHA=v>X5*8D7q~BKwEPxE_9nlS2{QBbI#lvNEn<PG_i$D=!b>eMA8~KPyQ}=PwVXk{V=u6+cC
km*2jOl6;d_75w1~QabR&b-3U$xNr?=sL~%wv6{HlM7rP|P$Ktfk+_em{#N>h5-nm(Qa%@I=cH6F
N2(&Q(l3|yo}`>mu_hm5GSpqSbijmLY6xezr!09<qu$}~(E6*(yUP92Ko|~R_vznc*T@B5JP57tu
zzC%-03dz#UVLw@cE^^P#%W{FZa0yQtgv<sj5E{hS|T=6TxS^@HU+*CSP{7T#f=d;K6qhylWiVhr
+f<@m+X*nCFW$N?U&5`iYC|_+5%9@EYWlN^0^Nsl$`cF<oLVIc#Y1tJnDrADsP?6W&U=3pUv=<uf
ZHX61^+T0`$QCH<^R+O)Pxepl9vh$~pozgakSKrig_fA7q@KR03<O*nn6?}!<jUJn{K?7HFRpPxC
K*cEh1Nh5&;M8wd-m%(BmE)1&hidu=vU_X%0l6LxaF3Gq#5;mHoHLO!!nCrYJ*XhYU)FiD3l*xkL
TX0Fc?#50-QXV25>a)^M`q#6C(4+1*bDp_EkzA^RuKT`%egK(CdmNnNtV#Osru2qq%{`vnG0&QZc
FfHUdvYcm!Gaov0}<2J0jcTT=Iaq;hv+e<LcJV)T82%4ib^koPXru9G8g{P@GgVmwxW47AIbM!N=
XNuw+`mf7iu1EXfS!;F$jn05)Z;N1D#O5=9$V9m$>Hz*(KRN8axil=hC3)-mp=F7*~T^+J@Jqc!M
kK7dq_9Jszow^yc@F!o8oDRs}us2CCp67=G<#Nh8-2WLVJVku=Yqh!$zusO_MPO~Q#l#JpLG4Y~F
Ykyl;MjvV~qHb|Z|Y=;a*dprj*GBnaPLn9Zr|B}>P<SrN1`NzoOfE(uL<Q-7-Uz4L7tz>LJgwv31
n4d7G%=IOh<Qv?K-yqX{6HKKaHENdZ{gcy<AUEpA(LnhW`qxe7tD4NGO}YixBJ$bslWqYf-|hWN^
`E}=p!Wo{s>%I7L>lCl2GX)V){Adzl4)On;nRZL2v%N3KI<@XCbPlrDE!i~y>j{z)31*{Lv^i<&p
IhWeT3W8*+!OQ%cAYv=5v|MXQ~BS>(>-mFG&wsFMaLkIr`wClhyFWbhm@ntH>^-i?xm#Jk;yZ`I$
%cIuaK~bvtpbUzj|GLLg#TM&DUd@ctU{WsylkE5AYt>dL(6yagmK^pV;=+0uY>e3y@%ZfI%q8Je`
Kth&59y0bh=3KJwb>rSYxdD42by46HD(i(1!Y=;uqKayMky6~VyHJty1ArF;zhi304A93<#7-sUd
2E?Ol>CM3X`!Ir(qvSEA`ZcI@S=liR*;zBvY76gZX7w1WP~gwvG4ezEjy!H9o}g9Ed4)yDbnK~e2
w#Z<)&kP+o`dhbcgCR;hwp}Vo<2WL3l~_|q3?d1oDq8ArK4mDA6>Vb4AV#C!{=YW7j_6(9+9w?_C
o&?8EaFvX!Y^Y0<;Eyw!5XRb;0(XC;#rjR`|6khr(Nw^jir&5-~nV%WLrnpRFikeUNFwYcAFIn7m
;tJ|x8Y6r%tSL!@QL=Tju*e1r(i?b(ZYE(>K*ZRa)u1mKXpqzi7~$YY`^ObJ3*f{|T+dBG6Q7A>m
SWmH6;!fmn(vaLT)rjg&^#VcfWnCB+-<%H)>?lZKkob4=YW(Q^V9DIt90Xre1kRMSJIg-~-Qn4ez
Rog{sAOA)ReW^v5rT+sr9VG8SqG)(4*-36Cc9Oy8PB&}icJ@dYG{>wS)sHD&1T8?iLM87|B+ll4d
`FU;HDAjDT&9gl5{S?TE%%*deHj3H1P|IH=xaNSSVz8EB!?}(?vj_&8;~82hgubUE2bI^5v>b&D)
@T{94?{7A_SUaY3^;aDBnf4<#!ADH+|HG&mVPp7OUVHxt9VJ?BZKAm8NMhKy=oQ-NpV*X8)>OmSo
$>a|`UQwnO6A;HM@ZBT#F>WC&<(6<v^pyUBk*O$4|px-7gLw354rY87BtN7-uf{Lw;`BT~7kZ(tf
C!7=P^IRr!OalRJ*8O_PV?POHIy&aIhg@@QrM6*Vfk#VLAVnwPUZeFi~;Xlc)R~N$i@LPA0MC>LR
BCYCZ%p|$B;7Vh1$*)2MoaxI6@{0Gc?T(CUP$6UVyNODh$u$DJNVK-VYw*II;)7Cf<$A}4Ik#M~m
D|3<_*|i8s!c@5pFwn|G_O@i=wne0PDcW-o+q!oZ8kTCD+(+?x60>FghT_{%x=R=T&)C|(G8DVQg
01Eh#LgB&ru=#4xp!o<gddx{;@~r-3l{(nQcWvMIIi1Q_*yBTe%WxEe|*Qwv|`MNg_+SPMkBZBCI
UDa_wzb&rZjl*c?Mwh?94XD7#H&Us2fC<gKld=BGusrjMkJlB<Fm+b<ZCwh|BHoZ_A@Fzfm#w7_q
--A`O4-%Ls}>)Q73-MoeTDl}nGxMpyo$ZLZf@>1vjN0s+7w6D+7DyTS09mrDhJ5gUAGDY8swgnfX
%E5Wfyc_T>jxBpPmxS71$Z&59e?=}koYT0<MiSI`(a^{cn9F|1m6wAysTve=TScWUa5e~H6Z54_6
I4bQl^!Jtrll95Cjg%a>DF*LZJ5Lw6skk<;?EZ+gyPr|IE(fcxT%qYe1~ujMK4~AUf9YWB+FHLq1
Ld2d&2ZN=8>f>ntqoY>mmt>aCh6z^_am~Ca~jER4==0ZaKSJzWnBz1I_z4JwSd}wkk{fC<x@Zo?b
2&C&;JdVCj2ib|`4H<Y_;_Wt4`mJJgaB;srEr6xBm5yUAZE`#bqRKFaO~Ih2Ou-)W0(25G@*_tF@
(dG8i3@}DIrcz-jnfxG~seucIO4$9FiHfwkmC+~K1@S)C$U!BUDr7sVczO+XFm1g!Zd}|#x#qQ2$
Bwkf$3b$~u{NO|9@uKq<?TV3qpOILcNCZIIxJ#Ot(%!cD2_ibKvex;2WLj6hOb79fFNLpN4h8akM
`kDGw>h`fxh!nA3a(Mc;q;E=$>)VSc=Sbb;1bV{5Lg@}%LeRorIF(%@}39pGHB0dWsGGYjJ%(qAy
+zW5A3B%+v<9R90F{M45rARhPAA(+o<&}>zx-SW4!Qo*t2U5^OVST0o?0ng(JCq&JrV?YJ2b4!2J
r5_n0~8Lw{WwT>{)mK{ciY>C}Uu{N2QgXH&-WWI3?`hFS`Ie9^O(7eFKjQ?PGuj?CM>V0(4>yw>X
Nk?r#|0%D21Cy7b#INZ-zpAqhC;Lw1-#lbgAZ!EGr_dFcq&C&8s<N*!YY`Mhqc1y5jc3|o;;Xr{4
@2oGAU<P9Y47uM|o?`Epv8UjL4vXvtE>xJ$&lPQ~6H%4Jw6?)*nl)iNHRV0!`SGz+{Qe$=%&j35x
JKsEg9_rf6ayRdzu;^7&vJo)hrKIudXA%u4W($gp1!&islJMbQ$4Zj^t%tgORMuX`D%ofh&_JwtC
fiqw{Ca0?M1>cxd=?LpUaggGEz^uPNM~-+sL{*Rhfo=K^2DWWfWO0tko}vTe$0F`MP&`-qdH_WoH
!mUEH2l-=&2;IV!yJ&Yz#b#dX=!C#z2asuX({(t^vYoADkzd?tVTWcn-R$Wco8dAj<#f4%p;^C#0
l_+1+Q-vumJTn+y8bC|^6dmfhczg!QoNlHQLm6>0HJ^V6xn#}ZnnUzx@;+zawnrCR@2sAR>(E*+H
wF4c{nc1~oi^E%8lZ=pj)>Sps#Yr;*LB?oEK>sGf&2)_nzCHpg33&jT8gPc!1P^@!4JLj)W=|wjL
&`UqWK(6G(SY@bUo!g<(~+rMFU9ex5N&M?YoCVT`pPOeW*b;r7x5cakOsht7dF0im2oKk^aSyN6C
;*bn8WHj600<KX+~_VMt<soJ8#RUO{o3&cV&DH+|^kX7Rp%ZNIep4zWdEec<Kwsjr88~Jl1MHZs`
k!q7@xEt@^g=Jy^>b1ev+ZAB=_lM*g;)SDQeLauI@N$9i+;=6pXdYi*U0fl3f56YWFSOvZg?CA4~
iF=K$T?zrvb-W-%%3_sK^n)=OfEZ7sP%kPEKj$DW5p^*_mIoQ$YgdKQWL$C)LLGfL&T?0m4BxZJ0
1|$6m6EDz$rmtb+J)RxIxjn~n84#%nCeDvTgDGrkNh3n;1R+_WtXMbtjt#GQXicu|SY0sY<DLoed
6rlMz6_)Sp?+iF%=gYfgDOI=rS<6>YdYa!F&2y^LF$Nsr9XXo$gE4`2hN;5Lz-4lA`%)`q&)>KAc
d@9#~o+bxEdNC9ftFf^&%aICer0#VH~#hWxL^KhivZgA}Cpz(~kA|(f3fulgRX|RmhbiwXWo}9C!
*(I`G#+xXw&h{W1{oo}H>aK=0tOnbMQa(XYUR=O7+^a(8I_dX(D{gM`L3T0ZX_Cx7AFn)A)dldG?
Xdh)n@J^n4u)w6exJ721!nggD($oT5e?w0Wr^60kR<M0gHGTwak>L-6Ye&VI^-Qz6}tag42?@Ls5
Q~?%+(ER<p(D>}np8qX!e@}LX#y|faz32qqf%cJsvYPhN>haaH$5%Vg+=<!a>RHb5kn<)&(`jQO_
fMhzBq23UBP55<K~x=g5FtP{I5IH&BBSHPYMvz9o(&ZKh`QRQJ2F*4-(LNvZ+vsk_sLj9?BSF`57
fH3+m)z#!CCF=>w`fO*@BZI=d>hJ#-{7#VvoT~qs##}6$r&XFIVQ}Um@-7g;_7xp`I`&TBFefRwt
U~FW)JmH*bda6SBSYj>v8#5=r_n9;x1Pm;zQF&R5jdXrA=i6ZCywe4a_iHUX@Zpgtpfxky)dZCep
L{9HhU4xtZkEbn5=ozoz79RxjU$ohpg<203HRI^M-vdf}@>gsLf^WaGd2HV!o@-Aq&x29Uj{ykxT
ZMp*6Fi@n$)Ha<bJAiFu100QY7Y^ZzR|%hwFMsIUd)Uv&lCL=kA*aB*x=>OT7WcDf(D5K$s2nDIG
D;=08Eoy5P+*QqU%kGXZ$EknQW%J$S}OQ*QYt46DKavG+7S=P(~ZsxQUg&-=-@`PS<;YBv=zx8|5
PIXx;PBKuzEuh!3B~zR<4``>mWPeJfw;bZo+*W$VYUz5>Q+z0N|Rz4s5h|D-J?QFlw6gwb5dcs)D
A{8lS1aYOm<V-S?f7cam+J6%aIlI*WU3EX7)3gkPhhg0Q_(v3T*phwl?xGHJBg11=$BD5qPC9pt+
;wqZUI$E}O6gH}*WvMr;C`e;=Z6+Z%f03E<n0Umb;<SimeQARN{AzEblnL~f%$PtK5xOX>1omQjc
C(aj(Z$Cj#3jKdL9a1}&FJF$0qDbmEHz-i&<3kK&fu4`y+Z4r2`x4fwetTkK!s}hJ9QN$5;q7-n{
`lkTsnwI+COQMQg^;0@P0-e|9YLJ~z}mTv965?jfrJCwGnKp&RPxYGMr-H@F1o6qFNT`V=orjUqP
2W~4@hH;7!{`?om7~oS<c-dluus^W*Id`hAX6^zTAEE=uvjuv2^LuQ7FV6hj9`<R801;)afT|)f+
$s&C?Z{?V@UeH;}a3CUe4>JWAR}i7CKn53C$Lhd4$pefyJq*Llem223ua<=hm74EQJ@o4G!&KOYs
z+yc*ns6(wLmIG-O)J5{-U@TAHFd+B>+(#q90fC*wxsQ)Cpw=+AB(TWJ8D=ilf->qiyw5u(zrCy|
B9qUDhmKAdTxFlz(lD=+_z!jRg4JHlxgb7kcZj|{%Rep+3^^O(%h7=7)3d$eyTjBwsBd3S-$UU#5
7%-KXV~Ff>=fo;P2DR~_gpaO^Vu9n;T(rvh0QphgTK)YM*`p(XxuA!2a{%Vk7PDiL@9qkn|GWY;-
l1Kq#`##8+{cR0zl6Uh?+;!?&`wFq{$!~OPww>lP-uU4?Buj)wesMX)?;i58R^Nk<AwmlX>!CsuT
Lw41I_?4Q~}uR)eaq@>Z<O2k=!AYQtG`MJyhNo-T)Mt}4tT${6oO#DpxHLuG9aRh)7@%biCclSs6
v`%%|RsC__XC0|;UqiI=}le;cHo;mWohN+2TTc4jZ{48S9JXM^tB30y{{3f?_r6E51L#+x1Dl08A
-_63P(h95$kaBE1&T+B1x>JGiR$v8nT`(sMW7MgL!)lI6UT1%>MqDSbl|h0!H#OkdBw53T2Cw7Eb
|2k4BOtb-M`1lWJx^O(Eli7|(Z?Pma?yGie4XsH(&^2cc|(k<lJLC2SuKs<?!dB|1Q}C-y{ynQjh
x+a?r&??aYq>zzS2kmjPA(}40gbzSEHyUZkQE;V51zfi^bzzzz@2>*0rszt>AHH9wWHwCEn(Bw6|
{{gF$X{tfF?oT#EQOk2R+V-r*#5PjcICxM4X;e1o}xJH#xoD-5mM%H4gy+cbE5g>&&@8fmkj&{qi
w%MJgX4!GiA?>IuC3HIL|6BDHF;3Xa(C4Y{V;PJ!~o%Fd}ekso9@kmJcm*G7ZQ04KTAij(_f&abt
-WzXeX&EQee~Z_prJ4B=Tiq1rtV+`x_FeVF)~#Csz6#)LYVdfpy}hk%E0(;QH}f%zdV+_1&8*<9L
UohV5i>)AgmhOIJd|*G4sT*n+vHd{^l=vYgaI2d&X8^HIXle18AUJ??3Pm^&JS^t<y47*FI%Sa0S
fT9ywr02^&~(H3AZ?OBDqE;1F0YFPN0uld4d>4xZBBtVU$Hkq6#+$tO=5?-NGHCn@<HDK%m46RmW
F(1z_ArkdHeu%f+}>R@T~TTMuIj;$69XWnjgM6;>A3v*=0mp$1{=MSbZCjHfG{iKy*vsN^O?Sk+l
-L^vV(+M92FjlIbyG4NQ3iG)JT9EQN0l|;KS_|iPca?rUzXC%Q`ArPGhlY0efD*><yJRdbCCPsPJ
;Ra_=6KQFIJ6_QuxZ~3mPVm$yRZzjOEa5<4=HKDC>n{4E6VnWft>9W{BW_Yp<z9@)VoG0$0dQqaO
$V%xoziScT1$q=s6GezjF_}Q{rCUIu5{Ypofejbfg;C08*L3qHHH85-Iv~j_7m}KBFTb#(V7shhD
jlewqPb%I7HdY%E}ZP&sYt<c~;=QBIgh?G*Xi<sdC!{&fqPJ&qmM7+{tL}*fH|NG%}KIm1LM#mq!
&EL#;@JkEItl?Ve$Fyp6^<?zl;qjD@+&4aEsZ!^bTs4O$q8;k;u67TY4+8I3mI-+cdZ^qAwvk6XR
qYZ&UH!>QKR1*rwCB~#{dy69I*EkbmNa$zUW{ZUP3$`UW;y0#cy>`|uDc6js`<k=ans48k~^FI1?
I}F@pS#+*x1Fu9g6PQ4+Eor6+cK~Duh`H5gP-$1%oPXAgLA*v4hR!pG_QZv;`iuz9ZZ7%opBh^#?
NV?16Jpg1Ov*p%FBF_x|HP;Moc}C4yu8|u3yF1Y{iU8kl`pVc?p1*cp`Uqw(==<*3ytfiz6eiq1$
CN9>GVusd0$j7crYaLoyE)7mR@X!e|ZsL|28Djood0pAV0HCVO%Pe3Y`8Bh5^6enK@5R$Df;JTDq
m<PAVMg^xz)X;HH`-O+V~>;#x28^GD^oAYM0-H@C3U^5i-#{d_6&R2E%4TF~&_V*p5hQIx6SGuOK
PVh*;YiF~-manC*0HTXsbJ{ST7JV^26N+3{K_~V@(s|m6C851A1umC`gikbw$6nN<LiUOTwlU|~i
a4qmO<ZHSJz9kwEh&EkJ&&BecbrmaIMc3JiVntCvS9+AwWD;MA=Rm%*E^9KM$%{vxDY_t~r^oCxd
paenQ_ux*$Mzi~s&JfV&<`lcRzp)~=dtAl?dX3yw5unQJG!IT+4;|9Z(<Eu*;Lr~>o1-vHtKJ7{p
jsuonLxVenA^p=-IKn=ZBrIdVGz~zUsN=hu0ig<Nx8lBeALjF|D!C`EX~GaU`|f)c&RThS~6$hid
n||HAD4Cku_U`wzT&Yune>v~|AWsh?Z$b#_LimM*`3y6q8P=jqSwtCH*8=Q?YT96eU-aQaTX_sp5
geWRxq7z5v4B)wH*wq4Www(tC_Z9P^0dfoX~dDJ5P&AH<XJ@<UY)9EO*?Q4E>QQ_4^Iud-pA8%gN
@_+R!&GkR}?5jWe>sNh0dG!VT$U*(cFFN}jE#3S7+mi=>(B7={JCV=~&xyZLj-+mFY5(GIV%PP@9
39s^^!k(SZGZKo{9yeJuikmkaP-gl@xhk%;cFV(+y44Vx&G!?AFTf}C3xB@pWOACUAO)C;LyQ-Wv
Km>d}P;)FGxrFpKl8yp-uXBYm4>6+5OFb^#l3f+wbhHf8rf*N=I2REGv~hXZhO5gAdj_&b=_V|A%
w?>z_z}@r7q!{h{<$|8FBV0>eu4TggW0trsrqubK72<^9JN?Q$)2uW|H`v?)&(+uX>=$&gM{pzgm
teNcMqH&QpwpOw4m=Ccajpoq_^-HUX+;PWiHM)yFIuC1!U^{+8)UrzTN@_fmo?`!Mwcy!NZJ+8kw
Yv+N+L;5_)U8Y~Ns7dpBs^W|G>DTCUG=CkwQr_9NsO^V(lkUW4=cU>5oAVFojn_d|7dg<NDP{Vb6
+fJ%;{%+!RQ4vO@7g}CLD#!Hxb)};biDy8S$<95|6{$}r_Xx93AH)T8r{<zM-uWZ)DJB3U|jKQ|5
ei<&hn^GE5ZqJZjI?0mPq?}QHtcDK)!~qbtLM#3ux#R>)E3HSd;64a87UN_vi(W^h)k~htLrl3y=
yHJqtZ+JosvSTf-J~eZA1>X?sZDvm@teD|p&+9`Au`^u{**hy8_XbbYQe>p&TLTSG(PAi5y^D*m=
u0e<2s^y-IhUDLQvFT2%qw0@#&ZlOub)M@&`qRVygs$#{>KRD|GLxFoZU2ieaH2{ge&{MDL_#P4R
RTOW2-Sv}-AKm<;ipBZc^g<(&b=_=2$$Dc>$E`o6X+4LYgi79y9R-i4kZUZfFX$3JbRXBWSQ9FgL
vcnM*rJ*GqBmfYIWV9N47_oGXz0{*O+%&Pr*ry)c!<%N=EOY+<|(5JLLSP3^DK`}Stt)BYjlmrXO
(jCK-bG0JcFjY@fL?&wnuU4Wf0wYsAR3I>=51_Mk|=*+2N5rJE#uvpXH>IXHhv(I#p3gjc$B-$<x
xJdA2Et^ViSPKp+hdyYxnvJAcSseteenrc+-O#*21%Iz66+Zl~^?*wG$EGxOt9P7U;#C~c=7kJpu
c9ug$hxnQ!Zu{uWst1AQ5>rC9%)%ok{>Ut21uwK6<_+0&}MZs08{$_Rk?RVV4>Q%kIUb^*;RX7K6
cYA$({VMP6H(9s;4H6nzy>r#-`UCa1*X#Ac=U3e<1x2PiR@dJag#EOB+f84-Y1N|JZ@T&RFZbPk+
Z|=I>h73WQ$OprJJ!_QUf0KSuln*$`b{XKzHs}^cia|Sb?fbQci=60eXk2a@YUP?<!^rncL?e~J$
nB&cVZu%_WVifV5|TIJ4;0npxJQ&-_N$j;0L7_-s}4CS@!PQWrZ=Tk3J9GhZOqEq=hv48eCwE+&v
_g_2QG3(z4$FPaoW!5Z`BqUpA}E6yEVI?hBA_uaiK^vOi$Uo#orHPO<PNhwzhk?l`1dP7@!U`}4m
p{=d;-!k8|ajvlnE%)#v8Xq?Ca$3$I_;l{IOY$VzRJHNw4xKXt5eTZ~4)@2o~_DmG6s>o!J90#W1
UGX3sEk*@#(=q<R5^_$|#nVP8hP;__Z?)E`?1A<JFaH0Bf_7WWmKuthh293anQRB8Oe;e!CySQQ=
MZjQvpf?Qh*BF<)8wSGi@TzYs-RJtZk#0ZgzA&)(2Ix04!tPa9DQDs!sy+b?zO|aMY!1x_wK#eeQ
T^W_Hn-32t1^j_n+EPD!<RZ=YEo-R{-S-gmX$tOwP%UIAR?Rg?<tWJ#^2eyF>qPcW(n9Wp(Ba-yb
uR%m*2CjTVvx#9Aex5@q|bNJ(VtwlwjTwoE7=irc5!3T(04wSCuCiMT$GkhI!vu}ZLvv>=&@3AL}
jg`~Mhc-$8VYf^tj3&9fEC+=h>CSx$dd}QwD|G&;XA)vPIv-`Zi_xJvixxdc2&$-UI&wcK5u5(@g
|B6s(<*rbH54KPZYwxO$aDUfbcgcRYa}EXL`=0Mv^_35(h8~dJAFYZ7pu~i}<Y*Ojb*4t8=h68K&
jf-CKQz;4OgrE^;yZwavcN-44+TupV1mxJifRqf{bG5c#|%=T<<5(dnQ9aA1KwsNvNrN$D75i=-`
lwHd!dc0&+6ESH8j3(*$ynToES`;Xp0azIRd?U8*Ehb`43{u{*V6U=BMW8s?IE;UZmO<rTIc3ml7
07=#L^t&H2HDXWFA5mQVCxuqSv>i&X^<9zBRkI?v&*`2wsTRC`bsyI5SlI(a!@Z!;3Q6HQ_3%H4O
?uUN6WWo=|dsDAC^k;u0C`fZV2s5nMK#Y7X46UUDqJ8|sTvDc4*OA1z5;{^I7ZWxKuP}##&PP+bc
YOP0co>u1*U|+^+Kr&C#?lyW#cO{AJFr4pjK0aAGzng@67Cbw1zuj@vZjU6QBl~H-NU((c!|MHr?
suL5uJ+7VfA8VF*Qi^W9~7OH8M<rb*0qssM6=x%iL~53B2|Yz$hNzr*Kza9H$tPS1ih*NApF{Q&w
lsb*R9)Nz+ibcswP?d;c6x37+nV56N2hZ*r<Cvy9j`}Lj)@)Lgh$@+H>v3zW@IF)pb6!q&l(*qi%
=nh{RZP>Qu(LQ}D4Rt-NyurIPcWGxo3SZ*TneMKyz^cMsQkg_(v3Syi$oho>+#t4PU8R7XQwxj};
Px_~T%SE_A)2o!AVHi*TlpCsX`F6@ZYf1Te~seMd)@e?n7Vl1uAulsi0w>Lg;VZ2;a6y4C1CX0rl
&mMusKR=w{1Br|zN1(pM!X%+*XC{dAbb5H8a6jKWP}R1ZRahr7dtxzwWdgaeO1AjnLGe+d0GHtB9
|XX~n~CJe+K4hAb_PEsZ2Y(1m$?1D`-J7*1~IL4wS-iJLVfwxyRmeErKbdz2lf{hAH0c3IJ|Qwmx
Ok1YA|d&3O@ti7L-9&i5g_F2&<xD?yn6u0521ct2XuffN|nQ!&iK*voBVnz<f_=h*;xhY;P-ZnX7
utGgYy@?L?OYf_RYRJRuk4U4A=c7H#<@d3JC3k|vI$e0L!!lS?2OPoBa1&9?orif>7eLD`F;nNGR
PU|?Yt%s+_PUX9UkvM6@&V9!w)QveQA0%?1}1J-`LD1a-BkDFvq&;*KmMPBT-mAEkOg^lC#+e4w{
A|760x|&=uK0clsO&vINY%HH!*rYuI#P%=$*+a7);c^v>7295Tb=l=WWd=dOelF~@l3^_GI(YCP)
(TP-s0T||JwZr`b?y}8s)h^{Ll)Q|AX#&<JP&yT3j@x+DsL_Fh>*9korWB#<UwPZ=bG8Y>TlK~vx
;XG&wgYU|8Sm%Nl6N&6t1D`ly7^H*jeU_SVPG6prnrjEN4_Z^{1*YRj9s+1F1iEBCf6-G@S}Gtwp
XpS8`z`Adgj=A%D^gJ+POaci<5JUVO=T1b?Z~UM269`ohnA<}+C1v%sLjN{&RXYj11IB)Xy;RkbV
Ycs!pxTHL{dL_N17QYF}<B260$eymBX$R#KxTWd;zoyxlwcfrWU6!R6_$f7a;;$|Y!g49T4p0vc<
okxu^Et(mdVjAm-d-h<V0pH$g5oRN{_BAiXMuB6MN_}Zr{nFXm?1n4#t4#i>xdaIV04ala)Ar@_>
~UJ~jHas<vSbwN-$^?1CIsa);_!ya+NV7tqe%yVCSL>;>%8KSY-hI;aYv(t_IRIakHIXybmRH4W6
_cO(JCG%G`WqJ=G2<ykTZ2ChQ9-cW@AAGe~&0BuL`oQXPgB(*22ZIWkw3Jc_QyCm|fjd%}<obN8@
HzOYnB5IZnq*GB!p?S0sYt<*UB1C35AJyHM1PShAfN!{dB+c5%3)<H_fr3RVlz0!?_QN+V*{?wtK
{{^dpdv+QYnvnU+wO(1hVDK$raMYnJ#P&Ue_#4Cq*6C-s;OcHuIxwK;i(!OTwUF%hI#R|L(;{=~Q
wsq^Bcdn>kP7qpq<C;}i6C;5b%LJ2zEWfH*S~l^U9iiomTH5qeUN)B88UA6+zDWJC?PgTv9aEA5k
AM|CxQopzkqCvvs>b<1$_H~~gpbUl7+oW5`m!WGrgj(<<`b}%$iH_$qJ|3e(Qz<!qtOU0Mpl^C0M
ZJQJ7A63evAvYYuDaKe!m^8ZWzFUL{I8F0)YKO8PuOs5<GY;+43V#zKo5b1Td4O=<rTR*cpDS+vP
LeW|KO_j%4wfizpEGk@l<@4>7My(SUW#9LU%(J~RimhVp-?udfIA)CUbK3Iia)=@B=IF@bES-JWY
hyS2gm`qxpk5u#+V30}j7LugoOIx?JbhAc5j?Pyg%KD6`*XqZiNhKfi<UM->zC)J;wNP<=+nXn@X
86Vh@$3x3s>x$$%y5tXbN_qC@WQ=)aCsT^=Y!DxVLOy?F*yxm|P!2q;pIXb2doV9)S{$lPljffhp
RWr>WEztX-0<=O(b7biA<kvrWA;QIx$bCXBM^j>NsKC89lsi;{lM5eZ;M%E=(Cr|e(A0AWMBG^Pv
^O>|LaQ+@uBYCc@(96Za*H_{-eKY{Z(h;(CL_yjqIby#+2IR&-`PhMES<VEFe_Mg<!PmrC7UMzI-
F!$`KlW!B&M0nSGaPaTks}QNF4}3l7bWqiQcs{1ATeIfK_HZdkeUD=Sv69Qs#i7QS5f9w7#<9)Nk
pOP@G5`ujhe{KKKs6D=Ck$bZ2;5pMa*6?Z2p4t3Oh`wJ^qe)+;j#J{FrwO-X)DTOsvkpu5r*lW~+
`$0RVFpl}Hrqk8+nL^)c%X=m9tDI4Ep#rhDIo4!zWYa`5D(v%k(wXUBn2uC1(u*gY>&8X<*_j1L7
G!)YD-x#<olY<<UN;KqG^p^3EweM3T>gRkzrXR~d~%D9F3Mr7;7C=)ZR~wZIuBjNC-crbCa+lG$p
xIUVP7@rUXF<Q%0-+MBLSXO9gQ3TZ$Y9W8I4Ew?8M*JN%1K~#E~JAka&r;$R&nfLZuyxII>29s*7
kzSQ&R00)N%?tER0n^&UFI@j!&<fhu(#D>Sf)o`D7Xs`}!v3!i9?F{if($US)NjF-_QKd8+gS#V_
jzswn&LnLZ^D&j5w*z!Mq``>@`-iTCWynI8V!dmM-bo%5U`1hVD_!C84M>e^xBE#x_`<;BgOF~h?
_q-CP&)slzQP0F<aLPO1ieF<534x>9Vt_P+`QSV^ET!m!LY@k3q^D;H*PxY(`v{y$2-o<?NUpoPy
Juu*h#oFO@C@<co*r{#)#}v)yjVPhZ4%UlBz=VC(~uc|e)a0-8M1vlXk5tTf-TIwh(j^N|K|r*Js
%%I%$C-np+SPt4&g(H47-`2i75Dc{`rA;E*Jl|e@k{!4lC*JMm$P^tMPx^@(eSjjPdv&HiO-g4jf
=|xgi`jMjMk+V$dpJUMCLj9>ENOOqK47!r-rh$-{mWqA?0TI6&VH;@Y5@<eu=hNH?0;hI<jtQBgD
RCIIeWQWXK)5z5xwyv>38#pS^ZW5pQ_aS*BON6nDGvhp-9UmOkb2xroqEJJFTR-H!0A;H09cQV<1
xU=&xcHK#*{4LFprg_`bk}Ham_|Y_=n79Yaw?{F#Ni>VBbOe$ck`yADRoJ~Kv=jV>QyJEvd%M-_6
6dI5m}cS98*x=v5E5+xo5O04M|O#mWM?xsgAU{`+Eh|uw+uC-`nKbDc!*ngPZd&%cPF<a-Oj@(Yj
d;0PR{z1WsN{(t%P3?Kv#i}3j9zUW-H<B0~pfUj_z8x0M+(2^Kxyn5$L2HwUz4_l*~3acL<QFe;q
MVv(ad_u^Yz49o<<!Axt}PTr24T>J%Z_Y+sUys<qu%-&vR|?<}utPG$kJTDuCja#ssH)9%VuQRLE
`TvZDwS{DIUbGckC45Kgn<?tIr=YCO$D_4gR2`*<J9kFlBDsg~-+P6BldhYflGV)h8vXser)EW0=
D}(l}jX<VN))K~deO>nGNq=pwGS}T#+x$I$Hh9V&nP&$dZNvwC9r^^MRhC^h2TYCG*6mr?1EiPK6
5=%&Jk>)G`;iTHWyki_b6W><btlu_IfE+>rw6AkNgr>SlUt2S+F{!>d)C+++Ox@_T<h5Y79MkT(@
^+ntgCe6y4sfV^|@BR{pcx<;2wPxNVj#l*1);I>bbe{)+OD|*~8I3zdxPzH>Y#kTTjjn5;`Avyt$
LDb60nE4z)Jra&>6}`y$1x9OQDXWMHFVan7|GuMBEW0#H>;Y9&HlE*G>}*R1UTexFCw_3#VIrqfx
#g{;WthH^PXKv)L1H`O7$HVq4gbT)n5kCNiRU)Q=GOP+!4IWI9va!tAQxz5(QZUis!Zf^9Z8`J5{
Po{xWdo%~+(9YKMw6}Asb0>$&M@L&*>$0m__6@dpnPd9Nbh-ubxc<7j?b~y?&HHle%X4*sxw+Q$b
^eZZ=|F2%@Ovx$bKXAQ%!1~cnsTd;uRvA7c@w2+X8Dj(mSxY?%3)M00A{f{6SXjuBR(>k3{C^Js;
%MXV$>h1gH>atJt(_t1sb!o!g7QTv3;chmyF6WnL`euiU6oLE9X`A^^A{q#L9YA2n1@iasVuD#4S
tGIc)Dv%iTF9lZDRgtAF#&(tk`?1N1i`x|;=yr38(*qHa#`h^tkSa1a*TC!sBNoj<<rPlOkNy&T$
-r8MppBeR1CHO_-Wp@|*bAi^|<r{+W}K;;dHrFFy=;;e!qZ50=b7C19uY8-W_oCXI55(!1hvwy$L
1UI<bH?*|u+O>6Sq(zNfpats!AU39wQJXv26U*UDkC1(F4%KreCsx&kB-!`FZaZP^aIe|%N0Qt9_
~Vb)*ONo5NHE^6K^dy0Aj%5{ItCGy-Qs|&tBc@o8;USeMR73ZPq>j5`%)mYCI$R02h0T<HfB8@bq
g+!xUC)Ud&}dGTlKWrPo*-}yDr*w5fvE>3kf;lmUhAm$Uvk>ATQ;VZonlBX4oPzOhpk9+(Hhs)3_
(i-GIrOpj|c;jyT%|`(OApM^F=dYMlRKc!5XShBC=6FZJhCBp1n8y|$uayePRH=9(QlcKqq&ZeMB
L?#|N*g?4KR<++nkURg5-64FG({@O|uvlP?{<wbpw$6F-r4`Op##Cf(%yJ^PE{Z>3rUWfa;T!)T<
vnG(d$<(~CzX)VhekV?xIL0t6IY}H8WexWqkR*nha_a0+tjIIZJcEh;FPtE#|6=B*O`7=h;8ZK@a
hdOhNmF=-UDQp-t|FQE=0zThS^|3f$gV@}><iAED0#I5k*J-o$5}m<?Ddok`<BNaZ{dFBiaXbG|M
=r~?Uw!SwJW*5^Uk$*aldsd3ub9sk?Ph$a#Xo}xQtblenR)bqGW!R@}Bclu~fbV%H}^-MCT4uJUo
=gAeK+r`fO9xpDEPxChMC!XcTC0oe<OV5!q&`IDD7tZ$6h$GD$_Uv;jHCbYJ$=IdfmQE|WLJ6Lo%
8QlggZidX`lc}@C6QYIyMj18>M@vavf8!ux^LpygoudD<e&8Vdir#ibhv1{wLZI3_B$+!(wr=7?M
n6ss2;6;&4UUa>^Ykx-vIy7FzyKZN?+CUZC_5p~4>IcPRo47yO8Qhs~kFt+akdokFWgm$IpytoBr
-b@+(q;Cb%R}S$-+M2aY{hO>UNuiF25&ZHtuN5QRaNsHH%L^)fa>`}Zr0m2YPg6GkmnV&^5g>>t-
o_+aXKGbj%trW{@yg{$_RS16g+Hf>k(HLimx6QS8GI}9#J%g+!IWYo`H^DQh<;E9o`O%Zwv`IrHK
G`DTxkalPvXQ+a-M{daE!Lj!c}lSU0%jeN&$xzGisKz%=H(Z6uTphihP!LnHctM|$rW6CbfRimdr
X)fLv|?t>3mf8{Qmq{7xxw{=u7deB%B^mU@*+F50RhlZ;iQz^jr94$I{z<SY*n!l5GTUA99hd0on
(XN7>Klk%Ny34&eUwkhjn?RKWmhp&DVeC}>IDBEq&n48!!lG*LclI>d&^NSiXjcy~KUsFG(p`PPT
I@bhI7wMycz&Fh9g#DN9?}|CzLxl=i{upifX($ENAkkq4MhvZZ$gZZus?N5IJ9tnP|ja{RanCCHV
bc@_#e4!()PMiAXTekQ$ms8J&8&Z?@4hHbm58cRJuzgzO~3*QEDA<FWxk9l5&TaP7+^GBvsW93zp
G{UrCR<UOb4eXe6YhcMe^@nm-=}uw|K8w4wBBL<JhSGU#e)8FXB)(6#i_izQDlxBd2hIz{HG)Kh}
NAM0S@AXPLW&|nKb;E9RWFwCYvt#v!U=Sr@F5~5^M2RCqS!T>oZottzmFKTY#S{?Mvp{q}x;237&
#H(+zz#^9Tp2~+$K86Zv2g?S3R65)pnIxQt^^Q#2sUH4d;ovidx4&v3++Un7+ScIR5iTjAn?qnye
YyYjU)e!U_+(<6&d`^Khwk&6H{P(WbUiKdxhtxHsP@poi4#0u)jZutdRXV<=ymbnGO%6eOPP1}c$
yp06YR-})b0ZZsbfd$bpHxybM70eoKtD6lp{u#2A7!<^M;rfpcrPso*pgJ^RE?LY7c^DSv=hXSXi
!#(UlsOk7jUD27?ZCq9E$Ve*S_5Q7&dzt8d@GCbL`-w+olqs%)+u<hk5!AAR{{zNJ`fBR4c!J8<!
LJ^%dJm~xqN2t_a4X8v%NOtm?s<xga@N1K|CFp=(Vu{d&8Yvw1D8D3qm;KugCwbNZ)?G#d7v+Y!8
y9f<i$yloYjyqsm5L*a$g%S=b7Sev@&jTb}Wba-iF4~`CcRcPI7})y0vb}fv=9}M<f#m0;Z3bi2J
+i_nM2#_6gb08=9osLV2NqVjV=B91y0{kq2V6QpT{>&x6y7}zvu1rza%QnlxUV9{g!4&5iavGpGA
3EP@=u$Is=#-h{`43)i@$El`4D<d6$|0TFex%khZGLgnv&oE8_X2eWflFdb9A?aQ@%5#afx?rwK5
l?Q|mkxua=CjA2aFsCj^U(g?jmOIw3K^t6|Gq#m7W*UFB2nVtysLpp&2{mf|4)BBHU_`?HUIaG3c
=ZV3F5u&V#ejQ+F3U~gu=w=rBl$!q2#@A0Imey?lIWzO-8LRc#JK~6qs=5vA<`n_FsQEGqjr<yj>
xY7LM;j1R)G2!r2xbT<eWNy#Y`M~?ShoEVVC*quWQCC{jT;3etzI~92)$Yz@cPGNShq_fXOlG>1o
jitm)kD4S`9LcBl7-M@x6=PIkt2!LXuKRcz_RY4H-s2XCGtkH41aOzd0pMf1a2!I>MkqmE_<=F6W
Zs_&Q2VbmF;`6d64ozy-5V7?qb1VG9_u`(=9qnoZ;SbtIRBaV@OV+rJay~iO0*WH!d&ZHR_$aqem
dr(?dgV4DpBWYT>Yxr9X_)K~f0a9T)BAU_bPjq7%hWC7%?Qv2LauA9|5_O^PNm3=JM0Jj@KKQk6O
=`(?bW4Dq~(*N=FeI4MJf<j{7ift4n>93^#PNSV#;@xkpvv4(6VP-R2d>%l=P)rS}g{-$KPQo6^7
4)5Cw?d)MZu^|`WuahPtG4V2dYKKe~wUd{B34G``hTbTHsvk<@;?8bN2wucNQXshFQ&<i*3u^prD
?ZZ)?h?Px(n}xI{o+6X$8(<>uAhGX`~8<#x+@@ux_*hk@A~~0MX_{uAqIeaB?%w>2z(VfO#F3m^H
5Q6q$^(oCgkg6B%efr<A?5}PlC?abYnmkmOd@uxFlFU4-$CL(oJ}g!0p7}aV3r){O#OmZzUM7faU
9JiuMJ3CvXFtJ6ey@+hXp?qk)rfA)<E|uzmX)n@*Nj`s$kf+kJtX^uQ&*y(ysoNY`(I+`rWWzt#1
VkmWe?>uuHgw)rYffOPbYw|{x1e#wJR>%Tp&_3qOjMBGad^S6HF7HBLF_@jPb_GDxWJkj)MBhq=$
+pBqh`!|U3;E!s5dwpeJM{}RQ!(X?)^@KlgVw--lTo0W5B~tJ<^m?(ozFgOveyRKC!V~1AKhW0^@
GbE9e9YsENKV(MY1-zenea_Gd$6yu5)Kr8Ruy7x!ISg+R)6}qrllWbDc}-!<u6;s`@_%gp3i(+s?
FV^X<i*LW0xSsH}r*Y^N9xhaBTtjHLC1sT*X5&{kYzQ0}r259}+>NUi|QMTvFkI!1lU8Q&fNY4PD
1gSMq@eO#duA5xQv9T7EcTpicbs)WA`b7HDb|9PaLbf3A3)G;xc)R*Q^V1GraVYzGSP&d9GOTLWK
-y4spr=jX4fs|nQ9w${}&!F|H2^-l8o@K1PsG$OM4)6_3oQ`<0ctwtO$kQ9>)AW=Aa1aKh>HxQl_
Gl<!Skso|G)Ln9u5~h0=qZJ`miW1d^Ypps@ZEr2h2e+mGOHd==&owMZH(avKdp4~9GmSuY7;f`>^
{ERF3ZNEX4&aVFA0KK*CJKxf0DKCcerV%HMuxQz)K??J*aHorYq(9T8KW*g2_Imn2LP5)3UyXnR~
x9XckU#jfc6YUFpC_1h9E%;#(%@VVX6^V$o5Wd-EvqzY~Q|ye-07GUV)V<8qV6Z-x=-_1qpO85m_
CO9W*f9b+yS3Ru~z<oT$UNh{GjeI4)LTQW#>T3OGccx==7B6vV<z2DxGCloVahh>aa|JlX92jx5Y
Em2?-#2apPna52j`Ju!lrAoM3d>%g$qvDgx*hp5aEMMpsl!)gyqmcRb><)>_@6OJ4?9nbinM+fY3
)b(@!o;-*E$Hqym4AU%nMqf(xO#2uHBrqn*+(-PQRwCQHe=#t{d>=_U$;tzxHUXw=a9qK#Q-HCs5
!oV~ZDeGx&?*4K8T9*v``0n$ikPIHgj>F)&BDy0o>)E`Oqx^ykn7(mjlq^BIvX>e5M2!BLCFr1=(
LMas7L&ZWNOw%0AUPsucLbH-<_RFFcH&~`p-uS)7^Hpr-_$K4A&>^M;vHa?V|v2=1ioT7Slw8$<c
iSEvff+%ZLa1LE<RRBB(w8*naQrYlPPQ#tR=5joY)ZAsilt4HxRe8g?n0KW9IJmO3m)kr7Z)LE}|
?hNOWN=oC@R#93Q(l-P?xK(mkiZtR_R<OTQ~;lo&Pv4v}G#Yer>e2@4SQ%haUHMRFNc+E~n5;tDg
(H6zu1ywCm9$<!Y0w123y0>$akZ~j*x8^#-mVKq}b`!wCfQDqxo{BBuwJVnay8PNrkzJvh8m;DzF
rJR)t^qPawViJvmI}<d-0xTAe@f>4r}y^bZ@A;S8~HbUUgp23T3F2oZJKUbc7P2cedNCJjjw#^OH
dQHv|L?U3KjC2HS#*1S@ye}yvD>m(LUAk(~Y!|qb=Tt5bA@3EBu`oYL0=I&!Y!}x9)hRr6qz1TF$
gL5}qw6izBc{IFss;m8kE$dkj{cV`p!JfE2u^=ggU$tV`jM=W>ED^r;VMsDFx7?1Kfo+NdPfMt<$
uZMz|0<oRb|Nr-nCdYx}9t-o_Or@ZVds8fT)L5O6JkDomYaW<Yh_1f30vqh{<^l@*a0(0h?YRG+%
09&Y6AU*=wix!*gA);)lXsX!!y9;pfU+NzIjs6{h?<?60p!xauE@*O!?0oGLetzsQ++u?XO-%dGt
)1@M?uXL|puvCzzhQYuR$-*m@EHf#nLYWW^)>StTuMS;T=vCf$G-aG`oF$><(w5QyS9Gu;V-(sxc
jcVtm7`CyV&lOT3WjS&N{z2h8xfUTlcyCBhRRCKKgg~Lm|<f+tJaZXQHxRL4!v2vhycaT-r0LXJ@
p$QvKLp{O#NFDU<KO#$&darL7rb!=fTRNITU|{D5kMD?j?tYo}C~ZKM6!_Sx6gJdn@CQ+9mk&Mg%
c+7P~K_-eIB#TuGgXd>jmJIFrwbAFQ>q=AI$*QuJ{;5d4<LV=7=^}-l51JzXY%G_K-T~rhB24&>T
{6p-}Qd8``|CHZK!r8Yka4dnNFFSssdu~vB<+Xu*bwo_T%%%!B(P97dBlC%%#E?BVs4DH@r;BwyU
#;pC$uc)WID%rxP0M5@&<>S;j-vt@8l3z2(fQ+NSI<9s{aILg^?b4q#C8P0sdj*Qh|$lsvHX9RKi
7NB%hWzH{{pMK`S!08j<s~_0#zqHr~|2+`K+yX&c1VY>^s>-J)e0^cniOGQFE0A5-N^e83D0wHFN
S_|G!qS|7C~RMe6V3*KJb4x@gfJ<&r>aN<*pe!Cm$LgJN~!L-)5RflXbd_%4}h&nu2MQ^8Wz{{Ko
jI^NUnc9@Qq&3#mG6e+d%asKZuSV6G&{iF`<MctnIUlYtpIEQ3LI?*w9I#g+MCun2Zta!*8EP_hr
fV;<vUk>nO_aM$ryJ^P>5OUvO8p~g4b&cw|nCG9NaEBS97)lPNu^1Ica9jm@`};xpg?WGqyx`WU!
MJlZKItkfC3jFY#E?Sfq;4DZdU3tDzh6RN<I!(2mmxQ9X`4PBf)_ivs4%FOpooflgTW!OLo^}DAo
<N=G3J7xfC_LGuBT$Wkg(!@l?haKPavSbKNSqb-h6ZS?%i*q0*X{YdEX#{J;e<T#c?i@d4e1}7s`
rCggql51>+43aitQRfsa>zJl;==xEaW_zi{0-2G1D;2b4Tc`?=%xJ}`p$_ckk<DUd_?8*bcN*&t+
5vq)Cfp$X4fKbX&y)*|emO1i12gp+m(X8;xN6HYY69Oei7OarE5Sj&K~*t~hO1GCD6REiP08~l$+
c6+h7K~U2>fHk^fwxrJcAM<E0pouXxAUB7#;Jh7}G&caPZsw!G;G+Uq4vD6Dz1rr@Uhigbg*9Sb3
zI`muBUbeAEjHBe{Um&Z0HDsbbijXeJxFa*g9=*cvkR~%)vR7n+fRk-YouVdwXS{%>`<*y^r<w-U
<-5RBtch;0TE5>HV2ZBf+U9QV#p6y}e<p7sD>wb88R^5Z^YRk7^Mhs`mnaMXPM+?TrD%XmdK;umc
v5gyn=m;vJ3u)dO%O4;bB|AY(&@4cY$Q@MDjGq-;rV7y@a2fED|DJ)eBl<9XNPDXZ}}ptkCA4SrC
rH9XefU9vgMD(Gzw+A+W9)mQ)P#}MsRR97z^QJ@nz=#Ozgqj|l18}KN+z(<<d+xzOPuX--W&!bdM
)PixL$m<~@jZ63XyoDgvJzjn<KJea;P!UO{F+k_JCQ+8*f=XlZrBcnS?!Mq+gBN^vP!Wawy_JB-M
>A>hdY@e4Z8^NeOA56mc!o>(uhpjfG4SXC`@OkFk)CA%<Fa{9ddWT%8n<}8(`vk%Q6Z!ps}+W_D7
Q7L)!}FfU~o1|axDeTR0rZq%e=$SBZ$Dqgx{=MExJUGm{*GNI}j#t@o0sBzt?JGyk}jF=(l)ZZ*4
yw#@?v3&c+(m)+@Dw2CTMFZrl9o`a3VhRP*!b{}ys)Mr(``9C)T$I>t=l(wU{!Oj8Tp9|BOO7CIZ
U&SG~8h@F!zE|-f16idyjfi1^1Znuk&iAc}AjO045kn3X=^XAQ)8k+jVo^zl6G>Cq5-k?EY9m0bJ
<_)6kj^tm~81-Wxn^#kVnd~?Ad|K0LLY(PpQ!fc!a><k98u1u44)J)qr>4|FR|{!^6U@8rpj!+Ma
q3=5=sx`1%hbVTD3PmlI%Ic+u)2L#wx?vvD=f@dhz?F0cW{Zg2GvkKZ{FNlSIwF`@6+c#U3{qc)9
0jeiU4y1_(uQBFXu~)QKMv@6YJCGR4mIV0)FoqxEe3C8ieZHC_0xud<4;NK(&0*nvMnNYj!-tS*o
Z`HX=u6=QoUsN{w?>bBu7t7$7bufMPg|{uIf~b605Ar-4PiM=J>8@#U?TO&UMVb7A^``h^t0@-&L
zHv^1KdqRSjGcW(}<<YJ-R78ZBwXQI2M2I?#;pKF9DaOmLmSx=1BF@>GTWe%TvmMBaa7}~Y#JII;
2+w|9#A-1g-mDDV#_tV<X!N&c`TDOw7x0zee?_{`kBYF@kjqNhB5)3Kbp=VyF55<8u1rTq7gBEr)
F=_>0ZokW@!}RF?V{D$%6cRY3!bf^uPj^kg!L6ulUdMJlI$Yg(RR!eMlln%S)P150aUo?e7g~;xK
=YNqV2aWFWuF0In3(DLXWSE)UWu)=h1ohpUYFgt0kpRL7k3rEnT{F_3CO;u+AevSsQF{ELcHV+Lx
f$vN1EK=VCI$x$D4N>3wZfD~+sL_4N%K#Gr*dGx|t7XMD0uO>+X&KQpLS$nk<d3^fCEbJtX0J)ok
Z0=Tt6XD0caPIGV6z+YS9?4+ifP*?e~M9@hB7~S2~AvP<}XF)NQx2XXfX^-^SN`(bG5tTk4D|7uE
%5pyA-g~I}uE31i1#>hQsKLU5N;2&;z|j!zs$xl|s|%Euv61$9?H!^#fhyF)%!h}wQ5fl22Ne{tX
HiPjEOsHc&zdDAmV&p)<rY>`BRPRtthN{)46*4(is1S;Je(hf(IDjLqW=3+{0xyVi1vJTB75!}mi
d)Rq}n}i9>vHOiAvbgsrn=i>y0<gtMr!;JGiJI#B6u{%IVWJ?dp0UfNax1tP^o*%XYPVW81dfB`_
Jjk6wV0qNw;M3iXUu1XvTA)&M<$c;;O^Sx7xha0)cl&=sLs$9k7q%ZTS&bmIcyjw=@9MY=cx7g)S
lm60M!F~wb4T1s6FP>w?dxn_Dig5bJs_wERkK+`!xg<TM~jugw?Zi!%pg0PQ6OQc;E%q&g1?aNd@
Ks&uyQK=R3L6$<o*G%_#yt*Op?OOQOLS1q}x}Ox_X*(~-BY+CmKzZ;#_C)#WmzH9siL>R9Sz3C<R
JcEXi7p4njzOoFk=_a5Immq&2ot+TMqo)3X@OCyk%(*!t$gvt2OqrYCcHKw_t==V%ms<r;S!bAy_
CSMg-+P>K0nvC>GhNvBt!6<6@fj^il)a*5b*-)*oRT;Lql)1u3x=+jq3C#{Vu~B0zBiy2`sV#u)5
vOW-@KC9EYq9Jb43o8Gr{~y|5$@422RInw_o;?PBkC_uZj-S`DMJraby+XM?807;)SMul&%mWlNW
$pPnT&8`YTvKPJlsqyd~v+?R?Oa)e(!m$Tit=G6cFi)Y)pB(PvXLb{)4k^HmrG|aWfj{UCZ=-6-C
L(6Qcy6lb8GH#_(k{yNf6K)A&z-L&B{L6TyhjDkF?woiF!fxT3@C(j&<PsWaN6h_#oKO^W%)|&Pf
N%P2rBoJ0T(vX{TWx(lZei^lfl2oSQG4Eg;e{83(wbJF=4-F5J#hkt?u0_1!D~CBWG*m)RVWl@Cj
`oahypJI`PJb44c#2|V=%PcvnL)ucdi3kZSV|gF8#8lhM~JJU(DxS+}2JEh&{>V%SX@y@}VbW-3Q
usUy(prtM|DG<Bgd!r%rw6op*YB@k}lWa``A??Qx7NOb?Cd(7y%&qTNPl?*t6D?0iC2XCPDypW5$
wV@Dg<6sLeM!pABAbt9qIc?<@L2x`x25Js*Ga(C&a%dDv`HinPj3o0n^vMj_rFVjnxqL%e5_=U`v
pHxdh(N18*MXBD)fvG@@kp7H`MyBlC3DHs6ML=4QSZ!#X=yewtG9<^b+sD^U==*8}P$5>J7f1=O_
rxKU$Rdo?z!`{xckMF1bjxaJH&eZk_DZmDLh&llNQ!pu+}XCXzcZ}*-M0M{RF(<Yw=OcVvY&~Bcj
AFWBH@Y%s2QU2I0e^R^qHVjiD+V3%9RLDSPdy41A9E90_+F)#)h@rh{8)b2=H8d)+#G2f&3mR3b*
dvyH{y0`H(9_pBr=UMKYgSP_aNY)DodGMXUWYpF&ahL@J!|iMzoWsu1@Y(BKig0DB@LZe&lG<G~n
`S_1%%2y*2(AZp6ErwDmfR{A3}!bH)+dxQm5t7nI&yGv<}ycEi5O?G_UYgXP3HT<P+*VL&~F{rFr
>T<axTh%(hhV*=HphO^<ZQD>FVS7RK$;;JJdNnX!B3tiVakn#~UaY(4Tt3H*-r6KKjK6;6+Ln4`v
2E?$yPv%4$z6|sMWp966TL7H()G|<WVCkWiq9_l$uEAgY}wbe%iexFhc7t$(wmq4?sqck`U=*7re
8j7#hpZ?Kzh5DJ%$!KZTjVI7HkE*2X@Wz)GS@L4CAsEG;7bC>2o+7d3;x7_qMw|+U{+4J-!y-pxx
W<+;;ab9;?~*jfNUFR1i3?z-WtOxvzbV{kil<uK)hd+vDTa)l+aNX4|*&<A!?B>Q}D#+ArAWU+d;
DEQFCZFe$X_I5OviVhX=zF5WVQ7#%@ROOT&HPcVq-90;1-mZ!MI1E5i_r=^7<SiQk5L3M<0o7vJ*
2yJohLnv-$sK*S-y-3>QxggAgBU7b|;i=_udEW>I-@uRgdV_L14gySqkyRXA1v~acC@w)<$}M4**
SXR16v1o7%byoQGe?AZ3SmghtAd>%zY6epy$nLk7OxZHMz>W6M09Tp=9?3@oeu<dDDGmYdr}zUdO
QLAPYQ(`2;nJW1zgM%bJ${53j*Y#oA>)Xj2Do&ER}P)n5D6TQ$2Dw=H0lB)xbzW1h_o1kx;KkvSm
2<Vx+!V>&(;1xe#gvOK=RM6i?x*Tr4WY=M<lLcnTqSa=~KOzgJyUSy<(6kK4^hI60u$D)(4!x4MS
MsgfvndCJw*V*D;CM}XVS+r9d?F5!zd+jwphKwFHB?yLW<w6sFoboJa$Lcw0@HW>J0L;r97j_=(_
xK!N@uEzsz_rsRkeAs<#m*sZ7^wOO?d-_3t6v(dn)eV5Yf7oq2?>;g6YK8|6T>X;!PUBL;c+LPiE
DVIoZhUb=SevQ^pEKOMd<KLm#jk0$`x9GdBgd~AMj3!v{n5%Bzx5Icax}<i_}p6&=@Tzqz0d&m>T
^3c8ODLxIwpz6u}zycQA-rm4(v1x-*d**t#wW7*Td4P+>L0Pj7xXuvyIuaAJ&bT!KbzGmD=d0hQ%
4fXksBd;gy;jGmM?1n~W)=Nbb3Z^|xV_^jrMi28_+NuRg~ZO|;VrAP%a-*fbh6Htoddlo9nG!L%v
0(`W2#A|P%6*u}v4WkRDtvnY&i>}{AL{SuLEj4hw@8Jltx4YB4TRpYsx#w(9*G9WpOpMtcg`sLgD
8~ujQ7;P2lo<wr30pk@^;473bt3S8{{leQ1>JPrHyT{P;AiecD`k{7Gg4V$3rH#g=S^tAG?ck4Cj
GOQonyL9tWQge-m`iM5v`QlY3TeM9IMYWXH~q?OzF>uq6~gvh4p)>W36BPY68>w;=W++i8AveX?H
IZET^$T8F8)X{(!dkgj=Ng%>kJr%y90^=ax@gXw*9!FCLCs=u~5T|k-fPIUyknPX8%n)_x!qe=0`
vPVL*R~<`xM2nB_1I{CIo$!q!$y0tnNK2MsO5%;Mrlj7@y>h7nlUN>e*j5~{o$=63||ZQgYHG}Nr
mojYfrK7D$zar$(t<K(;Z^y%E(@>~v=vwhZSkgPnxm^ekqX-wNT!3nZ6cRJT^pEeA;|IwIz?%H#w
&;1^#V~aJrA7hvth$3C5v(1QnKyK?leZW5VMEt<H_&FH_^2+JcwPo2XyvyNKo`X|xKX{w^alPOEJ
!Hbl<+&YDVPo28p3Y{Q;iPN!+s{GS9iM62w_v1ntDWz^wLjPYDDd_2NDhwF{SY5^*<b(rdoBfq={
43(MKv6h)wrCoztTRKGGphtfg|j$AZNMzGJKGXso0b*y-eqqXsJtAAEZmHsivbf(ybaHICmNDLJ~
DpTuH)fkfEh5aa%5(9Mh6u2vl&S0$Ij+i1C3xP;%7BJ_L6q9s3#%D{I8EY$`P-lELRBgG)nl!W%u
3JBs0Q&O=hRAV{$-m)n9SZK{+F@;aO{s?@ra#3Z@wO>V0OrynVmd?qD|o6cVdSW{(SR0BPnRwrTv
MR8Y5A(d81my50<Ms*=*DuZs4akg`F5kq+plq*xH?)%(L7(Z}0=&R&-Nr;I}GHFjfs1boLx_H5Xa
HUV$Nwx5FYT;_wiWF$kCvR^uHFXkZYG9q2*iJ2E0rHE8s`4=E<bnrpuuv1F)2b?<Z4-W)glr=^HG
|;E^-zm3PHyfs--YGHYnZkHLaHL8n93s@M!x?}Cruam&EZ`vJ3O+bcnB9BatNi@$dPDF^hiAhyK(
w)KF0b#FQhzAG|VfN3KZh5nP;6YvSy2GkVW7v^X%9-0Kra~Yc?*ozN;?>1Nj>3H62RN*T!H>Vq2$
*j=hdEm?A(OY9pqbW@DjZYYkm~bZZ<`l}2dHx|godBo#tIAgCHF>&Uc5_DTT5U2j-FF&}GqxMA|7
ACZiupS`I@<4o!UQ~@5PCXmshyqoiiP7?=bc7y<%7L<A;U?w)szK#;me1hI;^hu(SEa#eIHq9;IF
?&jvQ^F*<LTg^5a#e~{1c)w5eGDxKyL*i>tKQ@T$r#pFw>$vkywni@3D-=>Vz^e4FulR`peonY^N
}VUy3QZ!?{m1cP*3=6uz>gTaZ)YcTe@7FX~D^UiZ+i0*Jn}nT*DGR0KJ<Py27d#jSim7QWsgGHCO
#gHr>j|rXPpIR<mj)EV4^Kpn5-`$}j&o@M%zSm!r8z))}hQ_$s=AqpFVc6PIX(#*5L&#5G+QqxA@
U<wAN341VbDZt&GdQE-r#)?IH(XMi$gphJW^d^Ce+u$!?~+<oWQVF_kDF6`K@udKM2e#bsgB#ZyC
X4LG-NXOu6z=4pbEJx#@*B#MkKL>aPd{#ED3EfMPHuB+T3UvtX^(-MhJ<*I<lc;)4s2z<=qAD;>g
<`wbkjSen!vJ3E7yURhoJGYjb1cb|EuQS)yNKn5`CdKDbOevj6aYcw2TaSXunA^;=`rgV3t=pmx8
J02-~qQw&O&&|VvYmA58`Cb^@nSgHfW|lIImi<t!E1a;ky3fOLzgbrOWQzWwjXm5Y7WhwWj(H4Iq
mx*3~*#Y`4--m>GgxeT|JA^?R-R4WRdu&wZt#6rGBJex4&CDsIeNw*1T1YTf#K{V%>{-Q)h&@?{}
RRgF@*W?JpKwLwQOfldN1*Zpqti=TD<6j*m|>v#G)R1aDDz%lD}vt!^k>vh*w>vhllII~U~Al<g^
)R%o0PCu5RL&c)AfBg-qaxrX1H7x%w#Jh!6azArl^JNHW)$7))`Z1~oM7I=`7FH1VSdn$T@rjW23
H|z;tk3G!m-S^|{Bo)F5)w2*FHzEUZtJX@ZRM0~@Ar&D_~k#fw&HoU=#f`n`I5C5BV+6JD}HaC@L
<jjct_2ER!z6|=v4N*i*5;7HyPGv4e5;07kpN~=~!vVDs{0QzhFI}Q{sq6G_eAdstHD<G;P%m2rl
SSlH)x=(<E(tRJ}X`F?ozE!Plc0Q&(Gc#!_T<ll3kA9!yq{(K^H0AQcZN>kMh(nULYy#NF#|>nUu
5C#>T-2=gLqQC~MxTu88%A61mZ#pO2{H=qax2Mr;;)VhgZ-J5PE1gEvepuHoITS*sBpZ^RWt7h`W
Hq?h!4oF_lmzU*|7ce5gB}MH8b>O5@8_Lw#N(;3y68N&thP122y2tp|y=?vXF09nQH?Lh9U=SD-5
&rO0cEQ_GNA=*bhji81=*#60e*JppfoEHo)$7Jn&pyM~>veYg#_#*ARd}^^ykRv)>g{*%wyb6QnX
X&VDNrpouapQ5Oh<FqLBVAU37xHrN;I$5A|iT5-gXF_-~sbY<T-?JAJLd?MSVg2*+va1e!KV_qI$
dZ&ieCXe3&5^vToGnyA#sKtc@<d<jc`~5XSW=BSFETW`z-?zKj(R(wA@ilr>ZTE66=Ip0eK2KWll
65JWCzOAOy3AJvC34)`=jGwf)KDfh0By!bNO8JB_LaswZ=<)^H(`uJx+XzjdC=mGeJ7;{_qQQ7w!
kjq1dQ6u9-4l|ZvpoEIM$tpD%Zy81#+Q(U6{60CACR>jh@h(+*cg9#c>D%#1x7yEebUiMP8rKvd9
yC=hd>KP*f@t0$3wntMOzZplJ>N%r*+W70U<{|RDoWkbHH1tQ7jFYUx<5mLb<7?mp&X@#y9Va1`u
A@IUnJYIansEq))m5*8*A<%HDC<2@(2W*9a6%4l0_-yCgdzYT<TWeVs>wnvRt$A`&Ejr_%2<Q?Qi
t+-^i0ZMzk4)a^tvGu4zuGFL$e}7?$4PM8e?~=rgPrirE}rFeYt1md9_spi@J^Q1b;mc$|A)pdJH
z#K5me;ucL@#ce9iL^?>pP*-tfQoI)=-%0no8OyLPFUHRFhyaGVO_w7iXPytejLBM;dz~|NE5`qD
f0ZkjFgEW*440&_*O2o7!YycAP{R}e3bSHID2Tw8>g46aRd5QuV3sf?iH$3PiK~9gbA{Z5YI4dso
u#n+e6?}(QT)nYP{~iVUhpx@DGIii;;I+FnW|n@wh-)63H6Bx(<c?ZNJ3RUAC+yD_I)d$&$4FdCD
(P$uu6=8Hlt()E|ttEffrVZyA94&?pYSNkgO6t(5dmL{5r(+;6|eazpj!1cjcNBsR?0W?3vn(MMw
%P++Do+e5{fgvltjC3GBsQa?`j)hWd62fv7sw2wKS^B;&^I9%lIf!WZGLp-vDKF$G-v8Gdc}Eo1_
KKx8g$4EP~##K#D4UvIu-1~|2ipWSYC$pEfI|3kjyy8I7Ie)zKzt4+_Bp!{tpaXzK>mmom{SFY3B
kODgBHoc_lhX`XGb%7ua1_g+KUzdcJw3T!r=!f|kCAZJ$V(J*n<aHdme>ejNCAh@j5Akd3qChzV%
88tr%H@BCv2GiFUFzrVE6Wme%lHH0@>jx(I6xucZIjihQLs{mq>?q9T!xv;%W{rp_O{Np6E#XSm~
KHnC~#PVZPw3>8Ew%r|BMno3;o41dN_v5q}r`!-QO2&n^7V~#N$E|m48r=Q1@4MARJe+;WE_aR21
Cb4DTRZG8<<Q|J$#l&f1_Vf&*gID&xU!nwv@Pc>1VXSU^E0YKzLO8HT#sg;VL<!)Op}Cgu9v?Ii)
O+2F+}VRFszT8vtaI=m|}D%EG9i9$Toh~|2%q$}KphGdoL{*oE={L?%9VRp3vv%F+G)6?{Rj(1Ab
fnEZK1RX3}C6#4?lI__XqG-5eFswl<(Ps6x$@2^h^;70WGx9+C^TTY6F9;*`LU-jfsD5<!{TeS0&
nVHXe&-@GDuJ~ZZYb~90_CkI(G~)^lIu|X>(GES{W0dJNtNI%&tgMVL&<_Ro$H5nmmZc_vnHey>G
SZu)`w1#VT{r1%DLgSn%=N>2cyhlFW+yZv{^ZLoT_9EEnvIux$oYuUshq+vjGhS9ac)F(*aR=1h~
5Qa_KPvX9k83aekC@6Sj(ZKH^%3Mfr8Eqn%CUB3UR-gR&^7?#DKE;T5w;p`0ZW3iQOXm%LA=%n}(
3vQV3N!3o!WWJC}jBFHfmTE`5T@rTJ&fSPXofSic?-BzHx#)x}ektF>g%Y(&Q;-Wb-iW-Hb{k}O#
RkjfhNj5?sOBbt1L^jH8V%<7aDK@HXNB=WQS8eU~oRu;9HqR;9uk&nlikSP*>Hi<?7iC~hqNmT2j
nz3GnII+)IDTiED@Q7N*N1B!(mE1O>sZ__?lcz_?V|06EyAZ^kTf#z<_WtU0PA^Rz5&Ee(4dr%fd
ZedAT3{T$=UqL^Q!ZQ=7m9K?Bckw4~(mlbpaU&CLNF*hE#;{q13NpCShN5A0eM%+T4}TqI!zi=2%
0e;kW|u5Z|)d4SVOpOb9FKN#>TyVl6U8Z7XYoz^Z@%1DX}=v|5N|p24hKW|xD4L6&l5#N$;=3j$M
;*Huja<hY&v!pgfMd+cRDVF=AlT@#=W>P*w7WA)4!H+A5^!U|yIfyW<*G0`)Rq1VUquEZpryXNy{
JY1kP+rjV!#*aO1ktB>u4BtnZ_k`b@x&WBSk!p35ay4C1TuaCc47Jb&g`io0IR*3V($dQnfLmt2u
zuLYGO06HD?AJ|EzeOrBP@e|2mXU3I?=PqKR~DHYN)|Ve*+QmFtV#E66=kZ)~;Q-sI3032*_fdt?
%ftA6r@zgN4#hrS*9PTn?+@05Llv&CqjD?&hOmWAt2gv9#;3^*KGTnGt(6x-6NC7A;x;akHe_QH(
pJ_F4^s`>+4x7kgBsnA(Br&|Uf}7OZL41Dgf~OKDHxI)4=FuTCt2rBq#ieXwNFB7iz&Mmkh9&Tl=
f9Z@hpML>mFSGQ*SvR|lMs<1Ms-~Xd&A3Jhn3;C|1>auuMfi*_XVh0Nsfztx!5rpBHJal1KZ`&6Z
IEZqR%REr^B8SE8Fj?Un?*oN>vSSE#A#26VpjeFmf{A2i7?g0Z^9u;HJKd3Cr$Pq@>w43AN!YBYS
P;f5B5f<cJqOZ_YOQCUX?_Nl9((wR{3TfU#H!UZYfxfXb2aoQNJwXkh3TIC2>=8I6b4W5s;m6!HG
Iz_lLlrKi8=!|c-*&<(66IwIHM5dgj`C&r(tq8#k~IdtT48<cfbu8mUQC~^|gD?o?5f!wd1gYQV$
u7<MDHmByCb$4gKf-`K5n;>DY-AuQDx&hyqf-K1`QF)WnE-erO<BtWcf%bvz85!<Y*$?7+@|320>
me(i}i@<>E>x9olsib>@2y%Q_{YU#3{?1IfLEm^AWsoU;!nD0}};`84$RoJc$<^NpZRbzE01U1aL
)Zlu^L|I>a=_M>QGjfMLl4XfmC+KzL5pR58!^Q{b(FU?Ha*xpeGqQ5`?&I|<#3dB$4k#`vHm~%Jo
^ZGy&7~hr7|jetgRxW_`P|@(P7{>KU6HMKp+den3>pbKW_Q5$jS~H2*RGb9yI0;#v*?<dd+y;^#-
T-#7H3W>u3M3DWF2Hx-92Rr9F)OEh?i4+%=i@W<p`Pri&W(!m<Sq@Dty+d0@6E{3@Zn9@VR{Ro6X
y{33M!N*`&-UDv&#2-Lf)tjI98E<zZ;8Oj;GO<)JI8_mxz%6Ti^zimI2n3${Fwwg^4n3<iknA0GY
wrFAe0T(f31I+us!5xVio$he`&l5(NHI`QfNd;2aJld8hGM@K)y_GecIBVvHIb}dPxM)q?cl9h%V
1s_c~e8)o%nN>myufe#dqJq!4L#T2JjCzXrs+gMa{WRGH<RtuK9>0rk$bdO`?i`z@;9M2+rK_lD&
twzBLPrRqLNG*jb#-)%*pn()9cG1=Cpyv&6v})D?`YZ63iBzNUOjXb-b+(;{3D)h0^q5;Ud?Ao;b
ea_uYiHQ(xslWQUsSwEbvit6s83g6)I>#RdijisKC=JDOuFfl@$=Xj&{XvCQYY{Ef$=L8IcHYTt3
^8&+G^4fk633qB0)Na3GgeG<s;tnO~plOrfX8DiDq8z|9j)@MVcAdd6&)2C}%LqpJ(!Mt_?aptZM
WRk43FwhSN%{NDK{jh6FH7m8B-wS3mf2+cu@D?dy+gM2vbyVt_(HF7tt&Out#1@uoCb!A|jN|Fq*
M*H5z4eQns0QaXmzQ31dVDyM>XP@W_rxenw39}E_otRo%`*3@7-MY1W4fDeDR+5*8GJ>+hwQFG4P
nN+%^k_hkA%hnVM6Xb<2NBKi<ONY9nE5o-X;l)+v02foG5|!-QrC8OwAoIx8_p!6`#}Tqo3ZrZE<
(R9OQjTJm5exHEQjWJzO(wm`I*b5sFQ%0e0~%#oN{mlTCRsEdU7M%0j%N-R#&1e(sFgERD&0JE+y
1b7(h|ZfXd~AW-39B9IB`#qszZIVNX}sz_LY#0m<;ZtQQWTy%aJK6JRw{dNSBknjAEI3=Yd4sT+?
1X}dy+W0}R0z~?57g_R63u7WrXSykyZQoS?P7oZ@9z?M8@UUlJA<z^W*%7;84wwWK7B#B5SMYvYB
vv5&x-)7;3!z5jew5}mEKm6T1Z}#`U>49fj38AEdlTP8$_vV{%oZ&LViY|)Ia1Z|&t`MM#`s4VU6
u+FD3)v*0r=|}MfmeV?S^`V;7Dy9_&dazM4e&A`s&0GgHn`~Bw)M8R;<vr^7LJPnE0%PE<MG=D25
ytxil?weG?kF65Q)46@wX(>ZEp?4Z{v30E$o=;;Pz%GQhe~Xfq4Iv_*-v5T*Mye@5e1$pBfmTzu`
n$afHFW581(P$%!@)A9!nu`?lMN)>X(7(Gc_&gzI+?OhGi>hxqOR#3P%6liF>PKGTdNyMe7N4bCX
<;Q45Sw{2wsfUS;9wj%yp{mggkz@Sr6<b`6EamIOTK=MNV@wc8Da4@?{kTy_`Z<DaC4BtxVF)Ln*
`gSAvr?!%BLp`%ULu6d#6T8~ERPOA{1`E%zjA&}ET<7+=s~c14n(XEk-o5Yco`qd3ovPgDuX!?+*
0O`O(Yer0Y_A&%<jVURmZYNT^givM-<`TSJ(xP4YHZ2Qnxmz)j`X_h+;YTOp9_=^t<s)Mty?m<qW
8^r0iBvor5jeIv#E5-yOewYxu(@X!4ItFmF$x%(y4dfO|@W$v(2kg+}ExU(E7QISGg3|)9K?Y0EE
9;j<Zu&q-4Je!F2%A&t+4Gmy#r45RuH(66ONgSEM92CbE8Yj=5FdU71RU8`I5NOX}`$HXTj1Xe~8
;-fZ{wx?E>qbsb0p{7)_+`2RjoD?FLr45Ec}%MzY>?;cDi*VVNKP#f!eI_t7EhqsRZAc~s%!T2rx
=~zo@aK(*FmuQ12|K@CCZfNz~^+Q85b9J>XX*cek2C9N7NNe-h*puLthkG3e3;eZn14G2-w>w*F4
}1T1e97_DX7Bh9#*U|-Jbp{sdpMo$otAC^5kZc81?3<#XzfdnJ^P!#Z1L_J8-Espjy-$JODnw72A
_n?n>#93m(Lv%mV&w2eSbbaWmnei9=~P$<4>hw5Hh%A9FQXE+L{6*z<O34JPMvlk0TO-#;3>@d~#
`2aF!eeBy3=ubb9;;w><mo*yfMl@`Go8ke)In{nRb#<CW{c`cRiUxjr|vurd8F&)zb=Z~WQuKmW~
?@c5KJPmjO8<n{5_@4RJvPS#(3GKYvwt-00N^eyAhdehG$uV=@XJoW5tPe$L`_2=VHJvBbQqPdUN
G1LhLiq>qywDG6Xl}n~PJ3jt{tC8N_w><l|<5T|S<~uhp%{DgW=AO*e!3HmPV>sLIO?P{rP5<q)w
;Vq{{+r{Qk?Y5Ac?*qzd<$Oe*j~^ol4M~>Ri?9Kr$ZT+OjJccS`pe=stns&wj4Q2kEf;OPE<x+R)
wX~b5yKahN>TE7?_%hl}=|1*H>gyNjcgqsWQ(%Ay%po%bO~sm2_eO$d;K>4EW3zvT0C}YSURwmCx
lbc6}R03Z)NWPz@Xzev)Aq$H^Zo@ehiY0fUJBaGhGTh+lQM4$-|e#{s!kX9lA=e&aKyT@4Hm5bKg
0K0$ijoEnOYsrz4Zp|8TRtY4miCky=;I5cXjroJp6X;b8L!}7tc;E)n41rg7FP$5QKBOS?T2c~&x
`ZZyQ&tXpov5oUdkQ~ERY=jub8MC7;f&aF|{<bKm4-I<+Yy^|PJ)Cu3!(nR0wG~1>9*Gn`0^@oFR
BT}&Ki0Qm476a8&j6lyc4MmNyW<$x{~>=e^$sojKkf_qN_>8Je_^SZOp2sb26=EYO88@p##i2l!8
pbh839<zWRr>g5a}PrjvpiB?J!9p;c5hbmlC)rUc<5ZT8vYNhXpGn(J(<`%psll65NVUd{u5?K0o
?)>g`mv8p@?xFZnDexkg`EeCZbm0E<CX57MGoKJgof2>YbKO+Z}`jqKaC>)6&E%a`AF@2L&z1jN2
8X#+wEGmLfs#CHQrXw4eTKEC<QwYRT?iUIS={iyI_&f7ZZK2?tA4g_O!A)fMR90koR_@sR%K$3De
fGi?ul|a$L9h6OlD#5>i*z~glHZ?VdXww2fB-B!Y8ye8YdSY;#>k+p*6Dk(vb2ig71d@x()S~UcB
5G@s0^PAP09?-rY;iQYbIX=In~!hy?2PhzNRPe!Hn4<p3C#M}-h6W@pHQYPzNdB1ui+2@fMC%!VC
M3PPk<~mh<17#*0oF55WWdcC}+S=rF;M#ZiH(%whCe`Iv9iZlKYWI*c`WP;o>eGEC`bNAlmbRv}S
;U^z@cJG13TQG;5#?SRHmpcd+<J%^p?@eC!s2`IL}HP*LTqPP4UjG*3QVjzZ6*7$;{g)Xto#RwyW
*)?a^P{rYdL{|X1-n3K|9@QN$0u>Kzt0M<xrp=c>QqYz;<4KU#Ofp7QZlnAr{t#*^vq(|LXw8g6M
5cmm~dt_1qjost$;Fwlgx-}~k@f^p!B`B||14`ot!I6+~0Dmc?bZbET!=pTN21TL?2qKAV;W<&qU
YKRi%!LbqI3HZd@-Sb~-JpJwXk6D-R3vQW2Aa#Ul~3b{+4ix!P%T27G2xgRF&`n)#lfQnt$-UACf
Tax_1LiCn`<jlsdI5UIWc>2Qp|Z+*+mY{RrS%MM|)HoyA<GhJ)~wq6q^RB?~@@Cq2c4vNjb)@B^`
I($#KIsE6~Eu#p7&IGaUdcW~89C=rmRVo?s355(zr-_^!RSBv^T^|B*)?iMF088AZ#fb~Gt_q|R=
}dPj(|x*_&_GO?zpQD^O5fvSY~XQVp)GI4PUQj&XemOPr2qZwSdu#jW^+)n?`ky;@~x^vCsD}Wgw
bt71fJR*KX!bnRm&XB<1ZSldh)O{_y&$LI#>5O?5A4b?Eu1$(e!(WCu@06Z1M1My+kUF={;P?{A4
nnsxZXs*R*$3r8#$5daghJmN6enHzf<Ur`jsPG^rJ6#rU;7213fu05Xnz`e4L%;#@SM5eHKU{Ruf
N_+ztb+!R*};p*ZNNHvM)AViwZWjY@ri3pyJ>P6>gY?OBLdUZE`vYJK@Vwf|47NT**A@Me-wW;Zy
$B*w{PBcK#W<qvwD@*HdjRG+D=}CpHj3!13616pg&6r-vPwfUF_-44G*lVhpO1YP9n-zfkXHG98g
<8~Wm5ExbQMOc#{=!3Q6H_-P>$q1pg~+wEiH?<{N3dJfJnKY3CfuLfNhN*)xiqzQLoB6*AFvM=wD
?xH&l_OMpAxS+np`c_VyD~oO%&dT5Leg!21WlY4~N+MzSi}kQEoyh@4FnfH39lfFY<>*Erti^r>C
Hhe<cNB{0JP;;PZq~VG=SD}<!fQl%R~C#mgF+k>Y3Ii;5-niX{L`0z@-_Yy1jLgcf(plZ!IX5LQh
wT8g;7M14$TVt)1n&}slP&kf?;ne9&J--lXnm+^91Z!@k*XL`){JpNrPtwp8$M&w_(*h!-P@6bdG
G#w?(p!CNpv0eGgc-qx4?n`{v5EWNQr7uaLh9D4?I4|K;cZ<>v+FmnpKgRmHlWFWtoz&~SG14>81
-(g9*CDF_UOEdMBRv<;up-~490otn%x5C;torq9^9{78msUVxA!+B4B%@gq$L5pYY3L!z4(@Vkv`
vi7dAF@WbyXwU348DXG+`%*qL2>;~WD-v*W<TwWvC3uU`whlPl$=^SH*}By&{T-PY=*$j6SiY1l`
m%GK<w|F*1xf^)dT{%S-4E}2_-g#2cnu8^yzxQUC*on9$4X2{o8qT+KQ&vlb+g$Aoe?JYYT+>^XH
7mc3O>=u><GqLk&*1^qBC}`fUcR$_2A<L+#x6xIbwn%o-&72Bd0vuE;EyI-1+3!;J4hgu$tUYcqC
b}j@ws|DMC4FPQoU?O#EXJI`2{W3l_+IJo&J~C-t>eUg!52np2|d{KFk@?R)F_f#+4T5L!}KPC4f
1d_dYf!xuY42WFupAp+@w%()vfVjZZInA8*&B?jLdd^i2>_=R9uiSQF&`^lI8>8~hMfFDrw<$PhW
BBxM9m2fsW=4G(=DZAQ`)e8q%RTf+Kn0Pr%k5Hy&gs)q)UeJTmJKrVz2+n7F^vIC~3)0|!IIda&6
4~)}IkN3HWq%|y`lZF6|NQ6KQ<HDI{n0$Rb`vzfpa)|Rj<*$byk+sQ0qe8oK6Z>*)4Vq3=G*WoRJ
2B%zXP*2A>`4koKI84z31oH7)J}PE0;>U!m5MoNahGXWbA&5GNS^g&<3@wdwBnC-{oK8|2p~i{A0
2C5e_DfBu?WG!_XM}Ls~*$9K=Nnd>L%PN{|JO6d~(BMLdOIRZzY;rhPPZG(`oa_rQ_aK4^i9%`-7
U7z73-y<?G*n=VW(to;nQR~OXR--S*cPYJIGyN@is7V-?aj;akizkD1o82+LY{b0^s7}UZ58j%Y*
NGf_ZfE)R)g{N`kz${}AUjh5ks~!nI5}rjepdb{D@ISL-*Iv7`VoxNuunF7}GW%c)Kxr-)43UZkK
q;c<4{$)|_X#*@iPomt*RS*A`SI`UyF(l47y(uo$F+h{T7)%#qwe7bhY1T`oB&}#ZGNoqF=GVwjQ
~%QWNySmL$}J`j&DBY=?!g_cB5gE!C-;*=-(Sd&2p(9A5djQcsV|g^A`r?Gp-Sf1D{!}acG+b*n&
f5j!$z?pa$99a}}jfLAEEQ$<s&JjgW8{_Aal06eZ}Z2=CchTw%|v;8ZNaw=M$j?gns{HOTPJ49+(
Ld=)W1+4;zx90!i!S$LRl$iTju+~qyODva;<8PM3;6c|Ooh?xHAqzZ9YAG8<p>mvhlyJuk!$0w#U
i$dvMLuHu(`8?&$Xt<jRfihu!bwKd4fk<@*kZZ_1B?14Z6`xBy=eReqZ5wvQ+hpg(8h)J2rJikrg
Tii*NDwA%|Gs^~k?P(uIM_tk{rmRq1MjPM<*HSK`}Pr^?1}B02R}l<u_v~zST+3+!k{7CzX})Lc;
k)1CWM$z#N*qVw~-C?31JsVHb=pB`@|suMU!xD86nYmh%w^vRb;hI4DA<2SN}E+7Ly6Nc?e7kad6
j?eibAH)a44t>riudcXKo;=a6?$(dc>-BnN07Z0<gkRAC8bn`i-NteZ#M2KObS&CN|iL)()=>VS(
+46=;wLqa^;+}zSkR^O+e2E9USE7gZh-}{Hb1fd?|ZW7TpH#b9v8gDxC)0UPY7(=umji%N^Py(V-
w>PmwgA|A5Z~ceF;h`hx!`qwULr*j{9X<>egTvcVEk(_P$coxbG8-W76Y=dsh{O||Nwo|jD+UY+v
n;P4+8%F;4<14?h(~#a#+T8O#IW0Z=+L1i#60u_(%C%t>t7EFoh`U7Or`}EUNS=b`qyOe9ZU{MH4
3+GoK@Hiw&G@UsFQ>eq%H>I1n4P}CfO6fjLXt9jU*q4B831sZl~0Ga_BI2ZY$}LXC_KpGBL<A@F$
fBaYxJRNy^>J6b9B_g@x6j;Kn)w6K8Y?Js$?Q;)$48)p3sDG3uU(<n{TyzWrVT<|7@v(t*HU0_^*
J`@CM96tdcfwZy$70oczdT3|17D#D#X!QbC2Ob)*N>=QIUykMEqKE~4mod7Y|Qc>2ycv@M9zuWI_
ZhpQ(B;Pz|ns2)P<oY>?2XD|ypTF7fpB9Kt#SZp@tNf+z{d1cGo8hhg%S-loH+uuKn))g$`}(3F1
@<)~jSdn8obYey^Lvj2p$wbN$Gy{fy?u>kjbILF%=#Lmy=DF+5B*KP6MjE}k0YfePkNs`4jKn!3+
mrypAUFt-8jSl$-2J2W`Kws_jr#VKko1A>wqJ4-^sqdzT?Mxtv>VkGziewckcM{LF;(&v?V9|n)~
{e$TdXh>+L(St*`Hdzwh_I{{8VK)^Xp-lhaR}Kw!47Z!^M?CWF85`;*&`Gu&*UM03C#>m^;pjR0-
)wrKuoUd4M*9QZuE<hK+R0hMnX0OibLdUoS~o7W4lJ~^rM!%;q90%^|Y-HfXD28zLZ;i<)=Y9et0
6KeDqgP_5SI%*1FGba!ze#B2}%i^gL?nR6!;(MnBnl^hkBcnORfoQGpFZ2bx$6K}NUa&=Yy=ADPV
(;d;blzX$4b1g=$q-QnG(5i-W!MbpLbRR3jYzK%MG=k$@%wG`wzLu@fY-d<FxfrK7NJ^L;;pM|t*
wP2OP#gEtXr~V2`+gF4nQ2ZTE7=!ENKd~1jtDoC<irho%b+JI)SL@uPp~tbA#Z+0s4;rXjyfEn4h
^q_&TIB2#f-7PynN@4{&*vwNX@VZMKmKX^pl1x#ehh$U_pquEwuW=@3a;b~8AAwc5tYMt@}#)W80
+#+uqje{G{yOZdH-ZlKdeYjCyJ58%O$Fq&i|<%t5APo)MRm%qRJ@9$ji{~Ix~|4vY8B_9qF8^wyj
OlgM|H29TG!Kzrta4jen|1mwqh2<a=8Ja<jmH2_gat<-j7c5g}%xWDUaoicxiBPReQsS)273U{#a
}FGSCcPt4Or2vk4z<89j4=s#{(yl%-Rxp&ifHuAqzs8-%11q5Rpa!(VXc|DrIf@nR)d|YDaoW<LW
zjA(3HT16^<?lucqn^m$(Z1prikiMR6nrwH(<7siZ6B+9+?nTv^+3fFfI1WV<cJ69&Zx?f_d7SBd
>h%OM5+M9?nOX*I=`0gF`~kg^6RYJqcVsXCK2!o_5T#$!uVUGBm3gVl0rkhN(`h1#lS)Tv9h<l}W
Sg=*9f2CFF!(nNFR6#EK-+%PXbEQ7;Ik>v`Nq0~NvOc_KPK@@6Mls%;LY;%rYhqtiGKdD*|U^E~W
>kEp(B2{xALCUtu8t82-e$bGLF$7ahGL$-Ci%L1qpR?eg%v>;#kHPxQ)TP8ZG`=(XK?zK$%Dsa6K
&NSnPajJ~=c^dym!{>C7K4a-6&Lm~!lNNHgJa^nA`c)Zpg<{Ae<{_h=|p)@8m(SPjI18iQCH_uJw
cm8X1Z*$5y*{&rf%3Ns|Q8J?LG2joF*)CLLg>o(hnymcy>WdpIO86SjZqH(&P@v@DI2|dFf`xsVC
B^b{Cox+e^S<Q!A|wo=+Cha+D1sVk<4x1^PZFZLr#yay<vCY?{gsikeBIpa?Rm)lP^8^lG)E&WIW
+P4N#HYz27mc#ukWq}-`uQWG9Eb<)`;VjdxWFy%#K&Nmct=7iO7a?@mP!Fh3vv#Xe7XecIKJ$Jro
Pa+EY7{SS%9td$AHCE6O4S{GisQxo19UIVaq;VC*jY-z(xp8iHxmh4oEWAnQYeQT}4b{U<m0EU51
)()#A}~o_sdYK|fofK0;L@-hS2Hm_WvxO;zD2HTX5pd(At9!8(O+ps0pU;Gql@WkO3k%q;Ca7LXa
#>T>A}ldHl<0k7dr}*5QCkM4oXUcOKbCC1FjlIl_8xy3~E%Jnfe*Ys7f+&LRoQqVxFKw=9d$5RM7
P~=bZ5|&O!AQDuY$h7)|gB(leq`tVuQ~104jp4#K(<5C5R9aI|z`7hvbBZm6R1EX-}HMM~iw0G**
UYfgsTGQ&m=RXoGCiZ3^L2hSHwr6b*8m6)rDAZAK)(x)_qVxj#ToM#$9U35xk5a(YN2o6K0M5;0Z
@~8qvmAvFtE`Ij7t(Zt)BFtDgpS3q}E^RQVYFUy?6_OyEj>u?F`oBuJ%GCeA$tvrI{<B8)4{=FdH
t;hiF5vjRv3PNGatb`eo$nJ-cT$`b)s)MBET%Q;V!ZIBqs<MCsXlGg0Pb%?Hr1TknTpOH-J9JsJN
(LM$J9-))Xv(uc-^eUmv(E`X?^yl(ZwCJn*05!#skmQM0bw%XTv*ZzoOlkTKr0F&FD_QaeC7_WDt
(-ogMD$jm~P^^wrVXsYYw3p7MvETfFJHj?|Y@t9nO`=1WJPGZq^)(bT5VWU4ZpJ*`AOtwePhi?P8
^H&m$^8ber(iq?N&Jul6Uo>pakg(bt)z8Y>vnZizMwD|OBc66~suXPe*8b2OAJqkDO#iKioQR_Lq
ER_t80^DeH=cdsg&qnl}ql*n|lRoP2-^7Ft7)fnie|8q`>}}Mt;l5OKu`&9}rcnd+^2$yetxDmkr
C5>K)EE$~MZSit)|fKF{*=EVJGJjIph&0sxMZ(F2jB{i{W^6v%Xx6ltu?Y>&*D((G2`a3iL;9;fq
%Vlk9Fg>i<L5F_{S)O5{6Hf+YtP;Z<Y<b))C2-JvN4f^;)N9r1r-GDPHtD$%c~vhfc=E++%k>KXC
KaH;=isfmxtVV@^!vytp)&aLTo6LafG{cZIVJl{JmwM!-F1AFECE&03f03uAvrw*SV4Y%E%n-J1<
(rvjZj<)6xD*N3p$R3*+($2Hl8DATLSq7DHRor<PvAB!$+4kyE9spiL!*JFMC2<`8<BO8vU8mDF-
%MxZ9MP~}@YNB^!wQfzj;eP@#8X(^
"""
PIC_ORT = ["", "slw", "pub", "waf", "aut", "kdh", "sph", "sgl", "sub", "", "ban", "pol", "ble"]
LM_TXT = ["alle rein!", "nur neue...", "per abfrage"]          # Zeile 50700
RGB = [(0, 0, 0), (255, 255, 255), (136, 57, 50), (103, 182, 189), (139, 63, 150),
       (85, 160, 73), (64, 49, 141), (191, 206, 114), (139, 84, 41), (87, 66, 0),
       (184, 105, 98), (80, 80, 80), (120, 120, 120), (148, 224, 137),
       (120, 105, 196), (159, 159, 159)]
VIERTEL = " ▘▝▀▖▌▞▛▗▚▐▜▄▙▟█"       # Bit 0 oben links, 1 oben rechts, 2 unten links, 3 unten rechts
_pic = {"roh": None, "bild": {}, "zellen": {}, "sixel": {}, "kitty": {}}


def bild_laden(name):
    """Bild dekodieren: (160x200 Farbnummern als 200 bytes-Zeilen, Rahmen, Hintergrund)."""
    if name in _pic["bild"]:
        return _pic["bild"][name]
    if _pic["roh"] is None:
        raw = zlib.decompress(base64.b85decode("".join(PIC_BLOB.split())))
        _pic["roh"], p = {}, 0
        while p < len(raw):
            n = raw[p]
            key = raw[p + 1:p + 1 + n].decode()
            ln = int.from_bytes(raw[p + 1 + n:p + 3 + n], "big")
            _pic["roh"][key] = raw[p + 3 + n:p + 3 + n + ln]
            p += 3 + n + ln
    d = _pic["roh"][name]
    pos = 0
    teile = []
    for n in (8000, 1000, 1000):                   # Maschinenroutine "lh" ($C258)
        out = bytearray()
        while len(out) < n:
            b = d[pos]
            pos += 1
            if b == 0xBF:
                out += bytes([d[pos]]) * (d[pos + 1] + 1)
                pos += 2
            else:
                out.append(b)
        teile.append(out[:n])
    bm, sc, co = teile
    rahmen, grund = d[pos] & 15, d[pos + 1] & 15
    zeilen = [bytearray(160) for _ in range(200)]
    for i in range(1000):
        farben = (grund, sc[i] >> 4, sc[i] & 15, co[i] & 15)
        x0, y0 = i % 40 * 4, i // 40 * 8
        for y in range(8):
            b = bm[i * 8 + y]
            z = zeilen[y0 + y]
            z[x0], z[x0 + 1], z[x0 + 2], z[x0 + 3] = (farben[b >> 6], farben[b >> 4 & 3],
                                                      farben[b >> 2 & 3], farben[b & 3])
    _pic["bild"][name] = ([bytes(z) for z in zeilen], rahmen, grund)
    return _pic["bild"][name]


def bild_zellen(name, cols):
    """Bild als 25 Zeilen aus `cols` Zeichen (Viertelbloecke): Liste von (zeichen, vg, hg)."""
    key = (name, cols)
    if key in _pic["zellen"]:
        return _pic["zellen"][key]
    px = bild_laden(name)[0]
    bw = 160 // (cols * 2)                        # Quellpunkte je Viertelblock (waagerecht)
    rows = []
    for cy in range(25):
        row = []
        for cx in range(cols):
            x0, y0 = cx * 2 * bw, cy * 8
            zaehl = {}
            for j in range(y0, y0 + 8):
                for c in px[j][x0:x0 + 2 * bw]:
                    zaehl[c] = zaehl.get(c, 0) + 1
            hg = max(zaehl, key=zaehl.get)        # haeufigste Farbe der Zelle = Hintergrund
            p4 = []
            for k in range(4):                    # je Viertel: duenne Linien sollen ueberleben
                z = {}
                for j in range(y0 + 4 * (k // 2), y0 + 4 * (k // 2) + 4):
                    for c in px[j][x0 + bw * (k % 2):x0 + bw * (k % 2) + bw]:
                        if c != hg:
                            z[c] = z.get(c, 0) + 1
                p4.append(max(z, key=z.get) if z and sum(z.values()) * 4 >= 4 * bw else hg)
            z = {}
            for c in p4:
                if c != hg:
                    z[c] = z.get(c, 0) + 1
            vg = max(z, key=z.get) if z else hg
            bits = 0
            for k, c in enumerate(p4):
                if c != hg and (c == vg or
                                sum((a - b) ** 2 for a, b in zip(RGB[c], RGB[vg])) <
                                sum((a - b) ** 2 for a, b in zip(RGB[c], RGB[hg]))):
                    bits |= 1 << k
            row.append((VIERTEL[bits], vg, hg))
        rows.append(row)
    _pic["zellen"][key] = rows
    return rows


XLV = (0, 95, 135, 175, 215, 255)         # Stufen des xterm-256-Farbwuerfels


def farbe256(c):
    """Naechste xterm-256-Farbe zu einem RGB-Wert: (nummer, rgb)."""
    q = [min(range(6), key=lambda k: abs(XLV[k] - v)) for v in c]
    w = (XLV[q[0]], XLV[q[1]], XLV[q[2]])
    g = min(range(24), key=lambda k: abs(8 + 10 * k - sum(c) / 3))
    grau = (8 + 10 * g,) * 3
    bunt = max(c) - min(c) > 24 and len(set(q)) > 1   # Farbton erhalten, nicht ins Grau kippen
    if bunt or sum((a - b) ** 2 for a, b in zip(w, c)) <= sum((a - b) ** 2 for a, b in zip(grau, c)):
        return 16 + 36 * q[0] + 6 * q[1] + q[2], w
    return 232 + g, grau


def bild_misch(name, cols, echt):
    """Bild aus Viertelbloecken mit Mischfarben: jedes Viertel bekommt den
    Farbmittelwert seiner Bildpunkte, und je Zeichen werden die zwei Farben
    und das Muster gewaehlt, die diesen vier Mittelwerten am naechsten kommen.
    echt: 24-Bit-Farben; sonst die naechsten der 256 Terminalfarben.
    Rueckgabe: 25 Zeilen aus (muster, vordergrund, hintergrund)."""
    key = (name, cols, echt)
    if key in _pic["zellen"]:
        return _pic["zellen"][key]
    px = bild_laden(name)[0]
    bw = 160 // (cols * 2)
    n = 4 * bw
    rows = []
    for cy in range(25):
        row = []
        for cx in range(cols):
            m = []
            for k in range(4):
                r = g = b = 0
                for j in range(cy * 8 + 4 * (k // 2), cy * 8 + 4 * (k // 2) + 4):
                    for c in px[j][cx * 2 * bw + bw * (k % 2):cx * 2 * bw + bw * (k % 2) + bw]:
                        r += RGB[c][0]
                        g += RGB[c][1]
                        b += RGB[c][2]
                m.append((r / n, g / n, b / n))
            best = None
            for maske in range(8):                # Viertel 3 gehoert immer zum Hintergrund
                f = []
                for gruppe in (0, 1):
                    teil = [m[i] for i in range(4) if (maske >> i & 1) == gruppe]
                    if not teil:
                        f.append(None)
                        continue
                    mittel = tuple(sum(v[k] for v in teil) / len(teil) for k in range(3))
                    if echt:
                        f.append(tuple(int(v + .5) for v in mittel))
                    else:
                        f.append(farbe256(mittel))
                fehler = 0
                for i in range(4):
                    c = f[maske >> i & 1]
                    c = c if echt else c[1]
                    fehler += sum((a - b) ** 2 for a, b in zip(c, m[i]))
                if best is None or fehler < best[0]:
                    best = (fehler, maske, f[1] if f[1] is not None else f[0], f[0])
            vg, hg = best[2], best[3]
            row.append((best[1], vg if echt else vg[0], hg if echt else hg[0]))
        rows.append(row)
    _pic["zellen"][key] = rows
    return rows


def bild_text(name, cols, oy, ox, echt):
    """Das Mischfarben-Bild als fertige Terminal-Ausgabe (an curses vorbei,
    weil curses weder 24-Bit-Farben noch so viele Farbpaare kann)."""
    out = []
    for y, row in enumerate(bild_misch(name, cols, echt)):
        out.append("\x1b[%d;%dH" % (oy + y + 1, ox + 1))
        av = ah = None
        for bits, vg, hg in row:
            if bits == 15:
                bits, hg = 0, vg
            sgr = []
            if bits and vg != av:
                sgr.append("38;2;%d;%d;%d" % vg if echt else "38;5;%d" % vg)
                av = vg
            if hg != ah:
                sgr.append("48;2;%d;%d;%d" % hg if echt else "48;5;%d" % hg)
                ah = hg
            if sgr:
                out.append("\x1b[%sm" % ";".join(sgr))
            out.append(VIERTEL[bits])
        out.append("\x1b[0m")
    return "".join(out)


# Zeichensatz des Originals (Datei MF-ZEICHEN, 256 Zeichen zu 8x8 Punkten)
ZS_BLOB = "c-mc5&1&OF5U#;sUxYo!UN8ujJb+-p_|U}fu_v*C&S69FDVu|7TlnC~$%O174Ow*Bw^&$*J{YqBJwO;R7`BhG(Zy!HQ&ZJyCE59q)T$qSUsb6k0D=&S)JiL*VASi$UT*}aDos;$3P;5_f>!Bus&uucDaS7r#hv2k9B9GNFo*~jeNY$I!|RK4Sf|XR;q2G(FK1^Zs4J~6DPMYC$^4@<-Bz}2d;9vrF~4l85$K<oSHeH%6u*+Jr=%3%&d#2nQIRc$BtCX?p1zDka-~5g3<*NwGbMuLx*|!vN?$5`OvdBnBh-*gO70(N1`LehPiq~DQ>tSmh`%j|6q8E!&(#2;NccQbOA-+Qo#aXYltiigOi3q@3l4yO72`moN$Dx^U0(4VME~0NIa19ip?T5T<^EG@Y}{;u{(017o8~g&xoZ{qe3}~{yq<EL$o)~RB59LIBHCV_3mA%sgoni6?m|@{B44Ic0Ao-D)c)_6`ZfuO0?57I_W8+fr{!DhZ`ZUgJP;S_VZYmMH5#pUw?AC7Cqx<^AT>e03eampdMA(ukhj(83Spg=QaelewDV~H9Lmk#GrMdCaBb8E_u(&#MUwFO)>q^7s@DS?58_U%@uBW%8&JvPyKbwB76DIBpFZ)~2;d;w`1QEot{0QqPf~GQ%@H~TZ&zIVy{LDFm+^VN-r8B&KCjkY2ebm-lHXN|^)xFd_ru!NmLtC4dmr<?I#<}tWQGPeU9IeDHN{7h=ec>rhG8@?Gx;nxS+(Xl$8QbAh2iG}W{#2Jq9oic(cI1Ev%7nYbLPqL;q&CThldEwO_tqKzV*D8`KNi_scgIR_UukDzde{KW`8iR#UJh|eq&kB`0w)J;p7BpzZ&Z-@v)opvfI)XHyPT3VG;kuzwo~ov|Lw7wzIxed?_ZA;stA1CMEY5-aI^1g-Y@N<&o-`I^y5iImN88%X_oHvUEO=)QZBDNGG`pL}S4kKU2~P<c<TFy^3*wHm)mj;=8@!Ik@G__c=9(vY>g<y5atFYHV^iVD|g;z&6cg%5%?5>GNrBeDM0naU%CewYp+QB8A&|c`jh?N)nzE|89d-fqvfzDYTI%$_3Q^@0a?v2q*){9e0-e<Yv3~EiOATtpg8$K|Eh>cKhRTzuPS5F?&Mf=z%sP*jEAmA8WeJ1L$_Y-8d&jW^G1)b=t6o@|`n==WqxR2>c__R0sfF27{vD^R2Jr<IQS?Fj=g(`{UQTr%u4@r;q<bsCF=@zW%4DV*m%)h7XNaCmxJzKS{0E)f|z(HE&m3t(L2IhL`bqzTVnd**>q<jRW=pZ^`c}g?gHmllx)qYRftPX<*%B9s36M!37H"
_zs = {}


def zeichen_muster(code, sextant):
    """Ein Zeichen des Original-Zeichensatzes als 2 Zeilen x 4 Blockzeichen.
    Jedes Blockzeichen deckt 2x4 Punkte: als Sextant (2x3) oder Viertelblock
    (2x2). Rueckgabe: 8 Zeichen (oben links nach unten rechts)."""
    key = (code, sextant)
    if key in _zs:
        return _zs[key]
    if "roh" not in _zs:
        _zs["roh"] = zlib.decompress(base64.b85decode(ZS_BLOB))
    g = _zs["roh"][code * 8:code * 8 + 8]
    dicht = sum(bin(b).count("1") for b in g) > 32      # ueberwiegend gesetzt: Luecken erhalten
    mix = (lambda a, b: a & b) if dicht else (lambda a, b: a | b)
    out = []
    for j in (0, 4):
        if sextant:
            zeilen = (g[j], mix(g[j + 1], g[j + 2]), g[j + 3])
        else:
            zeilen = (mix(g[j], g[j + 1]), mix(g[j + 2], g[j + 3]))
        for i in range(4):
            p = 0
            for r, z in enumerate(zeilen):
                p |= (z >> (7 - 2 * i) & 1) << (2 * r) | (z >> (6 - 2 * i) & 1) << (2 * r + 1)
            if not sextant:
                out.append(VIERTEL[p])
            elif p == 0:
                out.append(" ")
            elif p == 63:
                out.append("█")
            elif p == 21:
                out.append("▌")
            elif p == 42:
                out.append("▐")
            else:
                out.append(chr(0x1FB00 + p - 1 - (p > 21) - (p > 42)))
    _zs[key] = out
    return out


def bild_sixel(name, pw, ph):
    """Bild als Sixel-Grafik mit pw x ph Pixeln."""
    key = (name, pw, ph)
    if key in _pic["sixel"]:
        return _pic["sixel"][key]
    px = bild_laden(name)[0]
    xw = [(i + 1) * pw // 160 - i * pw // 160 for i in range(160)]
    out = ['\x1bP0;1;0q"1;1;%d;%d' % (pw, ph)]
    for i, (r, g, b) in enumerate(RGB):
        out.append("#%d;2;%d;%d;%d" % (i, r * 100 // 255, g * 100 // 255, b * 100 // 255))
    for band in range(0, ph, 6):
        rows = [px[y * 200 // ph] for y in range(band, min(band + 6, ph))]
        for c in sorted(set().union(*(set(r) for r in rows))):
            teile, last, run = [], None, 0
            for x in range(160):
                n = xw[x]
                if not n:
                    continue
                m = 0
                for j, r in enumerate(rows):
                    if r[x] == c:
                        m |= 1 << j
                if m == last:
                    run += n
                    continue
                if last is not None:
                    teile.append(("!%d%s" % (run, chr(63 + last))) if run > 3 else chr(63 + last) * run)
                last, run = m, n
            teile.append(("!%d%s" % (run, chr(63 + last))) if run > 3 else chr(63 + last) * run)
            out.append("#%d%s$" % (c, "".join(teile)))
        out.append("-")
    out.append("\x1b\\")
    _pic["sixel"] = {key: "".join(out)}             # nur das letzte merken
    return _pic["sixel"][key]


def bild_kitty(name, cols, rows):
    """Bild fuer das Kitty-Grafikprotokoll, auf cols x rows Zeichen skaliert."""
    key = (name, cols, rows)
    if key in _pic["kitty"]:
        return _pic["kitty"][key]
    px = bild_laden(name)[0]
    farbe = [bytes(c) * 4 for c in RGB]            # 4 Pixel je C64-Punkt: 640 breit
    raw = b"".join(b"".join(farbe[c] for c in z) * 2 for z in px)   # 400 hoch
    data = base64.b64encode(zlib.compress(raw)).decode()
    out, erster = [], True
    for i in range(0, len(data), 4096):
        kopf = "a=T,f=24,s=640,v=400,o=z,c=%d,r=%d,q=2,C=1," % (cols, rows) if erster else ""
        out.append("\x1b_G%sm=%d;%s\x1b\\" % (kopf, 1 if i + 4096 < len(data) else 0, data[i:i + 4096]))
        erster = False
    _pic["kitty"] = {key: "".join(out)}
    return _pic["kitty"][key]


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
        self.pic = None                   # Name des gerade gezeigten Bildes
        self.karte = None                 # Stadtplan als 1000 (zeichencode, farbe) fuer die grosse Karte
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
        self.karte = None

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

    def bild(self, name):
        """Originalbild zeigen, bis eine Taste gedrueckt wird (syslh)."""
        self.pic = name
        self.status_text = ""
        while self.key() == "RESIZE":
            pass
        self.pic = None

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
    def __init__(self, stdscr, ascii_only=False, wide=True, grafik="auto"):
        import curses
        self.c = curses
        self.scr = stdscr
        self.ascii = ascii_only
        self.wide = wide
        self.grafik = "block"             # block, sixel oder kitty
        self.farben = None                # Blockbilder: "echt" (24 Bit), "256" oder None (curses)
        self.farbwunsch = "auto"
        self.bloecke = "auto"             # grosse Karte: sextant, viertel oder auto
        self.sextant = False
        self.karte_alt = None             # zuletzt gezeichnete grosse Karte
        self.zelle = None                 # (breite, hoehe) eines Zeichens in Pixeln
        self.pic_da = None                # was gerade als Pixelgrafik auf dem Schirm steht
        self.erkennen(grafik)
        curses.curs_set(0)
        stdscr.keypad(True)
        self.pairs = {}
        self.mode = 0
        if curses.has_colors():
            curses.start_color()
            self.mode = 256 if curses.COLORS >= 256 else 8
        if self.mode == 256 and os.name != "nt" and not ascii_only:
            term = os.environ.get("TERM", "")
            echt = (os.environ.get("COLORTERM", "") in ("truecolor", "24bit") or "direct" in term
                    or any(t in term for t in ("alacritty", "kitty", "foot", "wezterm", "ghostty")))
            self.farben = "echt" if echt else "256"
            # diese Terminals zeichnen Sextant-Zeichen selbst, unabhaengig von der Schrift
            self.sextant = any(t in term for t in ("alacritty", "kitty", "foot", "wezterm", "ghostty"))
        self.last = None

    def erkennen(self, wunsch):
        """Fragt das Terminal, ob es Kitty- oder Sixel-Grafik kann."""
        if wunsch == "block" or self.ascii:
            return
        scr, buf = self.scr, ""
        try:
            scr.keypad(False)
            scr.timeout(250)
            sys.stdout.write("\x1b_Gi=31,s=1,v=1,a=q,t=d,f=24;AAAA\x1b\\\x1b[16t\x1b[c")
            sys.stdout.flush()
            ende = time.time() + 1.5
            while time.time() < ende:
                try:
                    k = scr.get_wch()
                except self.c.error:
                    break
                if isinstance(k, str):
                    buf += k
                if re.search(r"\x1b\[\?[\d;]*c", buf):
                    break
        except Exception:
            pass
        finally:
            scr.keypad(True)
        m = re.search(r"\x1b\[6;(\d+);(\d+)t", buf)
        if m and int(m.group(1)) > 0 and int(m.group(2)) > 0:
            self.zelle = (int(m.group(2)), int(m.group(1)))
        da = re.search(r"\x1b\[\?([\d;]*)c", buf)
        kann_kitty = "_Gi=31;OK" in buf
        kann_sixel = bool(da and "4" in da.group(1).split(";"))
        if wunsch == "kitty" or (wunsch == "auto" and kann_kitty):
            self.grafik = "kitty"
        elif wunsch == "sixel" or (wunsch == "auto" and kann_sixel and self.zellgroesse()):
            self.grafik = "sixel"

    def zellgroesse(self):
        """Pixelgroesse eines Zeichens: vom System, sonst aus der Terminal-Antwort."""
        try:
            import fcntl
            import struct
            import termios
            r, c, xp, yp = struct.unpack("HHHH", fcntl.ioctl(1, termios.TIOCGWINSZ, b"\0" * 8))
            if r and c and xp and yp:
                return (xp // c, yp // r)
        except Exception:
            pass
        return self.zelle

    def render_karte(self, s, rows, cols):
        """Grosse Karte: jedes Feld 4x2 Blockzeichen aus dem Original-Zeichensatz.
        Rueckgabe False, wenn das Terminal dafuer zu klein ist."""
        farben = self.farben if self.farbwunsch == "auto" else self.farben and self.farbwunsch
        if not farben or not self.wide or rows < 2 * H or cols < 4 * W:
            return False
        scr = self.scr
        sextant = self.sextant if self.bloecke == "auto" else self.bloecke == "sextant"
        oy, ox = (rows - 2 * H) // 2, (cols - 4 * W) // 2
        da = ("karte", rows, cols, farben, sextant)
        if self.pic_da != da:
            self.bild_weg()
            self.karte_alt = None
        scr.bkgd(" ", self.attr(s.border, s.border))
        scr.erase()
        for text, row, farbe in ((s.status_text.upper()[:W], oy + 2 * H, 1),
                                 (s.info_zeile(4 * W) if hasattr(s, "info_zeile") else "", oy + 2 * H + 1, 7)):
            if text and row < rows:
                try:
                    scr.addstr(row, ox, "%-*s" % (min(4 * W, cols - ox - 1), text.upper()),
                               self.attr(farbe if s.border != farbe else 0, s.border))
                except self.c.error:
                    pass
        scr.refresh()
        alt = self.karte_alt or [None] * (W * H)
        out = []

        def sgr(c, vorn):
            if farben == "echt":
                return "%d;2;%d;%d;%d" % ((38 if vorn else 48,) + RGB[c])
            return "%d;5;%d" % (38 if vorn else 48, C256[c])

        for i, feld in enumerate(s.karte):
            if feld == alt[i]:
                continue
            code, farbe = feld
            m = zeichen_muster(code, sextant)
            for j in (0, 1):
                out.append("\x1b[%d;%dH\x1b[%s;%sm%s" % (oy + 2 * (i // W) + j + 1, ox + 4 * (i % W) + 1,
                                                        sgr(farbe, True), sgr(s.bg, False),
                                                        "".join(m[4 * j:4 * j + 4])))
        if out:
            sys.stdout.write("".join(out) + "\x1b[0m")
            sys.stdout.flush()
        self.karte_alt = list(s.karte)
        self.pic_da = da
        return True

    def bild_weg(self):
        if self.pic_da:
            if self.grafik == "kitty":
                sys.stdout.write("\x1b_Ga=d,d=A,q=2\x1b\\")
                sys.stdout.flush()
            self.pic_da = None
            self.scr.clearok(True)        # alles neu zeichnen, die Grafik uebermalen

    def render_bild(self, s, rows, cols):
        """Ein Originalbild anstelle des Textbildschirms zeigen."""
        scr = self.scr
        px, rahmen, grund = bild_laden(s.pic)
        sx = 2 if (self.wide and cols >= 2 * W) else 1
        oy, ox = (rows - H) // 2, (cols - W * sx) // 2
        zg = self.zellgroesse() if self.grafik == "sixel" else None
        pixel = self.grafik == "kitty" or (self.grafik == "sixel" and zg)
        farben = self.farben if self.farbwunsch == "auto" else self.farben and self.farbwunsch
        direkt = pixel or bool(farben)    # an curses vorbei schreiben
        da = (s.pic, rows, cols, sx, zg, farben)
        if direkt and self.pic_da == da:
            scr.refresh()                 # nur Textaenderungen (Infozeile)
            return
        self.bild_weg()
        scr.bkgd(" ", self.attr(rahmen, rahmen))
        scr.erase()
        if not direkt:
            for y, row in enumerate(bild_zellen(s.pic, W * sx)):
                for x, (ch, vg, hg) in enumerate(row):
                    if self.ascii:
                        ch = " "
                    try:
                        scr.addstr(oy + y, ox + x, ch, self.attr(vg, hg))
                    except self.c.error:
                        pass
            return
        scr.refresh()
        if not pixel:                     # Viertelbloecke mit Mischfarben
            sys.stdout.write(bild_text(s.pic, W * sx, oy, ox, farben == "echt"))
            sys.stdout.flush()
            self.pic_da = da
            return
        if self.grafik == "kitty":
            daten = bild_kitty(s.pic, W * sx, H)
        else:
            hoehe = H * zg[1] // 6 * 6
            if oy + H >= rows:            # unterste Zeile: Platz lassen, sonst rollt das Bild
                hoehe -= 6
            daten = bild_sixel(s.pic, W * sx * zg[0], hoehe)
        sys.stdout.write("\x1b[%d;%dH%s" % (oy + 1, ox + 1, daten))
        sys.stdout.flush()
        self.pic_da = da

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
        sx = 2 if (self.wide and cols >= 2 * W) else 1
        oy, ox = (rows - H) // 2, (cols - W * sx) // 2
        if getattr(s, "karte", None) and not getattr(s, "pic", None) and self.render_karte(s, rows, cols):
            return
        if getattr(s, "pic", None):
            self.render_bild(s, rows, cols)
            rahmen = bild_laden(s.pic)[1]
            return self.render_info(s, rows, cols, oy, ox, sx, rahmen)
        self.bild_weg()
        scr.bkgd(" ", self.attr(s.border, s.border))
        # Terminalzellen sind etwa doppelt so hoch wie breit: jede Spielzelle
        # wird zwei Spalten breit gezeichnet, damit das Bild wie beim C64
        # im Querformat erscheint.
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
        self.render_info(s, rows, cols, oy, ox, sx, s.border)

    def render_info(self, s, rows, cols, oy, ox, sx, rahmen):
        scr = self.scr
        breite = min(cols - ox - 1, W * sx)
        info = s.info_zeile(breite) if hasattr(s, "info_zeile") else getattr(s, "info_text", "")
        if info:                          # Netzspiel: Verbindungen und Zeit
            row = oy + H + 1 if oy + H + 1 < rows else 0 if oy > 0 else -1
            if row >= 0:
                try:
                    scr.addstr(row, ox, "%-*s" % (breite, info.upper()[:breite]),
                               self.attr(7 if rahmen != 7 else 0, rahmen))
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
        self.lm = 1               # Bilder: 0 alle, 1 nur neue, 2 per Abfrage (Zeile 127)
        self.lm_seen = [0] * 15   # lm(): Bild dieses Ortes schon gezeigt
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
        s.bild("titel")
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
            s.bild("sieg")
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
            s.say("bilder: %s  [g]" % LM_TXT[self.lm], 2, ink=2)       # 1022 (im Original F1)
            chef = self.netz and P.name == self.netz.chef_im_spiel()
            if not self.netz:
                s.say("5 - spiel speichern", 1, ink=2)
                s.say("6 - spiel beenden", ink=2)
            elif chef:
                s.say("5 - servermenue", 1, ink=2)
            k = s.keys(("12345" if chef else "1234" if self.netz else "123456") + "g", "4")
            if k == "g":                                  # 1032
                self.lm = (self.lm + 1) % 3
                continue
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
        karte = [(code, DATA["mapcol"][i] & 15) for i, code in enumerate(DATA["map"])]
        if P:
            if P.tp == 3:                                 # 2002
                s.put(569 // W, 569 % W, "G", 1, 6)
                karte[569] = (135, 6)
            if P.tp == 5:                                 # 2003
                s.put(861 // W, 861 % W, "B", 1, 2)
                karte[861] = (130, 2)
            s.karte = karte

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
                feld = s.karte[P.po]
                if blink:                                 # 2006: die Figur blinkt
                    s.karte[P.po] = (193, 0)
                k = s.key(0.35, "m")
                s.cells[P.po // W][P.po % W] = under
                s.karte[P.po] = feld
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
        if self.la != 9 and not (self.lm == 1 and self.lm_seen[self.la]):   # 3000
            zeigen = True
            if self.lm == 2:
                s.cls(0, 0, 1)
                s.at(11, 9)
                s.write("grafik laden ")
                zeigen = s.yesno("(j/n) ?")
            if zeigen:
                s.bild(PIC_ORT[self.la])                  # 3007
                self.lm_seen[self.la] = 1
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
        s.bild("pzug")                                    # 19020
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
        s.bild("gtp")                                     # 23001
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
        frame = {"t": "f", "b": s.border, "s": s.status_text, "p": s.pic or "", "h": s.bg,
                 "k": "".join("%02x%x" % f for f in s.karte) if s.karte else "",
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
        self.pic = None
        self.karte = None
        self.bg = 15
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
        k = str(m.get("k", ""))
        self.bg = int(m.get("h", 15)) & 15
        self.karte = ([(int(k[i:i + 2], 16), int(k[i + 2], 16)) for i in range(0, 3 * W * H, 3)]
                      if len(k) == 3 * W * H else None)
        p = str(m.get("p", ""))
        self.pic = p if p in PIC_ORT or p in ("gtp", "pzug", "sieg", "titel") else None
        self.cells = [[(c[y * W + x], int(f[y * W + x], 16), int(g[y * W + x], 16))
                       for x in range(W)] for y in range(H)]


def client(stdscr, lese, schreibe, args, sound):
    """Mitspieler: Bild anzeigen, Tasten schicken."""
    import threading
    be = CursesBackend(stdscr, args.ascii, not args.schmal, args.grafik)
    be.farbwunsch, be.bloecke = args.farben, args.bloecke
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
    ap.add_argument("--grafik", choices=("auto", "sixel", "kitty", "block"), default="auto",
                    help="Darstellung der Originalbilder: echte Pixel per Sixel oder "
                         "Kitty-Protokoll, oder Blockzeichen (Standard: auto = was das "
                         "Terminal kann)")
    ap.add_argument("--farben", choices=("auto", "echt", "256"), default="auto",
                    help="Farben der Blockbilder: echt = 24 Bit, 256 = Terminalfarben "
                         "(Standard: auto)")
    ap.add_argument("--bloecke", choices=("auto", "sextant", "viertel"), default="auto",
                    help="Blockzeichen der grossen Karte (ab 160x50 Zeichen): Sextanten sind "
                         "feiner, fehlen aber in manchen Schriften (Standard: auto)")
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
        be = CursesBackend(stdscr, args.ascii, not args.schmal, args.grafik)
        be.farbwunsch, be.bloecke = args.farben, args.bloecke
        scr = Screen(be)
        scr.sound = sound
        spiel(scr, args)

    try:
        curses.wrapper(wrapped)
    except KeyboardInterrupt:
        pass
    print("Bis zum naechsten Mal in Chicago.")


if __name__ == "__main__":
    main()
