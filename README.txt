================================================================
  WORD ULTRA V2  -  Traitement de texte moderne
  Alternative libre et legere a Microsoft Word
  Version 2.0.0 - Python / PySide6
================================================================

CONTENU DU PROJET
-----------------
  word_ultra/            Code source de l'application
    __main__.py          Point d'entree (python -m word_ultra)
    main.py              Initialisation de l'application
    main_window.py       Fenetre principale : ruban, actions, barre d'etat
    editor.py            Editeur pagine : pages A4, zoom, listes, tableaux,
                         images, liens, sauts de page, table des matieres
    ribbon.py            Ruban (onglets + groupes de boutons)
    dialogs.py           Boites de dialogue (mise en page, tableau, lien...)
    docx_io.py           Lecture et ecriture des fichiers .docx
    export.py            Export PDF, impression, export HTML / TXT
    templates.py         Modeles de documents
    icons.py             Icones vectorielles dessinees par code
    theme.py             Themes clair et sombre
    constants.py         Constantes (tailles papier, filtres, polices)
  tests/smoke_test.py    Tests fonctionnels automatiques (56 tests)
  requirements.txt       Dependances Python
  lancer.bat             Lancement depuis les sources (Windows)
  installer.bat          Installation : dependances + raccourci Bureau
  build_exe.bat          Compilation d'un .exe autonome (PyInstaller)
  README.txt             Ce fichier

INSTALLATION SOUS WINDOWS
-------------------------
  1. Installez Python 3.10 ou plus recent :
     https://www.python.org/downloads/windows/
     (cochez "Add Python to PATH" pendant l'installation)
  2. Double-cliquez sur installer.bat
     -> installe PySide6 et python-docx, teste l'application,
        cree un raccourci sur le Bureau.
  3. Lancez Word Ultra V2 avec lancer.bat ou le raccourci.

CREER UN EXECUTABLE AUTONOME (.exe)
-----------------------------------
  1. Double-cliquez sur build_exe.bat
  2. Patientez 2 a 5 minutes.
  3. L'executable est : dist\WordUltraV2.exe
     Il fonctionne sans Python installe (fichier unique, copiable).

LANCEMENT SOUS LINUX / MACOS (developpement)
--------------------------------------------
  pip install -r requirements.txt
  python -m word_ultra
  python tests/smoke_test.py     (tests fonctionnels)

FONCTIONNALITES
---------------
  Interface
  - Ruban professionnel : onglets Fichier, Accueil, Insertion,
    Mise en page, References, Affichage.
  - Barre d'acces rapide : nouveau, ouvrir, enregistrer, imprimer,
    PDF, annuler, retablir.
  - Pages A4 reelles (largeur papier, marges, reperes de pagination,
    numeros de page), page suivie avec sauts de page visualises.
  - Modes clair et sombre (onglet Affichage).
  - Barre d'etat : page en cours / nombre de pages, nombre de mots,
    nombre de caracteres, niveau de zoom.

  Edition
  - Gras, italique, souligne, barre.
  - Polices (liste systeme), tailles, couleurs de texte, surlignage.
  - Alignements gauche / centre / droite / justifie.
  - Retraits, interlignes (1.00 a 2.00), listes a puces et numerotees.
  - Styles : Normal, Titre 1, Titre 2, Titre 3.
  - Copier, couper, coller, annuler, retablir (menu contextuel inclus).
  - Menu contextuel de tableau : inserer / supprimer lignes et colonnes.

  Documents
  - Nouveau document (page vierge ou modele).
  - Ouvrir : .docx (python-docx), .html, .txt.
  - Enregistrer / Enregistrer sous : .docx, .html, .txt.
  - Export PDF pagine (en-tete, pied de page, numerotation inclus).
  - Impression (boite de dialogue systeme).
  - Detection des modifications non enregistrees (titre marque "*",
    demande d'enregistrement a la fermeture, ouverture, nouveau).

  Insertion
  - Tableaux (avec edition de la structure par menu contextuel).
  - Images (PNG, JPG, BMP, GIF, WEBP), mises a l'echelle automatiques.
  - Formes : encadres colores redimensionnables dans le texte.
  - Date du jour (format long ou court).
  - Sauts de page (reels : respectes a l'impression et en PDF).
  - Liens hypertexte.

  Mise en page
  - Tailles A4, Letter, Legal ; portrait et paysage.
  - Marges personnalisables (0 a 100 mm, controle de coherence).
  - En-tete et pied de page personnalises.
  - Numerotation automatique des pages (imprime et PDF ; champ PAGE
    reel dans les .docx).

  References
  - Table des matieres generee a partir des Titres 1-3,
    mise a jour en un clic.

  Affichage
  - Mode clair / sombre, zoom +/-, retour a 100 %, plein ecran.

  Modeles
  - Page vierge, Lettre officielle, Compte rendu, Rapport,
    Document scolaire.

RACCOURCIS CLAVIER
------------------
  Ctrl+N        Nouveau document        Ctrl+O        Ouvrir
  Ctrl+S        Enregistrer            Ctrl+Shift+S  Enregistrer sous
  Ctrl+P        Imprimer               Ctrl+Z / Y    Annuler / Retablir
  Ctrl+B        Gras                   Ctrl+I        Italique
  Ctrl+U        Souligne               Ctrl+L/E/R/J  Alignements
  F11           Plein ecran

LIMITES CONNUES
---------------
  - La vue de l'editeur est "page suivie" : les reperes de pagination
    sont des estimations fiables pour du texte courant ; la pagination
    exacte (sauts de page, marges) est appliquee a l'impression, a
    l'export PDF et dans les .docx.
  - La table des matieres est inseree sans numeros de page.
  - Les tableaux imbriques et certaines mises en forme complexes de
    Word ne sont pas restitues a l'ouverture d'un .docx.

DEPANNAGE
---------
  - "Python n'est pas installe" : installez Python et cochez
    "Add Python to PATH".
  - L'ecran reste vide au lancement : mettez a jour PySide6
    (python -m pip install --upgrade PySide6).
  - Enregistrement impossible : le fichier est ouvert dans Word ;
    fermez-le puis reessayez.
