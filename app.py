import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import difflib
import re
import os
from google import genai
from pydantic import BaseModel, Field

st.set_page_config(page_title="Legális Szürkezóna & Manipuláció-Detektor", page_icon="⚖️", layout="wide")

class ManipulacioElemzes(BaseModel):
    kockazati_index: int = Field(description="0-tól 100-ig terjedő manipulációs kockázati pontszám")
    valodi_szandek: str = Field(description="Rövid összefoglaló: őszinte közlésről, kritikáról vagy manipulációról van-e szó")
    azonositott_trukkok: list[str] = Field(description="A szövegben talált pszichológiai trükkök és manipulatív mondatok magyarázata")
    hasonlo_modell: str = Field(description="A katalógus-modellek közül melyikre hasonlít leginkább (vagy 'Egyik sem')")
    rejto_idezet: str = Field(description="Egyetlen valódi, szó szerinti Rejtő Jenő-idézet a megadott 50-es listából")
    rejto_magyarazat: str = Field(description="Egyetlen rövid, közérthető mondat arról, hogyan cseng össze az idézet a fenti átveréssel")

REJTO_AFORIZMAK = [
    "„Uram! A késemért jöttem!” – „Hol hagyta?” – „Valami matrózban.” (A három testőr Afrikában)",
    "„Nem lehet mindenki pék! Valakinek enni is kell a kiflit.” (Piszkos Fred, a kapitány)",
    "„Aki sokat kérdez, annak hamar megfájdul a feje, vagy esetleg más testrésze is.” (A láthatatlan légió)",
    "„Kérem, én nem vagyok babonás, de ha egy fekete macska átmegy előttem, és utána elüt egy villamos, abban már van valami.” (Vesztegzár a Grand Hotelben)",
    "„Az élet olyan, mint egy nyári ruha: rövid és lyukas.” (A szőke ciklon)",
    "„Mindenki a maga szerencséjének a kovácsa, csak éppen van, akinek ellopták az üllőjét.” (Csontbrigád)",
    "„Egy úriember nem számol, ha fizet – legfeljebb utána sír.” (A tizennégy karátos autó)",
    "„A papír mindent elbír, főleg ha még pecsét is van rajta.” (Az előretolt helyőrség)",
    "„Aki mer, az nyer – de aki nagyon mer, az rendszerint veszít.” (Piszkos Fred közbelép)",
    "„Doktor úr, én nem vagyok beteg, csak a pénztárcám kapott tüdőgyulladást.” (A megkerült cirkáló)",
    "„Itt mindenki gyanús, aki nem lop!” (A három testőr Afrikában)",
    "„A becsület olyan, mint a fehér kesztyű: ha egyszer leesik a sárba, már hiába fújjuk.” (Az elátkozott part)",
    "„Az élet nehéz, de meghalni sem könnyű.” (Rejtő Jenő)",
    "„Ha rövid az élet, toldd meg egy ballépéssel.” (Rejtő Jenő)",
    "„Fel a fejjel, fiatal barátaim! Az élet olyan, mint az asszony: ingatag!” (Rejtő Jenő)",
    "„A sors olyan, mint egy részeges szabász...” (Rejtő Jenő)",
    "„Európában minden orosz gyanús, ha nem herceg.” (A tizennégy karátos autó)",
    "„A pénz nem boldogít, de jobb egy jaguárban sírni, mint egy villamoson.” (A tizennégy karátos autó)",
    "„Ha egy úriembernek nincs pénze, az még nem ok arra, hogy ne költsön.” (A tizennégy karátos autó)",
    "„Aki a sötétben tapogatózik, az ne csodálkozzon, ha pofonba nyúl.” (Piszkos Fred, a kapitány)",
    "„Egy valamirevaló csirkefogó mindig ad a látszatra.” (Piszkos Fred közbelép)",
    "„A bizalom szép dolog, de a lakat mégis biztosabb.” (A megkerült cirkáló)",
    "„Minden pofon jó helyre megy, csak nem mindig az kapja, akinek szánták.” (A három testőr Afrikában)",
    "„A jó modor az, amikor az ember úgy küldi el a másikat a pokolba, hogy az még várja az utazást.” (Vesztegzár a Grand Hotelben)",
    "„Az igazság mindig kiderül, legfeljebb már senkit sem érdekel.” (A láthatatlan légió)",
    "„Aki nem tud úszni, az ne másszon fel a fára!” (Piszkos Fred, a kapitány)",
    "„Egy jó üzletnél mindkét fél azt hiszi, hogy ő csapta be a másikat.” (A tizennégy karátos autó)",
    "„A remény hal meg utoljára, de előtte még alaposan megkínozza az embert.” (Csontbrigád)",
    "„Soha ne vitatkozz bolondokkal, mert lehúznak a saját szintjükre, és legyőznek a rutinjukkal.” (Rejtő Jenő)",
    "„A tapasztalat az a fésű, amit akkor kapunk, amikor már megkopaszodtunk.” (Rejtő Jenő)",
    "„A becsületes ember ott kezdődik, ahol a lehetőség véget ér.” (Az elátkozott part)",
    "„Ha minden kötél szakad, még mindig ott a nadrágszíj.” (Az előretolt helyőrség)",
    "„A bölcs ember hallgat, amikor nincs mit mondania – a többiek előadást tartanak.” (Vesztegzár a Grand Hotelben)",
    "„Nincs lehetetlen, csak tehetetlen.” (A három testőr Afrikában)",
    "„Aki korán kel, az egész nap álmos.” (Piszkos Fred, a kapitány)",
    "„A csoda az, amikor valaki visszaadja a kölcsönkért pénzt.” (A tizennégy karátos autó)",
    "„A hazugság addig él, amíg az igazság felhúzza a csizmáját.” (A láthatatlan légió)",
    "„Mindenki tévedhet, mondta a sündisznó, és lemászott a súrolókeféről.” (Piszkos Fred közbelép)",
    "„A türelem rózsát terem, de a türelmetlenség hamarabb hoz eredményt.” (A szőke ciklon)",
    "„A pénz beszél, a kutya ugat, az ember meg fizet.” (A megkerült cirkáló)",
    "„Jobb egy biztos veréb ma, mint egy bizonytalan túzok holnap – főleg ha a túzok már elrepült.” (Az elátkozott part)",
    "„A szerencse forgandó, csak nálam valahogy mindig elakad.” (Csontbrigád)",
    "„Aki másnak vermet ás, az előbb-utóbb elfárad.” (Az előretolt helyőrség)",
    "„Az okos ember más kárán tanul, a buta a sajátján sem.” (Vesztegzár a Grand Hotelben)",
    "„A világ egy nagy színház, csak a jegyeket osztották el igazságtalanul.” (A tizennégy karátos autó)",
    "„Minden jó, ha a vége jó – és ha még nem jó, akkor még nincs vége.” (A három testőr Afrikában)",
    "„A hitelezők emlékezete mindig jobb, mint az adósoké.” (A tizennégy karátos autó)",
    "„Aki fél a farkastól, az ne menjen az erdőbe, vagy vigyen magával puskát.” (A láthatatlan légió)",
    "„A nagy szavak mögött gyakran üres zsebek lapulnak.” (Piszkos Fred, a kapitány)",
    "„Ne higgy a szemednek, főleg ha valaki éppen belenyúlt a zsebedbe!” (A megkerült cirkáló)"
]
DEFAULT_TAKTIKAK = [
  {
    "id": "mlm_piramis",
    "nev": "Többszintű hálózati értékesítés (MLM / Ál-piramis)",
    "kategoria": "Közösségi és hálózati manipuláció",
    "jogi_hatarvonal": "Amíg van mögötte valós termék (túlárazott vitamin, kozmetikum, tisztítószer), nem minősül illegális piramisjátéknak, hiába származik a bevétel 90%-a a tagtoborzásból.",
    "pszichologiai_mechanizmus": "Sunk cost fallacy (elsüllyedt költségek csapdája), 'Te vagy a saját főnököd' illúzió, és a kudarc áthárítása.",
    "karosultak": "Az alsó szinteken belépő kisbefektetők 95–99%-a pénzt veszít, és tönkreteszi a baráti kapcsolatait.",
    "jogi_kockazat_1_10": 2,
    "moralis_kar_1_10": 9,
    "tipikus_beveteli_modell": "Kezdőcsomag-eladás + havi kötelező önfogyasztás",
    "top_argumentaciok": [
      "„A munkahelyed a legnagyobb piramisjáték: a főnököd gazdagodik rajtad!” → (Valójában a munkahelyen fix bért kapsz a munkádért, itt viszont te fizetsz azért, hogy dolgozhass.)",
      "„Csak azért nem sikerült, mert nem akartad eléggé / negatívak a barátaid.” → (A rendszer matematikai hibáját az áldozat önbecsülésére hárítja.)",
      "„Passzív jövedelem: építsd fel egyszer, és utána a tengerpartról keresel pénzt.” → (A hálózat folyamatos fluktuációja miatt soha nem lehet leállni a toborzással.)",
      "„Mi nem eladunk, hanem életminőséget és lehetőséget adunk át.” → (Kognitív átkeretezés, hogy ne érezd magad tukmáló ügynöknek.)",
      "„Nézd meg a gyémánt szintű vezetőt, milyen autóval jár!” → (Túlélési torzítás: az 1 nyertest mutogatják a 10 000 vesztes helyett.)"
    ],
    "def_belepo_koltseg": 150000, "def_havi_kiadas": 55000, "def_havi_bevetel": 12000, "def_ebredes_honap": 14, "def_halozat_meret": 2500
  },
  {
    "id": "prosperity_gospel",
    "nev": "Spirituális / Vallási alapú pénzgyűjtés ('Jóléti teológia')",
    "kategoria": "Érzelmi és transzcendens kizsákmányolás",
    "jogi_hatarvonal": "Az önkéntes adományozás és a vallásszabadság védelme alatt áll. Nem ígér szerződéses megtérülést, így nem minősül csalásnak.",
    "pszichologiai_mechanizmus": "Bűntudatkeltés, isteni jutalom ígérete, transzcendens félelem.",
    "karosultak": "Kiszolgáltatott, beteg vagy reményvesztett emberek, akik a megtakarításaikat adják oda.",
    "jogi_kockazat_1_10": 1,
    "moralis_kar_1_10": 10,
    "tipikus_beveteli_modell": "Adómentes adományok, tized, 'gyógyító' rendezvények",
    "top_argumentaciok": [
      "„Vess magot a hitből: amit most adsz, azt Isten tízszeresen adja vissza!” → (Szerencsejáték-mechanizmus transzcendens köntösben.)",
      "„Ha nem gyógyultál meg / nem lettél gazdag, még nem volt elég erős a hited (és az adományod).” → (Visszamenőleges önigazolás: az áldozat a hibás, ha nem működik.)",
      "„A pénz csak eszköz Isten művéhez, ne ragaszkodj az anyagiakhoz!” → (Miközben a vezető magánrepülővel jár.)",
      "„Aki megkérdőjelezi a vezetőt, az Isten felkentje ellen támad.” → (Kritikai gondolkodás teljes blokkolása félelemmel.)"
    ],
    "def_belepo_koltseg": 50000, "def_havi_kiadas": 40000, "def_havi_bevetel": 0, "def_ebredes_honap": 180, "def_halozat_meret": 4000
  },
  {
    "id": "pasztori_sugallat_isteni_akarat",
    "nev": "Spirituális tekintély-manipuláció ('Isten azt helyezte a szívemre...')",
    "kategoria": "Érzelmi és transzcendens kizsákmányolás",
    "jogi_hatarvonal": "Nem történik közvetlen fenyegetés vagy szerződéses kényszerítés. A vezető csak 'isteni sugallatként' fogalmazza meg az anyagi elvárást, így a hívek formálisan 'szabad akaratukból' fizetnek.",
    "pszichologiai_mechanizmus": "Tekintélyelvűség (Isten földi szócsövének szerepe), bűntudat és engedetlenségtől való félelem, csoportnyomás.",
    "karosultak": "Hívő közösségek tagjai, akik a kötelező tizeden felül is erejükön felül adakoznak.",
    "jogi_kockazat_1_10": 1,
    "moralis_kar_1_10": 9,
    "tipikus_beveteli_modell": "Tizeden felüli 'célzott adományok', építési alapok, 'prófétai' gyűjtések",
    "top_argumentaciok": [
      "„Imádkoztam a gyülekezetért, és az Úr azt helyezte a szívemre, hogy most 20 embernek kell áldozatot hoznia!” → (A vezető saját pénzügyi igényét Isten parancsaként csomagolja be.)",
      "„Nem én kérem ezt tőled, hanem Isten teszi próbára az engedelmességedet.” → (A személyes felelősség áthárítása a transzcendensre.)",
      "„A tized csak a kötelesség, az igazi áldás a tizeden felüli 'vetésnél' kezdődik!” → (Folyamatos emelése a tétnek, hogy soha ne érezd elégnek, amit adtál.)",
      "„Ne a józan eszedre és a bankszámládra nézz, hanem hitből cselekedj!” → (A racionális pénzügyi önvédelem bűnként való beállítása.)"
    ],
    "def_belepo_koltseg": 30000, "def_havi_kiadas": 50000, "def_havi_bevetel": 0, "def_ebredes_honap": 216, "def_halozat_meret": 1500
  },
  {
    "id": "biorezonancia_alternativ_diagnosztika",
    "nev": "Biorezonancia és áltudományos 'állapotfelmérő' készülékek",
    "kategoria": "Érzelmi és transzcendens kizsákmányolás",
    "jogi_hatarvonal": "A szerződésben és a lelet alján apróbetűvel szerepel, hogy 'nem minősül orvostechnikai eszköznek / orvosi diagnózisnak, csak közérzetjavító energetikai mérés'. Így nem valósul meg a kuruzslás tényállása.",
    "pszichologiai_mechanizmus": "Barnum-hatás (mindenkire igaz tünetek), fehérköpeny-szindróma, félelemkeltés nem létező 'nehézfém-terheléssel' vagy 'parazitákkal'.",
    "karosultak": "Krónikus fájdalommal vagy szorongással küzdő betegek, akik az orvosi kivizsgálás helyett hagynak ott tízezreket havonta.",
    "jogi_kockazat_1_10": 2,
    "moralis_kar_1_10": 9,
    "tipikus_beveteli_modell": "30–50 ezer Ft-os 'teljes testelemzés' -> havi 80–150 ezer Ft-os 'harmonizáló' kúrák és túlárazott cseppek",
    "top_argumentaciok": [
      "„A gép sejtszinten látja az energetikai blokkokat, évekkel azelőtt, hogy a laborvizsgálat kimutatná!” → (Tudományosan igazolhatatlan állítás, amivel megelőzik a kontrollvizsgálatot.)",
      "„A hagyományos orvoslás csak a tüneteket nyomja el, mi a valódi, lelki és energetikai okot szüntetjük meg.” → (Bizalomrombolás a bizonyítékokon alapuló orvoslással szemben.)",
      "„Most indult be a méregtelenítés, a rosszullét csak átmeneti 'gyógyulási krízis'.” → (Ha rosszabbul leszel a kezeléstől, azt is a módszer sikerének állítják be.)",
      "„Ez nem orvosi kezelés, hanem állapotfelmérés (lásd az apróbetűs részt).” → (Azonnali jogi hátraarc, ha számonkérik rajtuk a téves diagnózist.)"
    ],
    "def_belepo_koltseg": 45000, "def_havi_kiadas": 95000, "def_havi_bevetel": 0, "def_ebredes_honap": 12, "def_halozat_meret": 1800
  },
  {
    "id": "csodaszerek_anekdotikus_gyogyitas",
    "nev": "Csodaszerek és 'ismerősöm meggyógyult' típusú egészségügyi átverések",
    "kategoria": "Érzelmi és transzcendens kizsákmányolás",
    "jogi_hatarvonal": "Étrend-kiegészítőként regisztrálják őket (amihez nem kell klinikai hatásosságot bizonyítani), a gyógyhatást pedig nem a cég állítja hivatalosan, hanem 'elégedett vásárlók' és zárt Facebook-csoportok.",
    "pszichologiai_mechanizmus": "Kétségbeesés-kihasználás, anekdotikus bizonyítás ('az unokatestvéremnek eltűnt tőle a daganata'), összeesküvés-elméletek ('a gyógyszerlobbi eltitkolja').",
    "karosultak": "Súlyos, akár daganatos vagy autoimmun betegséggel küzdő emberek, akik a valódi terápiát halogatják vagy elhagyják.",
    "jogi_kockazat_1_10": 3,
    "moralis_kar_1_10": 10,
    "tipikus_beveteli_modell": "Filléres hatóanyagú kapszulák / elixírek eladása 40–100 ezer Ft-os havi csomagokban",
    "top_argumentaciok": [
      "„Az egyik ismerősömnek a 4. stádiumú daganata / hepatitis C fertőzése is eltűnt tőle 3 hónap alatt!” → (Ellenőrizhetetlen anekdota, ami elhallgatja a párhuzamos orvosi kezelést.)",
      "„A gyógyszergyáraknak nem érdekük, hogy meggyógyulj, ezért tiltják és támadják ezt a természetes kivonatot.” → (Mártírszerep felvétele a bizonyítékok hiányának elfedésére.)",
      "„Klinikai tesztek azért nincsenek, mert ez ősi természetes formula, nem fizettük le a hatóságokat.” → (A biztonságossági vizsgálatok megkerülésének ideológiája.)",
      "„Nincs veszítenivalód, egy próbát megér!” → (Valójában az időveszteség és a valódi terápia elhagyása életveszélyes.)"
    ],
    "def_belepo_koltseg": 80000, "def_havi_kiadas": 120000, "def_havi_bevetel": 0, "def_ebredes_honap": 9, "def_halozat_meret": 3000
  },
  {
    "id": "aukcios_armanipulacio",
    "nev": "Műtárgy- és festményaukciós ármanipuláció (Kamulicit & 'Árcsinálás')",
    "kategoria": "Információs aszimmetria",
    "jogi_hatarvonal": "Az aukciósház szabályzata szerint a kikiáltó a beadó megbízásából a limitárig maga is licitálhat ('chandelier bidding'). Utólag nem bizonyítható, hogy egy telefonos licitáló valódi vevő volt-e.",
    "pszichologiai_mechanizmus": "Társas bizonyíték ('ha más ennyit ad érte, biztosan ennyit ér'), versenyszellem-indukció, presztízs- és státuszféltés.",
    "karosultak": "Műtárgybefektetők és gyűjtők, akik a mesterségesen felpumpált 'rekordárak' alapján vásárolnak túlárazott képeket.",
    "jogi_kockazat_1_10": 2,
    "moralis_kar_1_10": 8,
    "tipikus_beveteli_modell": "20–25%-os vevői + eladói jutalék a felvert leütési árból, valamint saját készlet felértékelése",
    "top_argumentaciok": [
      "„A telefonos licitáló tartja az árat, megadja Ön a következőt?” → (Sokszor nincs valódi vevő a vonal túlsó végén, csak a vevő ingerküszöbéig húzzák fel az árat.)",
      "„Ez a művész most rekordáron kelt el, történelmi pillanat!” → ('Árcsináló' kamuleütés: a ház saját maga vagy egy strómanja üti le a képet, hogy az életmű többi darabját drágábban lehessen eladni.)",
      "„A műtárgy mindig értékálló befektetés, nem eszi meg az infláció.” → (A másodpiacon az aukciós jutalékok és a divat-ciklus miatt gyakran töredékéért sem eladható.)",
      "„Két külföldi gyűjtő is élénken érdeklődik a tétel iránt.” → (Ellenőrizhetetlen FOMO-keltés a licitálókban.)"
    ],
    "def_belepo_koltseg": 3500000, "def_havi_kiadas": 0, "def_havi_bevetel": 0, "def_ebredes_honap": 108, "def_halozat_meret": 300
  },
  {
    "id": "rejtett_hibak_kereskedelem",
    "nev": "Elhallgatott rejtett hibák és kozmetikázott áruk (Használtautó & Kereskedelem)",
    "kategoria": "Információs aszimmetria",
    "jogi_hatarvonal": "A szerződésbe beleírják, hogy 'megtekintett, kipróbált állapotban', vagy bizományosként / magánszemélyként értékesítenek. A vevőre hárítják a bizonyítási terhet.",
    "pszichologiai_mechanizmus": "Időnyomás ('már úton van egy másik vevő'), bizalomépítő barátkozás, kognitív disszonancia.",
    "karosultak": "Átlagfogyasztók, családok, akik megtakarításaikból vásárolnak autót, gépet vagy ingatlant.",
    "jogi_kockazat_1_10": 3,
    "moralis_kar_1_10": 8,
    "tipikus_beveteli_modell": "Hibás termék olcsó felvásárlása -> minimális esztétikai elfedés -> piaci csúcsáron történő eladás",
    "top_argumentaciok": [
      "„Idős orvos / nyugdíjas házaspár használta, csak garázsban állt.” → (Klasszikus érzelmi altatás a műszaki állapot ellenőrzése helyett.)",
      "„Most volt nagyszervizen, csak a számlák sajnos elkallódtak.” → (Ellenőrizhetetlen állítás, amivel megspórolják a valós karbantartást.)",
      "„Egy órát tudom tartani, mert már indultak érte vidékről kp-val.” → (Mesterséges sürgetés, hogy ne vidd el független átvizsgálásra.)",
      "„Kopó alkatrész / használatból eredő jelenség, erre nem vonatkozik a szavatosság.” → (A jogi felelősség azonnali lerázása a hiba jelentkezésekor.)"
    ],
    "def_belepo_koltseg": 2800000, "def_havi_kiadas": 45000, "def_havi_bevetel": 0, "def_ebredes_honap": 48, "def_halozat_meret": 450
  },
  {
    "id": "teleshop_ekszer_tv_surgetes",
    "nev": "Teleshop és ékszer-show tukmálás (Mesterséges leárazás & Visszaszámláló)",
    "kategoria": "Digitális és szerződéses csapdák",
    "jogi_hatarvonal": "Az 'eredeti ár' egy fiktív referenciaár, így a '40–70%-os kedvezmény' formálisan igaznak tűnik. A készlethiány-szimuláció nehezen ellenőrizhető élő adásban.",
    "pszichologiai_mechanizmus": "Visszaszámláló óra okozta pánik, horgonyzás-hatás (Anchoring), magányos nézők paraszociális kötődése a műsorvezetőhöz.",
    "karosultak": "Idősebb, magányos tévénézők, akik tömeggyártott, filléres bizsukat vagy silány eszközöket vesznek meg sokszoros áron.",
    "jogi_kockazat_1_10": 3,
    "moralis_kar_1_10": 7,
    "tipikus_beveteli_modell": "Filléres nagykereskedelmi áru eladása 10–20-szoros árréssel + emelt díjas hívásdíjak",
    "top_argumentaciok": [
      "„Csak ma este, csak ebben az adásban vágtuk le az árát 40%-kal, utána visszamegy az eredeti árra!” → (Az 'eredeti áron' soha senki nem vette meg, a leárazott ár is többszöröse a piaci értéknek.)",
      "„Már csak 3 darab maradt a raktáron, izzanak a vonalak, azonnal tárcsázzon!” → (Mesterséges hiányérzet-keltés, hogy ne legyen időd rákeresni az interneten a termék valódi árára.)",
      "„Ez nem csak egy ékszer, hanem egy generációkon át öröklődő befektetés!” → (Valójában aranyozott réz vagy szintetikus kő, aminek a használtpiaci értéke nulla.)",
      "„A szerkesztőm most szól a fülemre, hogy még 2 percet kaptunk!” → (Színészi dramaturgia a döntési kontroll kikapcsolására.)"
    ],
    "def_belepo_koltseg": 65000, "def_havi_kiadas": 35000, "def_havi_bevetel": 0, "def_ebredes_honap": 24, "def_halozat_meret": 4500
  },
  {
    "id": "fake_guru_course",
    "nev": "'Gazdagodj meg gyorsan' mentorprogramok és VIP kurzusok",
    "kategoria": "Információs aszimmetria",
    "jogi_hatarvonal": "Oktatási szolgáltatásként számlázzák, az apróbetűs részben pedig szerepel, hogy 'nincs garancia az eredményre'.",
    "pszichologiai_mechanizmus": "FOMO (kimaradástól való félelem), bérelt luxusautókkal demonstrált hamis tekintély.",
    "karosultak": "Pénzügyi nehézségekkel küzdő fiatalok és pályakezdők.",
    "jogi_kockazat_1_10": 2,
    "moralis_kar_1_10": 8,
    "tipikus_beveteli_modell": "Ingyenes webinárium -> 400–800 ezer Ft-os 'VIP' mentorálás",
    "top_argumentaciok": [
      "„Az iskola csak rabszolgának képez ki, én megtanítom az igazi pénzcsinálást.” → (Intézményellenes lázadásra építő bizalomépítés.)",
      "„Csak ma éjfélig él a 70%-os kedvezmény, utána örökre bezárjuk a kapukat!” → (Mesterséges sürgetés, hogy ne legyen időd utánanézni.)",
      "„Ha nincs rá 500 ezer forintod, pont azért kell kifizetned, hogy kitörj a csóróságból.” → (Kölcsönfelvételre és eladósodásra buzdítás.)",
      "„A tudás a legjobb befektetés, amit senki nem vehet el tőled.” → (Közhely, amivel bármilyen túlárazott PDF-et el lehet adni.)"
    ],
    "def_belepo_koltseg": 450000, "def_havi_kiadas": 30000, "def_havi_bevetel": 5000, "def_ebredes_honap": 6, "def_halozat_meret": 1200
  },
  {
    "id": "dark_patterns_sub",
    "nev": "Sötét mintázatok és lemondhatatlan előfizetések (Roach Motel)",
    "kategoria": "Digitális és szerződéses csapdák",
    "jogi_hatarvonal": "A felhasználó elfogadta az ÁSZF-et. A belépés 1 kattintás, a lemondáshoz postai levél vagy hosszas ügyfélszolgálati procedúra kell.",
    "pszichologiai_mechanizmus": "Döntési fáradtság, rejtett opt-out jelölőnégyzetek, halogatás kihasználása.",
    "karosultak": "Átlagfogyasztók, akik hónapokig fizetnek nem használt szolgáltatásokért.",
    "jogi_kockazat_1_10": 3,
    "moralis_kar_1_10": 7,
    "tipikus_beveteli_modell": "Automatikusan megújuló 'ingyenes' próbaidőszakok",
    "top_argumentaciok": [
      "„Próbáld ki 30 napig teljesen ingyen! (Bankkártyaadatok megadása kötelező)” → (A feledékenység monetizálása.)",
      "„Biztosan le akarod mondani? Ezzel elveszíted az összes VIP kedvezményedet!” → (Confirmshaming / veszteségkerülés aktiválása.)",
      "„A lemondási kérelmét rögzítettük, kollégánk 15 munkanapon belül telefonon keresi.” → (Időhúzás a következő számlázási ciklusig.)"
    ],
    "def_belepo_koltseg": 0, "def_havi_kiadas": 8900, "def_havi_bevetel": 0, "def_ebredes_honap": 18, "def_halozat_meret": 50000
  },
  {
    "id": "statusz_luxus_fogyasztas",
    "nev": "Státuszadó: Erőn felüli autóvásárlás, luxusórák és logózott ruhák",
    "kategoria": "Közösségi és hálózati manipuláció",
    "jogi_hatarvonal": "Teljesen szabad piaci vásárlás és lízingszerződés. A luxusipar a termék fizikai önköltségének 20–50-szeresét kéri el a márkanévért, amit a fogyasztó önként fizet ki.",
    "pszichologiai_mechanizmus": "Veblen-hatás (minél drágább, annál kívánatosabb), Diderot-effektus (egy luxustárgy magával rántja a többi cseréjét), kirekesztéstől való félelem.",
    "karosultak": "Középosztálybeli családok, akik vagyonépítés helyett lízingre, hitelre és értékvesztő státuszszimbólumokra égetik el a jövedelmüket.",
    "jogi_kockazat_1_10": 1,
    "moralis_kar_1_10": 7,
    "tipikus_beveteli_modell": "Magas árrésű luxuscikkek + hosszú futamidejű autófinanszírozási kamatok",
    "top_argumentaciok": [
      "„Ebben a körben nem jelenhetsz meg egy 10 éves autóval, mert nem vesznek komolyan üzletileg!” → (A szakmai hitelesség összekötése a hitelből vett lemezzel.)",
      "„Egy svájci luxusóra / designer táska nem kiadás, hanem értékálló befektetés!” → (Önigazolás: a legtöbb modell a bolt elhagyásakor veszít az értékéből.)",
      "„Megérdemlem ennyi munka után, csak egyszer élünk!” → (Az érzelmi jutalmazás használata a jövőbeli pénzügyi szabadság felélésére.)",
      "„A minőséget meg kell fizetni, ez 20 évig kitart.” → (Miközben 2 év múlva lecserélik az újabb kollekcióra.)"
    ],
    "def_belepo_koltseg": 4500000, "def_havi_kiadas": 280000, "def_havi_bevetel": 0, "def_ebredes_honap": 240, "def_halozat_meret": 15000
  },
  {
    "id": "csoportnyomas_nyaralas_sieles",
    "nev": "Társasági licit: 5 csillagos nyaralások és drága síelések kényszere",
    "kategoria": "Közösségi és hálózati manipuláció",
    "jogi_hatarvonal": "Idegenforgalmi szolgáltatás, ahol a vendég önként foglalja le a prémium csomagot. A kényszert a baráti/szülői közösség és a közösségi média gyakorolja.",
    "pszichologiai_mechanizmus": "Társas összehasonlítás, FOMO, 'ha nem posztolod, meg sem történt' kényszer, a gyerekek előtti szégyenkezés elkerülése.",
    "karosultak": "Családok, akik személyi kölcsönt vesznek fel egy 1 hetes alpesi síelésre vagy egzotikus útra, hogy tartsák a lépést a baráti körrel.",
    "jogi_kockazat_1_10": 1,
    "moralis_kar_1_10": 6,
    "tipikus_beveteli_modell": "Szezonális prémium turizmus + személyi kölcsönök és hitelkártya-kamatok",
    "top_argumentaciok": [
      "„Mindenki az osztályból / baráti körből Ausztriába megy síelni, nem maradhat ki pont a mi gyerekünk!” → (A szülői bűntudat és a gyerek közösségi státuszának monetizálása.)",
      "„Nem tárgyakat gyűjtünk, hanem élményeket, az emlékeinket senki nem veheti el!” → (Kognitív átkeretezés, amivel bármilyen túlárazott luxusút megindokolható.)",
      "„Ha már elmegyünk, ne spóroljunk, legyen all-inclusive 5 csillag, egész évben ezért dolgoztunk!” → (A mértéktartás megbélyegzése.)"
    ],
    "def_belepo_koltseg": 0, "def_havi_kiadas": 150000, "def_havi_bevetel": 0, "def_ebredes_honap": 216, "def_halozat_meret": 20000
  },
  {
    "id": "presztizs_maganiskola_buborek",
    "nev": "Presztízs-magániskolák és diplomagyárak (Kétes munkaerőpiaci értékkel)",
    "kategoria": "Információs aszimmetria",
    "jogi_hatarvonal": "Akkreditált vagy magán oktatási intézményként működnek. A tandíjért cserébe oktatást és papírt adnak, de a munkaerőpiaci megtérülésért nincs jogi garancia.",
    "pszichologiai_mechanizmus": "Elitizmus-illúzió ('a mi gyerekünk nem járhat átlagos iskolába'), szülői szorongás a gyerek jövője miatt, kapcsolatrendszer-ígéret.",
    "karosultak": "Szülők, akik milliókat fizetnek ki évente olyan képzésekért, amelyek végén a diploma vagy tudás alig ér többet az ingyenes állami képzésnél.",
    "jogi_kockazat_1_10": 1,
    "moralis_kar_1_10": 8,
    "tipikus_beveteli_modell": "Féléves/éves magas tandíjak + 'alapítványi hozzájárulások' és kötelező különprogramok",
    "top_argumentaciok": [
      "„Itt nemcsak diplomát kap, hanem egy életre szóló elit kapcsolatrendszert!” → (Sokszor csak hasonlóan eladósodott, státuszkereső családok gyerekei ülnek az évfolyamon.)",
      "„Az állami oktatás összeomlott, ha jót akarsz a gyerekednek, ez az egyetlen út.” → (Szülői pánikkeltés a kritikus ár-érték arány elemzése helyett.)",
      "„A gyerek jövőjén spórolni a legnagyobb bűn.” → (Érzelmi zsarolás, ami elnémít minden racionális pénzügyi számítást.)"
    ],
    "def_belepo_koltseg": 1000000, "def_havi_kiadas": 440000, "def_havi_bevetel": 0, "def_ebredes_honap": 180, "def_halozat_meret": 3000
  },
  {
    "id": "barati_rokoni_vissza_nem_fizetett_kolcson",
    "nev": "Rokoni és baráti 'kölcsönök', amik soha nem térnek vissza",
    "kategoria": "Érzelmi és transzcendens kizsákmányolás",
    "jogi_hatarvonal": "Írásos szerződés és tanúk nélkül adott készpénz vagy utalás ('ajándék' vagy 'közös költség' jogcímen). Peres úton szinte bizonyíthatatlan, a behajtás pedig a családi kapcsolat teljes felbomlásával járna.",
    "pszichologiai_mechanizmus": "Érzelmi zsarolás ('a családnak segíteni kell'), áldozatszerep felvétele, bűntudat-áthárítás (végül a hitelező érzi magát kínosan, ha rákérdez a saját pénzére).",
    "karosultak": "Empatikus, megbízható családtagok és barátok, akik a saját vésztartalékukat adják oda, és évekig hitegetik őket.",
    "jogi_kockazat_1_10": 1,
    "moralis_kar_1_10": 8,
    "tipikus_beveteli_modell": "Egyszeri nagyobb 'áthidaló segítség' + időszakos kisebb 'kisegítések' visszafizetés nélkül",
    "top_argumentaciok": [
      "„Csak jövő hónapig kell, amíg bejön az a nagy utalás / megkapom a bónuszt, te vagy az egyetlen, akire számíthatok!” → (Sürgősség és kizárólagos bizalom hízelgő kombinációja.)",
      "„Neked úgyis jól megy, nekem meg most ezen múlik mindenem – hát nem segít a család / egy igaz barát?” → (Morális kényszerítés: ha nem adsz, önzőnek állítanak be.)",
      "„Hogy kérheted most számon rajtam, amikor látod, milyen nehéz helyzetben vagyok?! Neked csak a pénz számít?” → (Támadás a legjobb védekezés: az adós megsértődik, hogy ne kelljen fizetnie.)",
      "„Amint egyenesbe jövök, kamatostul megadom, esküszöm!” → (Határidő nélküli ígéret, ami soha nem teljesül, mert mindig jön egy 'újabb vészhelyzet'.)"
    ],
    "def_belepo_koltseg": 1500000, "def_havi_kiadas": 25000, "def_havi_bevetel": 0, "def_ebredes_honap": 60, "def_halozat_meret": 1
  },
  {
    "id": "unit_linked_eletbiztositas",
    "nev": "Túlárazott befektetési életbiztosítások (Unit-Linked & Nyugdíjcsapdák)",
    "kategoria": "Pénzügyi és hitelkonstrukciók",
    "jogi_hatarvonal": "A szerződés apróbetűs részében és a TKM (Teljes Költségmutató) táblázatban szerepelnek a levonások. Mivel az ügyfél aláírta a tájékoztatót, teljesen legális, hogy az első 2–3 év befizetései az ügynök jutalékára és kezdeti költségekre mennek el.",
    "pszichologiai_mechanizmus": "Időskori szegénységtől való félelemkeltés, állami nyugdíj összeomlásával való riogatás, ismerős/rokon ügynök iránti bizalom kihasználása.",
    "karosultak": "Hosszú távra megtakarítani vágyó családok, akik 3–5 év után megszorulnak, felmondják a szerződést, és a befizetett pénzük töredékét kapják csak vissza.",
    "jogi_kockazat_1_10": 1,
    "moralis_kar_1_10": 8,
    "tipikus_beveteli_modell": "Az első 24–36 hónap befizetésének 70–100%-a kezdeti jutalékként levonva + éves 3–5%-os alapkezelési díjak",
    "top_argumentaciok": [
      "„Az állami nyugdíjrendszer 10 év múlva összeomlik, ha most nem lépsz, éhen halsz öregkorodra!” → (Pánikkeltés, amivel azonnal aláíratják a 20 éves szerződést.)",
      "„Ezt most rugalmasan kezelheted, bármikor hozzáférhetsz a pénzedhez!” → (Elhallgatják, hogy az első 3–5 évben a visszavásárlási érték szinte nulla.)",
      "„Az állam 20% adójóváírást ad rá, ez ingyen pénz!” → (Az adójóváírást teljes egészében felemésztik a rejtett biztosítói költségek.)",
      "„Barátként / ismerősként mondom, nekem is ilyen van, ez a legjobb a piacon.” → (A személyes bizalom monetizálása magas jutalékért.)"
    ],
    "def_belepo_koltseg": 0, "def_havi_kiadas": 45000, "def_havi_bevetel": 0, "def_ebredes_honap": 48, "def_halozat_meret": 8000
  },
  {
    "id": "ingyen_gyakornok_kizsakmanyolas",
    "nev": "Ingyenes vagy alulfizetett gyakornoki munka ('Tapasztalatért dolgozol')",
    "kategoria": "Közösségi és hálózati manipuláció",
    "jogi_hatarvonal": "Kötelező egyetemi szakmai gyakorlatként, önkéntes jogviszonyként vagy minimális diákbérért foglalkoztatják a fiatalokat. Mivel a gyakornok aláírja, hogy 'tanulási céllal' van jelen, a cég legálisan spórolja meg a teljes munkaidős bért.",
    "pszichologiai_mechanizmus": "Pályakezdői szorongás ('tapasztalat nélkül sehova nem vesznek fel'), hamis karrierígéret ('ha jól teljesítesz, felveszünk állományba'), alárendelt szerep elfogadtatása.",
    "karosultak": "Egyetemisták és pályakezdők, akikkel hónapokon át elvégeztetik a legunalmasabb adminisztratív és aljamunkát valódi mentorálás és fizetés nélkül.",
    "jogi_kockazat_1_10": 2,
    "moralis_kar_1_10": 7,
    "tipikus_beveteli_modell": "Ingyen munkaerővel kiváltott teljes állású pozíciók + rotáló gyakornoki fluktuáció",
    "top_argumentaciok": [
      "„Nálunk nem pénzt kapsz, hanem olyan referenciát és kapcsolati tőkét, ami megnyitja előtted a kapukat!” → (Fizetőeszközként használt üres ígéret.)",
      "„Mindenkinek a ranglétra legalján kell kezdenie, a fénymásolásból és kávéfőzésből is tanulsz!” → (A szakmai képzés hiányának ideologizálása.)",
      "„Ha a 6 hónap végén elégedettek vagyunk, akár főállású ajánlatot is kaphatsz.” → (A 6. hónap végén megköszönik a munkát, és felveszik a következő ingyen gyakornokot.)",
      "„Fiatal vagy még, ne a pénz motiváljon, hanem a szakmai alázat!” → (Bűntudatkeltés, ha a gyakornok megélhetési bérre kérdez rá.)"
    ],
    "def_belepo_koltseg": 0, "def_havi_kiadas": 180000, "def_havi_bevetel": 20000, "def_ebredes_honap": 6, "def_halozat_meret": 500
  },
  {
    "id": "szakertoi_elhallgatas_dragabb_termek",
    "nev": "Szakértői elhallgatás: Drága márkás termék ajánlása az olcsó helyett",
    "kategoria": "Információs aszimmetria",
    "jogi_hatarvonal": "Az orvos, gyógyszerész vagy szakértő nem mond valótlanságot: a drágább márkás gyógyszer vagy termék valóban hatásos. Jogilag nem mindig köteles külön felhívni a figyelmet arra, hogy létezik pontosan ugyanazzal a hatóanyaggal feleannyiba kerülő generikum.",
    "pszichologiai_mechanizmus": "Tekintélyelvűség (a fehér köpeny és a szakmai cím iránti feltétlen bizalom), egészségféltés ('az egészségemen nem spórolok'), információs kiszolgáltatottság.",
    "karosultak": "Betegek, idősek és laikus vásárlók, akik a gyártói jutalékok vagy magasabb árrés miatt 2–4-szeres árat fizetnek ugyanazért a hatóanyagért.",
    "jogi_kockazat_1_10": 1,
    "moralis_kar_1_10": 7,
    "tipikus_beveteli_modell": "Magasabb árrésű márkás készítmények értékesítése + gyártói ösztönzőprogramok",
    "top_argumentaciok": [
      "„Ezt a prémium készítményt ajánlom, ez a legmodernebb és legtisztább formula a piacon.” → (Elhallgatja, hogy a polcon mellette lévő generikum hatóanyaga milligrammra azonos.)",
      "„Az olcsóbb utánzatokban mások a vivőanyagok, én a saját családomnak is csak ezt az eredetit adnám.” → (Burkolt félelemkeltés az olcsóbb alternatívával szemben.)",
      "„Az egészségeden ne spórolj pár ezer forintot!” → (Érzelmi zsarolás, ami elnémítja a racionális ár-összehasonlítást.)"
    ],
    "def_belepo_koltseg": 0, "def_havi_kiadas": 22000, "def_havi_bevetel": 0, "def_ebredes_honap": 120, "def_halozat_meret": 10000
  }
]

