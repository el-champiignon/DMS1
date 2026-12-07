---
name: interface-une
description: Description de la première interface à réaliser.
---

# Titre de la page
Mettre le titre suivant à la page : "Sets de skins League of Legends"

# Section Sets 
La section Sets permet à l'utilisateur de choisir un set parmi une liste de sets issue du csv `skins_sets.csv` (colonne set). Ce fichier se trouve dans la skill "skins" et le fichier est dans `references/skins_set.csv`. 

L'interface doit être construite ainsi : 
- une selectbox permettant à l'utilisateur de choisir parmi la liste de sets. L'utilisateur peut choisir UN set.
- une sous-section Images : elle doit afficher les images de tous les skins appartenant au set sélectionné. Comme le nombre de skins varie en fonction des sets, elle doit être flexible et s'adapter au nombre d'images disponibles. Les urls des images des skins sont dans la colonne "image_url" de `skins_sets.csv`. Adapte la taille des images pour pouvoir afficher 4 images par ligne. 
- l'utilisateur doit pouvoir cliquer sur les images pour les agrandir. L'image passe alors au premier plan, et deux boutons streamlit apparaissent, un à droite de l'image et un à gauche : ils permettent de faire défiler les différentes images. 
- une sous-section Informations, en-dessous de la sous-section Images : il s'agit de montrer un dataframe affichant les informations suivantes : nom du skin (colonne "nom_complet" de `skins_sets.csv`), le prix (colonne "prix_rp" de `skins_sets.csv`), la date de sortie (colonne "date_sortie" de `skins_sets.csv`) et la description du skin (colonne "description" de `skins_sets.csv`). Le dataframe montre seulement les informations des skins appartenant au set choisi. 
- le dataframe doit pouvoir être téléchargé au format csv et UNIQUEMENT csv, à l'aide d'un bouton "Télécharger" situé en-dessous du dataframe. 