# LITRevu

Application web Django qui permet à une communauté de lecteurs de demander et de publier des critiques de livres ou d'articles.

## Fonctionnalités

- Inscription, connexion et déconnexion. Sans compte, seules ces pages sont accessibles.
- **Flux** : tickets et critiques de l'utilisateur, des personnes qu'il suit, et critiques reçues sur ses tickets, du plus récent au plus ancien.
- **Tickets** : demander une critique sur un livre ou un article, avec une image facultative.
- **Critiques** : répondre à un ticket (une seule critique par ticket), ou créer un ticket et sa critique en une seule étape.
- **Vos posts** : voir, modifier et supprimer ses propres tickets et critiques.
- **Abonnements** : suivre un utilisateur par son nom, se désabonner, voir ses abonnés, bloquer ou débloquer un utilisateur.
- Interface conforme aux wireframes et respectant les règles d'accessibilité WCAG.

## Technologies

- Python 3.12 ou plus récent
- Django 6.1
- SQLite (base de données fournie dans le dépôt)
- Pillow (images), python-dotenv (configuration)
- flake8 et Black (qualité du code)

## Installation

Les commandes sont données pour macOS et Linux. Sous Windows, les différences sont indiquées en dessous.

### 1. Récupérer le projet

```bash
git clone https://github.com/Samyelamal/litrevu.git
cd litrevu
```

### 2. Créer et activer l'environnement virtuel

```bash
python3 -m venv venv
source venv/bin/activate
```

Sous Windows :

```bash
python -m venv venv
venv\Scripts\activate
```

L'invite de commande doit maintenant commencer par `(venv)`.

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Créer le fichier de configuration `.env`

La clé secrète de Django n'est pas stockée dans le code. Elle est lue dans un fichier `.env`, à créer à partir du modèle fourni :

```bash
cp .env.example .env
```

Sous Windows : `copy .env.example .env`

Générez ensuite une clé secrète :

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Ouvrez le fichier `.env` et remplacez `remplacer-par-une-cle-secrete` par la clé obtenue :

```
DJANGO_SECRET_KEY=la-cle-generee
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
```

`DJANGO_DEBUG=True` est nécessaire en local pour que Django serve le CSS et les images.

### 5. Lancer le serveur

```bash
python manage.py runserver
```

Ouvrez ensuite http://127.0.0.1:8000/ dans votre navigateur.

La base de données `db.sqlite3` est fournie avec des données de test : aucune migration n'est nécessaire. Pour arrêter le serveur, appuyez sur `Ctrl+C`.

## Comptes de test

Tous les comptes utilisent le même mot de passe : **`LitRevu-Test-2026`**

| Nom d'utilisateur | Rôle |
|---|---|
| `admin` | Administrateur, accès à http://127.0.0.1:8000/admin/ |
| `jean_5679` | Utilisateur, suit sarahj et severine123 |
| `sarahj` | Utilisateur, suit jean_5679 et lea_m |
| `severine123` | Utilisateur, suit jean_5679 et a bloqué paul_d |
| `paul_d` | Utilisateur, suit sarahj |
| `lea_m` | Utilisateur, suit jean_5679 et sarahj |

Pour découvrir l'application, commencez par vous connecter avec `jean_5679`.

## Réinitialiser les données de test

La commande suivante supprime toutes les données (comptes, tickets, critiques, images) et recrée le jeu de test ci-dessus :

```bash
python manage.py load_test_data
```

Pour repartir d'une base vide, supprimez `db.sqlite3`, puis lancez :

```bash
python manage.py migrate
python manage.py createsuperuser
```

## Qualité du code

Le code respecte la PEP 8. La configuration se trouve dans `.flake8` et `pyproject.toml` (lignes de 119 caractères au maximum).

Vérifier le code :

```bash
flake8
```

Formater le code :

```bash
black .
```

## Structure du projet

```
litrevu/            Configuration du projet (réglages, URL principales)
authentication/     Comptes : modèle User, inscription, formulaire de connexion
reviews/            Tickets, critiques, flux, abonnements et blocages
templates/          Pages HTML (gabarit commun, pages et éléments réutilisables)
static/css/         Feuille de style
media/tickets/      Images des tickets
db.sqlite3          Base de données avec les données de test
.env.example        Modèle du fichier de configuration
```
