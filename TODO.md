
# Itse logiikka
- Implementoi taistelut
- Implementoi toisen monin kommentointi
-

# Monit
- Moni voi olla tilassa
- - Piilotettu
- - Voi nähdä
- - Voi haastaa
- - Nämä siis täyttämään sen SQL scheman kautta noudetut ja asetettavat ehdon täyttämään

- Miten olis toiminnallisuus jossa voitettu moni katoaa? KWAB.

- Välilyönnit pitäisi validoida. Mahdollista esim luoda nimetön käyttäjä --> Self explanatoru
- Ilmoitukset tulisi näyttää samalla sivulla --> toastit flashit mitkälie samalle sivulle jossa yrittäessä menee pieleen, reload
- Osaa tekstiä hankala lukea kontrastin takia (voi johtua myös minun näyttöasetuksista) --> Taiteellisesta näkemyksestä ei Mastero luovu mutta hienosäädetään värejä ja fonttia johonkin chillimpään ja murretumpaan. Helppolukuiset oletusfontit google haku?
- Käyttäjäsivujen tulisi näyttää jotain tilastoja (esim. kuinka monta on luotu jne). --> Work in progress jahka tasitelut saadaan aikaan
- Csrf tarkistukselle voisi tehdä oman funktion, jota kutsua. Tämä siistisi hieman koodia. Lisäksi tarkistus puuttuu osasta POST-toiminnallisuudesta. --> Tämä tarkoittaa session/required login wrapperia. 
- - Require login
- - Require right login?
- Luokat puuttuvat
- Validoi kaikki inputit