REJTO_PAJZS = {
    "mlm_piramis": "„Nem vesztettem el a megtakarításomat, hanem vettem belőle egy háromszázötvenezer forintos vitamin-készletet és egy életre szóló emberismeretet – a barátaim meg amúgy is csak hátráltattak volna a jachtom megvásárlásában.”",
    "prosperity_gospel": "„Az égiek nem bankautomaták, kérem: ha most elvitték az utolsó húszezresemet is, az csak azért van, mert odafent épp egy nagyobb kamatú égi kötvényt állítanak ki a nevemre.”",
    "pasztori_sugallat_isteni_akarat": "„Én a pénzt közvetlenül a Teremtőnek utaltam; ha a karizmatikus pásztor közben vett belőle egy terepjárót, az már az ő elszámolási gondja lesz a túlvilágon.”",
    "biorezonancia_alternativ_diagnosztika": "„A körzeti orvos szerint kutya bajom, de a villogó műszer ötvenezerért kimutatta a sarki fény okozta auratörést – ha nem járok ide havonta, már rég elvitt volna a huzat.”",
    "csodaszerek_anekdotikus_gyogyitas": "„Ha javultam tőle, az a cseppek csodája; ha meg rosszabbul lettem, az csak a méregtelenítés diadala – ilyen biztosra még a lóversenyen sem lehet fogadni!”",
    "aukcios_armanipulacio": "„Kérem, én nem buktam rajta kétmilliót, hanem mecénássá nemesedtem: a kép ott lóg a falon, és a dédunokáim idejében majd biztosan felébred a műértő közönség.”",
    "rejtett_hibak_kereskedelem": "„Igaz, hogy a motorja már az első sarkon kiköpte a vezérműszíjat, de egy nyugdíjas svájci orvos garázsából származik – ha ráköltök még másfél milliót, legalább tudom, mi zörög benne.”",
    "teleshop_ekszer_tv_surgetes": "„Negyvenezerért vettem egy aranyozott rézgyűrűt, ami az eredeti árához képest féláron volt – igaz, hogy az eredeti árát csak a műsorvezető látta álmában.”",
    "fake_guru_course": "„A félmilliós tanfolyam azért nem hozott még egy fillért sem, mert a tizenkettedik leckénél tartok, és a milliárdossá válás titka nyilván a tizenharmadikban van elrejtve.”",
    "dark_patterns_sub": "„Havi nyolcezer forintot vonnak le egy olyan szolgáltatásért, amit sosem használok, de legalább edzésben tartom a bankkártyámat – majd jövő kedden felhívom őket.”",
    "statusz_luxus_fogyasztas": "„Lehet, hogy hónap végén vajas kenyéren élek, de amikor megállok a piros lámpánál, a szomszéd sávban ülő könyvelő is látja, hogy én egy másik ligában játszom.”",
    "csoportnyomas_nyaralas_sieles": "„Igaz, hogy személyi kölcsönből síeltünk egy hétig Ausztriában, de a fényképeket elnézve még a sógorom is sárgult az irigységtől – a családi emlékeken pedig nem szabad garasoskodni.”",
    "presztizs_maganiskola_buborek": "„Az igaz, hogy a diploma után ugyanannyit keres, mint az államiból kikerült unokatestvére, de legalább olyan úri társaságban töltötte a tizenkét évet.”",
    "barati_rokoni_vissza_nem_fizetett_kolcson": "„Másfél millió forintom bánja, de legalább kiderült, hogy a sógorom nemcsak szavahihetetlen, hanem még sértődékeny is – ennyi pénzért egy ilyen alapos jellemrajz ma már ajándék!”",
    "unit_linked_eletbiztositas": "„Igaz, hogy az első három évben befizetett másfél milliómból most még csak negyvenezer forint van a számlámon, de az ügynök szerint a tizennyolcadik évben már rakétaként lő ki a hozam – addig meg legalább nem költöm el hülyeségekre.”",
    "ingyen_gyakornok_kizsakmanyolas": "„Fél éve ingyen viszem a hátamon az egész osztály adminisztrációját, de a főnök tegnap megveregette a vállamat, és azt mondta, hogy fényes jövő áll előttem – az ilyen erkölcsi tőkét pedig nem lehet forintban mérni.”",
    "szakertoi_elhallgatas_dragabb_termek": "„Ugyanaz a hatóanyag van a háromszáz forintos tablettában is, de a négyezer forintosnak sokkal bizalomgerjesztőbb a doboza, és a patikus úr is olyan meggyőzően bólogatott, hogy biztosan jobban hat.”"
}

