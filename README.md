# public-SQL-MON
Harjoitusprojekti TIetokannat ja Web-ohjelmointi -kurssille
Pieni HTML, Flask ja SQLite -pohjainen pelillistetty taulukoiden luomis- ja vertailu-toteutus


-    Käyttäjä pystyy luomaan tunnuksen ja kirjautumaan sisään sovellukseen.
-    Käyttäjä pystyy lisäämään sovellukseen käyttäjätiliinsä sidottuja SQLmoneja (pääsijaiset tietokohteet), antamaan näille muutamia vertailuun käytettäviä arvoja ja kirjoittamaan lyhyen kuvauksen. 
-    Käyttäjä pystyy hallinnoimaan omia SQLmonejaan tai päästämään ne vapaaksi (poistamaan). Käyttäjä näkee sekä itse lisäämänsä että muiden käyttäjien lisäämät SQLmonit.
-    Käyttäjä pystyy etsimään SQLmoneja niiden ominaisuuksien (WIP), kuten haastevalmiuden, perusteella. Käyttäjä pystyy hakemaan sekä itse lisäämiään että, muiden käyttäjien lisäämiä SQLmoneja.
-    Sovelluksessa on käyttäjäsivut, jotka näyttävät jokaisesta käyttäjästä tilastoja ja käyttäjän omistamat SQLmonit.
-    Käyttäjä voi valita omille SQL-MONeilleen luokan Ready, Training tai Resting.
-    Käyttäjä voi haastaa toisen käyttäjän Ready-tilassa olevan SQL-MONin omalla Ready-tilaisella SQL-MONillaan. Haastelinkki näkyy vain muiden käyttäjien Ready-MONeissa.
-    Taistelun voittaja määräytyy kolmen ominaisuuden summan perusteella. Käyttäjälle tallennetaan voittojen, tasapelien ja häviöiden määrät.


# Miten tätä saadaan käyttökuntoon
1. Asenna virtuaaliympäristö ja riippuvaisuudet juurijakemistosta. Saatat joutua kirjoittamaan **python3** pelkän **python** sijasta

Linux/macOS:
```bash
python -m venv venv
# Odota että kansio on luotu
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install flask
python --version
flask --version
```

Windows (PowerShell):
```powershell
python -m venv venv
# Odota että kansio on luotu
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install flask
python --version
flask --version
```

Windows (Command Prompt):
```bat
python -m venv venv
venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install flask
python --version
flask --version
```

2. Jos käytät uv:tä, projektiriippuvuudet ja virtuaaliympäristö voidaan asentaa komennolla **`uv sync`**.
3. SIIRRY hakemistoon **"src"**. "src" toimii tässä toteutuksessa sovelluksen juurihakemistona siinä missä itse juurihakemisto on koko projektin juurihakemisto. Kaikki mitä ajat tämän jälkeen terminaalissa on tarkoitus ajaa kansion **src** sisällä

4. Luo tietokanta ajamalla sqlitellä:

```
sqlite3 database.db < schema.sql
```

5. Täytä tietokanta ajamalla sqlitellä:

```
sqlite3 database.db < populate_database.sql
```

6. Jos jokin menee pieleen (kuten vaikka luot tietokannan vahingossa juurihakemistoon etkä **src** kansioon josta mainittiin pari kohtaa aikaisemmin) tietokanta täytyy poistaa manuaalisesti ja luoda oikeaan paikkaan

7. Tarkista että config.py on olemassa. Esimerkkisisällöksi toimii
```
secret_key = "00000000000000000000000000000004"
```


# Miten tätä käytetään/testataan
1. Käynnistä serveri komennolla "flask run"
2. Navigoi osoitteeseen "[http://127.0.0.1:5000]" haluamallasi selaimella
3. Luo tunnus tai kirjaudu sisään sivuston ohjeiden mukaan
    - Tunne itsesi vapaaksi testaamaan vääriä salasanoja, virheellistä tunnuksenluontia tai perusluontoisia SQL-injektioita ja kerro palautteessasi tuloksista

4. Mallitunnuksen nimi on *Mikko* ja salasana *4*, kuten myös *Testimies* ja *4*
5. Käyttäjän etusivulla pystyy 
    - tarkastelemaan olemassaolevia SQL-MONeja (tietokohteet) ja pääsee halutessaan tietokohteiden toissijaiset tietokohteet sisältävälle sivulle nimilinkin kautta.
    - treenaamaan niitä (tietokohteiden muuttaminen) 
    - asettamaan SQL-MONisi toiminnan (luokan asettaminen tietokohteelle)
    - pääsemään käyttäjäkohtaisia tietoja näyttäville sivuille
    - pääsemään kaikki tietokannan pääasialliset kohteet
6. Etusivulla on myös linkki uuden SQL-MONin luomiseen (tietokohteen lisääminen)
    - Nimen tulee olla enintään 16 merkkiä pitkä merkkijono ja arvojen positiivisia kokonaislukuja.
    - TEST: Koeta syöttää kykykenttiin jotain ei-numeerista
    - TEST: Koeta lähettää sivulle POST-request johon olet livauttanut merkkijonon pyydettyyn arvoon jonka pitäisi olla numeerinen. Ilmestyykö SQL-MON etusivullesi? Kaatuuko ohjelma?
    - **Kaikki arvot ovat pohjimmiltaan merkityksettömiä**, ajattele niiden kuvaavan mitä tahansa. Niiden merkitys on yhtä konkreettinen kuin onko fiktiivisen huutokaupatun tavaran hinta 0.99 euroa vai 1000.99 euroa. Ei tarvitse pohtia mitään niitä asettaessa.

7. Etusivulta löytyy linkki kaikki luodut monit sisältävälle sivulle. 
Kupletin juoni on yksinkertainen: Jos moni on luotu, "Ready" tilassa ja ei ole sinun omasi, voit haastaa sen taisteluun linkistä.
Linkki vie sivulle jossa voit valita yhden omista "Ready" tilassa olevista moneistasi taisteluun. Jos tälläisiä ei ole, ohjelma huomauttaa.

8. Ajanpuutteen ja kiinnostuksen vuoksi tästä on karsittu kaikki varsinnainen numeerinen toiminnallisuus, SQL-MONia pyörittävän serverin tehtävät siirtää moneja automaattisesti tilasta toiseen, rajoitukset ja niin edelleen.
Taistelusivu laskee lopputuloksen siitä kummalla on suuremmat yhteisarvot.