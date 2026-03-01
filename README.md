# Election Scraper

## Popis projektu

Tento projekt slouží ke stažení a zpracování výsledků voleb z webu **volby.cz** pro zvolený územní celek.

Program:

- stáhne seznam obcí v daném územním celku
- pro každou obec získá detailní volební statistiky
- stáhne počty hlasů pro jednotlivé politické strany
- uloží vše do přehledného CSV souboru

Výsledkem je jeden CSV soubor obsahující kompletní volební data pro všechny obce ve vybraném okrese.

---

## Použité knihovny

Všechny externí knihovny jsou uvedeny v souboru:

```
requirements.txt
```

---

## Instalace

Doporučuji použít nové virtuální prostředí.

### 1) Ověření instalace pip

```bash
pip3 --version
```

### 2) Instalace závislostí

```bash
pip3 install -r requirements.txt
```

---

## Spuštění programu

```python
election_scraper(odkaz_uzemniho_celku, vysledny_soubor)
```

### Povinné argumenty

- **odkaz_uzemniho_celku** – URL stránky územního celku na volby.cz
- **vysledny_soubor** – název výsledného CSV souboru

---

## Ukázka projektu

### Výsledky hlasování pro okres Nový Jičín

```python
election_scraper(
    "https://www.volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=14&xnumnuts=8104",
    "vysledky_novy_jicin.csv"
)
```

---

## Konzolový výstup

```
Stahuji data z vybraného url: https://www.volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=14&xnumnuts=8104
Zjistil jsem veškeré údaje. Ukládám je do souboru vysledky_novy_jicin.csv
Hotovo, ukončuji election-scraper
```

---

## Ukázka částečného výstupu (CSV)

```csv
Kód obce,Obec,Voliči v seznamu,Vydané obálky,Odevzdané obálky,Platné hlasy,Občanská demokratická strana,ANO 2011,...
599191,Albrechtičky,500,320,318,315,45,120,...
599203,Bernartice nad Odrou,700,450,445,440,60,180,...
```