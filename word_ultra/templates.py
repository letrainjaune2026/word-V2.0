"""Modèles de documents Word Ultra V2 (HTML natif Qt)."""

VIERGE = "<p><br></p>"

LETTRE_OFFICIELLE = """
<p style="text-align:right">[Votre nom]<br>[Votre adresse]<br>[Code postal, Ville]<br>[Téléphone] - [Courriel]</p>
<p style="text-align:right">[Ville], le [date]</p>
<p><br></p>
<p>[Nom du destinataire]<br>[Fonction]<br>[Organisation]<br>[Adresse du destinataire]</p>
<p><br></p>
<p><b>Objet :</b> [objet de la lettre]</p>
<p><br></p>
<p>Madame, Monsieur,</p>
<p><br></p>
<p>[Paragraphe d'introduction : exposez le motif de votre courrier en une ou deux phrases.]</p>
<p><br></p>
<p>[Développement : présentez vos arguments, les faits ou les demandes de façon structurée.]</p>
<p><br></p>
<p>[Conclusion : indiquez l'issue attendue et restez à la disposition de votre interlocuteur.]</p>
<p><br></p>
<p>Je vous prie d'agréer, Madame, Monsieur, l'expression de mes salutations distinguées.</p>
<p><br></p>
<p style="text-align:right">[Signature]</p>
"""

COMPTE_RENDU = """
<h1>Compte rendu de réunion</h1>
<p><b>Date :</b> [date] &nbsp;&nbsp; <b>Heure :</b> [heure] &nbsp;&nbsp; <b>Lieu :</b> [lieu]</p>
<p><b>Participants :</b> [liste des participants]</p>
<p><b>Animateur :</b> [nom] &nbsp;&nbsp; <b>Rédacteur :</b> [nom]</p>
<p><br></p>
<h2>Ordre du jour</h2>
<ul><li>Point 1</li><li>Point 2</li><li>Point 3</li></ul>
<p><br></p>
<h2>Décisions et discussions</h2>
<table border="1" cellspacing="0" cellpadding="4" width="100%">
<tr style="background-color:#dbe9fb"><th width="10%">N°</th><th width="55%">Sujet</th><th width="35%">Décision</th></tr>
<tr><td>1</td><td>[sujet]</td><td>[décision]</td></tr>
<tr><td>2</td><td>[sujet]</td><td>[décision]</td></tr>
</table>
<p><br></p>
<h2>Actions à mener</h2>
<table border="1" cellspacing="0" cellpadding="4" width="100%">
<tr style="background-color:#dbe9fb"><th width="45%">Action</th><th width="30%">Responsable</th><th width="25%">Échéance</th></tr>
<tr><td>[action]</td><td>[nom]</td><td>[date]</td></tr>
</table>
<p><br></p>
<p><i>Prochaine réunion : [date].</i></p>
"""

RAPPORT = """
<h1 style="text-align:center">[Titre du rapport]</h1>
<p style="text-align:center">[Auteur] - [Organisation] - [Date]</p>
<p><br></p>
<h2>1. Résumé</h2>
<p>[Synthèse du rapport en quelques phrases : contexte, objectif, principales conclusions.]</p>
<p><br></p>
<h2>2. Introduction et contexte</h2>
<p>[Présentez le sujet, le contexte et les objectifs du rapport.]</p>
<p><br></p>
<h2>3. Méthodologie</h2>
<p>[Décrivez les méthodes, données et outils utilisés.]</p>
<p><br></p>
<h2>4. Résultats</h2>
<p>[Présentez les résultats obtenus, éventuellement sous forme de tableaux.]</p>
<table border="1" cellspacing="0" cellpadding="4" width="100%">
<tr style="background-color:#dbe9fb"><th>Indicateur</th><th>Valeur mesurée</th><th>Objectif</th></tr>
<tr><td>[indicateur]</td><td>[valeur]</td><td>[objectif]</td></tr>
</table>
<p><br></p>
<h2>5. Analyse et discussion</h2>
<p>[Analysez les résultats, comparez-les aux objectifs et discutez des limites.]</p>
<p><br></p>
<h2>6. Conclusion et recommandations</h2>
<p>[Concluez et formulez des recommandations concrètes.]</p>
"""

DOCUMENT_SCOLAIRE = """
<h1 style="text-align:center">[Titre du devoir ou de l'exposé]</h1>
<p style="text-align:center">Nom : [nom] &nbsp;&nbsp; Prénom : [prénom]<br>
Matière : [matière] &nbsp;&nbsp; Classe : [classe] &nbsp;&nbsp; Date : [date]</p>
<p><br></p>
<h2>Partie 1</h2>
<p>[Développez la première partie de votre travail. Utilisez la barre d'outils pour mettre en forme le texte : gras, italique, listes, etc.]</p>
<p><br></p>
<h2>Partie 2</h2>
<p>[Développez la deuxième partie. Vous pouvez insérer des tableaux, des images et des liens via l'onglet Insertion.]</p>
<p><br></p>
<h2>Conclusion</h2>
<p>[Concluez votre travail en résumant les points essentiels.]</p>
"""

TEMPLATES = [
    ("Page vierge", VIERGE, "Nouveau document sans contenu."),
    ("Lettre officielle", LETTRE_OFFICIELLE, "Modèle de courrier formel avec expéditeur et objet."),
    ("Compte rendu", COMPTE_RENDU, "Compte rendu de réunion avec tableaux de décisions et d'actions."),
    ("Rapport", RAPPORT, "Rapport structuré en six sections numérotées."),
    ("Document scolaire", DOCUMENT_SCOLAIRE, "Devoir ou exposé avec en-tête scolaire."),
]
