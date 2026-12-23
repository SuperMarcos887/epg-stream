import gzip
import os
import re
import shutil
import tempfile
import requests
import xml.etree.ElementTree as ET

# ==============================================================================
# 1. LE 29 SORGENTI EPG COMPLETE
# ==============================================================================
EPG_URLS = [
    # Nazionali e Sky Sport Italia / Cinema / DAZN
    "http://epg-guide.com/wltv.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_IT1.xml.gz",
    # Sky Sport Germania & Austria 1-8
    "https://epgshare01.online/epgshare01/epg_ripper_DE1.xml.gz",
    # Sport 1-2 CZ
    "https://epgshare01.online/epgshare01/epg_ripper_CZ1.xml.gz",
    # Slovacchia: Eurosport 1-2 HD SK
    "https://epgshare01.online/epgshare01/epg_ripper_SK1.xml.gz",
    # Match! Canali Sport Russia
    "https://epgshare01.online/epgshare01/epg_ripper_UA1.xml.gz",
    # Eleven Sports 1-4 PL
    "https://epgshare01.online/epgshare01/epg_ripper_PL1.xml.gz",
    # Olanda: Ziggo Sport 1-5
    "https://epgshare01.online/epgshare01/epg_ripper_NL1.xml.gz",
    # Spagna: DAZN 1-2 Bar
    "https://epgshare01.online/epgshare01/epg_ripper_ES1.xml.gz",
    # Setanta Sports 1 & 2 HD + Go3 Sport 1-3 & Open (Lettonia / Baltici)
    "https://epgshare01.online/epgshare01/epg_ripper_LV1.xml.gz",
    # Albania: Sport 1-6 (mappati su Tring Sport 1-6)
    "https://epgshare01.online/epgshare01/epg_ripper_AL1.xml.gz",
    # Norvegia: V Sport 1-3 & V Sport+
    "https://epgshare01.online/epgshare01/epg_ripper_NO1.xml.gz",
    # Arena Sport Premium 1 e Arena Sport 2-5 (Bosnia / Serbia)
    "https://epgshare01.online/epgshare01/epg_ripper_RS1.xml.gz",
    # Abu Dhabi Sports 1 & 2 HD + STARZPLAY Sports 1-3
    "https://epgshare01.online/epgshare01/epg_ripper_AE1.xml.gz",
    # Arena Sport 1-10 HR (Croazia) & SportKlub 1-12 HR
    "https://epgshare01.online/epgshare01/epg_ripper_HR1.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_SPORTKLUB1.xml.gz",
    # Svizzera RSI LA 1-2
    "https://epgshare01.online/epgshare01/epg_ripper_CH1.xml.gz",
    # Brasile: ESPN 1-6 + SporTV 1-3
    "https://epgshare01.online/epgshare01/epg_ripper_BR1.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_BR2.xml.gz",
    # Messico: ESPN 1-4 & Sky Sports 16 (LaLiga)
    "https://epgshare01.online/epgshare01/epg_ripper_MX1.xml.gz",
    # Sud America (Uruguay): DSPORTS, DSPORTS 2, DSPORTS +
    "https://epgshare01.online/epgshare01/epg_ripper_UY1.xml.gz",
    # TNT Sports 1-4 UK/Irlanda + Sky Sports Premier League IE
    "https://epgshare01.online/epgshare01/epg_ripper_IE1.xml.gz",
    # Sport TV 1-7 Portogallo & Eleven Sports PT
    "https://epgshare01.online/epgshare01/epg_ripper_PT1.xml.gz",
    # USA: CBS Golazo Network, Fox Deportes HD, Fox Sports 4K
    "https://epgshare01.online/epgshare01/epg_ripper_US2.xml.gz",
    # Fubo Sports Network (da Plex US)
    "https://epgshare01.online/epgshare01/epg_ripper_PLEX1.xml.gz",
    # beIN Sports 1-3 Australia
    "https://epgshare01.online/epgshare01/epg_ripper_AU1.xml.gz",
    # SPOTV 1-2 Filippine
    "https://epgshare01.online/epgshare01/epg_ripper_PH1.xml.gz",
    # Romania: Prima Sport 1-5 HD (RO1 + RO2 per aggiornamento quotidiano continuo)
    "https://epgshare01.online/epgshare01/epg_ripper_RO1.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_RO2.xml.gz",
]

