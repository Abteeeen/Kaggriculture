"""Replay-derived anti-meta route for Kaggriculture.

The 719 decisions come from the winning seat of user-supplied public episode
90635995. Runtime adaptation is identity-free: actor-local weed recovery plus
in-place ranking of existing SELL slots by the official price-impact curve.
Ordinary turns never inspect names, submissions, or private opponent state.
"""
import base64
import copy
import json
import math
import zlib


ROUTE_PROVENANCE_EPISODE = 90635995
_ACTIONS = json.loads(zlib.decompress(base64.b85decode('c-rk<(QX_^lKdAw^I>O5QPjQB(kvt_EeRC0gFRzl7`R<5aM*kB-P_^*{cMry>FJD&jLga=W!P^6a>%Z(s;<tAjEMZ<f6xB$)6f6<`_E_p_QTnCpWofS`SIh;r~A)$yR*aj**|~!umAY(Uw-q;$AA6w^MC&Re}4J=!`a(+Uw&Kt@ZIOX{rG9OdvkVv_Wkbm!~3)Ii^Y%kZ+AEMXXl&k*Pq|KfA{^(?JvK1{b7H0zC9fN?|eS)kMCap<@3kmua5)&;cUPAbpPeD??2q#zy0#*mmB=F_>udq(>u3gv_t&#cDMTo2Knah!^g9ep&hRU#<pAwI9fYKZ)T=Z$pb)Ba(nase!6#U0Jk@<chmJxuKxAEJ#2!?G~C?p?zCZi{iFHDIR3R62-_iK@*j4>$GZ=2KEJ-7?c;+!DW5)kcJ2;N1{ivNjlNzJ4ukEC;}F?W$g@J8;^}wu$IiRewx<W|nm_;g^gGK#9~5C()QNh$0r(&<ZVp~qTQ+CU{<=8MjF?N$F4Xw+fK_>Yvv?lBmH<O&ToZSC=mV|nlf)W<2YLD6T!bq%eTrX&@w9*uvAsI|<Tz`E^K5ssd_KY@hrjZdj$Hh4D~d<P@ki{$YJFC~fj)gW-to`^*aK>s19r{Fb?bSX*mXD_5@rn3mBAbK^vmpoeE24O_U$FZEA?M8{E)iRG-u5hvIo|BX~=0_VfN7Du3a;mC_Tcbk<#YN|Azt6*P*@saC^IZegEU1cX#*iZr}a;<I^=g5p0}^-~&v`aX&g^NL-pMhdo~&)2-PD8hU)%-Tt}{W`jGXc4m#X!WvCiBgYPyrNShfh92S(uozX(32P^xjR5b5f$^Y!h(-rvqMp@35g14h{A(>v)#9Z<7GORs)+l@&%zWE0D|LPSm0*#R>2FC~p<Kwh(Q`TKH*ZDn0c(H#y1R3|D;3`O-}r@;bE@S+YX@V0T<CXuArpJ_MahXs6v7LsAeqISkNF@<C>fl9erMw3_O#jusPT{<-V{X`QbJP<rc**4?IKL?H~{p;AYd`c0C&Y^_hF`*ZrEaoB0QeIVSpO3xjl|UzTxemY1YAHgnJrHE`r;%=|z!$5jEk3kLik2g!1rV_+khfHqlVwT8qCGbC2QqbaFdo5Yw6RI60~7PVt-)eLI7E_#a`GaFNLcSgJdka*n13J(o)DueC$=Y-+nb{1J}+_Ad0B1&ZS+qA4bIquvYWwFZD?0u=U4!YpX$Mg%GAgT%`|qMZui2s#ah(SXR36_Apnen{3p#K#*4lQOH)o*>!{q=5(=UWTqwl-;meViJiKj7Gl0d?>pzFu9d!G$7X3rhEK8Ek?~y_+tSY@DK`j$)b96mp$OW^5N;Ol#RtMb@Y97XnL&ibXOv^j=>9QMV&ta(myWr6wq=qz+M-6E*|g4_aqt$9RUcmhiIusBvy*$&LwCsHyh3cNd#(t_4elOuOrid;*@A2ved`Kz5pmanE&}rFG4SJ-Q!=OZE*bW00RQaM{}NIgSz=mx{+q>sxFJk+gW-_%W57Xp9${sYB-A*JsOBc_f5p}{#vjy!F&l$wnNK>r|a1>#DVpP5*U2FJ-M*NZdKNMe!*D<fn0i-Pp6Jq5c^KILJJtE&M`)%nvRR(zk#c5s~%(5ot}C3|G|q6C0StOG+)%_#__yCVkNoclyrQ};VusPD7*_~Guq`KUVOQ;62r}oL>Zfs13!-Ksy;Sb85!hJ`K;K}F;6M`?ali)XNNLQzt}1-ovGM1q#TgnV&PL1PeP22CjjP?t1A6;e|NM0Zg+S0H>-*b#Ihw$GE<%Sx3`JzxmG0z0~wmZEq|FrKiNNIDp0z%Vf>OH<{PD_72YK%RdyL@^`FsN$cJX(4qFGCbQ#gt<J48CF;V$IkHPITIDJ@BewvC3C`Npok=b$Mz~0dYEijub%Fd+NAQYh+G&K}Y8^X9gOdOYI8rU%zLE>VONO<AL<y_cnF9S*aq?$nj(n@xfW3Z$GQ5sY+oIl62A68fN4W*~dv69@6h)8}9S1bq+253!WAis%n);CkvDq=V5l}|wWaGlo2C6gHSQ)+u4L^`Oh;MXJ?(6l5t@BHxLmL=f+RBv#m_A+Z<bWE=})qgrQ5G6#dfuuYPpr&Ez*8+nkb)kysn#&nFp5;NTyBu>%{ub5-oI%lARAGE9U*%hdkCknn;F!_VeFkotJRuHrmD%yHv{)&C=7-A@9>Bp)^%4SaF31#)T4lwv!H^4Y8LJ36xL>;8E4xQ4gGg%uGOAeYK(J`ZVhEU<E%S-~S^*`%Md^C+n&d-xNgI!_+`4v2M@=GoO)xy&36|_rp{KB=P$@oAY>_AD84$=gm2AjDpp23%3`!SQrlfZu?vwW5kjm1clReiY@V{N$BRNXCcwPBuuJ}AD+m%=GDYD_#E?VVDdlsAriGq*=Zb!w;Wa~RI4l9*`9Bo;&Xg7LfsTTU$;-IYs%3)Szsa*o;vDI*qi=HU=4aJdRV5q6{StZELVMkslRA0SQS1~U7_3Ud<%d{5+^dGjyP19znwKklxZ_8!4m?RwG)c6>mkTfF)Ni65IGHEO|LJt=wh9v~xjH)%=7zo_Kldvp(7LO!aNsDT!c2#X+xp-1@i=9MrsBVjA-(anmPj=BW0qiXM&>gu9GS!z|lRS5k(?P_lD2&UR9H8m8G`(y|@@0z;TFBIU0u9XX;fi`C@wZSsdoppq(w<^FN)+s<thMXkgFyi#oaA7m<TG$xkX_A!97_qCGr=v$-2uc<lw182zx~+k(9D7ntLC%Qic`@w0W(IT=t6xfdcE3ROt%$_QR>MJTNgIK3a^t&RctDQ3XUunlOHUBuPze$a1aS%pUg8BmEwd9LC|v{)lsF^66(fGSZcv4dLM~8l;s9MZ564=MQPA-emiQ-q_G6bwxVMtAtzE?lA#>W&R|JKMO?axB3Cm>3r3;^m$GfQQk`KEsm_Kw%+z~yRQko083`3j&DQT$`fD?jP^qNXOM?<bmPN~*;X&Jl4Bz+rcej6;ceR6ZDRN$b0fX%qrk-8g*yd}iH8`*vt~&ESC=HX?7lPgJMFc<EKZw#@r<S-)+ydxD!)qr1iKk4neC8p<kGzy)hQmT460LBiLBei|4HBevtlX%iPQ!IHvOBnO2iNAg2}e7?K^;y;c+J+_xW0+e{|CFl=49AV!-oZ$s$n2aMF$|<4+(u|g7hlx0Whgyb%hpf^V>HCHt8zNV`1M<g;kgC1;gw5P@o1dGKBp$c!MmCx1NZd)M{g!!Kh4*Qt2W0_vo2{#{ezAg_$h>YHjq1%Y*b^F%Xfaml*le<T?TsUC2VDQ6`Hn0LZiO;dC0<*LHL}9@(+gKRX&ku2ZD<?NPsUiS0|u%{`{-wscEo$9~z}l_Wd$IK3~2YJ#a|Sl~?PEtTdN++I%m^rhl&Z7^QR`P;1PrY&EdfKuC;@NYH-6MN_{ueGa;BtHBufFe=+TG%OuEfFQbf>QT1AyKg+(wqj1Hcs#5&2T9Agfl}B{)ed*F^OSl#+)Sl1zUKS_Bc}ww_azeRS~tJz*?aX*YfdEJ~-@UWR_(5I^H)v&#zXf=cy7am6K{Jh~2t6enq<kTM>fi&L1jXvsP4$)Ov%q@9yoQf9c}FO{+oY(DB7&+(?Su6Y1U~F>JHVupAO70*KrL&O0EhE~wCJ*j~Yh86^KphO?(|Mh`ZywvIvu!k{3MZx3qWj5+#zpSTVuJs4DKLo}yWU@4VLEKCNAH>VH8JbQe|C)35wyl5ww2nM1TJjMDO&LGic-hxjO7?mUy2~%}&Zn1GeUrD<Is|Xsn7ceY~n<P<SQ^d1RT%xg(XLwq!l9G-HHj@Xha)8}Lp+WzBSz*4__b8ABQ!`6_c#`UU0oAowZVn`4-I^MxK1>&raxZgXJ^VC=NaclV4;&;T&w(?s5<~zW@u(vvEL^OGH~lH)PrQ}UDW%59FmBex3l@LrtRF`?D40g?Itnom<_fxvf|7HSK}i^eKVW)z&{NK}naUBtKg=;`fEvL5gGB^cZB9eyjdNveHiTN~oq{~oVWK`QQ4X637WKeA4qGXrjdDrwOLaGcjw$kdi<m|jUSq6D(vU3a8L2!vT1v3T<H~<zF&#m0EJH2eGqF!ugywM=pH{$YepulYQ9(8&Yf)mv$XGcv7j2tp1C9+lQt)#rhT>gLOgJ7r#1q(SZ-chPUS&)SUM-17&JvEOQbQqL&lG?|;RUXQpVz(=APSI+^Mgf;a{c0A2fask>8H0~c`oP%itZM2{y37%t4$CQ8spe|qVz;$%T=s4ju|)}52)d@&Vr}`8aeq?z(psy1o%CJPt@WIIQwM4CG&7u;TL`QEkqVjQOaXx4nP)r10r4$KgQ2a3*X3VMg7FGB1&HgVIft4r1oyAm>B9bBqr$rZ*ssZ=i~rIt588nC?m<t`<!zWQY?tffRG-VNCF_8pu8?k{3Y$l@zfr=lb|i*C&Uzu8!*kFAPd;&4v{2b(9op0qljBTucHB~V!Tdx7?~ZyDt^@6kZSUoxFgcgusq%b!ivv@^H6#iXVXqV;6uKC!Lhb}T@6!)fy|2tEkMe%NQRptDT?%>M=vTngJ+E*F%jKH9CHrPu_v0XNV6m(qT4hm$;3#*;to|vbj(zgjXMECi(`}bVe%%RqZPdmrC6pCq}5%+d?!RFR=lkOwj=Q1YCVgnVXNKfbf-nz!^T4`6rcc*Sg@m`;)LIA)a~MOnh$r$-XmMJRLKRscP-f?K4Qn<HE^4DuaUK*M0ka56CbmdmlSPgkWpDyL!t9|0qMLNK{}a;&W5qvSV!Rzi6p?wLni{XU7r}VlNhi8Ew(}-(o94G{3j;!BuV@rET<%M)t$7J6hrTT>a{4u;9FF513Un*27?8_$Sy-%>CtI1BX?>i!Q@3?0>Wc-qxWdC2qDw_P_2`1piX=>nnKnf{T6-S!4?zw?bXzPf{)s?v&~j=VbzSFcmqiETL4-x;nHy@E8%n2&x*?<+2H|!3>|_fdnQY@DEp;Rm|=U!v|J@H?-3MHi7_F$gKwnr%g1I)Xybs?5g7J_&7-1dcsv0CyDH)?jbmY6s@+q?(usH@K5FqzHX(PQ0e9vd#G$0nph+N@7CSIgeuAy6kX+JF^9wJJi$ilGU<~!yvYl>qJ0yf5(kj4pka@BRli-@&Ga04QgcIfY25A}YFcR$*TccqEl%~?v!xi@aR!<FB&nk|RXg6vnsL$3*=7UQMpkQ0d*ge4KF_KI<316=c_)vjurIgC+t0VtMLxM7i8G5ItX+5Bo$$C%^OCUKXX1XtXcKPMP9>~OPP9K-qMNwi&zqM27UNlXxVy&G*KiBc73(p?;>$^@B1MDSJPKIAK%`Bf|#@A&8sdNv}i$e(_Ng5r5BOPn)!-+<k@pP86lj+Tp6&-34O`x==ubj0enCW^cuLtw#d}h^p1SzsV0ZYX4rM0YLMJIJof3@pV>_Gcu?WRHuK%-(%2N&H<x!!Xn#)Sg2G0r5+z!kDjRD>~wT4Ab&nf@w#$Z}>(>eCV7es-_N7%ZUuc94=u)JP$F8Y@N~SP3cSd@0rT4yVgcQw-9>yVOWhc_9!b3>B-BS3~7-s(A&652i`$!JXvZ4B@HKhgC|Z;GVa8suLg!`CGigiA6Y*jaj@n?dNo<qhQ>V=UIRm^uP{+FkNU4dlRGTR+)RGdF4??1`8yh2hPYlOmc)_o1Jl8Y+&2;X7Cy1u+TxpDKtXW+=q1rj-)r@FoS?blqfhCDdHJb0Eq^<0VliCx9E6u^W%hb+eI!ERf)GUky#?l$t^f`TvBMM_-ep9(IU7cYSdUJZvWz*O%F@nCnmH$Z@o@X;%QIQwzAPMHK4X1K+x?HQ7V9DKsT^&8n`ZUh%eZ&HO>5doNU|Vg8ML6c8dP<3@?6ml-GjXkw~PnaTDtVOYfz$#SpQ}Y@*Y7<D-sDtA~l2AX2Fkq5$$n5%0wzP-|hp*-!JpW<KdI)(CdAju4SMfV(B$2&{62-qu0u&v2q?!I;85VXiGclgk?|$|{kvP2!72HJNqQpx%B>!J6|w1jvc^)p+E9azel}vD$?^i9_@MeDCZCoC8!OaEdW5O{E=JRuA>H*TwY=OPl+>SkM1!2X%Wj`}sVv>EzNpHycL$VEvId2_+28qIs28ZX@C&{;8KH&fvTrB@w$d7+yV(W%>cCu8tK&E@O#xWf))+Vho8HwAxak4fA~(OS^*-0|@{W#W>KK0i~MZ1(Qu_KpL_d0D+C|kQvQKLmp`>xB~U6+Qv$6gf4pfm_JSFj@%Z9ta*4ibjo>zukHCOI#HOhEQ6|;1+P%42YjV>VMIw_YzWm!m7<u7B)nU~>pFdeNHO?JVTHPAED-h<@?^9Ur^r+>dGQhb9(F>+F_LrY;MZ-2M})~19Zf+W0A^a7P}j1@A|#<9mWT6Q;VZCjBiM+!W_7c-117W-Z20LiEKe<JdY#Y+1J6CpCn0=%?Eho>{i$8!`Jz7b!bxf`RN@E(+4y4+qy^0MNz|GSycYS3n0emuE&|?%D(TKzM>Au-So3TK%sOmT`{#k+nTiNRlXuyWsR;_&UYh6VN&tsW1b~}o>fheO$?3p?oVT$C4vD6?G-%b{7LpLCDG;RQKMWya!TcCfl;a%v&9cYrKJ-JANrBkuO<&8R&Z52-B)=T$H$%39aJTK43L9!<?@Y;E>vVaevyCyX2%DgjA@r}=B|8H%;vYTW;Qz&(hk?z)<Uu<{m=(avNO&^R7K^<lc%&z`t!Zz#Y|jvmgp(G4&J!BCZB*VTFoB3LgWy>JZ%>BzVmLuXtu9h8c8i7L<HNDHmD%-G1w@-^409OfFn{}#!Fb;4=xC3MsMWmMGJc*pY)x7D)ge!Cv1y_u21?bXpoG`@v_wo;IH<f@bf1P0YZ^=9)-Idna+Ma9Md;fs>3yP8Aoqpp2VP|H?{jdY|7x`JFQN`X7{-KK0IM_Yg`~FMq~&(rxe462g&@VhZLu+rLIh@%<TcQ9tflq8B~1JmuIJ==^*t8WJvUbdsJiS1q*jrWHTwV!z*V-t`=(;qE0c|A4O382HbFWt|6|@hL9E0us{uxeoq9&*nU7IV+9k7(Cx}mxoEQZIlr|>HpE8)A-3x-iB+)mzoLSOR1Q(w~+d9*kw#kc{81+&vm`&e(oAq{#N7YD0ZVJ?|SZh|7m|<qdPt45pA{!5wJLybxO^8WUvG)=0W|lBi5xH+HnN3h&0!iJJP&YL{WDU(CD;EUw!X%k$`Vvyy#5CskRFYn)SIGy+%DZ8*LBuT^xCO3vqmJ!0@?o-bUU5rFO0YOsL!Uer9GH(DS1tO;DTr-!Zyp&cT30Hlt~EO2QK>~i#h$q^{y!b?l}bnAO+2IqfPtPbNOZynL+O61v19Zoqi38J43nCI3N&WBdkBznS#RE9aXr#{ESzYMoM``N?9;HB-xY!YxqDNV$aDe{UAmW9$!Uld$ezeaXqeMf>cPwq6izaEZZ{!Hz@xk+)&-1}=vV6VMYCUcYAGD0%6v28GlhLL(`Uu9u-jRb87uF1DZ6OZAE~^zDgPv6t4+IexA(B)ZX_(Rp%3$bwe>c$Lm*_yAHXp7^7a~|{yx^lA6~V34L2-92LYu|amvB3s<hTtBKZFC{U*AaxdVHLgd|07_az#)j2(qK!mLsen5vBi(nD#jUS0*@h%Z7*SsY1!3J!p(7GV}6K%kAi9zc=FH=;|CJP~aK7>pC-ryz|gbQh%Ipq<0hIbK-)?1ZlAUE)5eu%gJ}?CK<akGv#0x1Xg;fwz1@6&kzPEL?s@HxhH=Rh7wm#c>;^!$XdVj!&D16sVuVr`tJ5Yb&7yvk^9x6mAZL$OXZEzV0R7HFen-Ci7U;*~XJ;zF42k)8Z-gd@{6>0TIhmMQCToz#FlhYqi0FWD}YL?McMc)D$Udq`)~F`-~!Y9li#~@NLY)7#m~Fy=ucIG?OSFSK{QNmX9HOSuZV^8;`Kk7?4WDCW5U5=X51(Nh6&HA*}}-ZThZ+Rozq-D&f1sKuC`7mW<<rDNUQ)M+!su50y!!wF<9-9#9Mm?ZA0xJ`P56ED@X=5l}}hc-r_Kfn%W5!Y8Iigz}N<{M*_KX)L7s#`}&=JqR`EF%-!<>}yU8LH6`vRj2+jJC5|80f-&3vvkB@QBx<y?pKbqMH9Fcz%NQQ);V1XK`}D$Pj&^w$FK$T%g)<$>8spKiU-<V#VQa;)!J+J<4xEsl1w|8`<V7V)<=whf3&lw7@fyZPHCVtf21g1bO_H{dr@Ea5M7CxWZ}QqZVW)<;WL-k33~Gl$gZASY?VQ080RTqd8E}=91~g5zF5j_SqrMwMsD$AYTXV)ze1NM*YKtr{-9_vwZs5Pr28*Y0DWXMslgu1@u<*vSTN8fMk7+UZK}3fiHSA6lz7g<U$D9}sFMh|yjP>(AILXx{3vuk4D1`dsIN&xgR>dxuEI?YtyPA|_mdnk1^XR&iqWpiVnFsWjbJH4+=&=k<b9Nae^q@ZSA(&zH-JULNenSN8+}It5K5O6y60UUl37szBZR>@o&&s6-ZzRcCf^_#r=>s-B6}2tpp9<n#G|@o2eDMgs?3{6QD$h?m;1c@D*(q6UAd;%bm7&ZDY6~n(|jyeO*8!j9t{JQF;^oe0MX3Y3GilZZpY$&Mf4Wa<k4;#KKDav=)>XJ!BFu@p<8-nJQ;52XwAWEk#HeJk7ob-IRHt=bt#&Z9jmOX<mcjLuU_lbY8E~Tano~lfv@6B7FF6F60+rTCwPAbHu&kPCrW{p4?Rva*G$kga*dYow40TNbco<gYuB{EX=g{x^~*ijd!}4+?9`6Xpb%O|YV3>?o)T$W9yFC1Qp{~joeV){$ZWm=g^WT_J=@z3&FNC@?<CokYS)KAGT<>__3sNg>*%}_;DgV*zz&xhzU91nN)FCqYqz8kh|Qe3Nkw>E_JE1}<&Mdo<Q__*&TC^7ytz0G6v9>CA4fOEA=QAx+q`U!OeI2mXzyfK1S2aO;^RtpO{2qShGvA-wp#ZjPZSb~I$6)Z4wbdm!As}@z9hVbTyxR*q^M7-dAT#*j%Ev`N_p-1QN-Gn7ntLrVT(RHp~Y7R&caG&iT#(bn$iWI1wn95^r*tP&PyiA0|U1MaH8W(GTU$9Zbduv>?GCU3-c1ca;ZbZM5Pl1iJK~2e@m{=E%c=Ig=E_Z?%Uv8Q1i|aeW6FW>IzlK5@RhxLa```Vr3auy2!N03mqm<xTt1}V_fe{O3S&;M8>m^a#-CfE_&xFn}BDwK~1^_cx)4jPbZZi5K|P@%6V-KC&T@j6+91ucL-$?vfr*ejvX0rypab5{4Ou3)!Afry98$+91+PT+FK^Eln5hXEUp#Vhm}m|Bxbriq*zY0;1S3}b$=Wr0w@_BM2SVB;Ws=^L1fFi+wsJsqf81yj!K3Ufrh6G#A1JyfpA?nSV}%dVNy6V)-<VZf(}#A;fjs16Bb4sgQHw(_%_tL`-oDcr2DSMf&>|pSxIh-Lzp}0>-OJsq$n1~n1tv-wZm=UK!_r;YIr}FCG5;dU}l`2EQ%J^?dzWdxETV9_U>Re0$>k)yVEkHXpEC<oSwNg(6r21HoZ5W;3SdSQ5IyK#>yTF4@-~zwDR58(sZSV_xwxeJ%8;i?aOAY$tM5LMp_!gm%szAiR2iaDdIX)N|Vq>dRuo?N%l4dw`7l8vCt=<SsDPv73=^(Vu~ovV;UQI-B)cNc0&kX#FT@!R*QO}54IRluy)x!yWNqe14dk+fRft9*ZsTTc2^a(v7Zl!2u-Xif;ov)Q|hw@p^!k!o1bt+!b;lkv5lRe8h{RT1J3Nk;Db=&JiULK&mF>+@pwZ65t$3cQKJa^9$|wr<2~Aak5KDW^nO*=PpT6ZL%EZLC>u)UM0!cOL%!>IrI%j^0fOHLGeE~cp7W$M8C+4RS_T<bdc=hruVBr?tb_DC-*qNcSX)gXhN`w@Fb3dpL`Q)|&*FAY*RB#zY~HRvL>4w6{J%mk^dWol2&cAJ0j;x5zxi4CCyX*BRZW;FXzhFK2yHAw`p(;%7mH&XS&Ylr&e9?rrJd$J$gdtg6v{*!l^9iotuC2o(;DhJ5vS@h+{OV>2PdlhMip(Cz<UeSECsV_?RXd#$uK_^`xA(t!Egqu2x~O2i!$uPL}HP5F$3(PxVa&0W42mM2Cc_FO`N;EVkgW-Om!VpAK41lB16}m;P*s(ysP}|I>(OMjuB1|<8xCx`=0#Q@8Km%#CD1`uV2foOg`^)y;qQah89`G9UM{J%_phTrVggdt`P}32ll7}`$mE~0x>QADeELwbr;3LE=p&TXtaq&zL!>w_a~L_wBMy3Wp-bV&Q3<XD(+kgJOk#G`>UrLo8`;fn%tAiWfK<Ex<UT1rwai9z~%wJ6W$i?<5EcNt}+F@lZbetOzcF!p}_oDvPsGwfYI1MZs5QG!Er@$Y|k)>_8He2Do%s7Z(R=t2xwg4eABjm!EEP@)5slI=ICPm*0fY3z32cKg|cgMXXF;iol$TmH(nc2E2E8;INVl4K229^N$S?%J8@6u9^O=kVN=eWjk?}TGWpo`BNojwmmsS7BbjBwj<Z7{Z*ybKEQ)uAXHMC*>^Q?NU@RK79p{sAB5Wp$cP8yU2pS2iXh5@96P4))^clenek`Xan;i~K?n%xJ<Vgy*8gfW~L=K-Qv|2<79a5mc%0dLF@}1ZAZT^~UquaxSSjuMl%GX-#=^j9&Y#Tnjo^Y_&TO(lTk$Fbz6dac=4WS~*F$K0#Y$tBEHfSluFn`^tL~blug-~drsKNr{?Or9buZG^3<n#u`)4(FsW_?V><GGU2Ue#rmqCG|=$eNq#lT0+%AOPSJmaz<QH&159q(L?{PN)nKfO1Ub*Z_gXiVHrYtbDM;7-On{v4UgDnR3<%wi~-)s0^Syu)6`@(kWfGU4eubS=tW`%Tg?^Udqo2vFQ36W&S+b4@1uE6S!=Ptt5k3ArP`vK%1233+*VQSOoSk807A*kYmk*`i$&<D3_%WA0bo)<f6!HwnarJDbSc$Q70IsOBro`#YnG4V5p@13Jc5hl@SCMK|3o80x=&3h71Z5e-b%g50NW%^-&Z;a~77+g`6dr%~=4|$grAeO3IPrgX9seWc!y$zQgsGwJgE!3z0jGG%`f6czuB5K3%?Now+>{OhtoLW>;L6T0jK*jbpGNSE)WcR4yZtu+vncoIZ9h8TiFsae0-!dQ8cOVThVZ6kqTPWF!xYW+ui)8qfk~BSM~Ly?}!nRfVv^9Py$;3n0@ae4#CqD$KkuYF=#&S)=3>{wbVp(%_dp5!%=&;#-|hJ7R#PSQ6N}Bc`Ta7Aqohw&Z|a1X`cr23Mnp@4ZNBJ72918gU)hll`!2a#T)XM5u_pkht+r{QjmLz<g+elxGq?9MojKp|>S5KH2+(lL%K?i{M~U6!HOV1v!C<GQ<iR0Rq@8SD#n2^-QDCf@_nL^MGQ2O`h1sikh}rpM(KaC|CzJ=jJ;+Bya8KT4`L9_#3nsAg1E*mMs;VrodI0m2&j#n(-U6K?*Ad>Of--A<?r|+>A@5MJJo96n&}F<|p9nX6wQz3X?D^fp4)6!+ReiW`o`Da^+6N{fndo_GpbZV&~v56B&-JAIq(%qzqFr)2Qh(UL@{PvHfseTovU5%VIVvv_{f8rSNZ~a9z2P&zh~hZb~O&pYg`QZq^!X>aSwW%h;$2GpA4Cws{IiKCCx|zpGL4=z*SKudLMiGCIA+)ximrF((jBXsr{BEfW7EDZQf??V9ECD7$Cz8Me)8JM1YYb^rVu{=67hpI-m)|1Bvr?E')))


