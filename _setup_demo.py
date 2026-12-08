# Setup temporaire : calendrier + candidats. NON commité.
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
django.setup()

from datetime import datetime
from zoneinfo import ZoneInfo

from apps.campagnes.models import Candidature, Programme
from apps.comptes.models import CustomUser
from apps.elections.models import Election
from apps.elections.services import phase

TZ = ZoneInfo("Africa/Dakar")


def dt(y, m, d, h=0, mi=0):
    return datetime(y, m, d, h, mi, tzinfo=TZ)


NOM = "Élections du Bureau des Étudiants DIT — Mandat 2026-2027"

# nettoyage de mes doublons/artefacts (ne touche pas les autres données)
Candidature.objects.filter(directeur__username__in=["CAND1", "CAND2", "CAND3"]).delete()
CustomUser.objects.filter(username__in=["CAND1", "CAND2", "CAND3"]).delete()
Election.objects.filter(pk__in=[3, 4, 5]).delete()

e = Election.objects.create(
    nom=NOM,
    campagne_debut=dt(2026, 12, 1, 0, 0),
    campagne_fin=dt(2026, 12, 3, 23, 59),
    vote_debut=dt(2026, 12, 4, 9, 0),
    vote_fin=dt(2026, 12, 5, 18, 0),
)
e.full_clean()
e.save()
print("ELECTION", e.pk)
print("  nom", e.nom.encode("ascii", "ignore").decode())
print("  campagne_debut", e.campagne_debut, "| campagne_fin", e.campagne_fin)
print("  vote_debut", e.vote_debut, "| vote_fin", e.vote_fin)
print("  phase maintenant:", phase(e, dt(2026, 11, 30, 12)),
      "| demain:", phase(e, dt(2026, 12, 1, 12)),
      "| vote:", phase(e, dt(2026, 12, 4, 12)))


def add(username, prenom, nom_fam, email, nom_liste, slogan, resume, axes):
    u = CustomUser.objects.create(
        username=username, first_name=prenom, last_name=nom_fam, email=email,
        role="directeur", statut="approuve", matricule=username, mdp_temporaire=False)
    u.set_password("Candidat-BDE-2026!")
    u.save()
    cand = Candidature.objects.create(election=e, directeur=u, nom=nom_liste, slogan=slogan)
    prog = Programme.objects.create(candidature=cand, resume=resume, axes=axes, statut=Programme.Statut.VALIDE)
    print("CANDIDAT", username, "|", nom_liste, "| resume_len", len(resume),
          "| nb_axes", len(prog.liste_axes), "|", prog.statut)
    return cand


AXES1 = "\n".join([
    "Salle de révision : ouvrir une salle calme et équipée jusqu'à 22h pendant les examens, capacité 120 places, budget 8 000 000 FCFA",
    "Restauration : créer un self permanent ouvert 7j/7 avec tarif étudiant, 1 500 FCFA le repas, budget 25 000 000 FCFA/an",
    "Numérique : 30 postes informatiques + imprimantes + Wi-Fi renforcé dans 2 bibliothèques, accès 24h, budget 12 000 000 FCFA",
    "Mobilité : 4 navettes étudiantes gratuites campus-centre-ville, budget 18 000 000 FCFA/an, déploiement sous 90 jours",
    "Santé : cabinet médical + psychologue du campus, consultations gratuites, ouvert 5j/5, budget 9 000 000 FCFA/an",
    "Budget : rendu trimestriel des comptes du BDE, publication des dépenses, comité de contrôle étudiant, transparence totale",
])
AXES2 = "\n".join([
    "Sports : rénover 2 terrains + gymnase, accès gratuit tous les soirs, clubs subventionnés, budget 15 000 000 FCFA",
    "Culture : subventionner 12 clubs + festival annuel, budget 7 000 000 FCFA, financement participatif étudiant",
    "Insertion : cellule emploi-stage-alternance, 1 500 stages/an proposés, partenariats entreprises + État, budget 6 000 000 FCFA",
    "Frais : réduire de 50% les frais de photocopie/administration pour tous les étudiants, dématérialisation, budget 4 000 000 FCFA",
    "Associations : fonds d'aide 2 000 000 FCFA + formation gestion, appels à projets ouverts, compte rendu annuel public",
    "Représentation : 1 siège BDE garanti + voix au conseil + audits annuels, rapport d'activité soumis au vote étudiant",
])
AXES3 = "\n".join([
    "Logement : partenariat 200 chambres résidences étudiantes tarif maîtrisé 45 000 FCFA/mois, garantie accès, budget 20 000 000 FCFA",
    "Transport : forfait transport étudiant 5 000 FCFA/an au lieu de tarif plein, négociation ATU, budget 14 000 000 FCFA/an",
    "Alimentation : panier de base étudiant subventionné + cantine sociale prix solidaire, budget 10 000 000 FCFA/an",
    "Bourse : aide d'urgence 50 000 FCFA x 200 étudiants/an + prêt sans intérêt, commission sociale, budget 12 000 000 FCFA/an",
    "Suivi pédagogique : tutorat par pairs + cliniques de révision + suivi échecs, budget 5 000 000 FCFA/an, gratuit",
    "Gouvernance : budget BDE augmenté + appels à projets + assemblée générale semestrielle + contrôle citoyen étudiant",
])

add("CAND1", "Mamadou", "Mbow", "cand1@dit.sn", "LISTE AVENIR", "Construire demain, ensemble.",
    "LISTE AVENIR est une équipe étudiante qui veut transformer le Bureau des Étudiants en véritable service public au service de tous les étudiants de DIT. Nous proposons une politique sérieuse, financée, mesurable et transparente, avec un budget détaillé, des échéances précises, des indicateurs de suivi et un rendu de comptes trimestriel. Notre priorité est le quotidien étudiant : révisions, repas, mobilité, santé, sport, logement, insertion. Nous nous engageons à rendre le BDE efficace, à honorer les promesses, à impliquer chaque étudiant et à publier toutes nos dépenses.", AXES1)
add("CAND2", "Awa", "Diop", "cand2@dit.sn", "LISTE UNION", "L'étudiant d'abord, avec des projets concrets.",
    "LISTE UNION rassemble les étudiants pour un BDE fort et représentatif. Nous avons élaboré un programme ambitieux, coûteux mais responsable, financé par des partenariats avec des entreprises, l'État et la communauté. Chaque engagement est chiffré, calendaire, et suivi par un comité étudiant. Notre mission : renforcer la vie du campus, créer des services utiles, défendre les intérêts des étudiants, favoriser l'insertion et rendre le BDE transparent. Un BDE sérieux, une équipe compétente, un budget clair, des résultats vérifiables.", AXES2)
add("CAND3", "Ousmane", "Fall", "cand3@dit.sn", "LISTE RENOUVEAU", "Des projets solides pour un campus meilleur.",
    "LISTE RENOUVEAU propose un plan d'investissement étudiant ambitieux et rigoureux. Nous voulons un campus moderne, accessible et durable, avec des projets solides, des budgets conséquents et une gestion transparente. Nous détaillons pour chaque axe l'action, le montant, le calendrier et les responsables. Logement, transport, alimentation, aide sociale, réussite et gouvernance sont au cœur du programme, financés et suivis. Un BDE engagé, responsable et exigeant, qui défend l'intérêt général des étudiants de DIT.", AXES3)

print("TOTAL candidatures election:", e.candidatures.count())
print("TOTAL programmes valides (election):", Programme.objects.filter(candidature__election=e, statut="valide").count())