# ==============================================================================
# 2. TARGET IDS (Tutti i tvg-id usati in canali.m3u e nelle varianti ammesse)
# ==============================================================================
TARGET_IDS = {
    # Romania: Prima Sport 1-5 HD
    "Prima.Sport.1.HD.ro", "Prima.Sport.2.HD.ro", "Prima.Sport.3.HD.ro",
    "Prima.Sport.4.HD.ro", "Prima.Sport.5.HD.ro",

    # Abu Dhabi Sports & STARZPLAY Sports (UAE)
    "AD.Sports.1.HD.ae", "AD.Sports.2.HD.ae",
    "STARZPLAY.Sports.1.ae", "STARZPLAY.Sports.2.ae", "STARZPLAY.Sports.3.ae",

    # Setanta Sports & Go3 Sport Baltici
    "Setanta.Sports.1.HD.lv", "Setanta.Sports.2.HD.lv",
    "Go3.Sport.1.HD.lv", "Go3.Sport.2.HD.lv", "Go3.Sport.3.HD.lv", "Go3.Sport.Open.HD.lv",

    # Albania: Tring Sport 1-7
    "Tring.Sport.1.al", "Tring.Sport.2.al", "Tring.Sport.3.al",
    "Tring.Sport.4.al", "Tring.Sport.5.al", "Tring.Sport.6.al", "Tring.Sport.7.al",

    # Norvegia: V Sport 1-3 & V Sport+
    "V.Sport.1.no", "V.Sport.2.no", "V.Sport.3.no", "V.Sport.+.no",

    # Arena Sport Bosnia / Serbia
    "Arena.PREMIUM.1.rs", "Arena.Sport.2.rs", "Arena.Sport.3.rs", "Arena.Sport.4.rs", "Arena.Sport.5.rs",

    # Arena Sport Croazia
    "Arena.Sport.1.HD.hr", "Arena.Sport.2.HD.hr", "Arena.Sport.3.HD.hr", "Arena.Sport.4.HD.hr",
    "Arena.Sport.5.HD.hr", "Arena.Sport.6.HD.hr", "Arena.Sport.7.HD.hr", "Arena.Sport.8.HD.hr",
    "Arena.Sport.9.HD.hr", "Arena.Sport.10.HD.hr",

    # SportKlub 1-12 Croazia
    "SportKlub.1.hr", "SportKlub.2.hr", "SportKlub.3.hr", "SportKlub.4.hr",
    "SportKlub.5.hr", "SportKlub.6.hr", "SportKlub.7.hr", "SportKlub.8.hr",
    "SportKlub.9.hr", "SportKlub.10.hr", "SportKlub.11.hr", "SportKlub.12.hr",

    # Sport 1-2 CZ & Eurosport SK
    "Sport1.cz", "Sport2.cz",
    "Eurosport.1.HD.sk", "Eurosport.2.HD.sk",

    # Olanda: Ziggo Sport 1-5
    "Ziggo.Sport.1.nl", "Ziggo.Sport.2.nl", "Ziggo.Sport.3.nl", "Ziggo.Sport.4.nl", "Ziggo.Sport.5.nl",

    # Spagna: DAZN Bar
    "DAZN.1.Bar.es", "DAZN.2.Bar.es",

    # Sud America: DSPORTS
    "DSPORTS.(COL).(DTSC).co", "DSPORTS.2.(DTS2).co", "DSPORTS.+(DTS+).co",

    # Match! Sport Russia
    "Match.TV.ru", "Match.Futbol.1.ru", "Match.Futbol.2.ru", "Match.Futbol.3.ru",
    "Match.Arena.ru", "Match.Premier.ru", "Match.Fight.ru",

    # Eleven Sports PL
    "Eleven.Sports.1.HD.pl", "Eleven.Sports.2.HD.pl", "Eleven.Sports.3.HD.pl", "Eleven.Sports.4.HD.pl",

    # Sky Sport Austria
    "Sky.Sport.Austria.1.HD.de", "Sky.Sport.Austria.2.HD.de", "Sky.Sport.Austria.3.HD.de", "Sky.Sport.Austria.4.HD.de",
    "Sky.Sport.Austria.5.HD.de", "Sky.Sport.Austria.6.HD.de", "Sky.Sport.Austria.7.HD.de", "Sky.Sport.Austria.8.HD.de",

    # Sky Sport Germania (sia formato con HD che senza HD per canali.m3u)
    "Sky.Sport.1.de", "Sky.Sport.2.de", "Sky.Sport.3.de", "Sky.Sport.4.de", "Sky.Sport.5.de",
    "Sky.Sport.6.de", "Sky.Sport.7.de", "Sky.Sport.8.de", "Sky.Sport.9.de", "Sky.Sport.10.de",
    "Sky.Sport.Top.Event.de", "Sky.Sport.Bundesliga.HD.de", "Sky.Sport.Bundesliga.1.HD.de",
    "Sky.Sport.Bundesliga.2.HD.de", "Sky.Sport.Bundesliga.3.HD.de", "Sky.Sport.Bundesliga.4.HD.de",
    "Sky.Sport.Bundesliga.5.HD.de",
    "Sky.Sport.Premier.League.HD.de", "Sky.Sport.Premier.League.de",
    "Sky.Sport.Mix.HD.de", "Sky.Sport.Mix.de",
    "Sky.Sport.Tennis.HD.de", "Sky.Sport.Tennis.de",
    "Sky.Sport.F1.HD.de", "Sky.Sport.F1.de",
    "Sky.Sport.News.de",

    # Portogallo Sport TV, DAZN PT (Eleven) & Disney PT
    "SPORT.TV1.HD.pt", "SPORT.TV2.HD.pt", "SPORT.TV3.HD.pt", "SPORT.TV4.HD.pt",
    "SPORT.TV5.HD.pt", "Sport.TV.6.HD.pt", "Sport.TV.7.HD.pt", "SPORT.TV+.HD.pt",
    "Sport.TV.1.pt", "Sport.TV.2.pt", "Sport.TV.3.pt", "Sport.TV.4.pt",
    "Sport.TV.5.pt", "Sport.TV.6.pt", "Sport.TV.7.pt",
    "DAZN.1.pt", "DAZN.2.pt", "DAZN.3.pt", "DAZN.4.pt", "DAZN.5.pt", "DAZN.6.pt",
    "eleven-sport1-pt", "eleven-sport2-pt", "eleven-sport3-pt", "eleven-sport4-pt", "eleven-sport5-pt", "eleven-sport6-pt",
    "Disney.Channel.HD.pt", "Disney.Junior.HD.pt",

    # Svizzera RSI LA 1-2
    "RSI.La.1.ch", "RSI.La.2.ch", "RSI.LA.2.ch",

    # ESPN Brasile, SporTV 1-3 & Fox Sports
    "ESPN.br", "ESPN.2.br", "ESPN.3.br", "ESPN.4.br", "ESPN.5.br", "ESPN.6.br", "Fox.Sports.2.br",
    "SporTV.br", "SporTV.2.br", "SporTV.3.br",

    # ESPN Messico & Sky Sports 16 (LaLiga)
    "ESPN.mx", "ESPN.MX.mx", "ESPN.2.mx", "ESPN.3.mx", "ESPN.4.mx",
    "Sky.Sports.16.mx",

    # TNT Sports & Sky Sports UK / Irlanda
    "TNT.Sports.1.uk", "TNT.Sports.2.uk", "TNT.Sports.3.uk", "TNT.Sports.4.uk", "TNT.Sports.Ultimate.uk",
    "TNT.Sports.1.HD.ie", "TNT.Sports.2.HD.ie", "TNT.Sports.3.HD.ie", "TNT.Sports.4.HD.ie",
    "Sky.Sports.Premier.League.HD.ie",

    # USA Sports
    "CBS.Sports.Golazo.Network.us", "CBS.Sports.Golazo.Network.us2",
    "Fox.Deportes.us", "Fox.Deportes.HD.us2",
    "Fox.Sports.1.us", "Fox.Sports.2.us", "Fox.Sports.4K.us2",
    "Fubo.Sports.1.us",

    # Australia beIN Sports
    "beIN.Sports.1.au", "beIN.Sports.2.au", "beIN.Sports.3.au",
    "beINSports1.au", "beINSports2.au", "beINSports3.au",

    # SPOTV Filippine
    "SPOTV.ph", "SPOTV.2.ph",

    # Sky Sport Italia & DAZN Italia & Eurosport IT
    "Sky.Sport.24.it", "Sky.Sport.Uno.it", "Sky.Sport.Calcio.it", "Sky.Sport.F1.it",
    "Sky.Sport.MotoGP.it", "Sky.Sport.Tennis.it", "Sky.Sport.Arena.it", "Sky.Sport.Max.it",
    "Sky.Sport.Golf.it", "Sky.Sport.Plus.it",
    "Sky.Sport.251.it", "Sky.Sport..251.it",
    "Sky.Sport.252.it", "Sky.Sport..252.it",
    "Sky.Sport.253.it", "Sky.Sport..253.it",
    "Sky.Sport.254.it", "Sky.Sport..254.it",
    "Sky.Sport.255.it", "Sky.Sport..255.it",
    "Sky.Sport.256.it", "Sky.Sport..256.it",
    "Sky.Sport.257.it", "Sky.Sport..257.it",
    "Sky.Sport.258.it", "Sky.Sport..258.it",
    "Sky.Sport.259.it", "Sky.Sport..259.it",
    "Sky.Sport.260.it", "Sky.Sport..260.it",
    "Sky.Sport.261.it", "Sky.Sport..261.it",
    "DAZN.1.it.it", "DAZN.2.it.it",
    "Eurosport.Italia.it", "Eurosport.2.Italia.it",
    "Milan.TV.it", "Inter.TV.it", "inter-it",

    # Sky Intrattenimento & Cinema Italia
    "Sky.Uno.it", "Sky.Atlantic.it", "Sky.Serie.it", "Sky.Investigation.it",
    "Sky.Arte.it", "Sky.Documentaries.it", "Sky.Nature.it",
    "Sky.Cinema.Uno.it", "Sky.Cinema.Uno.24.it", "Sky.Cinema.Uno.+24.it",
    "Sky.Cinema.Due.it", "Sky.Cinema.Collection.it", "Sky.Cinema.Family.it",
    "Sky.Cinema.Action.it", "Sky.Cinema.Suspense.it", "Sky.Cinema.Romance.it",
    "Sky.Cinema.Drama.it", "Sky.Cinema.Comedy.it",

    # Canali Nazionali Italia
    "Rai1.it", "Rai2.it", "Rai3.it", "Rete4.it", "Canale5.it", "Italia1.it",
    "la7", "Tv8.it", "Nove.it", "20Mediaset.it", "Rai4.it", "Iris.it",
    "RaiMovie.it", "RaiPremium.it", "Cielo.it", "TwentySeven.it", "La5.it",
    "RealTime.it", "QVC.it", "Rai5.it", "MediasetItalia2.it", "MediasetExtra.it",
    "DMAX.it", "RaiStoria.it", "RaiScuola.it", "RaiSport.it", "Supertennis.it",
    "Focus.it", "TopCrime.it", "Giallo.it", "Boing.it", "K2.it", "RaiGulp.it",
    "RaiYoyo.it", "Frisbee.it", "Cartoonito.it", "Super.it", "TgCom24.it",
    "RaiNews24.it", "SkyTG24.it", "Cine34.it", "MotorTrend.it",
}