if "egyedi_taktikak" not in st.session_state:
    st.session_state["egyedi_taktikak"] = []

tiszta_alap = [x for x in DEFAULT_TAKTIKAK if isinstance(x, dict) and "nev" in x]
st.session_state["taktikak"] = tiszta_alap + st.session_state["egyedi_taktikak"]
df = pd.DataFrame(st.session_state["taktikak"])

st.title("⚖️ Legális Szürkezóna: Amorális, de Büntetlen Üzleti Elvek")
st.markdown("Ez az alkalmazás olyan üzleti, spirituális, kereskedelmi és digitális modelleket boncolgat, amelyek **súlyos anyagi vagy lelki kárt okoznak**, mégis **teljesen legálisak** maradnak. *(Kizárólag fogyasztóvédelmi és edukációs célokat szolgál.)*")

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📚 Katalógus & Kedvenc Érveik",
    "🔍 Élő AI & Szómágia-Detektor",
    "💸 'Megérési' Kalkulátor (Loser vs. Ötletgazda)",
    "📊 Jogi vs. Morális Mátrix",
    "➕ Új Taktika Hozzáadása",
    "📉 Vagyonrombolási Rangsor"
])

# --- 1. FÜL: KATALÓGUS & REJTŐ-PAJZSOK ---
with tab1:
    if not df.empty:
        kategoriak = ["Összes kategória"] + sorted(df["kategoria"].dropna().astype(str).unique().tolist())
        valasztott_kat = st.selectbox("Szűrés kategória szerint:", kategoriak)
        szurt_df = df if valasztott_kat == "Összes kategória" else df[df["kategoria"] == valasztott_kat]
        for _, row in szurt_df.iterrows():
            with st.expander(f"🚨 {row['nev']}  |  Jogi kockázat: {row['jogi_kockazat_1_10']}/10  |  Morális kár: {row['moralis_kar_1_10']}/10", expanded=True):
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown(f"**🛡️ Miért nem bünteti a jog?**\n{row['jogi_hatarvonal']}")
                    st.markdown(f"**💰 Bevételi modell:** `{row['tipikus_beveteli_modell']}`")
                with c2:
                    st.markdown(f"**🧠 Pszichológiai trükk:**\n{row['pszichologiai_mechanizmus']}")
                    st.markdown(f"**🎯 Kik a károsultak?**\n{row['karosultak']}")
                st.markdown("---")
                st.markdown("**🗣️ Kedvenc argumentációik (Top érvek és a valódi jelentésük):**")
                ervek = row.get("top_argumentaciok")
                if isinstance(ervek, list):
                    for erv in ervek:
                        st.markdown(f"- {erv}")
                pajzs_szoveg = REJTO_PAJZS.get(row.get("id", ""), "")
                if pajzs_szoveg:
                    st.info(f"🎩 **Az Áldozat Önámítási Pajzsa (Rejtő Jenő módra):** *{pajzs_szoveg}*")
