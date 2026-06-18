"""
modeles/prediction.py
Module de prédiction du sentiment pour un avis unique ou un fichier CSV.
"""

from __future__ import annotations

import os
import pickle
import re
import sys
import warnings

import pandas as pd

warnings.filterwarnings("ignore")

# ── Règles linguistiques de correction post-modèle ────────────────────────────
# Le pipeline NLP supprime "pas"/"ne" (stopwords NLTK), ce qui casse la négation.
# Ces règles corrigent les cas évidents sur le texte ORIGINAL (avant nettoyage).

_NEGATIF_FORT = [
    # Négation explicite
    r"\bne\b.{0,25}\bpas\b", r"\bne\b.{0,25}\bplus\b", r"\bne\b.{0,25}\bjamais\b",
    r"\bpas\s+(satisf|conform|recommand|r.solu|bon|bien|correct|d.accord)",
    r"\bne\s+recommande\s+pas\b",
    # Déception / insatisfaction
    r"\bd.?c.?\b", r"\binsatisf", r"\binsatisfait", r"\bd.?(ception|cevant|cevante)",
    r"\btr.s\s+d.?c", r"\btr.s\s+insatisf",
    # Problèmes matériels
    r"\bendomm.g", r"\bab.m.", r"\bdét.rior", r"\bend.mmag.",
    # Qualité / conformité inférieure ou non conforme à l'annonce
    r"\binferieur(e)?s?\b",
    r"\bnon\s+conforme\s+(a\s+|aux?\s+)?(l.annonce|la\s+description|ce\s+qui|l.annonce|la\s+fiche|le\s+site)\b",
    r"\bpas\s+conforme\s+(a\s+|aux?\s+)?(l.annonce|la\s+description|ce\s+qui)\b",
    r"\bne\s+correspond\s+pas\s+a\s+(la\s+description|l.annonce|ce\s+qui)\b",
    r"\bmoins\s+bien\s+(que\s+prevu|qu.annonc|qu.attendu|que\s+decrit)\b",
    r"\bpire\s+(que\s+prevu|qu.annonc|qu.attendu)\b",
    # Attente / réclamation sans réponse
    r"\battends?\s+(toujours|encore|depuis|en\s+vain)\b",
    r"\btoujours\s+(en\s+attente|sans\s+reponse|sans\s+retour|sans\s+nouvelles)\b",
    r"\breclamation\b",
    r"\bplainte\b",
    r"\blitige\b",
    r"\bsans\s+(reponse|retour|nouvelles|suite)\b",
    # Problèmes service
    r"\bretard\s+(import|signific|consid)", r"\bmauvaise\s+exp.r",
    r"\bproblème\s+non\s+r.solu\b", r"\bdifficile\s+.\s+join",
    r"\baucune\s+r.ponse\b", r"\baucun\s+(retour|service|suivi)\b",
    r"\bmauvais(e)?\s+(exp.r|qualit|service|produit|livraison)",
    r"\btr.s\s+m.content", r"\bjamais\s+plus\b",
    # Négation de qualités positives (contrebalance les règles positives ci-dessous)
    r"\bpas\s+(reactif|efficace|rapide|professionnel|aimable|serieux|disponible|correct)",
    r"\bpeu\s+(reactif|efficace|professionnel|rapide|serieux|disponible|fiable|performant|solide|robuste|durable|utile|stable|satisfaisant)",
    r"\bjamais\s+(reactif|efficace|rapide|professionnel|disponible|serieux)",
    r"\bmanque\s+(react|efficac|professionn|serieux|disponibilit|fiabilit)",
    r"\bpas\s+du\s+tout\s+(satisf|content|react|efficac|professionn)",
    r"\blaisse\s+(vraiment\s+)?\bbeaucoup\b",
    # ── Intensité négative (trop / beaucoup trop) ────────────────
    r"\bbeaucoup\s+trop\b",
    r"\btrop\s+(lent|lente|long|longue|cher|chere|bruyant|chaud|froid|compliqu|diffic|petit|court|limit|rar|rare|vite|souvent|facilement)",
    r"\bchauffe\s+(trop|beaucoup)\b", r"\bsurchauffe\b",
    r"\bvendu\s+(du\s+)?r[eê]ve\b", r"\br[eê]ve\s+seulement\b",
    r"\b(produit|article|colis|commande)\b.{0,25}\bgat[eé]\b",
    r"\bgat[eé]\b.{0,20}(arriv|livr|transit|recu|ouvert|debal)",
    r"\bextremement\s+(lent|mauvais|decu|cher|long|frustrant|decevant)",
    # ── Non-conformité / qualité insuffisante ────────────────────
    r"\bnon\s+(conform|correspond|fonctionnel|recu|arriv|correct|satisfais|acceptable|adequat)",
    r"\bpas\s+(conform|complet|correct|fonctionnel|fiable|propre|intact|suffis|acceptable)",
    r"\binsuffisant(e)?s?\b",
    r"\bincompl.t(e)?s?\b",
    r"\bdefectu(eux|euse)?\b",
    r"\binutilisable\b",
    r"\binacceptable\b",
    r"\bincorrect(e)?s?\b",
    # ── Personnel / accueil négatif ──────────────────────────────
    r"\bpeu\s+(accueillant|aimable|sympat|soign|praticable|rassurant|clair|adequat|professionn)",
    r"\b(personnel|accueil|staff|equipe)\b.{0,30}\b(peu|pas|jamais|manque).{0,15}\b(aimable|accueillant|professionn|sympat|agreabl|poli|serieux)",
    # ── Produit/commande abîmé ou manquant ──────────────────────
    r"\b(produit|article|colis|commande)\b.{0,30}\b(manqu|incompl|endommag|abim|cass|bris|defaut|mauvais|deteriore)",
    r"\bmanquant(e)?s?\b",
    r"\bendomm(age|agee)\b",
    r"\babim(e|ee)\b",
    # ── Adjectifs fortement négatifs ────────────────────────────
    r"\bnul(le)?s?\b",
    r"\brate(e)?s?\b",
    r"\barnaqu(e|er)\b",
    r"\batroce\b",
    r"\bhorrible\b",
    r"\bterrible\b",
    r"\bdesastreux\b", r"\bcatastrophique\b", r"\blamentable\b",
    r"\bhonteux\b", r"\bscandaleux\b", r"\bindigne\b",
    r"\bm.content(e)?s?\b",
    r"\bfurieux\b",
    # ── Délais / attente explicitement négatifs ──────────────────
    r"\bretard\b",
    r"\b(delai|attente)\b.{0,25}\b(long|excessif|important|inadmissible|scandaleux|interminable)",
    # Produit physiquement défaillant
    r"\bfragile\b",
    r"\bfrustrante?\b",
    r"\bpanne\b",
    r"\btombe\s+en\s+panne\b",
    r"\ba\s+cess.\s+de\s+fonctionn",
    r"\bne\s+(fonctionne?|march)\s+plus\b",
    # Achat / communication négatifs
    r"\bmauvais\s+(achat|choix|investissement)\b",
    r"\bcommunication\s+difficile\b",
    r"\bdifficile\s+(avec\s+|a\s+contacter|d.atteind|a\s+atteind)\b",
    # Déception qualité
    r"\btr.s\s+d.?u\b",
    r"\bvivement\s+d.?u\b",
    # ── Adjectifs négatifs fréquents non couverts ────────────────
    r"\bregrett",                  # regrette, regrettable, regrettons
    r"\binefficac",                # inefficace, inefficaces
    r"\binutile\b",
    r"\bdeplorables?\b",
    r"\bdecevoir\b", r"\bdecois\b",
    r"\btr.s\s+mauvais",           # très mauvais(e) + n'importe quel nom
    r"\bmauvais(e)?\s+(exp.r|qualit|service|produit|livraison|finition|fabrication|impression|achat|choix|etat|aspect|rendu)",
    r"\bpas\s+(bon|bonne|bien)\s+(du\s+tout|du\s+tout)",
    # ── Verbes d'échec ───────────────────────────────────────────
    r"\bne\s+(repond|correspond|convient|fonctionne?)\s+(pas|plus)\b",
    r"\ba\s+l.che\b",              # a lâché
    r"\bne\s+tient\s+pas\b",
    r"\bne\s+vaut\s+pas\b",
    r"\blaisse\s+tomber\b",
    r"\bm.a\s+d.?u\b",             # m'a déçu
]

