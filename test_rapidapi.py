"""
Script de test pour vérifier la connexion à API-Football via RapidAPI.
"""

import sys
import io

# Fix encodage Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

import requests
import json

# Votre clé RapidAPI
RAPIDAPI_KEY = "4ada737746msh4ecc3efc36289b0p16a0aajsn0c063b69d77b"

print("=" * 70)
print("TEST DE CONNEXION SPORTAPI7")
print("=" * 70)

# Test 1: Vérifier les informations de l'API
print("\n1. Test de connexion basique...")
print("-" * 70)

from datetime import datetime, timedelta

# Test avec SportAPI7 - récupérer les matchs en direct et récents
url = "https://sportapi7.p.rapidapi.com/api/v1/sport/football/events/live"
headers = {
    'X-RapidAPI-Key': RAPIDAPI_KEY,
    'X-RapidAPI-Host': 'sportapi7.p.rapidapi.com'
}

try:
    response = requests.get(url, headers=headers, timeout=10)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("\n[OK] CONNEXION REUSSIE a SportAPI7!")
        
        events = data.get('events', [])
        print(f"\n{len(events)} matchs en direct/recents trouves")
        
        if events:
            # Afficher quelques exemples
            print("\nExemples de matchs:")
            for i, match in enumerate(events[:10], 1):
                home = match.get('homeTeam', {}).get('name', '')
                away = match.get('awayTeam', {}).get('name', '')
                status = match.get('status', {}).get('description', 'Unknown')
                home_score = match.get('homeScore', {}).get('current', 0)
                away_score = match.get('awayScore', {}).get('current', 0)
                comp = match.get('tournament', {}).get('name', '')
                print(f"{i}. {home} {home_score}-{away_score} {away} | {status} | {comp}")
    elif response.status_code == 403:
        print("\n[ERREUR] 403: Acces refuse")
        print("\nRaisons possibles:")
        print("1. Vous n'etes pas abonne au plan SportAPI7 sur RapidAPI")
        print("2. Votre abonnement n'est pas active")
        print("3. La cle API n'est pas correcte")
        print("\nReponse de l'API:")
        print(response.text)
        print("\n" + "=" * 70)
        print("SOLUTION:")
        print("=" * 70)
        print("1. Allez sur: https://rapidapi.com/fluis.lacasse/api/sportapi7")
        print("2. Verifiez que vous etes connecte")
        print("3. Cliquez sur 'Subscribe to Test'")
        print("4. Selectionnez le plan gratuit")
        print("5. Confirmez l'abonnement")
        print("6. Revenez ici et relancez ce script")
    elif response.status_code == 429:
        print("\n[LIMITE] Limite de requetes atteinte")
    else:
        print(f"\n[ERREUR] Code inattendu: {response.status_code}")
        print(response.text)
        
except Exception as e:
    print(f"\n❌ Erreur: {str(e)}")

# Test 2: Essayer d'autres endpoints
if response.status_code == 200:
    print("\n\n2. NOTE IMPORTANTE sur SportAPI7...")
    print("-" * 70)
    print("SportAPI7 ne fournit que les matchs EN DIRECT et a venir.")
    print("Pour recuperer les SCORES des matchs termines, vous aurez besoin d'un webhook")
    print("ou de consulter l'API au moment des matchs.")
    print("\nCette API n'est PAS ideale pour recuperer l'historique des scores.")
    print("\nRECOMMANDATION:")
    print("- Utilisez 'Ajout manuel' pour vos matchs")
    print("- Ou abonnez-vous a API-Football pour l'historique complet")

print("\n" + "=" * 70)

