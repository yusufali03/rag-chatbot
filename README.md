## Installation & Setup
### Clone the repository:

```
Bash
git clone <your-repo-link>
cd QurulishVazirlikTask
```
### Setup Virtual Environment:

```
Bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
### Environment Variables: Create a .env file and add:

```
bash
python -m app.ingest
```

### Start the Bot:

```
Bash
python -m app.bot
```