_PRICE_FLOOR = 1
_MARKET_PARAMS = {
    "WHEAT": (25, 10000, 400, "sqrt", 0.8, "log", 0.2),
    "CARROT": (35, 10000, 450, "log", 0.2, "sqrt", 0.7),
    "TOMATO": (60, 10000, 200, "linear", 0.4, "sqrt", 0.6),
    "STRAWBERRY": (120, 10000, 100, "sqrt", 0.7, "linear", 1.6),
    "MELON": (250, 10000, 300, "log", 0.2, "sq", 3.6),
    "EGG": (50, 10000, 332, "linear", 0.4, "log", 0.2),
    "MILK": (160, 10000, 122, "sqrt", 0.6, "linear", 1.6),
    "WOOL": (200, 10000, 105, "log", 0.2, "sq", 3.2),
    "FERTILIZER": (100, 10000, 200, "linear", 0.4, "linear", 0.4),
}
_WEED_STATE = {0: {}, 1: {}}
_WEED_REPLAY_STEPS = 8


def _get(value, key, default=None):
    if isinstance(value, dict):
        return value.get(key, default)
    getter = getattr(value, "get", None)
    if callable(getter):
        return getter(key, default)
    return getattr(value, key, default)


def _copy_action(action):
    action = copy.deepcopy(action or {})
    return {
        "farmer": list(action.get("farmer") or ["PASS"]),
        "hands": [list(order or ["PASS"]) for order in (action.get("hands") or [])],
        "market": [list(order) for order in (action.get("market") or [])],
    }


