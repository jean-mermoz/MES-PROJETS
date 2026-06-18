from ia_avancee.bert_sentiment import predire_bert
from modeles.prediction import predire_un_avis

cas = [
    "Le delai de livraison a ete respecte.",
    "Je n ai rencontre aucun probleme majeur.",
]
print(f"{'Texte':<45} {'SVM':>12} {'CamemBERT':>12}")
print("-" * 72)
for t in cas:
    svm = predire_un_avis(t)
    bert = predire_bert(t)
    print(f"{t:<45} {svm['sentiment']+' '+str(svm['score_confiance'])+'%':>12} {bert['sentiment']+' '+str(bert['confiance'])+'%':>12}")