_POSITIF_FORT = [
    # Mots forts positifs
    r"\bexcellent", r"\bimpeccable\b", r"\bparfait",
    r"\btr.s\s+satisf", r"\benti.rement\s+satisf", r"\btout\s+.\s+fait\s+satisf",
    r"\bje\s+recommande\s+(sans|vivement|fortement|absolument)",
    r"\bje\s+reviendrai\b", r"\bje\s+suis\s+(tr.s\s+)?satisf",
    r"\brapport\s+qualit..prix\b",
    r"\btr.s\s+bonne?\s+exp.r", r"\btr.s\s+bonne?\s+qualit",
    r"\baccueil\s+chaleureux\b", r"\btr.s\s+professionnel\b",
    r"\blivraison\s+rapide\b", r"\bparfait\s+.tat\b",
    r"\bbon\s+produit\b.{0,5}$",
    r"\btr.s\s+bonne?\s+qualit",
    r"\brecommande\s+sans\s+h.sit",
    r"\bconforme\s+.\s+(mes\s+)?attentes?\b",
    # Rapport qualité/prix satisfaisant
    r"\bconforme\s+(au\s+|aux?\s+)?prix\b",
    r"\ba\s+la\s+hauteur\s+(du\s+|de\s+son\s+)?prix\b",
    r"\bjuste\s+prix\b",
    r"\bprix\s+(juste|correct|honnete|raisonnable|abordable|justifie)\b",
    r"\bqualite\s+(conforme|correcte|bonne)\b.{0,20}\bprix\b",
    r"\bprix\b.{0,20}\bqualite\s+(conforme|correcte|bonne)\b",
    r"\bbon\s+rapport\s+qualite.?prix\b",
    r"\brapport\s+qualite.?prix\s+(bon|correct|satisf|bien|honnete|acceptable)\b",
    # Livraison/commande reçue comme prévu = satisfaction
    r"\bcomme\s+prevu\b",
    r"\bcomme\s+attendu\b",
    r"\bcomme\s+annonce\b",
    r"\b(commande|colis|produit)\b.{0,30}\b(bien\s+)?(recu|recue|arrive|arrivee|livre|livree)\b",
    r"\brecue?\s+(correctement|bien|parfaitement|sans\s+probleme|sans\s+souci)\b",
    r"\blivraison\s+(conforme|correcte|correcte|bien|parfaite|impeccable)\b",
    r"\bsatisfait\(e\)\b",
    r"\btr.s\s+content",
    r"\bsatisfaction\b",           # "satisfaction générale" — pas "insatisfaction" (\b protège)
    r"\bje\s+(suis\s+)?(ravi|enchanté|enchante|heureux|content)\b",
    r"\bravi(e)?\s+de\b",
    r"\bje\s+racheter",            # "je rachèterais", "je rachète"
    # "ça fait le travail" est neutre, pas positif → retiré
    # ── Adjectifs positifs courants souvent mal classés ───────────
    r"\btres\s+(reactif|efficace|rapide|aimable|agreable|professionnel|serieux)",
    r"\b(service|accueil|personnel|equipe|staff)\b.{0,35}\b(reactif|efficace|rapide|aimable|agreable|professionnel|serieux)",
    r"\b(reactif|efficace|rapide|agreable|professionnel)\b.{0,35}\b(service|accueil|personnel|equipe)",
    r"\bbonne?\s+(qualit|experience|livraison|communicat|rapport)",
    r"\bbon\s+(service|accueil|rapport|produit|suivi)",
    r"\btres\s+(bien|bon|bonne)\b",
    r"\b(service|produit|livraison)\b.{0,20}\b(rapide|qual|conform|excellent|impeccabl)",
    # ── Négation de problème = expérience positive/neutre ────────────
    r"\baucun\s+probl[eè]me\b",
    r"\bpas\s+(eu\s+)?(de\s+)?probl[eè]me\b",
    r"\bsans\s+(aucun\s+)?probl[eè]me\b",
    r"\baucun\s+souci\b", r"\bpas\s+de\s+souci\b",
    # ── Délai / livraison honorés ────────────────────────────────────
    r"\bdelai\b.{0,30}\brespect",
    r"\blivraison\b.{0,30}\brespect",
    r"\bdelai\b.{0,20}\btenu\b",
    r"\bdelai\s+respect",
    # ── Autres formulations positives à base de négation ────────────
    r"\brien\s+a\s+red?ire\b",
    r"\bne\s+m.a\s+pas\s+d[eé][cç]u\b",
    r"\bpas\s+d[eé][cç]u\b",
    # ── Intention de revenir ─────────────────────────────────────────
    r"\bje\s+vais\s+revenir\b", r"\bvais\s+y\s+revenir\b",
    r"\bon\s+va\s+revenir\b",
    # ── Rapport qualité/prix positif ─────────────────────────────────
    r"\bvaut\s+(son|le|bien\s+son)\s+prix\b",
    r"\bprix\s+(correct|honnete|raisonnable|justifie|abordable)\b",
    # ── Sérieux / professionnalisme ressenti ─────────────────────────
    r"\bsentir?\b.{0,30}\bserieux\b",
    r"\bserieux\b.{0,20}(derriere|chez\s+eux|dans\s+ce)",
    r"\bon\s+sent\b.{0,30}\b(serieux|professionn|qualit|soin|rigueur)\b",
    # ── Amabilité / accueil / service client positif ──────────────────
    r"\baimable\b",
    r"\baccueillant(e)?\b",
    r"\brespect(e|ant)\s+(les?\s+)?clients?\b",
    r"\baccueil(le)?\b.{0,30}\brespect\b",
    r"\brepond\s+(a|aux?)\s+toutes?\s+(les?\s+)?questions?\b",
    # ── Conformité / qualité de réalisation ───────────────────────────
    r"\bconforme(s)?\s+aux?\s+attentes?\b",
    r"\btravaux?\s+propres?\b",
    r"\ben\s+bon\s+etat\b",
    r"\blive\b.{0,25}\ben\s+bon\s+etat\b",
    r"\btoujours\b.{0,25}\ben\s+bon\s+etat\b",
    r"\bpas\s+d.article\s*(abim|endommag|cass)",
    r"\bpas\s+(abim|endommag|casse?|deteriore)\b",
    r"\bnon\s+(abim|endommag|casse?|deteriore)\b",
    # ── Expressions ivoiriennes et argot positif ───────────────────────
    r"\bvite.?vite\b",
    r"\bbien\s+fait\s+le\s+(travail|boulot)\b",
    r"\bc.est\s+bien\s+fait\b",
    # ── Valeur / honnêteté prix ────────────────────────────────────────
    r"\bquantites?\s+genereuses?\b",
    r"\bpour\s+(son|notre|leur|votre)\s+argent\b",
    r"\bsans\s+profiter\b",
    r"\bprix\s+stables?\b",
]

