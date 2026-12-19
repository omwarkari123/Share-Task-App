# Run Locally

From the repository root, create and activate a virtual environment:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```
```wsl terminal 
        python3 --version
        py -m venv .venv

#If the venv module is missing:
        sudo apt update  
        sudo apt install python3-venv -y


# Create virtual environment
         python3 -m venv .venv

# Activate virtual environment 
         source .venv/bin/activate


```


Install the application dependencies and start Django:

```powershell
cd todolist
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. The project defaults to SQLite for local
development. To use AI-powered features, set a Groq API key in PowerShell
before starting Django:

```powershell
$env:GROQ_API_KEY = "your-groq-api-key"
```

Groq's free access requires an account and is subject to its current usage
limits. You can optionally set `GROQ_MODEL` to another model enabled for your
account.