# --- 2. FÜL: HIBRID AI & SZÓMÁGIA-DETEKTOR ---
with tab2:
    st.subheader("🔍 Élő AI & Szómágia-Detektor")
    try:
        alap_kulcs = st.secrets["GEMINI_API_KEY"]
    except Exception:
        alap_kulcs = os.environ.get("GEMINI_API_KEY", "")

    col_api1, col_api2 = st.columns([2, 1])
    with col_api1:
        if alap_kulcs:
            api_kulcs = alap_kulcs
            st.success("🟢 AI Elemzőmotor aktív (Szerveroldali Gemini API-kulccsal)")
        else:
            api_kulcs = st.text_input("Ingyenes Gemini API-kulcs (ha üres, az offline kulcsszókereső fut):", type="password")
    with col_api2:
        valasztott_ai_modell = st.selectbox(
            "AI modell verzió:",
            [
                "gemini-3.5-flash-lite",
                "gemini-3.8-flash",
                "gemini-3.6-flash",
                "gemini-helium"
            ],
            index=0
        )

    minta_szoveg = (
        "Kedves Testvéreim, fel szeretném hívni a figyelmeteket a Malakiás átokra, amiben arról van szó, "
        "hogy Istent csalták meg a tizeddel és az áldoznivalóval. Már Ábrahám is adott tizedet, ez örök kötelezettség!"
    )
    vizsgalt_szoveg = st.text_area("Vizsgálandó szöveg:", value=minta_szoveg, height=140)
    erzekenyseg = st.slider("Offline kulcsszókereső érzékenysége (ha nincs AI kulcs):", min_value=0.65, max_value=0.95, value=0.76, step=0.02)

    if st.button("🔎 Szöveg átvilágítása", type="primary"):
        if api_kulcs.strip():
            try:
                client = genai.Client(api_key=api_kulcs.strip())
                modell_lista = "\n".join([f"- {t['nev']} ({t['pszichologiai_mechanizmus']})" for t in st.session_state["taktikak"]])
                rejto_lista_str = "\n".join([f"- {idezet}" for idezet in REJTO_AFORIZMAK])

                prompt = f"""
                Elemezd az alábbi magyar nyelvű szöveget fogyasztóvédelmi és pszichológiai szempontból!
                Ha a szöveg csupán elemzi, kritizálja vagy parodizálja a manipulációt, akkor alacsony (0-15) kockázati pontszámot adj!
                
                Ismert modelljeink referenciaként:
                {modell_lista}
                
                Válassz egyetlen valódi, szó szerinti Rejtő Jenő-idézetet az alábbi ellenőrzött 50-es listából, amelyik leginkább ráillik a szöveg manipulációs trükkjére (NE találj ki új idézetet!):
                {rejto_lista_str}
                
                Vizsgálandó szöveg:
                \"\"\"{vizsgalt_szoveg}\"\"\"
                """
                with st.spinner("AI pszichológiai átvilágítás folyamatban..."):
                    response = client.models.generate_content(
                        model=valasztott_ai_modell,
                        contents=prompt,
                        config={
                            "response_mime_type": "application/json",
                            "response_schema": ManipulacioElemzes,
                            "temperature": 0.2,
                        },
                    )
                eredmeny = json.loads(response.text)
                pont = eredmeny["kockazati_index"]
                c1, c2 = st.columns([1, 2])
                with c1:
                    st.metric("AI Manipulációs Index", f"{pont} / 100")
                    if pont >= 60:
                        st.error("🔴 MAGAS MANIPULÁCIÓS VESZÉLY")
                    elif pont >= 25:
                        st.warning("🟡 KÖZEPES KOCKÁZAT")
                    else:
                        st.success("🟢 ALACSONY KOCKÁZAT")
                    st.caption(f"**Legközelebbi modell:** {eredmeny['hasonlo_modell']}")
                with c2:
                    st.markdown(f"**Értékelés:** {eredmeny['valodi_szandek']}")
                    if eredmeny["azonositott_trukkok"]:
                        st.markdown("**Feltárt pszichológiai trükkök:**")
                        for trukk in eredmeny["azonositott_trukkok"]:
                            st.markdown(f"- {trukk}")
                    st.info(f"🎩 **Rejtő-pajzs:** *{eredmeny['rejto_idezet']}*\n\n👉 {eredmeny['rejto_magyarazat']}")
            except Exception as e:
                st.error(f"API hiba történt (ellenőrizd a kulcsot vagy a kvótát): {e}")
        else:
            POZITIV_KIVETELEK = ["jókedvű adakozó", "szabad akarat", "nincs kényszer", "nem kötelező", "szívből jövő", "önkéntes támogatás"]
            MINTAK = {
                "1. Vallási tizedkényszer & átok-fenyegetés": ["malakiás", "átok", "tized", "áldoznivaló", "istent csal", "ábrahám is adott", "szívemre helyezte", "engedelmesség", "prófétai", "vess magot", "tízszeresen"],
                "2. MLM & Hálózati toborzó szómágia": ["passzív jövedelem", "anyagi függetlenség", "saját főnököd", "tengerpartról", "legnagyobb piramisjáték", "nem akarod eléggé", "gyémánt szint"],
                "3. Kuruzslás & Csodaszer-ígéretek": ["sejtszinten", "gyógyszerlobbi", "energetikai blokk", "méregtelenítés", "gyógyulási krízis", "ismerősöm meggyógyult", "közérzetjavító"],
                "4. Teleshop, VIP kurzus & Hamis sürgetés": ["csak ma", "éjfélig", "utolsó lehetőség", "bezárul a kapu", "izzanak a vonalak", "eredeti árra", "iskola rabszolgának"],
                "5. Aukciós kamulicit & Rejtett hibák": ["telefonos licitáló", "rekordáron", "értékálló befektetés", "idős orvos", "garázsban állt", "elkallódtak a számlák"],
                "6. Státuszadó & Magániskolai zsarolás": ["nem vesznek komolyan", "másik ligában", "csak egyszer élünk", "élményeket gyűjtünk", "elit kapcsolatrendszer", "gyerek jövőjén spórolni"],
                "7. Sötét előfizetések & Rokoni kölcsön": ["próbáld ki ingyen", "elveszíted a kedvezményed", "15 munkanapon belül", "egyetlen, akire számíthatok", "kamatostul megadom"],
                "8. Biztosítási ügynök, gyakornok & szakértő": ["állami nyugdíj összeomlik", "adójóváírás", "ingyen pénz", "tapasztalatot szerzel", "szakmai alázat", "legtisztább formula"]
            }
            szoveg_lower = vizsgalt_szoveg.lower()
            szavak_a_szovegben = re.findall(r'\w+', szoveg_lower)
            talalt_pozitiv = [p for p in POZITIV_KIVETELEK if p in szoveg_lower]
            talalatok, osszes_talalat = [], 0
            for kategoria, kulcsszavak in MINTAK.items():
                megtalalt_szavak = []
                for kw in kulcsszavak:
                    if kw in szoveg_lower:
                        megtalalt_szavak.append(kw)
                    elif " " not in kw and len(kw) >= 4:
                        kozeliek = difflib.get_close_matches(kw, szavak_a_szovegben, n=1, cutoff=erzekenyseg)
                        if kozeliek:
                            megtalalt_szavak.append(f"{kozeliek[0]} (~{kw})")
                if megtalalt_szavak:
                    osszes_talalat += len(megtalalt_szavak)
                    talalatok.append((kategoria, megtalalt_szavak))
            manipulacios_index = min(100, osszes_talalat * 18)
            col_d1, col_d2 = st.columns([1, 2])
            with col_d1:
                st.metric("Offline Manipulációs Index", f"{manipulacios_index} / 100")
            with col_d2:
                if talalatok:
                    for kat, szavak in talalatok:
                        st.markdown(f"- **{kat}** → `{', '.join(szavak)}`")
                elif talalt_pozitiv:
                    st.info("A szöveg az önkéntes, örömteli adakozást hangsúlyozza.")
                else:
                    st.info("Nem találtam tipikus manipulációs kulcsszavakat.")