# ==============================================================================
# 3. ID MAPPING (Normalizza e mappa varianti verso i target)
# ==============================================================================
ID_MAPPING = {
    # --- ALBANIA: TRING SPORT 1-6 (da epg_ripper_AL1.xml.gz) ---
    "Sport.1.al": ["Tring.Sport.1.al"],
    "Sport.2.al": ["Tring.Sport.2.al"],
    "Sport.3.al": ["Tring.Sport.3.al"],
    "Sport.4.al": ["Tring.Sport.4.al"],
    "Sport.5.al": ["Tring.Sport.5.al"],
    "Sport.6.al": ["Tring.Sport.6.al"],

    # --- NORVEGIA: V SPORT 1-3 & + (da epg_ripper_NO1.xml.gz) ---
    "V.Sport.1.Norway.(NO,nb-NO).no": ["V.Sport.1.no"],
    "V.Sport.2.Norway.(NO,nb-NO).no": ["V.Sport.2.no"],
    "V.Sport.3.Norway.(NO,nb-NO).no": ["V.Sport.3.no"],
    "V.Sport.+.Norway.(NO,nb-NO).no": ["V.Sport.+.no"],

    # --- SPORTKLUB 1-12 CROAZIA (da epg_ripper_SPORTKLUB1.xml.gz verso .hr) ---
    "SK.1.HD.(HR).ba": ["SportKlub.1.hr"],
    "SK.2.HR.(Portals).ba": ["SportKlub.2.hr"],
    "SK.3.HR.(Portals).ba": ["SportKlub.3.hr"],
    "SK.4.HD.HR.(Portals).ba": ["SportKlub.4.hr"],
    "SK.5.HD.HR.(Portal).ba": ["SportKlub.5.hr"],
    "SK.6.HR.(Portals).ba": ["SportKlub.6.hr"],
    "SK.7.HD.(HR).ba": ["SportKlub.7.hr"],
    "SK.8.HD.(HR).ba": ["SportKlub.8.hr"],
    "SK.9.HD.(HR).ba": ["SportKlub.9.hr"],
    "SK.10.HD.(HR).ba": ["SportKlub.10.hr"],
    "SK.11.HD.HR.(Portals).ba": ["SportKlub.11.hr"],
    "SK.12.HD.HR.(Portals).ba": ["SportKlub.12.hr"],

    # --- PRIMA SPORT ROMANIA (da RO1 e RO2 con parentesi) ---
    "Prima.Sport.1.ro": ["Prima.Sport.1.HD.ro"],
    "Prima.Sport.2.ro": ["Prima.Sport.2.HD.ro"],
    "Prima.Sport.3.ro": ["Prima.Sport.3.HD.ro"],
    "Prima.Sport.4.ro": ["Prima.Sport.4.HD.ro"],
    "Prima.Sport.5.ro": ["Prima.Sport.5.HD.ro"],
    "Prima.Sport.1.(HD).ro": ["Prima.Sport.1.HD.ro"],
    "Prima.Sport.2.(HD).ro": ["Prima.Sport.2.HD.ro"],
    "Prima.Sport.3.(HD).ro": ["Prima.Sport.3.HD.ro"],
    "Prima.Sport.4.(HD).ro": ["Prima.Sport.4.HD.ro"],
    "Prima.Sport.5.(HD).ro": ["Prima.Sport.5.HD.ro"],

    # --- NAZIONALI ITALIA (da wltv.gz e IT1) ---
    "rete4": ["Rete4.it"],
    "canale5": ["Canale5.it"],
    "italia1": ["Italia1.it"],
    "tv8": ["Tv8.it"],
    "TV8.HD.it": ["Tv8.it"],
    "cielo": ["Cielo.it"],
    "nove": ["Nove.it"],
    "italia2": ["MediasetItalia2.it"],
    "rai1": ["Rai1.it"],
    "rai2": ["Rai2.it"],
    "rai3": ["Rai3.it"],
    "rai4": ["Rai4.it"],
    "rai5": ["Rai5.it"],
    "raigulp": ["RaiGulp.it"],
    "raimovie": ["RaiMovie.it"],
    "rainews24": ["RaiNews24.it"],
    "raipremium": ["RaiPremium.it"],
    "raiscuola": ["RaiScuola.it"],
    "raisport": ["RaiSport.it"],
    "raistoria": ["RaiStoria.it"],
    "raiyoyo": ["RaiYoyo.it"],
    "skytg24": ["SkyTG24.it"],
    "la7": ["la7"],
    "LA7.it": ["la7"],

    # --- SVIZZERA RSI (da CH1) ---
    "RSI.LA.2.ch": ["RSI.LA.2.ch", "RSI.La.2.ch"],
    "RSI.La.2.ch": ["RSI.LA.2.ch", "RSI.La.2.ch"],
    "RSI.La.1.ch": ["RSI.La.1.ch"],

    # --- SKY SPORT CALCIO / 251-261 (da IT1 con doppio punto) ---
    "Sky.Sport..251.it": ["Sky.Sport..251.it", "Sky.Sport.251.it"],
    "Sky.Sport.251.it": ["Sky.Sport..251.it", "Sky.Sport.251.it"],
    "Sky.Sport..252.it": ["Sky.Sport..252.it", "Sky.Sport.252.it"],
    "Sky.Sport.252.it": ["Sky.Sport..252.it", "Sky.Sport.252.it"],
    "Sky.Sport..253.it": ["Sky.Sport..253.it", "Sky.Sport.253.it"],
    "Sky.Sport.253.it": ["Sky.Sport..253.it", "Sky.Sport.253.it"],
    "Sky.Sport..254.it": ["Sky.Sport..254.it", "Sky.Sport.254.it"],
    "Sky.Sport.254.it": ["Sky.Sport..254.it", "Sky.Sport.254.it"],
    "Sky.Sport..255.it": ["Sky.Sport..255.it", "Sky.Sport.255.it"],
    "Sky.Sport.255.it": ["Sky.Sport..255.it", "Sky.Sport.255.it"],
    "Sky.Sport..256.it": ["Sky.Sport..256.it", "Sky.Sport.256.it"],
    "Sky.Sport.256.it": ["Sky.Sport..256.it", "Sky.Sport.256.it"],
    "Sky.Sport..257.it": ["Sky.Sport..257.it", "Sky.Sport.257.it"],
    "Sky.Sport.257.it": ["Sky.Sport..257.it", "Sky.Sport.257.it"],
    "Sky.Sport..258.it": ["Sky.Sport..258.it", "Sky.Sport.258.it"],
    "Sky.Sport.258.it": ["Sky.Sport..258.it", "Sky.Sport.258.it"],
    "Sky.Sport..259.it": ["Sky.Sport..259.it", "Sky.Sport.259.it"],
    "Sky.Sport.259.it": ["Sky.Sport..259.it", "Sky.Sport.259.it"],
    "Sky.Calcio.10..260.it": ["Sky.Sport..260.it", "Sky.Sport.260.it"],
    "Sky.Calcio.11..261.it": ["Sky.Sport..261.it", "Sky.Sport.261.it"],

    # --- MILAN TV, INTER TV & SKY CINEMA UNO +24 ---
    "Inter.TV.it": ["Inter.TV.it", "inter-it"],
    "inter-it": ["inter-it", "Inter.TV.it"],
    "Milan.TV.it": ["Milan.TV.it"],
    "Sky.Cinema.Uno.+24.it": ["Sky.Cinema.Uno.+24.it", "Sky.Cinema.Uno.24.it"],

    # --- BEIN SPORTS AUSTRALIA (da AU1) ---
    "beINSports1.au": ["beINSports1.au", "beIN.Sports.1.au"],
    "beINSports2.au": ["beINSports2.au", "beIN.Sports.2.au"],
    "beINSports3.au": ["beINSports3.au", "beIN.Sports.3.au"],
    "beIN.Sports.1.au": ["beINSports1.au", "beIN.Sports.1.au"],
    "beIN.Sports.2.au": ["beINSports2.au", "beIN.Sports.2.au"],
    "beIN.Sports.3.au": ["beINSports3.au", "beIN.Sports.3.au"],

    # --- USA: GOLAZO, FOX DEPORTES, 4K & FUBO SPORTS (da US2 e PLEX1) ---
    "CBS.Sports.Golazo.Network.us2": ["CBS.Sports.Golazo.Network.us2", "CBS.Sports.Golazo.Network.us"],
    "CBS.Sports.Golazo.Network.us": ["CBS.Sports.Golazo.Network.us2", "CBS.Sports.Golazo.Network.us"],
    "Fox.Deportes.HD.us2": ["Fox.Deportes.HD.us2", "Fox.Deportes.us"],
    "Fox.Deportes.us": ["Fox.Deportes.HD.us2", "Fox.Deportes.us"],
    "Fox.Sports.4K.us2": ["Fox.Sports.4K.us2"],
    "plex.tv.Fubo.Sports.Network.plex": ["Fubo.Sports.1.us"],

    # --- PORTOGALLO SPORT TV & DAZN (ELEVEN) PT (da PT1) ---
    "SPORT.TV1.HD.pt": ["SPORT.TV1.HD.pt", "Sport.TV.1.pt"],
    "SPORT.TV2.HD.pt": ["SPORT.TV2.HD.pt", "Sport.TV.2.pt"],
    "SPORT.TV3.HD.pt": ["SPORT.TV3.HD.pt", "Sport.TV.3.pt"],
    "SPORT.TV4.HD.pt": ["SPORT.TV4.HD.pt", "Sport.TV.4.pt"],
    "SPORT.TV5.HD.pt": ["SPORT.TV5.HD.pt", "Sport.TV.5.pt"],
    "Sport.TV.6.HD.pt": ["Sport.TV.6.HD.pt", "Sport.TV.6.pt"],
    "Sport.TV.7.HD.pt": ["Sport.TV.7.HD.pt", "Sport.TV.7.pt"],
    "SPORT.TV+.HD.pt": ["SPORT.TV+.HD.pt"],
    "DAZN.1.pt": ["DAZN.1.pt", "eleven-sport1-pt"],
    "DAZN.2.pt": ["DAZN.2.pt", "eleven-sport2-pt"],
    "DAZN.3.pt": ["DAZN.3.pt", "eleven-sport3-pt"],
    "DAZN.4.pt": ["DAZN.4.pt", "eleven-sport4-pt"],
    "DAZN.5.pt": ["DAZN.5.pt", "eleven-sport5-pt"],
    "DAZN.6.pt": ["DAZN.6.pt", "eleven-sport6-pt"],

    # --- TNT SPORTS & SKY SPORTS IRLANDA / UK (da IE1) ---
    "TNT.Sports.1.HD.ie": ["TNT.Sports.1.HD.ie", "TNT.Sports.1.uk"],
    "TNT.Sports.2.HD.ie": ["TNT.Sports.2.HD.ie", "TNT.Sports.2.uk"],
    "TNT.Sports.3.HD.ie": ["TNT.Sports.3.HD.ie", "TNT.Sports.3.uk"],
    "TNT.Sports.4.HD.ie": ["TNT.Sports.4.HD.ie", "TNT.Sports.4.uk"],
    "TNT.Sports.1.ie": ["TNT.Sports.1.HD.ie", "TNT.Sports.1.uk"],
    "TNT.Sports.2.ie": ["TNT.Sports.2.HD.ie", "TNT.Sports.2.uk"],
    "TNT.Sports.3.ie": ["TNT.Sports.3.HD.ie", "TNT.Sports.3.uk"],
    "TNT.Sports.4.ie": ["TNT.Sports.4.HD.ie", "TNT.Sports.4.uk"],
    "Sky.Sports.Premier.League.ie": ["Sky.Sports.Premier.League.HD.ie"],

    # --- SKY SPORT GERMANIA (da DE1) ---
    "Sky.Sport.F1.de": ["Sky.Sport.F1.de", "Sky.Sport.F1.HD.de"],
    "Sky.Sport.Premier.League.de": ["Sky.Sport.Premier.League.de", "Sky.Sport.Premier.League.HD.de"],
    "Sky.Sport.Mix.de": ["Sky.Sport.Mix.de", "Sky.Sport.Mix.HD.de"],
    "Sky.Sport.Tennis.de": ["Sky.Sport.Tennis.de", "Sky.Sport.Tennis.HD.de"],
    "Sky.Sport.News.de": ["Sky.Sport.News.de"],

    # --- ESPN MESSICO & SKY SPORTS 16 (da MX1) ---
    "ESPN.MX.mx": ["ESPN.MX.mx", "ESPN.mx"],
    "ESPN.mx": ["ESPN.MX.mx", "ESPN.mx"],
    "Canal.Sky.Sports.16.mx": ["Sky.Sports.16.mx"],

    # --- BRASILE SPORTV (fallback da BR1 verso id canonici BR2) ---
    "São.Paulo/SP..SporTV.br": ["SporTV.br"],
    "São.Paulo/SP..SporTV.2.br": ["SporTV.2.br"],
    "São.Paulo/SP..SporTV.3..br": ["SporTV.3.br"],

    # --- SUD AMERICA DSPORTS (da UY1 verso id canali.m3u) ---
    "[SPOARHD].DSports.Argentina.HD.uy": ["DSPORTS.(COL).(DTSC).co"],
    "[DT2SPT].DirecTV2.Sports.uy": ["DSPORTS.2.(DTS2).co"],
    "[SPOPLH].DSports.+.HD.uy": ["DSPORTS.+(DTS+).co"],

    # --- MATCH TV RUSSIA (da UA1) ---
    "Матч.ТВ.HD.[RU].ua": ["Match.TV.ru"],
    "Матч.ТВ.[RU].ua": ["Match.TV.ru"],
    "Матч!.Футбол.1.HD.[RU].ua": ["Match.Futbol.1.ru"],
    "Матч!.Футбол.1.[RU].ua": ["Match.Futbol.1.ru"],
    "Матч!.Футбол.2.HD.[RU].ua": ["Match.Futbol.2.ru"],
    "Матч!.Футбол.2.[RU].ua": ["Match.Futbol.2.ru"],
    "Матч!.Футбол.3.HD.[RU].ua": ["Match.Futbol.3.ru"],
    "Матч!.Футбол.3.[RU].ua": ["Match.Futbol.3.ru"],
    "Матч!.Арена.HD.[RU].ua": ["Match.Arena.ru"],
    "Матч!.Арена.[RU].ua": ["Match.Arena.ru"],
    "Матч.Премьер.HD.[RU].ua": ["Match.Premier.ru"],
    "Матч.Премьер.[RU].ua": ["Match.Premier.ru"],
    "Матч!.Боец.[RU].ua": ["Match.Fight.ru"],

    # Abu Dhabi Sports & STARZPLAY Sports (da AE1)
    "en:.Abu.Dhabi.Sports.1.ae": ["AD.Sports.1.HD.ae"],
    "en:.Abu.Dhabi.Sports.2.ae": ["AD.Sports.2.HD.ae"],
    "Abu.Dhabi.Sports.1.ae": ["AD.Sports.1.HD.ae"],
    "Abu.Dhabi.Sports.2.ae": ["AD.Sports.2.HD.ae"],
    "en:.STARZPLAY.Sports.1.ae": ["STARZPLAY.Sports.1.ae"],
    "en:.STARZPLAY.Sports.2.ae": ["STARZPLAY.Sports.2.ae"],
    "en:.STARZPLAY.Sports.3.ae": ["STARZPLAY.Sports.3.ae"],

    # Arena Sport RS
    "Arena.Sport.Premium.1.rs": ["Arena.PREMIUM.1.rs"],
}