_NEUTRE_FORT = [
    # Structures "positif MAIS limitation"
    r"\bcorrect\b.{0,50}\b(mais|cependant|toutefois)\b",
    r"\b(mais|cependant|toutefois)\b.{0,60}\b(amelior|revoir|longue|attente)\b",
    r"\bsans\s+(\w+\s+)?exceptionnel",
    r"\b(bon|bien|correct)\b.{0,40}\b(mais|cependant)\b.{0,40}\b(long|lent|attente|amelior|revoir)\b",
    r"\bconforme\b.{0,30}\bemballage.{0,20}\brevoir\b",
    r"\bsympathique\b.{0,40}\battente\b",
    r"\bcorrect\b.{0,40}\bamelio",
    r"\bcorrect\b.{0,40}\bcertain(s)?\s+points\b",
    r"\bun\s+peu\s+(long|lent|longue)\b",
    r"\b(bon|bien|correct)\b.{0,30}\b(delai|livraison).{0,20}\blong\b",
    r"\b(bon|bien)\b.{0,30}\bmais\b.{0,30}\b(long|lent|amelior|revoir|attente)\b",
    r"\bpersonne.{0,20}\bsympathique\b.{0,30}\b(mais|cependant)\b",
    r"\bemballage\b.{0,20}\brevoir\b",
    r"\b(mais|cependant)\b.{0,30}\b(amelior|revoir|longue|lente|attente)\b",
    # "on dit que c'est positif/négatif" — méta-discours, pas un vrai sentiment exprimé
    r"\bon\s+(dit|pretend|affirme|pense|croit)\s+(que\s+)?c.?est\b",
    r"\bparait.?il\s+(que\s+)?c.?est\b",
    r"\bd.?apres\s+(eux|lui|elle|les\s+avis|certains)\b",
    r"\bsoi.?disant\b",
    # "ça fait le travail" — neutre (fait le boulot, sans enthousiasme)
    r"\bca\s+fait\s+le\s+travail\b", r"\bfait\s+le\s+travail\b",
    r"\bfait\s+le\s+boulot\b",
    # ── Mention explicite des deux côtés (positif + négatif) ────────────
    # "bon comme/et/ou mauvais", "de bon comme de mauvais", etc.
    r"\bbon(ne)?\s+(comme|et|ou)\s+mauvais(e)?\b",
    r"\bbon(ne)?\b.{0,30}\bmauvais(e)?\b",
    r"\bmauvais(e)?\b.{0,30}\bbon(ne)?\b",
    r"\bdu\s+bon\s+et\s+du\s+(moins\s+bon|mauvais)\b",
    r"\ble\s+bon\s+et\s+le\s+mauvais\b",
    # "bien et mal", "bien comme mal"
    r"\bbien\s+(et|comme|autant\s+que)\s+mal\b",
    r"\bmal\s+(et|comme)\s+bien\b",
    # avantages ET inconvénients
    r"\bavantages?\b.{0,60}\binconvenients?\b",
    r"\binconvenients?\b.{0,60}\bavantages?\b",
    # points forts ET faibles / positifs ET négatifs
    r"\bpoints?\s+(forts?|positifs?)\b.{0,60}\bpoints?\s+(faibles?|negatifs?)\b",
    r"\bpoints?\s+(faibles?|negatifs?)\b.{0,60}\bpoints?\s+(forts?|positifs?)\b",
    r"\baspects?\s+(positifs?|bons?)\b.{0,60}\baspects?\s+(negatifs?|mauvais)\b",
    r"\baspects?\s+(negatifs?|mauvais)\b.{0,60}\baspects?\s+(positifs?|bons?)\b",
    # pour et contre
    r"\bpour\s+et\s+(les\s+)?contre\b",
    r"\bles\s+pour\s+et\s+les\s+contre\b",
    # hauts et bas
    r"\bdes\s+hauts\s+et\s+(des\s+)?bas\b",
    r"\bhauts\s+et\s+bas\b",
    # en demi-teinte
    r"\ben\s+demi.?teinte\b",
    # "pas parfait mais…" — concession neutre
    r"\bpas\s+parfait(e)?\s+(mais|cependant|toutefois|quand\s+meme)\b",
    r"\bloin\s+d.?etre\s+parfait\b",
    # "malgré quelques… mais…" — bilan mitigé
    r"\bmalgre\s+(quelques|les|ces|des)\b.{0,50}\b(mais|cependant|reste|tout|quand\s+meme)\b",
    r"\bmalgre\s+(tout|cela|ca)\b.{0,40}\b(bien|bon|correct|satisf|positif)\b",
    # "quelques bons aspects, quelques mauvais"
    r"\bquelques\b.{0,20}\b(bons?|positifs?)\b.{0,40}\bquelques\b.{0,20}\b(mauvais|negatifs?|defauts?)\b",
    # "certains points positifs, d'autres négatifs"
    r"\bcertains?\s+(points?|aspects?|elements?)\b.{0,30}\b(positifs?|bons?|forts?)\b.{0,50}\b(d.autres?|mais)\b.{0,30}\b(negatifs?|mauvais|faibles?)\b",
    # "à améliorer sur certains points" + sentiment positif résiduel
    r"\ba\s+amelior\b.{0,40}\b(mais|cependant|reste|tout|globalement)\b.{0,40}\b(bon|bien|correct|satisf)\b",
    # "globalement correct mais…" / "dans l'ensemble correct mais…"
    r"\b(globalement|dans\s+l.ensemble|en\s+general|somme\s+toute|tout\s+compte\s+fait)\b.{0,30}\b(correct|moyen|passable|acceptable)\b",
    r"\b(globalement|dans\s+l.ensemble)\b.{0,40}\b(mais|cependant|toutefois|sauf)\b",
    # Structures "ni X ni Y" — expression de neutralité explicite
    r"\bni\s+\w+\s+ni\s+\w+",
    r"\bni\s+(bon|bonne|bien|mauvais|mauvaise|satisf|insatisf)",
    # Qualité moyenne explicite (toutes formes : moyen/moyenne/moyens/moyennes)
    r"\bexp.rience\s+moyenne\b", r"\bqualit.\s+moyenne\b",
    r"\bservice\s+moyen\b", r"\bproduit\s+moyen\b",
    r"\b(tout\s+est\s+)?(moyen|passable|correct)\b.{0,20}$",
    r"\bmoyen(ne)?s?\b.{0,10}\b(qualit|service|exp.r|produit)",
    r"\b(delais?|livraisons?|vitesse|qualit|service|produit).{0,20}\bmoyen(ne)?s?\b",
    r"\betai(en)?t\s+moyen(ne)?s?\b",  # "étaient moyens"
    # "peut mieux faire" et variantes
    r"\bpeut\s+(encore\s+)?mieux\s+faire\b",
    r"\bdes\s+progr.s\s+(sont\s+)?(possible|a\s+faire|peuvent)",
    r"\bbeaucoup\s+.\s+am.liorer\b",
    r"\blaisse\s+.\s+d.sirer\b",
    # Sans plus / bof / sans intérêt particulier
    r"\bsans\s+plus\b", r"\bbof\b", r"\bpassable\b",
    r"\brien\s+(d.)?exceptionnel\b", r"\brien\s+de\s+special\b",
    r"\bpas\s+exceptionnel\b", r"\bpas\s+extraordinaire\b",
    r"\brien\b.{0,20}\bspecial\b", r"\brien\b.{0,20}\bparticulier\b",
    r"\brien\s+de\s+mauvais\b", r"\brien\s+d.extraordinaire\b",
    r"\brien\s+d.anormal\b", r"\brien\s+a\s+signaler\b",
    # Mitigé / entre les deux
    r"\bmitig.\b", r"\bentre\s+les\s+deux\b",
    r"\b(assez\s+)?correct\b.{0,5}$",
    # ── Nouvelles règles pour cas courants mal classés ────────────
    # "correct(e) dans l'ensemble / globalement"
    r"\bcorrect(e)?\b.{0,50}(ensemble|globalement?|general|tout)",
    r"\bexper.{0,10}correct",        # "expérience correcte..."
    r"\bcorrect(e)?\b.{0,5}(dans|en|globalement|au|pour)",
    # "rien à signaler / rien de particulier"
    r"\brien.{0,15}signal",          # "rien à signaler"
    r"\brien.{0,15}particuli",       # "rien de particulier"
    r"\brien.{0,15}(noterl?|reproch|redire|a\s+dire)",
    # "quelques points à améliorer" (neutre, pas franchement négatif)
    r"\bpoints?.{0,15}amelior",
    r"\bchoses?.{0,15}amelior",
    r"\bquelques\s+(points?|choses?|aspects?|elements?|petits?\s+problemes?)\b",
    r"\bdes?\s+points?\s+.\s+amelior",
    # Acceptable / convenable — qualité suffisante mais pas enthousiasmante
    r"\bacceptable\b", r"\bconvenable\b", r"\bhonnete\b", r"\bhonorable\b",
    r"\bsuffisant(e)?\b", r"\bpotable\b",
    # Négation d'un mot négatif = neutralité ("pas décevant", "pas mal", "pas mauvais")
    r"\bpas\s+(decevant|decu|mauvais|mauvaise|mal\b|terrible|desastreux)",
    r"\bpas\s+si\s+(mauvais|mal|decevant)\b",
    r"\bsans\s+.tre\s+(decevant|mauvais|horrible)",
    # Produit sans valeur ajoutée (neutre, pas positif)
    r"\b(produit|article|service)\s+standard\b",
    r"\bbasique\b", r"\bordinaire\b",
    # ── Descriptions factuelles (horaires, équipe, modalités) ───────────
    r"\bouvre\s+(a|de|le|les)\s+\w",
    r"\bferme\s+(a|de|le|les)\s+\w",
    r"\bdisponible\s+(du|de|en)\s+(lundi|semaine|journee|matin|soir)",
    r"\bpropose\s+(des?\s+)?(service|formule|tarif|modele|gamme|circuit|devis|agent|equipe|option|livraison)",
    r"\bdispose\s+(d.une?|des?)\s+(equipe|espace|registre|local|service)",
    r"\baccepte\s+(les?\s+)?(paiement|carte|mobile|espece)",
    r"\binforme\s+(les?\s+)?clients\s+(par|sur|de|via)\b",
    r"\b(lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche)\s+(au|a|et)\b",
    r"\b(lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche)\s+matin\b",
]


