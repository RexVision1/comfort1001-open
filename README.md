# Comfort1001 Application

A small generic FastAPI application with strict JSON parsing and SVG chart utilities. It uses no credentials, external services, or personal data.

## Installation

Python 3.11 or newer is required.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\activate` instead.

## Usage

Start the application:

```sh
python main.py
```

Open `http://127.0.0.1:8000` in a browser. The `HOST` and `PORT` environment variables can override the default address and port. For development with automatic reloading, run:

```sh
python -m uvicorn app:app --reload
```

The application provides a health endpoint at `/api/health` and an echo endpoint at `/api/echo?message=Hello`.

Parse JSON while rejecting duplicate keys and non-finite numbers:

```python
from strict_json import loads

value = loads('{"name":"example","value":1.5}')
```

Generate a bar chart as a self-contained SVG file:

```python
from chart_renderer import render_chart

chart = {
    "title": "Example",
    "unit": "",
    "labels": ["A", "B"],
    "values": [1, 2],
}
path = render_chart(chart, "output")
print(path)
```

Generated charts and other local output should remain untracked.