DISPLAY_NAMES = {
    # Tring Sport Albania
    "Tring.Sport.1.al": "Tring Sport 1",
    "Tring.Sport.2.al": "Tring Sport 2",
    "Tring.Sport.3.al": "Tring Sport 3",
    "Tring.Sport.4.al": "Tring Sport 4",
    "Tring.Sport.5.al": "Tring Sport 5",
    "Tring.Sport.6.al": "Tring Sport 6",
    "Tring.Sport.7.al": "Tring Sport 7",

    # V Sport Norvegia
    "V.Sport.1.no": "V Sport 1",
    "V.Sport.2.no": "V Sport 2",
    "V.Sport.3.no": "V Sport 3",
    "V.Sport.+.no": "V Sport+",

    # SportKlub Croazia
    "SportKlub.1.hr": "SportKlub 1",
    "SportKlub.2.hr": "SportKlub 2",
    "SportKlub.3.hr": "SportKlub 3",
    "SportKlub.4.hr": "SportKlub 4",
    "SportKlub.5.hr": "SportKlub 5",
    "SportKlub.6.hr": "SportKlub 6",
    "SportKlub.7.hr": "SportKlub 7",
    "SportKlub.8.hr": "SportKlub 8",
    "SportKlub.9.hr": "SportKlub 9",
    "SportKlub.10.hr": "SportKlub 10",
    "SportKlub.11.hr": "SportKlub 11",
    "SportKlub.12.hr": "SportKlub 12",

    # Disney PT
    "Disney.Channel.HD.pt": "Disney Channel",
    "Disney.Junior.HD.pt": "Disney Junior",

    # Prima Sport Romania
    "Prima.Sport.1.HD.ro": "Prima Sport 1 HD",
    "Prima.Sport.2.HD.ro": "Prima Sport 2 HD",
    "Prima.Sport.3.HD.ro": "Prima Sport 3 HD",
    "Prima.Sport.4.HD.ro": "Prima Sport 4 HD",
    "Prima.Sport.5.HD.ro": "Prima Sport 5 HD",

    # STARZPLAY Sports UAE
    "STARZPLAY.Sports.1.ae": "STARZPLAY Sports 1",
    "STARZPLAY.Sports.2.ae": "STARZPLAY Sports 2",
    "STARZPLAY.Sports.3.ae": "STARZPLAY Sports 3",

    # DSPORTS
    "DSPORTS.(COL).(DTSC).co": "DSPORTS",
    "DSPORTS.2.(DTS2).co": "DSPORTS 2",
    "DSPORTS.+(DTS+).co": "DSPORTS +",

    # Fubo Sports US
    "Fubo.Sports.1.us": "Fubo Sports Network",

    # Match TV Russia
    "Match.TV.ru": "Match!",
    "Match.Futbol.1.ru": "Match! Futbol 1",
    "Match.Futbol.2.ru": "Match! Futbol 2",
    "Match.Futbol.3.ru": "Match! Futbol 3",
    "Match.Arena.ru": "Match! Arena",
    "Match.Premier.ru": "Match! Premier",
    "Match.Fight.ru": "Match! Fight",
}