# Patterns qui annulent un signal NÉGATIF ("pas d'article abimé" = positif, pas négatif)
_NEGATION_NEGATIF = [
    r"\bpas\s+d.?(article|produit|colis|commande)\s*.{0,10}(abim|endommag|cass)",
    r"\bpas\s+(abim|endommag|casse?|deteriore)\b",
    r"\bnon\s+(abim|endommag|casse?|deteriore)\b",
    r"\bpas\s+de\s+(dommage|defaut|anomalie)\b",
]


def _est_negatif(s: str) -> bool:
    sl = s.lower().replace("é", "e").replace("è", "e").replace("â", "a")
    return "neg" in sl or "n\u00e9g" in sl.lower()


def _est_positif(s: str) -> bool:
    return "pos" in s.lower()


def _corriger_sentiment(texte_original: str, sentiment: str, confiance: float | None) -> tuple[str, float | None]:
    """Applique des règles linguistiques sur le texte original pour corriger le sentiment."""
    # Normalisation accent-agnostique pour la correspondance
    t = texte_original.lower()
    # Remplace accents pour matching des patterns sans accents
    t_norm = (t.replace("é","e").replace("è","e").replace("ê","e").replace("à","a")
               .replace("â","a").replace("ô","o").replace("î","i").replace("û","u")
               .replace("ç","c").replace("ï","i").replace("ù","u"))

    neg = sum(1 for p in _NEGATIF_FORT if re.search(p, t_norm))
    # Déduire les faux-positifs négatifs : "pas d'article abimé" est positif
    neg -= sum(1 for p in _NEGATION_NEGATIF if re.search(p, t_norm))
    neg = max(neg, 0)
    pos = sum(1 for p in _POSITIF_FORT if re.search(p, t_norm))
    neu = sum(1 for p in _NEUTRE_FORT  if re.search(p, t_norm))

    is_neg = _est_negatif(sentiment)
    is_pos = _est_positif(sentiment)

    # Correction seulement si signal fort diverge du modèle
    if neg > 0 and neg >= pos and not is_neg:
        return "Négatif", max(confiance or 72, 72)
    if pos >= 1 and pos > neg and is_neg:
        return "Positif", max(confiance or 72, 72)
    # Neutre : structure "positif MAIS limitation" détectée
    if neu >= 1 and is_pos and (neg >= 1 or pos <= 1):
        return "Neutre", max(confiance or 72, 72)
    if neu >= 2 and is_pos and neg == 0:
        return "Neutre", max(confiance or 72, 72)
    # Modèle dit Négatif mais les signaux neutres sont au moins aussi forts que les négatifs
    if neu >= 1 and is_neg and pos == 0 and neg <= neu:
        return "Neutre", max(confiance or 72, 72)
    # Signal neutre nettement dominant (≥2 neutres, au plus 1 négatif résiduel)
    if neu >= 2 and is_neg and neg <= 1:
        return "Neutre", max(confiance or 72, 72)
    # Les règles confirment le sentiment SVM → boost confiance au-dessus du seuil cascade
    # Evite que CamemBERT écrase un résultat déjà correct avec faible confiance SVM
    if pos >= 1 and pos > neg and is_pos:
        return sentiment, max(confiance or 72, 72)
    if neg >= 1 and neg > pos and is_neg:
        return sentiment, max(confiance or 72, 72)
    # SVM dit déjà Neutre et les règles confirment → boost
    if neu >= 1 and not is_pos and not is_neg:
        return sentiment, max(confiance or 72, 72)

    return sentiment, confiance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from nlp.nettoyage import nettoyer_texte

