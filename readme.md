# Chapter Zero

**Chapter Zero** is an AI-powered interactive fiction application built with Django and Google's Gemini API. Users can create personalized stories by designing a protagonist, selecting a genre, and providing a premise. The application uses generative AI to create interactive storytelling experiences.

**Live Application:** https://chapter-zero-c55ba510.easyhost.fun

**GitHub Repository:** https://github.com/sublime665/chapter-zero

## Features

- **User Authentication:** Register an account, sign in, and securely access your stories.
- **Character Creation:** Customize a protagonist with a name, age, gender, personality, and background.
- **Genre Selection:** Choose from genres such as fantasy, horror, romance, mystery, drama, and more.
- **AI Story Generation:** Uses Google's Gemini API to generate original story content.
- **Interactive Storytelling:** Experience generated narratives with choices and consequences.
- **My Stories:** View stories created through your account.
- **Personalized Narratives:** Story generation incorporates the protagonist's details and the user's selected preferences.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Django | Web framework and backend |
| HTML/CSS/JavaScript | Frontend and user interface |
| Google Gemini API | AI story generation |
| SQLite | Local development database |
| PostgreSQL (Neon) | Production database |
| Gunicorn | Production application server |
| WhiteNoise | Static file serving |
| Reverhost | Application hosting |

## Installation and Setup

### Requirements

- Python 3.12 or later
- pip
- A Google Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/sublime665/chapter-zero.git
cd chapter-zero
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project's root directory and add the following:

```env
DJANGO_SECRET_KEY=your-django-secret-key
DJANGO_DEBUG=True
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-3.5-flash-lite
```

For local development, Django uses SQLite by default when no production database URL is configured.

**Important:** Never upload your `.env` file or expose API keys and secret credentials in your GitHub repository.

### 5. Set Up the Database

Run the following commands:

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Start the Development Server

```bash
python manage.py runserver
```

Open the application at:

http://127.0.0.1:8000/

## API Integration

Chapter Zero integrates Google's Gemini API through the `google-genai` Python SDK.

The API is used to generate original story content based on user-provided character information, genre selections, and story premises.

The API key is configured through the `GEMINI_API_KEY` environment variable rather than being stored directly in the source code.

## Database

Chapter Zero uses Django's authentication system and a story-management database model.

| Model / Component | Purpose |
|---|---|
| User | Stores account information, including usernames, email addresses, and securely hashed passwords |
| Story | Stores generated stories and associates them with the user who created them |

The application uses SQLite for local development and PostgreSQL through Neon for production.

Django's authentication framework handles password hashing and user authentication.

## Deployment

The application is deployed using **Reverhost**.

Production configuration uses environment variables for sensitive settings, including:

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `ALLOWED_HOSTS`
- `DATABASE_URL`
- `GEMINI_API_KEY`
- `GEMINI_MODEL`

Gunicorn is used to serve the Django application in production, while WhiteNoise handles static files.

## Project Structure

```text
chapter-zero/
│
├── accounts/
│   └── User authentication
│
├── config/
│   └── Django project configuration
│
├── stories/
│   └── Story creation and management
│
├── static/
│   └── Static assets
│
├── templates/
│   ├── accounts/
│   └── stories/
│
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Project Purpose

Chapter Zero was developed as a generative AI web application project. Its goal is to combine traditional web development, database management, user authentication, and artificial intelligence into an interactive creative experience.

The project demonstrates how an external AI API can be integrated into a Django application to provide personalized, dynamically generated content.