# ==============================================================================
# 4. MODULO DI TRADUZIONE RUSSO
# ==============================================================================
RU_TOURNAMENTS = {
    'Альфа-Банк Российская Премьер-Лига': 'Russian Premier League',
    'Российская Премьер-Лига': 'Russian Premier League',
    'Премьер-Лига': 'Premier League',
    'Премьер-лига': 'Premier League',
    'Чемпионат Италии': 'Serie A',
    'Чемпионат Испании': 'LaLiga',
    'Чемпионат Германии': 'Bundesliga',
    'Чемпионат Франции': 'Ligue 1',
    'Чемпионат Португалии': 'Primeira Liga',
    'Чемпионат Бразилии': 'Brasileirão',
    'Чемпионат Турции': 'Süper Lig',
    'Чемпионат России': 'Campionato Russo',
    'Чемпионат Европы': 'Campionati Europei',
    'Чемпионат мира': 'Campionati Mondiali',
    'Лига чемпионов УЕФА': 'UEFA Champions League',
    'Лига чемпионов': 'UEFA Champions League',
    'Лига Европы УЕФА': 'UEFA Europa League',
    'Лига Европы': 'UEFA Europa League',
    'Лига конференций': 'UEFA Conference League',
    'Единая лига ВТБ': 'VTB United League',
    'Кубок России': 'Coppa di Russia',
    'Кубок Италии': 'Coppa Italia',
    'Кубок Испании': 'Copa del Rey',
    'Кубок Сильнейших': 'Coppa dei Campioni',
    'Суперлига': 'Super League',
    'Журнал Серии А': 'Magazine Serie A',
    'Формула-1. Гаснут огни': 'Formula 1: Luci Spente',
}

