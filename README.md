# Contenu 

## Partie Notebook 
- le notebook `dm_python_s1.ipynb` est le notebook principal avec les exercices complétés.
- les fichiers `all_pokemons` et `chemin` sont des résultats demandés dans des exercices du notebook (pages html)
- le fichier `pokemon.csv` est aussi une sortie demandée lors d'un exercice
- le dossier `images/` contient les 60 images de Pokemon téléchargées 
- le dossier `pages/` contient les 60 pages html de Pokemon téléchargées 

## Partie agentique 
La partie agentique propose de construire une interface streamlit permettant :
- de visualiser des skins du jeu League of Legends classés par Sets (ce qui n'est à ma connaissance pas possible dans le jeu ; le wiki propose une telle classification mais la visualisation n'est pas pratique). (**Section Sets**)
- de scraper la page du wiki League of Legends d'un champion pour obtenir quelques informations de base sur le champion (**Section Champion**)


### Section Sets :
Pour cette section, j'ai repris des données que j'avais récoltées pour un ancien projet (cf. dossier `archive/`, j'y ai mis le csv contenant les données et le script qui m'avait permis d'obtenir ce csv, que j'avais à l'époque vibecodé avec Claude. Toutes les données ont été extraites à partir ce cette page : https://wiki.leagueoflegends.com/en-us/Champion_skin/Skin_themes/Official_Sets). 

L'objectif de cette section est de permettre à l'utilisateur de sélectionner un set de skins, et de faire en sorte que les images des skins appartenant au set choisi s'affichent. Ensuite, un tableau s'affiche avec quelques informations sur les skins. Toutes les données sont issues du fichier `skins_sets.csv`. 
Il est aussi possible de télécharger le tableau au format csv. 


### Section Champion : 
Je l'ai ajoutée afin d'avoir une partie de l'interface streamlit qui faisait directement du scraping, au lieu de juste récupérer des données à partir d'un csv. L'utilisateur entre l'url de la page d'un champion du wiki officiel de League of Legends. La liste de tous les champions du jeu peut être trouvée ici : https://wiki.leagueoflegends.com/en-us/List_of_champions 

Sinon, voici quelques exemples d'url à entrer : 
- https://wiki.leagueoflegends.com/en-us/Aatrox
- https://wiki.leagueoflegends.com/en-us/Caitlyn
- https://wiki.leagueoflegends.com/en-us/Garen 
- https://wiki.leagueoflegends.com/en-us/Braum

Ensuite, le script permet de récupérer des informations de cette page et les présente sur la page streamlit sous la forme d'un petit tableau. 

## Structure agentique et construction de la page web 
L'image `skins_sets_scrape_agents.png` représente l'architecture agentique utilisée. Il y a :
- un agent principal Coordinateur, qui a servi à appeler les différents agents et a été utile pour débugger certains éléments.
- un sous-agent Sets, qui a servi à construire la section Sets de l'interface. La skill "interface-une" lui décrit l'interface à construire et la skill "skins" lui donne les données dont il a besoin.
- un sous-agent Champion, qui a servi à construire la section Champion. La skill "interface-deux" lui décrit l'interface à construire et la skill "champion-scrap" lui donne un exemple de page html à scraper. 
- j'ai laissé tous les skills et agents entièrement rédigés et détaillés dans le fichier .vibe pour plus de détails 

Pour pouvoir vérifier les différents scripts, seul un sous-agent à la fois pouvait être exécuté. L'interface complète a donc été construite en deux temps principaux (correspondant aux deux sections). La section Sets a demandé quelques étapes de débuggage, et la section Champion, plus simple, a été plus rapide. L'ensemble des prompts peut être retrouvé dans le fichier `historique.md`. 

Le script `main.py` a ainsi été obtenu et est normalement fonctionnel. Le dossier `screenshots/` contient des screenshots de la page web. 