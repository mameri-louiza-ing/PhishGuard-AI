import re
from urllib.parse import urlsplit
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

# Corpus pédagogique synthétique, sans liens actifs malveillants.
DATA = {
'URL': ([f'https://{h}.example/{p}' for h in ['universite','bibliotheque','documentation','association','meteo','journal'] for p in ['accueil','contact','actualites','ressources']], [f'http://{h}.example/{p}' for h in ['secure-login-verify','urgent-account-update','bank-confirm-password','reward-claim-now','support-reset-account','payment-verification'] for p in ['verify','password','confirm','login']]),
'Email': (['Bonjour, le cours aura lieu demain','Voici le compte rendu de la réunion','Merci pour votre participation','Le document est disponible à la bibliothèque','Votre rendez-vous est confirmé','Le planning des examens est disponible','Merci de relire le rapport','La réunion est reportée à lundi','Voici les notes du cours','Bonne journée à toute équipe','Le colis a été livré','Invitation à la conférence'], ['Urgent vérifiez votre mot de passe immédiatement','Votre compte sera suspendu cliquez ici','Confirmez vos coordonnées bancaires maintenant','Vous avez gagné un prix réclamez votre récompense','Envoyez votre code OTP pour débloquer votre compte','Paiement urgent veuillez saisir votre carte','Votre compte expire cliquez sur ce lien','Réinitialisez votre mot de passe sous peine de suspension','Confirmez votre identité et votre code secret','Action immédiate requise compte bloqué','Verify your password now urgent','Claim your prize enter banking details'])}

def train():
    models={}
    for kind,(safe,risky) in DATA.items():
        model=make_pipeline(TfidfVectorizer(analyzer='char',ngram_range=(2,5),sublinear_tf=True),LogisticRegression(random_state=42))
        model.fit(safe+risky,[0]*len(safe)+[1]*len(risky)); models[kind]=model
    return models

def analyze(models,kind,value):
    value=value.strip()
    if not value: raise ValueError('Veuillez saisir un contenu.')
    if len(value)>30000: raise ValueError('Contenu trop long (30 000 caractères maximum).')
    flags=[]
    if kind=='URL':
        try: u=urlsplit(value if '://' in value else 'https://'+value); host=u.hostname
        except ValueError: raise ValueError('URL invalide.')
        if not host or '.' not in host or any(c.isspace() for c in value) or u.scheme not in ('http','https'): raise ValueError('Saisissez une URL HTTP(S) valide.')
        if u.scheme=='http': flags.append('Connexion HTTP non chiffrée')
        if u.username: flags.append('Identifiant intégré dans URL')
        if re.fullmatch(r'\d+\.\d+\.\d+\.\d+',host): flags.append('Adresse IP utilisée comme hôte')
        if 'xn--' in host: flags.append('Nom de domaine internationalisé (à vérifier)')
        if len(value)>100: flags.append('URL particulièrement longue')
    patterns=[(r'urgent|immédiat|immediate|suspend|bloqu|expire','Pression ou urgence'),(r'password|mot de passe|otp|code secret|banking|bancaire|carte','Demande de données sensibles'),(r'prize|reward|gagné|récompense|claim','Promesse de récompense'),(r'verify|vérifi|confirm|cliquez|login','Incitation à une action')]
    for p,label in patterns:
        if re.search(p,value,re.I): flags.append(label)
    prob=float(models[kind].predict_proba([value])[0,1]); score=round(min(100,prob*65+min(35,len(flags)*12)))
    return score, 'Élevé' if score>=65 else 'Modéré' if score>=40 else 'Faible', flags, prob