RU_SPORTS_TERMS = {
    'Прямая трансляция': '🔴 LIVE',
    'Прямой эфир': '🔴 LIVE',
    'Трансляция': 'Diretta',
    'Баскетбол': 'Basket',
    'Волейбол': 'Volley',
    'Велокросс': 'Ciclocross',
    'Бокс голыми кулаками': 'Bare Knuckle Boxing',
    'Бокс': 'Boxe',
    'Художественная гимнастика': 'Ginnastica Ritmica',
    'Смешанные единоборства': 'MMA',
    'Футбол': 'Calcio',
    'Хоккей': 'Hockey',
    'Теннис': 'Tennis',
    'Автоспорт': 'Motorsport',
    'Женщины': 'Donne',
    'Мужчины': 'Uomini',
    'Финальный этап': 'Fase Finale',
    'Группы': 'Gironi',
    'Перед туром': 'Pre-partita',
    'Все на Матч!': 'Tutti su Match!',
    'Д/ф': 'Doc.',
    'Студия': 'Studio',
    'Обзор': 'Highlights',
    'Новости': 'News',
    'против': 'vs',
    'тур': 'Giornata',
    'в Москве': 'a Mosca',
    'в Нидерландах': 'in Olanda',
    'в Ливерпуле, Великобритания': 'a Liverpool (UK)',
    'в Миртл-Бич, США': 'a Myrtle Beach (USA)',
    'в Глазго, Великобритания': 'a Glasgow (UK)',
}

