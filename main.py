import pandas as pd
import streamlit as st

# Chemin vers le fichier CSV
CSV_PATH = ".vibe/skills/skins/references/skins_sets.csv"

# Configuration de la page
st.set_page_config(
    page_title="Sets de skins League of Legends",
    layout="wide",
)

# Titre de la page
st.title("Sets de skins League of Legends")

# Chargement des données
@st.cache_data
def load_data():
    df = pd.read_csv(CSV_PATH)
    return df

df = load_data()

# Section Sets
st.header("Sets")

# Selectbox pour choisir un set
sets_uniques = sorted(df["set"].dropna().astype(str).unique().tolist())
set_selectionne = st.selectbox(
    "Choisissez un set :",
    options=sets_uniques,
    index=0,
)

# Filtrer les skins du set sélectionné
skins_set = df[df["set"].astype(str) == set_selectionne].reset_index(drop=True)

# Détection d'un changement de set : ferme toute modal encore ouverte
# (même fermée via la croix native de st.dialog) et réinitialise l'index
if "set_precedent" not in st.session_state:
    st.session_state.set_precedent = set_selectionne
elif st.session_state.set_precedent != set_selectionne:
    st.session_state.modal_ouverte = False
    st.session_state.image_index = 0
    st.session_state.set_precedent = set_selectionne

# ── Sous-section Images ──
st.subheader("Images")

# Initialisation du state pour la navigation dans la modal
if "image_index" not in st.session_state:
    st.session_state.image_index = 0
if "modal_ouverte" not in st.session_state:
    st.session_state.modal_ouverte = False

# Affichage des images, 4 par ligne
cols_per_row = 4
images_urls = skins_set["image_url"].tolist()
noms_skins = skins_set["nom_complet"].tolist()

# Borne l'index mémorisé pour qu'il reste valide pour le set courant
if len(noms_skins) > 0:
    st.session_state.image_index = min(
        st.session_state.get("image_index", 0), len(noms_skins) - 1
    )
else:
    st.session_state.image_index = 0

for i in range(0, len(images_urls), cols_per_row):
    cols = st.columns(cols_per_row)
    for j, col in enumerate(cols):
        idx = i + j
        if idx < len(images_urls):
            with col:
                st.image(
                    images_urls[idx],
                    caption=noms_skins[idx],
                    use_container_width=True,
                )
                if st.button(
                    "🔍 Agrandir",
                    key=f"btn_agrandir_{idx}",
                    use_container_width=True,
                ):
                    st.session_state.image_index = idx
                    st.session_state.modal_ouverte = True

# ── Modal plein écran pour agrandir et naviguer ──
def fermer_modal():
    st.session_state.modal_ouverte = False

@st.dialog(
    "Skin : "
    + (
        noms_skins[st.session_state.image_index]
        if 0 <= st.session_state.image_index < len(noms_skins)
        else ""
    ),
    width="large",
    on_dismiss=fermer_modal,
)
def afficher_modal():
    idx = st.session_state.image_index
    total = len(images_urls)

    # Boutons de navigation et image centrée
    col_gauche, col_image, col_droite = st.columns([1, 8, 1])

    with col_gauche:
        if st.button("◀", key="btn_precedent", use_container_width=True):
            st.session_state.image_index = (idx - 1) % total
            st.rerun()

    with col_image:
        st.image(
            images_urls[st.session_state.image_index],
            caption=noms_skins[st.session_state.image_index],
            use_container_width=True,
        )
        st.markdown(
            f"<p style='text-align:center;'>{st.session_state.image_index + 1} / {total}</p>",
            unsafe_allow_html=True,
        )

    with col_droite:
        if st.button("▶", key="btn_suivant", use_container_width=True):
            st.session_state.image_index = (idx + 1) % total
            st.rerun()

    if st.button("✕ Fermer", key="btn_fermer", use_container_width=True):
        st.session_state.modal_ouverte = False
        st.rerun()


if st.session_state.modal_ouverte and len(images_urls) > 0:
    afficher_modal()

# ── Sous-section Informations ──
st.subheader("Informations")

df_info = skins_set[["nom_complet", "prix_rp", "date_sortie", "description"]]
st.dataframe(df_info, use_container_width=True, hide_index=True)