# --- 3. FÜL: "MEGÉRÉSI" KALKULÁTOR (LOSER VS. ÖTLETGAZDA) ---
with tab3:
    st.subheader("💸 'Megérési' Kalkulátor: Mennyit bukik a 'Loser' vs. Mennyit nyer az Ötletgazda?")
    st.markdown("Modellezd, mennyibe kerül egy átlagos résztvevőnek a rendszer az **'ébredésig' (awakening)**, és mekkora vagyon koncentrálódik közben a piramis csúcsán!")

    model_nevek = [item["nev"] for item in st.session_state["taktikak"]]
    valasztott_modell_nev = st.selectbox("Válassz alapmodellt (vagy állítsd át a számokat kézzel):", model_nevek)
    aktiv_modell = next(item for item in st.session_state["taktikak"] if item["nev"] == valasztott_modell_nev)

    k_col1, k_col2 = st.columns(2)
    with k_col1:
        st.markdown("#### 👤 Az Átlagos Belépő ('Loser') Paraméterei")
        belepo_dij = st.number_input("Belépési / kezdőcsomag / kurzus díja (Ft):", min_value=0, max_value=10000000, value=int(aktiv_modell.get("def_belepo_koltseg", 150000)), step=10000)
        havi_kiadas = st.number_input("Havi kötelező vásárlás / adomány / előfizetés (Ft/hó):", min_value=0, max_value=2000000, value=int(aktiv_modell.get("def_havi_kiadas", 50000)), step=5000)
        havi_bevetel = st.number_input("Átlagos havi visszaosztás / jutalék (Ft/hó):", min_value=0, max_value=2000000, value=int(aktiv_modell.get("def_havi_bevetel", 10000)), step=2000)
        ebredes_honap = st.slider("Hány hónap alatt 'ébred fel' (mikor száll ki)?", min_value=1, max_value=240, value=int(aktiv_modell.get("def_ebredes_honap", 12)))

    with k_col2:
        st.markdown("#### 👑 Az Ötletgazda / Rendszergazda Skálázása")
        halozat_meret = st.number_input("Hány belépőt / áldozatot ér el a rendszer összesen (fő)?", min_value=1, max_value=1000000, value=int(aktiv_modell.get("def_halozat_meret", 2500)), step=100)
        otletgazda_reszesedes = st.slider("Ötletgazda(k) tiszta haszonkulcsa a befizetéseken (%):", min_value=10, max_value=100, value=65)
        jogvedelmi_koltseg = st.number_input("Ügyvédek, PR és 'jótékonysági' mosdatás éves költsége (M Ft):", min_value=0, max_value=500, value=15)

    havi_netto_buko = havi_kiadas - havi_bevetel
    eves_loser_veszteseg = belepo_dij + (havi_netto_buko * min(12, ebredes_honap))
    teljes_loser_veszteseg = belepo_dij + (havi_netto_buko * ebredes_honap)

    osszes_befolyt_penz = halozat_meret * (belepo_dij + (havi_kiadas * ebredes_honap))
    otletgazda_brutto_nyeresege = osszes_befolyt_penz * (otletgazda_reszesedes / 100.0)
    otletgazda_netto_nyeresege = otletgazda_brutto_nyeresege - (jogvedelmi_koltseg * 1_000_000 * (ebredes_honap / 12.0))

    st.markdown("---")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Loser 1. évi vesztesége", f"-{eves_loser_veszteseg:,.0f} Ft".replace(",", " "))
    m2.metric(f"Loser teljes bukása ({ebredes_honap} hó)", f"-{teljes_loser_veszteseg:,.0f} Ft".replace(",", " "), delta="Ébredésig realizált kár", delta_color="inverse")
    m3.metric("Rendszer teljes bevétele", f"{osszes_befolyt_penz / 1_000_000:,.1f} M Ft".replace(",", " "))
    m4.metric("Ötletgazda(k) tiszta profitja", f"+{otletgazda_netto_nyeresege / 1_000_000:,.1f} M Ft".replace(",", " "), delta="Teljesen legális haszon")

    honapok = list(range(0, ebredes_honap + 1))
    loser_egyenleg = [-belepo_dij - (havi_netto_buko * h) for h in honapok]
    otletgazda_egyenleg_m = [((halozat_meret * (belepo_dij + havi_kiadas * h) * (otletgazda_reszesedes / 100.0)) / 1_000_000) for h in honapok]

    g_col1, g_col2 = st.columns(2)
    with g_col1:
        fig_loser = go.Figure()
        fig_loser.add_trace(go.Scatter(x=honapok, y=loser_egyenleg, mode="lines+markers", name="Belépő egyenlege (Ft)", line=dict(color="#ef4444", width=3)))
        fig_loser.add_vline(x=ebredes_honap, line_dash="dash", line_color="gray", annotation_text="Awakening (Kiszállás)")
        fig_loser.update_layout(title="👤 A 'Loser' pénzügyi lejtmenete az ébredésig (Ft)", xaxis_title="Hónapok száma", yaxis_title="Kumulatív egyenleg (Ft)", height=380)
        st.plotly_chart(fig_loser, use_container_width=True)

    with g_col2:
        fig_guru = go.Figure()
        fig_guru.add_trace(go.Scatter(x=honapok, y=otletgazda_egyenleg_m, mode="lines+markers", name="Ötletgazda profitja (M Ft)", line=dict(color="#10b981", width=3)))
        fig_guru.update_layout(title="👑 Az Ötletgazda(k) vagyongyarapodása (Millió Ft)", xaxis_title="Hónapok száma", yaxis_title="Kumulatív profit (M Ft)", height=380)
        st.plotly_chart(fig_guru, use_container_width=True)