MODEL_PATH = os.path.join(ROOT, "modele_sentiment.pkl")
VECT_PATH  = os.path.join(ROOT, "vectorizer.pkl")

# ── Chargement paresseux ──────────────────────────────────────────────────────
_modele     = None
_vectorizer = None


def _charger_modeles():
    global _modele, _vectorizer
    if _modele is not None:
        return

    manquants = [p for p in (MODEL_PATH, VECT_PATH) if not os.path.exists(p)]
    if manquants:
        raise FileNotFoundError(
            f"Fichiers manquants : {manquants}\n"
            "Lancez d'abord : python modeles/entrainement.py"
        )

    with open(MODEL_PATH, "rb") as f:
        _modele = pickle.load(f)
    with open(VECT_PATH, "rb") as f:
        _vectorizer = pickle.load(f)


def predire_un_avis(texte: str) -> dict:
    """
    Prédit le sentiment d'un avis texte.

    Parameters
    ----------
    texte : str
        Avis brut.

    Returns
    -------
    dict
        ``sentiment`` : str  (Positif | Negatif | Neutre)
        ``score_confiance`` : float | None  (0-100)
        ``texte_nettoye`` : str
    """
    _charger_modeles()

    texte_propre = nettoyer_texte(texte)
    if not texte_propre.strip():
        return {"sentiment": "Neutre", "score_confiance": None, "texte_nettoye": ""}

    vect = _vectorizer.transform([texte_propre])
    sentiment = _modele.predict(vect)[0]

    confiance = None
    if hasattr(_modele, "predict_proba"):
        confiance = round(float(max(_modele.predict_proba(vect)[0])) * 100, 2)
    elif hasattr(_modele, "decision_function"):
        scores = _modele.decision_function(vect)[0]
        if hasattr(scores, "__len__"):
            exp_s   = [2 ** s for s in scores]
            confiance = round(max(exp_s) / sum(exp_s) * 100, 2)

    # Correction post-modèle : rattrape les erreurs de négation et signaux forts
    sentiment, confiance = _corriger_sentiment(texte, sentiment, confiance)

    return {
        "sentiment":      sentiment,
        "score_confiance": confiance,
        "texte_nettoye":  texte_propre,
    }


