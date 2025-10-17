
# Support Elyamaje - Desktop Ticketing (Flet + SQLite)

## Démarrage
1) Installe Python 3.10+
2) Installe les dépendances :
   ```bash
   pip install -r requirements.txt
   ```
3) Lance l'appli :
   ```bash
   python main.py
   ```

Un fichier `support.db` sera créé automatiquement à côté de `main.py`.

## Fonctionnalités
- Création / modification / suppression de tickets
- Filtres : statut, site, urgence + recherche texte
- Export CSV des tickets filtrés
- Stockage local SQLite (offline)

## Champs d'un ticket
- Titre (obligatoire)
- Description
- Statut (À traiter, En cours, En attente, Résolu)
- Assigné à
- Site (Vitrolles, Fos-sur-Mer, Tarbes, Marseille, Autre)
- Urgence (Basse, Moyenne, Haute)
- Créé le / MAJ le (automatique)

## Emballage en EXE (optionnel)
Utilise `pyinstaller` si besoin :
```bash
pip install pyinstaller
pyinstaller --noconsole --onefile main.py
```
Le binaire sera dans `dist/main.exe`.