# --- 4. FÜL: MÁTRIX GRAFIKON ---
with tab4:
    st.subheader("A 'Tökéletes Szürkezóna' Térképe")
    st.caption("Vidd az egeret a pontok fölé a modellek teljes nevéhez és adataihoz!")
    if not df.empty:
        df_plot = df.copy()
        df_plot["rovid_nev"] = df_plot["nev"].apply(lambda x: x[:26] + "..." if len(x) > 26 else x)
        fig = px.scatter(
            df_plot,
            x="jogi_kockazat_1_10",
            y="moralis_kar_1_10",
            text="rovid_nev",
            hover_name="nev",
            hover_data={"rovid_nev": False, "tipikus_beveteli_modell": True},
            color="kategoria",
            size=[18]*len(df_plot),
            labels={
                "jogi_kockazat_1_10": "Jogi kockázat (1 = Teljesen legális, 10 = Határeset)",
                "moralis_kar_1_10": "Morális és anyagi kár (1 = Enyhe, 10 = Egzisztenciális pusztítás)",
                "tipikus_beveteli_modell": "Bevételi modell"
            },
            range_x=[0, 11],
            range_y=[0, 11],
            height=560
        )
        fig.update_traces(textposition="top center")
        st.plotly_chart(fig, use_container_width=True)

