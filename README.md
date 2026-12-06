# Esityspohja

Pohja, jolla agentti tekee esityksen mistä tahansa aiheesta. Lopputulos on yksi HTML-tiedosto, joka toimii selaimessa ilman verkkoyhteyttä: näppäimistö- ja painikenavigointi, sisällysluettelo, esittäjän muistiinpanot, automaattinen toisto ja koko näytön tila.

Pohjassa ei ole minkään yrityksen logoja, värejä tai sisältöä. Nimi, logo ja värit annetaan esityskohtaisesti.

## Näin pyydät esityksen

Avaa tämä repo agentille ja kirjoita esimerkiksi:

```text
Tee esitys aiheesta <aihe>. Yleisö: <kenelle>. Kieli: <fi/en>. Pituus: <montako diaa>.
Lopetus: <mitä haluan yleisön tekevän>. Aineisto: <liitteet tai linkit>.
```

Agentti lukee ohjeet tiedostosta `AGENTS.md`, kysyy puuttuvat asiat, kirjoittaa sisällön kansioon `decks/<nimi>/` ja avaa pull requestin. Sinä hyväksyt sen itse.

## Rakenne

| Polku | Sisältö |
| --- | --- |
| `decks/<nimi>/deck.json` | Yhden esityksen koko sisältö |
| `decks/<nimi>/assets/` | Esityksen kuvat ja logot |
| `decks/esimerkki/` | Esimerkki, jossa on kaikki yhdeksän diatyyppiä |
| `template/engine.html` | Ulkoasu ja toiminnot. Ei muokata esityskohtaisesti |
| `template/strings/` | Painikkeiden ja valikoiden tekstit kielittäin |
| `docs/layouts.md` | Diatyyppien kentät ja pituusrajat |
| `tools/build.py` | Tarkistaa ja kokoaa esitykset kansioon `dist/` |
| `tools/check.py` | Valinnainen: kuvakaappaukset ja tarkistus, mahtuuko sisältö dialle |

## Koonti

GitHub Actions kokoaa esitykset jokaisella pushilla ja pull requestilla. Valmiit HTML-tiedostot löytyvät ajon artefaktista `decks`.

Paikallisesti, pelkkä Python 3 riittää:

```bash
python3 tools/build.py
```

Koonti pysähtyy virheeseen, jos pakollinen kenttä puuttuu, kuvaa ei löydy, tekstissä on pitkä ajatusviiva tai värien kontrasti alittaa WCAG AA -tason 4.5:1.

## Näppäimet

| Näppäin | Toiminto |
| --- | --- |
| Nuoli oikealle, välilyönti | Seuraava dia |
| Nuoli vasemmalle | Edellinen dia |
| Home, End | Ensimmäinen ja viimeinen dia |
| N | Esittäjän muistiinpanot |
| C | Sisällysluettelo |

Suora linkki diaan: lisää osoitteen perään `#slide-3`.
