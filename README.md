# Timely School Backend

Backend FastAPI minimal pour la première tranche `Dashboard Client` :

- authentification établissement ;
- création d'un établissement ;
- création automatique d'un abonnement d'essai ;
- consultation des plans ;
- sélection d'un plan ;
- dépôt d'une demande de paiement manuel ;
- accès au profil courant.

## Architecture

Le backend suit une architecture hexagonale :

```text
app/
  domain/
  application/
  infrastructure/
  presentation/
  container.py
  main.py
```

La couche `presentation` expose FastAPI, `slowapi` et `fastapi-pagination`. Les couches `domain` et `application` restent indépendantes du framework HTTP.

## Lancement

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8080
```

## Compte de démonstration

```text
Email: admin@demo.timelyschool.ci
Mot de passe: password123
```