# --- 5. FÜL: BŐVÍTÉS ---
with tab5:
    st.subheader("Új amorális üzleti elv rögzítése")
    with st.form("uj_taktika_form", clear_on_submit=True):
        nev = st.text_input("Taktika / Modell neve:")
        kategoria = st.selectbox("Kategória:", [
            "Közösségi és hálózati manipuláció",
            "Érzelmi és transzcendens kizsákmányolás",
            "Digitális és szerződéses csapdák",
            "Információs aszimmetria",
            "Pénzügyi és hitelkonstrukciók",
            "Egyéb szürkezóna"
        ])
        jogi_hatarvonal = st.text_area("Miért nem bünteti a jog? (Jogi kiskapu):")
        pszichologiai_mechanizmus = st.text_area("Milyen pszichológiai gyengeségre épít?")
        karosultak = st.text_input("Kik a tipikus károsultak?")
        tipikus_beveteli_modell = st.text_input("Hogyan keletkezik belőle a pénz?")
        top_ervek_raw = st.text_area("Kedvenc argumentációik (soronként 1 érv, opcionálisan '→' jellel a fordítással):")

        col_s1, col_s2 = st.columns(2)
        with col_s1:
            jogi_kockazat = st.slider("Jogi kockázat (1–10):", 1, 10, 2)
        with col_s2:
            moralis_kar = st.slider("Morális / anyagi kár (1–10):", 1, 10, 8)

        submitted = st.form_submit_button("Hozzáadás a listához")
        if submitted and nev:
            ervek_lista = [sor.strip() for sor in top_ervek_raw.split("\n") if sor.strip()]
            uj_elem = {
                "id": f"custom_{len(st.session_state['taktikak'])+1}",
                "nev": nev,
                "kategoria": kategoria,
                "jogi_hatarvonal": jogi_hatarvonal,
                "pszichologiai_mechanizmus": pszichologiai_mechanizmus,
                "karosultak": karosultak,
                "jogi_kockazat_1_10": jogi_kockazat,
                "moralis_kar_1_10": moralis_kar,
                "tipikus_beveteli_modell": tipikus_beveteli_modell,
                "top_argumentaciok": ervek_lista,
                "def_belepo_koltseg": 100000,
                "def_havi_kiadas": 30000,
                "def_havi_bevetel": 0,
                "def_ebredes_honap": 12,
                "def_halozat_meret": 1000
            }
            st.session_state["egyedi_taktikak"].append(uj_elem)
            st.success(f"Sikeresen hozzáadva: {nev}!")
            st.rerun()