def _seat(obs):
    return 1 if int(_get(obs, "player", 0) or 0) == 1 else 0


def _farm(obs, seat):
    farms = list(_get(obs, "farms", []) or [])
    return farms[seat] if seat < len(farms) else {}


def _align_hands(action, obs):
    action = _copy_action(action)
    expected = len(_get(_farm(obs, _seat(obs)), "hands", []) or [])
    hands = list(action.get("hands") or [])
    if len(hands) < expected:
        hands.extend([["PASS"] for _ in range(expected - len(hands))])
    action["hands"] = [list(order or ["PASS"]) for order in hands[:expected]]
    return action


def _tile_at(farm, position):
    try:
        x, y = int(position[0]), int(position[1])
        return (_get(farm, "tiles", []) or [])[y][x]
    except (IndexError, TypeError, ValueError):
        return "LOCKED"


def _trace_actor_action(actions, step, actor):
    trace = actions[min(max(int(step), 0), len(actions) - 1)] or {}
    if actor == "farmer":
        return list(trace.get("farmer") or ["PASS"])
    hands = trace.get("hands", []) or []
    return list(hands[actor] if actor < len(hands) else ["PASS"])


def _weed_repair_action(obs, action, actions, step):
    action = _align_hands(action, obs)
    seat = _seat(obs)
    game = _WEED_STATE[seat]
    if step == 0 or step < game.get("last_step", -1):
        game = {"last_step": step, "active": {}}
        _WEED_STATE[seat] = game
    game["last_step"] = step
    farm = _farm(obs, seat)
    positions = [_get(farm, "farmer"), *list(_get(farm, "hands", []) or [])]
    unit_actions = [action.get("farmer", ["PASS"]), *list(action.get("hands") or [])]
    active = game["active"]

    for actor, transaction in list(active.items()):
        index = 0 if actor == "farmer" else int(actor) + 1
        if index >= len(unit_actions):
            active.pop(actor, None)
            continue
        age = step - transaction["start"]
        if age == 1:
            unit_actions[index] = list(transaction["intended"])
        elif 2 <= age <= 1 + _WEED_REPLAY_STEPS:
            unit_actions[index] = _trace_actor_action(actions, step - 1, actor)
        else:
            active.pop(actor, None)

    for index, (position, intended) in enumerate(zip(positions, unit_actions)):
        actor = "farmer" if index == 0 else index - 1
        if actor in active or not isinstance(intended, list) or not intended:
            continue
        if intended[0] not in ("BUILD_PASTURE", "PLANT"):
            continue
        tile = _tile_at(farm, position)
        if not isinstance(tile, dict) or tile.get("kind") != "WEED":
            continue
        active[actor] = {"start": step, "intended": list(intended)}
        unit_actions[index] = ["DIG"]

    action["farmer"] = unit_actions[0] if unit_actions else ["PASS"]
    action["hands"] = unit_actions[1:]
    return _align_hands(action, obs)