def predire_fichier_csv(chemin: str, colonne_texte: str = "content") -> pd.DataFrame:
    """
    Analyse en masse un fichier CSV.

    Parameters
    ----------
    chemin : str
        Chemin vers le fichier CSV.
    colonne_texte : str
        Nom de la colonne contenant les avis.

    Returns
    -------
    pd.DataFrame
        DataFrame original enrichi de colonnes :
        ``Sentiment``, ``Confiance (%)``
    """
    _charger_modeles()

    df = pd.read_csv(chemin)
    if colonne_texte not in df.columns:
        # Tentative de détection automatique
        candidats = [c for c in df.columns if "text" in c.lower() or "content" in c.lower() or "avis" in c.lower()]
        if not candidats:
            raise ValueError(f"Colonne '{colonne_texte}' introuvable. Colonnes : {list(df.columns)}")
        colonne_texte = candidats[0]

    df = df.dropna(subset=[colonne_texte])
    df[colonne_texte] = df[colonne_texte].astype(str)

    textes_bruts  = df[colonne_texte].tolist()
    textes_propres = [nettoyer_texte(t) for t in textes_bruts]
    vects = _vectorizer.transform(textes_propres)
    preds = _modele.predict(vects)

    if hasattr(_modele, "predict_proba"):
        probas   = _modele.predict_proba(vects)
        confiances = (probas.max(axis=1) * 100).round(2).tolist()
    else:
        confiances = [None] * len(preds)

    # Appliquer les règles de correction post-modèle (identique à predire_un_avis)
    sentiments_corriges = []
    confiances_corrigees = []
    for texte_orig, sent, conf in zip(textes_bruts, preds, confiances):
        sent_c, conf_c = _corriger_sentiment(str(texte_orig), sent, conf)
        sentiments_corriges.append(sent_c)
        confiances_corrigees.append(conf_c)

    df["Sentiment"]    = sentiments_corriges
    df["Confiance (%)"] = confiances_corrigees

    return df
