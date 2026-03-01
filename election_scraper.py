import requests  # pip install requests
from bs4 import BeautifulSoup  # pip install beautifulsoup4
import csv

    
def vypis_obce_v_uzemnim_celku(url):
    """
    Docstring for vypis_obce_v_uzemnim_celku
    
    :param url: Description

    Funkce vrací ... 
    """
    slovnik_obci = {}
    odpoved = requests.get(url)
    rozdelene_html = BeautifulSoup(odpoved.text, features="html.parser")    # pomocí features se to rozdělilo podle tagů
    #print(rozdelene_html)
    #print("------------")
    cislo_v_a = rozdelene_html.find_all("td", class_="cislo")
    nazvy_obce = rozdelene_html.find_all("td", class_= "overflow_name")
    for td_cislo, td_obce in zip(cislo_v_a, nazvy_obce):
        cislo = td_cislo.a.text.strip()
        obec = td_obce.text.strip()
        cast_url = td_cislo.a["href"]
        cele_url = "https://www.volby.cz/pls/ps2017nss/" + cast_url
        slovnik_obci[cislo] = {"obec": obec, "url": cele_url}
    return slovnik_obci

#slovnik_obci_vystup_z_vypisu_obci = vypis_obce_v_uzemnim_celku("https://www.volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=14&xnumnuts=8104")

def zjisti_udaje_obci(slovnik_obci):
    """
    Docstring for zjisti_udaje_obci
    
    :param slovnik_obci: Description

    # - mám slovník s url --> postupně procházím slovník a čtu jednotlivé url
    # - jdu na url aktuální obce
    #- připíšu do slovníku údaje z tabulk
    """
        
    for hodnoty in slovnik_obci.values():
        #print(hodnoty["url"])               # procházím slovníky a vypisuju jen url
        odpoved = requests.get(hodnoty["url"])
        rozdelene_html = BeautifulSoup(odpoved.text, features="html.parser")
        
        #print("voliči v seznamu: ", volici_v_seznamu)
        hodnoty["Voliči v seznamu"] = int(rozdelene_html.select_one('td.cislo[headers="sa2"]').text.replace('\xa0', '').strip())
        hodnoty["Vydané obálky"] = int(rozdelene_html.select_one('td.cislo[headers="sa3"]').text.replace('\xa0', '').strip())
        hodnoty["Odevzdané obálky"] = int(rozdelene_html.select_one('td.cislo[headers="sa5"]').text.replace('\xa0', '').strip())
        hodnoty["Platné hlasy"] = int(rozdelene_html.select_one('td.cislo[headers="sa6"]').text.replace('\xa0', '').strip())

        for radek in rozdelene_html.select("table.table tr"): 
            sloupce = radek.find_all("td")

            if len(sloupce) >= 3:
                nazev = sloupce[1].text.strip()
                hlasy = sloupce[2].text.replace('\xa0', '').replace(' ', '').strip()

                if nazev and hlasy.isdigit():
                    hodnoty[nazev] = int(hlasy)
    
    #print("Slovník čísla a obce: ", slovnik_obci)
    return slovnik_obci  # tohle je teď slovník, ve kterém je číslo obce: obec, url, voliči v seznamu, vydané obálky, odevzdané obálky, platné hlasy, názvy stran a počet hlasů


def export_do_csv(data, nazev_souboru):
    keys_in_order = []
    seen = set()

    for obec_data in data.values():
        for k in obec_data.keys():
            if k == "url":
                continue
            if k not in seen:
                seen.add(k)
                keys_in_order.append(k)

    fieldnames = ["Kód obce"] + keys_in_order

    with open(nazev_souboru, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for kod, obec_data in data.items():
            row = {"Kód obce": kod}
            for k, v in obec_data.items():
                if k == "url":
                    continue
                row[k] = v
            writer.writerow(row)
    print("Hotovo. Soubor je vyexportovaný.")


#export_do_csv(vypis_udaje_obci(slovnik_obci_vystup_z_vypisu_obci))
    

# takhle se zadává dotaz:  "https://www.volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&kraj=12&xnumnuts=7103", vysledky_prostejov.csv





print("--------------------------------------------------")
#vypis_udaje_obci(slovnik_obci_vystup_z_vypisu_obci)

#election_scraper("https://www.volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=14&xnumnuts=8104")
#vypis_obce_v_uzemnim_celku("https://www.volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=14&xnumnuts=8104")


def election_scraper(odkaz_uzemniho_celku, vysledny_soubor):
    print("Začínám")
    slovnik_obci = vypis_obce_v_uzemnim_celku(odkaz_uzemniho_celku)   # vrací slovník obcí
    print("Mám seznam obcí (slovník)")
    slovnik_vsech_udaju = zjisti_udaje_obci(slovnik_obci)    #vrací slovník se všemi údaji, které potřebuju
    print("Zjistil jsem veškeré údaje. Začínám exportovat soubor CSV.")
    export_do_csv(slovnik_vsech_udaju, vysledny_soubor)

election_scraper("https://www.volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=12&xnumnuts=7103", "okres_prostejov.csv")










"""
- výběr obce X
- scrap výsledků hlasování ve všech obcích toho celku
- výsledky stáhneš pomocí odkazů ve sloupci číslo

- výstupem je CSV soubor s uloženými výstupy

spuštění souboru: python election_scraper <odkaz-uzemniho-celku> <vysledny-soubor>
<odkaz-uzemniho-celku> = https://www.volby.cz/pls/ps2017nss/ps311?xjazyk=CZ&xkraj=12&xnumnuts=7103
<vysledny-soubor> = vysledky_prostejov.csv

def election_scraper(odkaz_uzemniho_celku, vysledny_soubor)

průběh stahování (hlášky): 
STAHUJI DATA Z VYBRANÉHO URL: https://www.volby.cz/pls/ps2017nss/ps311?xjazyk=CZ&xkraj=12&xnumnuts=7103
UKLÁDÁM DO SOUBORU: vysledky_prostejov.csv
UKONČUJI election_csraper
"""

# zapis_data(vysledky_ukladam, "data_o_hracich.csv")    # vytvořil se mi soubor csv (vidím ho vlvevo)

# poslední projekt - india.py (projít si to, pomůže to u posledního prodjektu)
# projekt - vzít data ze 3 různých tabulek
#virtuální prostředí --> v terminálu: v mem projektu aktivuju : source jine_virtualni_prostredi/bin/activate --> pip freeze (vypíšu si vše, co je v mém virtuálním prostředí (VIRTUÁLNÍ PROSTŘEDÍ SE NIKDY
# NEDÁVÁ NA GITHUB) - na github dám vše kromě virtuálního prostředí (python soubor atd., ale ne VP), na github přidat seznam všech balíčků ("pip freeze > requirements.txt" --> tohle mi vytvořilo textový soubor, který obsahuje
# všechny povinné knihovny a jejich verze --> tohle nahrát na github), když přidám něco nového k projektu, musím si znovu stáhnout ten txt soubor s knihovnama (neaktualizuje se sám totiž)
# plus přidat readme - o mém projektu, jak se to spouští
# plus příloha csv - musím přiložit jeden výsledek jako příklad toho, jak vypadá výstup toho mého projektu