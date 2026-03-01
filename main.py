import requests
from bs4 import BeautifulSoup
import csv


def vypis_obce_v_uzemnim_celku(url):
    """
    Stáhne stránku územního celku z volby.cz a vytvoří slovník všech obcí, které se na stránce nachází.

    Z HTML vybere kódy obcí a jejich názvy, ke každé obci sestaví URL odkaz na detail obce (stránka s výsledky).

    :param url: URL stránky územního celku na volby.cz.
    :type url: str
    :return: Slovník obcí ve tvaru: {kod_obce: {"Obec": nazev_obce, "url": cele_url}, ...}
    """
    slovnik_obci = {}
    odpoved = requests.get(url)
    rozdelene_html = BeautifulSoup(odpoved.text, features="html.parser")
    print("Stahuji data z vybraného url: ", url)
    cislo_v_a = rozdelene_html.find_all("td", class_="cislo")
    nazvy_obce = rozdelene_html.find_all("td", class_="overflow_name")
    for td_cislo, td_obce in zip(cislo_v_a, nazvy_obce):
        cislo = td_cislo.a.text.strip()
        obec = td_obce.text.strip()
        cast_url = td_cislo.a["href"]
        cele_url = "https://www.volby.cz/pls/ps2017nss/" + cast_url
        slovnik_obci[cislo] = {"Obec": obec, "url": cele_url}
    return slovnik_obci


def zjisti_udaje_obci(slovnik_obci):
    """
    Projde slovník obcí a pro každou obec stáhne výsledky voleb.

    Do slovníku obce doplní:
    - základní volební statistiky (Voliči v seznamu, Vydané obálky, Odevzdané obálky, Platné hlasy)
    - počty hlasů pro jednotlivé strany (název strany -> počet hlasů)

    :param slovnik_obci: Slovník obcí z funkce vypis_obce_v_uzemnim_celku, kde každá obec obsahuje klíč "url".
    :return: Stejný slovník rozšířený o volební statistiky a hlasy pro strany.
    """

    for hodnoty in slovnik_obci.values():
        odpoved = requests.get(hodnoty["url"])
        rozdelene_html = BeautifulSoup(odpoved.text, features="html.parser")

        hodnoty["Voliči v seznamu"] = int(
            rozdelene_html.select_one('td.cislo[headers="sa2"]')
            .text.replace("\xa0", "")
            .strip()
        )
        hodnoty["Vydané obálky"] = int(
            rozdelene_html.select_one('td.cislo[headers="sa3"]')
            .text.replace("\xa0", "")
            .strip()
        )
        hodnoty["Odevzdané obálky"] = int(
            rozdelene_html.select_one('td.cislo[headers="sa5"]')
            .text.replace("\xa0", "")
            .strip()
        )
        hodnoty["Platné hlasy"] = int(
            rozdelene_html.select_one('td.cislo[headers="sa6"]')
            .text.replace("\xa0", "")
            .strip()
        )

        for radek in rozdelene_html.select("table.table tr"):
            sloupce = radek.find_all("td")

            if len(sloupce) >= 3:
                nazev = sloupce[1].text.strip()
                hlasy = sloupce[2].text.replace("\xa0", "").replace(" ", "").strip()

                if nazev and hlasy.isdigit():
                    hodnoty[nazev] = int(hlasy)
    return slovnik_obci


def export_do_csv(data, nazev_souboru):
    """¨
    Exportuje data o obcích do CSV souboru.

    Nejprve sestaví seznam sloupců podle všech klíčů, které se v datech vyskytují napříč obcemi (kromě klíče "url").
    První sloupec je vždy "Kód obce". Každý řádek odpovídá jedné obci.

    :param data: Slovník obcí s daty ve tvaru {kod_obce: {"Obec": ..., "Voliči v seznamu": ..., "Název strany": ..., ...}, ...}
    :param nazev_souboru: Název výstupního CSV souboru.
    """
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


def election_scraper(odkaz_uzemniho_celku, vysledny_soubor):
    """
    Orchestruje celý proces scrapování volebních výsledků pro zadaný územní celek.

    Postup:
    1) Získá seznam obcí a jejich detailní URL z daného územního celku.
    2) Pro každou obec stáhne detailní data (statistiky + hlasy pro strany).
    3) Uloží výsledky do CSV souboru.

    :param odkaz_uzemniho_celku: URL územního celku na volby.cz
    :param vysledny_soubor: Název výsledného CSV souboru.
    """
    slovnik_obci = vypis_obce_v_uzemnim_celku(
        odkaz_uzemniho_celku
    )  # vrací slovník obcí
    slovnik_vsech_udaju = zjisti_udaje_obci(
        slovnik_obci
    )  # vrací slovník se všemi údaji, které potřebuju
    print(f"Zjistil jsem veškeré údaje. Ukládám je do souboru {vysledny_soubor}")
    export_do_csv(slovnik_vsech_udaju, vysledny_soubor)
    print("Hotovo, ukončuji election-scraper")


election_scraper("https://www.volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=14&xnumnuts=8104", "okres_novy_jicin.csv")