# --- 6. FÜL: VAGYONROMBOLÁSI RANGSOR & EMPIRIKUS ÁR/ÉRTÉK MÉRLEG ---
with tab6:
    st.subheader("📉 Háztartási Vagyonrombolási Rangsor (Életszerű Ébredési Időkkel)")
    st.markdown(
        "Nem minden csapdából ugyanakkor ébrednek fel az emberek: egy gagyi kurzust **6 hónap** után ott lehet hagyni, "
        "de a **tizedet, az évenkénti síelést, a 4 évente cserélt új autót vagy a 2 gyerekes magániskolát** sokszor **15–20 éven át** fizetik a családok."
    )

    ELETSZERU_CIKLUSOK = {
        "mlm_piramis": (14, 0),
        "prosperity_gospel": (180, 0),
        "pasztori_sugallat_isteni_akarat": (216, 0),
        "biorezonancia_alternativ_diagnosztika": (12, 0),
        "csodaszerek_anekdotikus_gyogyitas": (9, 0),
        "aukcios_armanipulacio": (108, 36),
        "rejtett_hibak_kereskedelem": (48, 48),
        "teleshop_ekszer_tv_surgetes": (24, 0),
        "fake_guru_course": (6, 0),
        "dark_patterns_sub": (18, 0),
        "statusz_luxus_fogyasztas": (240, 48),
        "csoportnyomas_nyaralas_sieles": (216, 0),
        "presztizs_maganiskola_buborek": (180, 0),
        "barati_rokoni_vissza_nem_fizetett_kolcson": (60, 0),
        "unit_linked_eletbiztositas": (48, 0),
        "ingyen_gyakornok_kizsakmanyolas": (6, 0),
        "szakertoi_elhallgatas_dragabb_termek": (120, 0)
    }

    v_col1, v_col2, v_col3 = st.columns(3)
    with v_col1:
        id_ev = st.slider("📅 Vizsgált teljes időtáv (év):", min_value=5, max_value=30, value=20, step=1)
    with v_col2:
        alternativ_hozam = st.slider("📈 Alternatív állampapír / ingatlan hozam (%/év):", min_value=3.0, max_value=12.0, value=7.5, step=0.5)
    with v_col3:
        ebredes_szorzo = st.slider("🧠 'Makacssági' szorzó (ébredési idő módosítása):", min_value=0.25, max_value=2.0, value=1.0, step=0.25)

    r_havi = (alternativ_hozam / 100.0) / 12.0
    honapok_ossz = id_ev * 12

    rangsor_adatok = []
    for item in st.session_state["taktikak"]:
        item_id = item.get("id", "")
        alap_ebredes, ismetles_ciklus = ELETSZERU_CIKLUSOK.get(
            item_id, (int(item.get("def_ebredes_honap", 12)), 0)
        )
        aktiv_ebredes = min(honapok_ossz, max(1, int(alap_ebredes * ebredes_szorzo)))

        belepo = float(item.get("def_belepo_koltseg", 0))
        havi_netto = max(0.0, float(item.get("def_havi_kiadas", 0)) - float(item.get("def_havi_bevetel", 0)))

        vagyon = belepo
        befizetett_toke = belepo

        for h in range(1, honapok_ossz + 1):
            vagyon = vagyon * (1 + r_havi)
            if h <= aktiv_ebredes:
                vagyon += havi_netto
                befizetett_toke += havi_netto
                if ismetles_ciklus > 0 and h % ismetles_ciklus == 0 and h < aktiv_ebredes:
                    vagyon += belepo
                    befizetett_toke += belepo

        elmaradt_hozam = vagyon - befizetett_toke
        rangsor_adatok.append({
            "Modell": item["nev"],
            "Benne töltött idő (év)": round(aktiv_ebredes / 12.0, 1),
            "Közvetlen befizetés (M Ft)": round(befizetett_toke / 1_000_000, 2),
            "Elmaradt kamatos kamat (M Ft)": round(elmaradt_hozam / 1_000_000, 2),
            "Teljes nettó vagyonkiesés (M Ft)": round(vagyon / 1_000_000, 2)
        })

    df_rangsor = pd.DataFrame(rangsor_adatok).sort_values("Teljes nettó vagyonkiesés (M Ft)", ascending=True)

    fig_rangsor = go.Figure()
    fig_rangsor.add_trace(go.Bar(y=df_rangsor["Modell"], x=df_rangsor["Közvetlen befizetés (M Ft)"], name="Közvetlen pénzkidobás (M Ft)", orientation="h", marker_color="#ef4444"))
    fig_rangsor.add_trace(go.Bar(y=df_rangsor["Modell"], x=df_rangsor["Elmaradt kamatos kamat (M Ft)"], name="Elmaradt kamatos kamat (M Ft)", orientation="h", marker_color="#f59e0b"))
    fig_rangsor.update_layout(barmode="stack", title=f"🏆 Életszerű Vagyonrombolási Rangsor ({id_ev} év távlatában, {alternativ_hozam}% hozammal)", xaxis_title="Háztartási nettó vagyonkiesés (Millió Ft)", yaxis_title="", height=700, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    st.plotly_chart(fig_rangsor, use_container_width=True)

    st.markdown("### 📋 Részletes Háztartási Összehasonlító Táblázat")
    df_table = df_rangsor.sort_values("Teljes nettó vagyonkiesés (M Ft)", ascending=False).reset_index(drop=True)
    df_table.index = df_table.index + 1
    st.dataframe(df_table, use_container_width=True)

    st.markdown("---")
    st.subheader("⚖️ Empirikus Ár/Érték Mérleg: Van-e Statisztikailag Mérhető Pénzügyi Megtérülés?")
    alkalmazotti_profil = st.radio(
        "Milyen munkaerőpiaci pozícióban van a háztartás fő keresője?",
        [
            "Átlagos alkalmazott / Szakember / Közszféra (A státuszjelzés nem emeli a fizetést)",
            "Ügyfélszerző / Értékesítő / Vállalkozó (A megjelenés és kapcsolati tőke hozhat +5–10% bevételi prémiumot)"
        ]
    )
    is_sales = "Ügyfélszerző" in alkalmazotti_profil

    EMPIRIKUS_MEGJEGYZES = {
        "mlm_piramis": (0.0, "FTC adatok: a résztvevők 95–99%-ánál negatív a mérleg; nincs mérhető külső karrier-hozam."),
        "prosperity_gospel": (0.0, "Nincs empirikus összefüggés a befizetett adomány és a háztartás jövedelme között."),
        "pasztori_sugallat_isteni_akarat": (0.0, "Közösségi élményt ad, de a vagyoni mérleg tisztán negatív."),
        "biorezonancia_alternativ_diagnosztika": (-1.5, "0 pénzügyi hozam, sőt az elmaradt valódi kezelés miatti munkaképesség-kiesés további kárt okoz."),
        "csodaszerek_anekdotikus_gyogyitas": (-2.0, "Nincs igazolt gyógyhatás; a valódi terápia halogatása súlyos egészségügyi és anyagi kockázat."),
        "aukcios_armanipulacio": (5.5, "A műtárgy-indexek (~2–4% reálhozam) jutalékok nélkül és 'túlélési torzítással' számolnak: a divatból kimenő alkotók képei gyakran el sem kelnek, a dupla jutalék (~40%) és az infláció pedig elviszi a tőke felét."),
        "rejtett_hibak_kereskedelem": (1.2, "A termék használati értéke megvan, de a rejtett hibák javítása elviszi a piaci előnyt."),
        "teleshop_ekszer_tv_surgetes": (0.05, "A megvásárolt bizsu/eszköz valódi másodpiaci értéke az ár töredéke."),
        "fake_guru_course": (0.2 if is_sales else 0.0, "Átlagosan nincs mérhető bérprémium; vállalkozóknál elvétve hasznosulhat egy-egy marketingtipp."),
        "dark_patterns_sub": (0.0, "Feleslegesen futó előfizetés, nulla pénzügyi megtérülés."),
        "statusz_luxus_fogyasztas": (12.0 if is_sales else 2.5, "Nelissen & Meijers: ügyfélszerzőnél mérhető a bizalmi bérprémium, átlagos állásban csak a használt óra/autó maradványértéke marad."),
        "csoportnyomas_nyaralas_sieles": (0.0, "Pénzügyi megtérülése 0 Ft (tiszta fogyasztás), viszont magas a nem-pénzügyi családi élményértéke."),
        "presztizs_maganiskola_buborek": (14.0 if is_sales else 6.0, "Dale–Krueger-hatás: a későbbi magasabb fizetés 70–80%-a a családi háttérből fakad, maga az iskola csak mérsékelt nettó kapcsolati/nyelvi prémiumot ad."),
        "barati_rokoni_vissza_nem_fizetett_kolcson": (0.0, "Statisztikailag a 2 éven túl húzódó, szerződés nélküli családi kölcsönök visszafizetési esélye <10%."),
        "unit_linked_eletbiztositas": (0.65, "4 év utáni felmondáskor a magas kezdeti költségelvonások (TKM) miatt a befizetett összegnek jellemzően csak ~30%-a jár vissza."),
        "ingyen_gyakornok_kizsakmanyolas": (0.3, "A CV-be írt tapasztalat minimális kezdőbér-előnyt adhat, de az elmaradt 6 havi piaci bér és kamata nem térül meg."),
        "szakertoi_elhallgatas_dragabb_termek": (0.0, "Mivel a hatóanyag azonos az olcsóbb generikummal, a többletköltség 100%-a tiszta árrés-veszteség.")
    }

    roi_lista = []
    for _, r in df_table.iterrows():
        modell_nev = r["Modell"]
        m_id = next((x["id"] for x in st.session_state["taktikak"] if x["nev"] == modell_nev), "")
        vagyon_veszteseg = r["Teljes nettó vagyonkiesés (M Ft)"]
        varhato_visszaterules, indoklas = EMPIRIKUS_MEGJEGYZES.get(m_id, (0.0, "Nincs mérhető pénzügyi hozam."))
        netto_egyenleg = round(varhato_visszaterules - vagyon_veszteseg, 2)
        megterulesi_arany = round((varhato_visszaterules / max(0.1, vagyon_veszteseg)) * 100, 1)

        roi_lista.append({
            "Modell": modell_nev,
            "Vagyonkiesés (M Ft)": vagyon_veszteseg,
            "Becsült megtérülés + maradványérték (M Ft)": varhato_visszaterules,
            "Nettó Ár/Érték Egyenleg (M Ft)": netto_egyenleg,
            "Megtérülési arány (%)": f"{megterulesi_arany}%",
            "Empirikus / Statisztikai magyarázat": indoklas
        })

    df_roi = pd.DataFrame(roi_lista).sort_values("Nettó Ár/Érték Egyenleg (M Ft)", ascending=True).reset_index(drop=True)
    df_roi.index = df_roi.index + 1
    st.dataframe(df_roi, use_container_width=True)

    with st.expander("📖 Módszertan & Közgazdasági Források (Mire alapozzuk a megtérülési számokat?)"):
        st.markdown("- **Elit / Magániskolák (*Dale & Krueger, 2002, 2014*):** Azonos képességű és családi hátterű diákoknál a méregdrága magánegyetem és a jó nevű állami egyetem között nincs szignifikáns különbség a későbbi keresetben.")
        st.markdown("- **Státuszszimbólumok (*Nelissen & Meijers, 2011 - Evolution and Human Behavior*):** Ügyfélszerző/értékesítő munkakörben hozhat bizalmi bérprémiumot, átlagos állásban csak a tárgyak használtpiaci maradványértéke marad meg.")
        st.markdown("- **Műtárgy-aukciók (*Mei Moses Art Index / Renneboog & Spaenjers, 2013*):** A ~2–4%-os éves reálhozam jutalékok nélkül értendő és túlélési torzítással terhelt; a ~35–45%-os oda-vissza jutalék levonása után a nettó reálhozam gyakran negatív.")
        st.markdown("- **MLM, Unit-Linked & Fogyasztóvédelmi adatok (*FTC / MNB TKM*):** Az FTC szerint az MLM-résztvevők 95–99%-a veszteséges, az MNB TKM adatai pedig igazolják a korai visszavásárlás (3–5 év) drasztikus tőkevesztését.")

    st.markdown("---")
    json_str = json.dumps(st.session_state["taktikak"], ensure_ascii=False, indent=2)
    st.download_button(
        label="📥 Frissített taktikak.json letöltése",
        data=json_str,
        file_name="taktikak.json",
        mime="application/json"
    )