# Bouton Télécharger en CSV
csv_data = df_info.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Télécharger",
    data=csv_data,
    file_name=f"skins_{set_selectionne}.csv",
    mime="text/csv",
)

# ─────────────────────────────────────────────
# Section Champion (ajoutée sous la section Sets)
# ─────────────────────────────────────────────
import re

import requests
from bs4 import BeautifulSoup


def scrape_champion(url):
    """Scrape le rôle, le prix en BE et la classe d'un champion du wiki LoL."""
    headers = {
        "User-Agent" : "garen flash r"
    }
    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    role = ""
    prix_be = ""
    classe = ""

    # Rôle et prix : libellés "Role(s):" / "Store price:" dans des
    # <span id="champinfo-container"> dont le parent contient la valeur.
    for label_span in soup.find_all("span", id="champinfo-container"):
        label = label_span.get_text(strip=True).lower()
        container = label_span.parent
        if container is None:
            continue
        if label.startswith("role"):
            roles = [
                span.get("data-tip")
                for span in container.find_all("span", attrs={"data-tip": True})
                if span.get("data-tip")
            ]
            if not roles:
                roles = [
                    a.get_text(strip=True)
                    for a in container.find_all("a")
                    if a.get_text(strip=True)
                ]
            role = ", ".join(dict.fromkeys(roles))
        elif "price" in label or "cost" in label:
            # Prix en Bleu Essence : lien de catégorie MediaWiki dont le href
            # matche "Category:<nombre>_BE_champion" (ex "Category:2400_BE_champion")
            be_link = container.find(
                "a", href=re.compile(r"Category:([\d,]+)_BE_champion", re.I)
            )
            if be_link is not None:
                match = re.search(r"([\d,]+)_BE_champion", be_link.get("href", ""), re.I)
                if match:
                    prix_be = match.group(1)

    # Fallback prix BE : regex appliquée sur tout le HTML de la page
    if not prix_be:
        match = re.search(r"([\d][\d,]*)\s*BE\s*champion", response.text, re.I)
        if match is None:
            for a in soup.find_all("a", href=re.compile(r"_BE_champion", re.I)):
                match = re.search(r"([\d,]+)_BE_champion", a.get("href", ""), re.I)
                if match:
                    break
        if match:
            prix_be = match.group(1)

    # Nettoyage : retirer virgules et espaces (ex "4,800" -> "4800")
    prix_be = prix_be.replace(",", "").replace(" ", "")

    # Classe : ligne de l'infobox dont le libellé est "Class"
    for row in soup.find_all("div", class_="infobox-data-row"):
        label_div = row.find("div", class_="infobox-data-label")
        value_div = row.find("div", class_="infobox-data-value")
        if (
            label_div is not None
            and value_div is not None
            and label_div.get_text(strip=True).lower() == "class"
        ):
            # Toutes les classes : un span glossary par classe dans la valeur
            classes = []
            for glossary in value_div.find_all("span", attrs={"data-tip": True}):
                nom = glossary.get("data-tip", "").strip()
                if not nom:
                    link = glossary.find("a")
                    if link is not None:
                        nom = (link.get("title") or link.get_text(strip=True)).strip()
                if nom:
                    classes.append(nom)
            if not classes:
                # Repli : texte des liens de la valeur
                classes = [
                    (a.get("title") or a.get_text(strip=True)).strip()
                    for a in value_div.find_all("a")
                    if (a.get("title") or a.get_text(strip=True)).strip()
                ]
            # Nettoyage : première lettre en majuscule, sans doublons
            classes = list(
                dict.fromkeys(c.strip().capitalize() for c in classes if c.strip())
            )
            classe = ", ".join(classes)
            break

    return role, prix_be, classe


st.header("Champion")

url_champion = st.text_input(
    "URL de la page du champion sur le wiki officiel :",
    placeholder="https://wiki.leagueoflegends.com/en-us/Aatrox",
)

if url_champion:
    try:
        role, prix_be, classe = scrape_champion(url_champion)
        df_champion = pd.DataFrame(
            [{"Rôle": role, "Prix (BE)": prix_be, "Classe": classe}]
        )
        st.dataframe(df_champion, use_container_width=True, hide_index=True)
    except requests.exceptions.RequestException as e:
        st.error(f"Erreur réseau lors du téléchargement de la page : {e}")
    except Exception as e:
        st.error(f"Erreur lors de l'analyse de la page : {e}")
