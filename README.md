# IndianAnimeDrama

A phone-friendly starter for planning Indian 2D anime / TV-drama episodes from a script and character references.

## What this first version does
- Accepts a Hindi or English story/script.
- Lets you define recurring characters and their visual traits.
- Splits a script into editable scene beats.
- Creates consistent visual prompt drafts and a storyboard JSON export.
- Keeps the project ready for a future image/video generation backend.

> **Important:** This starter does not yet render finished videos or generate voices. A real video-generation backend needs a compatible model and compute (usually a supported GPU). Free GPU availability and usage limits vary. We will add and test generation components in stages rather than promise one-click full episodes prematurely.

## Run
Python 3.10+ is recommended.

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the local Streamlit URL in a browser. The app is responsive and can be used from a phone when hosted on a reachable server.

## Project direction
See [ROADMAP.md](docs/ROADMAP.md) for the staged build plan.