RU_TEAMS = {
    'Аталанта': 'Atalanta', 'Парма': 'Parma', 'Венеция': 'Venezia', 'Удинезе': 'Udinese',
    'Дженоа': 'Genoa', 'Милан': 'Milan', 'Интер': 'Inter', 'Комо 1907': 'Como 1907', 'Комо': 'Como',
    'Наполи': 'Napoli', 'Лацио': 'Lazio', 'Болонья': 'Bologna', 'Рома': 'Roma',
    'Сассуоло': 'Sassuolo', 'Фиорентина': 'Fiorentina', 'Торино': 'Torino', 'Лечче': 'Lecce',
    'Ювентус': 'Juventus', 'Верона': 'Verona', 'Кальяри': 'Cagliari', 'Эмполи': 'Empoli',
    'Монца': 'Monza',
    'Атлетико Мадрид': 'Atlético Madrid', 'Атлетико': 'Atlético Madrid', 'Барселона': 'Barcellona',
    'Валенсия': 'Valencia', 'Реал Мадрид': 'Real Madrid', 'Вильярреал': 'Villarreal',
    'Хетафе': 'Getafe', 'Леванте': 'Levante', 'Малага': 'Málaga', 'Реал Расинг': 'Racing Santander',
    'Осасуна': 'Osasuna', 'Атлетик': 'Athletic Bilbao', 'Реал Сосьедад': 'Real Sociedad',
    'Райо Вальекано': 'Rayo Vallecano', 'Севилья': 'Siviglia', 'Депортиво Алавес': 'Alavés',
    'Алавес': 'Alavés', 'Эльче': 'Elche', 'Реал Бетис': 'Real Betis', 'Бетис': 'Real Betis',
    'Эспаньол': 'Espanyol', 'РК Депортиво Ла-Корунья': 'Deportivo La Coruña',
    'Депортиво': 'Deportivo La Coruña', 'Сельта': 'Celta Vigo', 'Жирона': 'Girona',
    'Мальорка': 'Mallorca', 'Лас-Пальмас': 'Las Palmas', 'Вальядолид': 'Valladolid',
    'Витория Гимарайнш': 'Vitória Guimarães', 'Порту': 'Porto', 'Спортинг': 'Sporting CP',
    'Морейренсе': 'Moreirense', 'Эштрела': 'Estrela Amadora', 'Бенфика': 'Benfica',
    'Брага': 'Braga',
    'Аланьяспор': 'Alanyaspor', 'Трабзонспор': 'Trabzonspor', 'Галатасарай': 'Galatasaray',
    'Амед': 'Amed SK', 'Чорум': 'Çorum FK', 'Фенербахче': 'Fenerbahçe', 'Бешикташ': 'Beşiktaş',
    'Атлетико Паранаэнсе': 'Athletico Paranaense', 'Васко да Gamа': 'Vasco da Gama',
    'Витория': 'Vitória', 'Флуминенсе': 'Fluminense', 'Крузейро': 'Cruzeiro', 'Баия': 'Bahia',
    'Палмейрас': 'Palmeiras', 'Ремо': 'Remo', 'Сан-Паулу': 'São Paulo', 'Коринтианс': 'Corinthians',
    'Фламенго': 'Flamengo', 'Ботафого': 'Botafogo', 'Гремио': 'Grêmio', 'Интернасьонал': 'Internacional',
    'Атлетико Минейро': 'Atlético Mineiro', 'Сантос': 'Santos',
    'Ахмат': 'Akhmat', 'Родина': 'Rodina', 'Балтика': 'Baltika', 'Динамо': 'Dinamo',
    'Махачкала': 'Makhachkala', 'Зенит': 'Zenit', 'Ростов': 'Rostov', 'Краснодар': 'Krasnodar',
    'ЦСКА': 'CSKA Mosca', 'Крылья Советов': 'Krylya Sovetov', 'Оренбург': 'Orenburg',
    'Локомотив': 'Lokomotiv Mosca', 'Рубин': 'Rubin Kazan', 'Спартак': 'Spartak Mosca',
    'Акрон': 'Akron Tolyatti', 'Факел': 'Fakel', 'Москва': 'Mosca', 'Санкт-Петербург': 'San Pietroburgo',
    'Динамо-Урал': 'Dinamo-Ural', 'Уфа': 'Ufa',
    'Бавария': 'Bayern Monaco', 'Боруссия': 'Borussia', 'ПСЖ': 'Paris Saint-Germain',
}

CYRILLIC_TO_LATIN = {
    'А': 'A', 'Б': 'B', 'В': 'V', 'Г': 'G', 'Д': 'D', 'Е': 'E', 'Ё': 'Yo', 'Ж': 'Zh',
    'З': 'Z', 'И': 'I', 'Й': 'Y', 'К': 'K', 'Л': 'L', 'М': 'M', 'Н': 'N', 'О': 'O',
    'П': 'P', 'Р': 'R', 'С': 'S', 'Т': 'T', 'У': 'U', 'Ф': 'F', 'Х': 'Kh', 'Ц': 'Ts',
    'Ч': 'Ch', 'Ш': 'Sh', 'Щ': 'Shch', 'Ъ': '', 'Ы': 'Y', 'Ь': '', 'Э': 'E', 'Ю': 'Yu',
    'Я': 'Ya',
    'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'yo', 'ж': 'zh',
    'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm', 'н': 'n', 'о': 'o',
    'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u', 'ф': 'f', 'х': 'kh', 'ц': 'ts',
    'ч': 'ch', 'ш': 'sh', 'щ': 'shch', 'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu',
    'я': 'ya'
}


def translate_russian_text(text: str) -> str:
    if not text:
        return ""
    res = text
    for d in [RU_TOURNAMENTS, RU_SPORTS_TERMS, RU_TEAMS]:
        for k in sorted(d.keys(), key=len, reverse=True):
            v = d[k]
            pattern = re.compile(rf'(?<!\w){re.escape(k)}(?!\w)', re.IGNORECASE)
            res = pattern.sub(v, res)
    res = re.sub(r'(\d+)-[йяе]\s*Giornata', r'\1ª Giornata', res)
    out = [CYRILLIC_TO_LATIN.get(ch, ch) for ch in res]
    clean = "".join(out)
    return re.sub(r'\s+', ' ', clean).strip()


