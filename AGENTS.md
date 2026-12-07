# Interface streamlit pour afficher les skins des champions League of Legends par sets
Construire une interface streamlit qui permet de visualiser les différents skins, classés par sets, ainsi que certaines informations sur le champion du choix de l'utilisateur. 

## Règles
- Python : utiliser `uv run python scripts/<script>`. Jamais `pip`, `python` seul ni `python -c`
- Ne jamais lire `images/`, `pages/` 
- Pour construire l'interface web, utiliser uniquement streamlit.
- Tu exécutes seulement les sous-agents que je te demande d'exécuter. 
- N'installer aucune librairie. Construire les scripts en faisant comme si elles étaient là. Je les installerai moi-même. 

## Rôles 
- agent coordinateur : appeler les agents en fonction de la tâche demandée. N'écris pas de scripts et ne créé pas de sous-agent seul.
- sous-agent sets : construit la première partie de l'interface streamlit, qui permet de visualiser les champions d'un set sélectionné.
- sous-agent champion : construit la deuxième partie de l'interface streamlit, qui permet d'obtenir des informations sur un champion sélectionné, en scrapant la page du champion. 