def _shape(name, value):
    value = max(0.0, float(value))
    if name == "linear":
        return value
    if name == "sq":
        return value * value
    if name == "sqrt":
        return math.sqrt(value)
    if name == "log":
        return math.log1p(value)
    if name == "log10":
        return math.log10(1.0 + value)
    raise ValueError(name)


def _market_price(item, inventory):
    base, equilibrium, scale, below_func, below_target, above_func, above_target = (
        _MARKET_PARAMS[item]
    )
    if inventory < equilibrium:
        amplitude = below_target * base / _shape(below_func, scale)
        price = base + amplitude * _shape(below_func, equilibrium - inventory)
    else:
        amplitude = above_target * base / _shape(above_func, scale)
        price = base - amplitude * _shape(above_func, inventory - equilibrium)
    return max(_PRICE_FLOOR, int(round(price)))


def _is_sell(order):
    return (
        isinstance(order, (list, tuple))
        and len(order) >= 3
        and order[0] == "SELL"
        and order[1] in _MARKET_PARAMS
    )


def _impact_score(obs, order):
    if not _is_sell(order):
        return float("-inf")
    item = str(order[1])
    try:
        quantity = max(0, int(order[2]))
    except (TypeError, ValueError):
        return 0.0
    market = _get(obs, "market", {}) or {}
    inventory = _get(market, "inventory", {}) or {}
    prices = _get(market, "prices", {}) or {}
    current_inventory = int(_get(inventory, item, 10000) or 0)
    current_quote = float(
        _get(prices, item, _market_price(item, current_inventory)) or 0
    )
    later_quote = float(_market_price(item, current_inventory + quantity))
    return float(quantity) * max(0.0, current_quote - later_quote)


def _impact_slots(obs, action):
    action = _copy_action(action)
    market = list(action.get("market") or [])
    rows = [
        (_impact_score(obs, order), -index, list(order))
        for index, order in enumerate(market)
        if _is_sell(order)
    ]
    if len(rows) < 2:
        return action
    rows.sort(reverse=True)
    ranked = iter(row[2] for row in rows)
    action["market"] = [next(ranked) if _is_sell(order) else order for order in market]
    return action


def agent(obs):
    try:
        step = min(max(0, int(_get(obs, "step", 0) or 0)), len(_ACTIONS) - 1)
        action = _weed_repair_action(obs, _copy_action(_ACTIONS[step]), _ACTIONS, step)
        return _align_hands(_impact_slots(obs, action), obs)
    except (AttributeError, IndexError, KeyError, TypeError, ValueError, OverflowError):
        farm = _farm(obs, _seat(obs))
        return {
            "farmer": ["PASS"],
            "hands": [["PASS"] for _ in (_get(farm, "hands", []) or [])],
            "market": [],
        }


def _kaggle_submission_entrypoint(obs):
    return agent(obs)