# ==============================================================================
# 5. LOGICA DI PARSING & GENERAZIONE EPG
# ==============================================================================
def resolve_target_ids(source_id: str) -> list[str]:
    """Risolve un channel ID sorgente verso i target ammessi."""
    if source_id in ID_MAPPING:
        return ID_MAPPING[source_id]
    if source_id in TARGET_IDS:
        return [source_id]
    return []


def download_file(url: str, dest_path: str) -> bool:
    print(f"[*] Download sorgente: {url}")
    try:
        r = requests.get(url, stream=True, timeout=45, headers={"User-Agent": "SuperTeo/2.0 EPG Downloader"})
        r.raise_for_status()
        with open(dest_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=512 * 1024):
                if chunk:
                    f.write(chunk)
        return True
    except Exception as e:
        print(f"[!] Errore durante il download da {url}: {e}")
        return False


def process_epg(output_gz_path: str = "epg.xml.gz"):
    temp_dir = tempfile.mkdtemp(prefix="superteo_epg_")
    merged_xml_path = os.path.join(temp_dir, "epg_merged.xml")

    channels_collected: dict[str, ET.Element] = {}
    programmes_collected: list[ET.Element] = []
    seen_programmes: set[tuple[str, str]] = set()

    try:
        for idx, url in enumerate(EPG_URLS):
            gz_path = os.path.join(temp_dir, f"source_{idx}.xml.gz")
            if not download_file(url, gz_path):
                continue

            try:
                with gzip.open(gz_path, "rb") as gz_in:
                    context = ET.iterparse(gz_in, events=("start", "end"))
                    _, root = next(context)

                    for event, elem in context:
                        if event == "end" and elem.tag == "channel":
                            raw_id = elem.attrib.get("id", "")
                            target_ids = resolve_target_ids(raw_id)
                            for tid in target_ids:
                                if tid not in channels_collected:
                                    new_ch = ET.Element("channel", {"id": tid})
                                    for child in list(elem):
                                        new_child = ET.SubElement(new_ch, child.tag, child.attrib)
                                        if child.tag == "display-name" and tid in DISPLAY_NAMES:
                                            new_child.text = DISPLAY_NAMES[tid]
                                        else:
                                            new_child.text = child.text
                                    channels_collected[tid] = new_ch
                            root.clear()

                        elif event == "end" and elem.tag == "programme":
                            raw_channel = elem.attrib.get("channel", "")
                            start_time = elem.attrib.get("start", "")
                            target_channels = resolve_target_ids(raw_channel)

                            for tch in target_channels:
                                prog_key = (tch, start_time)
                                if prog_key not in seen_programmes:
                                    seen_programmes.add(prog_key)
                                    new_prog = ET.Element("programme", elem.attrib)
                                    new_prog.attrib["channel"] = tch

                                    is_russian = tch.startswith("Match.")

                                    for child in list(elem):
                                        new_child = ET.SubElement(new_prog, child.tag, child.attrib)
                                        txt = child.text or ""
                                        if is_russian and child.tag in ("title", "desc") and txt:
                                            trans = translate_russian_text(txt)
                                            new_child.text = trans
                                        else:
                                            new_child.text = txt

                                    programmes_collected.append(new_prog)
                            root.clear()

            except Exception as e:
                print(f"[!] Errore durante il parsing di {url}: {e}")

        print(f"\n[+] Canali unificati estratti: {len(channels_collected)}")
        print(f"[+] Programmi totali indicizzati: {len(programmes_collected)}")

        # Verifica canali chiave
        canali_verifica = [
            "Prima.Sport.1.HD.ro", "Prima.Sport.2.HD.ro", "Prima.Sport.3.HD.ro",
            "SportKlub.1.hr", "SportKlub.2.hr", "SportKlub.12.hr",
            "Ziggo.Sport.1.nl", "SporTV.br", "STARZPLAY.Sports.1.ae",
            "DAZN.1.Bar.es", "DSPORTS.(COL).(DTSC).co", "Fubo.Sports.1.us",
            "Sky.Sports.Premier.League.HD.ie", "Sky.Sports.16.mx",
            "Eurosport.1.HD.sk", "Match.TV.ru", "Match.Arena.ru",
            "Rete4.it", "Canale5.it", "Italia1.it", "Tv8.it",
            "RSI.LA.2.ch", "Sky.Sport..251.it", "beINSports1.au",
            "CBS.Sports.Golazo.Network.us2", "SPORT.TV1.HD.pt",
            "TNT.Sports.1.HD.ie", "Sky.Sport.F1.de", "ESPN.MX.mx",
            "Tring.Sport.1.al", "Tring.Sport.2.al", "Tring.Sport.3.al",
            "Go3.Sport.1.HD.lv", "Go3.Sport.2.HD.lv", "Go3.Sport.3.HD.lv", "Go3.Sport.Open.HD.lv",
            "V.Sport.1.no", "V.Sport.2.no", "V.Sport.3.no", "V.Sport.+.no",
            "Disney.Channel.HD.pt", "Disney.Junior.HD.pt",
            "DAZN.1.pt", "DAZN.5.pt",
            "eleven-sport1-pt", "inter-it", "Eurosport.Italia.it"
        ]
        print("\n--- STATO VERIFICA CANALI CHIAVE ---")
        for ck in canali_verifica:
            presente = "SI" if ck in channels_collected else "NO"
            progs = sum(1 for p in programmes_collected if p.attrib.get("channel") == ck)
            print(f" - {ck:<34}: Canale presente = {presente:<3} | Programmi = {progs}")

        # Generazione XML finale
        root_out = ET.Element("tv", {"generator-info-name": "SuperTeo EPG Generator 2.0"})
        for ch_elem in channels_collected.values():
            root_out.append(ch_elem)
        for pr_elem in programmes_collected:
            root_out.append(pr_elem)

        tree = ET.ElementTree(root_out)
        tree.write(merged_xml_path, encoding="utf-8", xml_declaration=True)

        print(f"\n[*] Compressione finale in {output_gz_path}...")
        with open(merged_xml_path, "rb") as f_in:
            with gzip.open(output_gz_path, "wb", compresslevel=9) as f_out:
                shutil.copyfileobj(f_in, f_out)

        out_size_mb = os.path.getsize(output_gz_path) / (1024 * 1024)
        print(f"[OK] File EPG generato con successo: {output_gz_path} ({out_size_mb:.2f} MB)")

    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    process_epg("epg.xml.gz")
