# Comfort1001 Application

A small, generic FastAPI application for local use and modification. This clean copy contains a static landing page, a health/echo API, strict JSON parsing, and SVG chart rendering. It does not use credentials, external AI services, a database, or personal data.

## Requirements and installation

Python 3.11 or newer is recommended; `requirements.txt` does not pin a Python version. The direct dependencies are FastAPI and Uvicorn.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\activate` instead. No dependency installation is performed by the application itself.

## Start the application

From the repository root:

```sh
python main.py
```

Open `http://127.0.0.1:8000` in a browser. The default address and port can be changed with environment variables:

```sh
HOST=127.0.0.1 PORT=8000 python main.py
```

For development with automatic reloading, run:

```sh
python -m uvicorn app:app --reload
```

`HOST` and `PORT` are read by `main.py`; `PORT` must be an integer. The default is loopback only. Setting `HOST` to a non-loopback address can expose the application to the network, so review the exposure before doing so.

## HTTP endpoints

- `GET /` serves `static/index.html`.
- `GET /api/health` returns `{"status": "ok"}`.
- `GET /api/echo?message=Hello` returns the supplied message, defaulting to `Hello`.
- `GET /docs` is FastAPI's generated API documentation.

The application has no authentication, persistence, or external-service integration in this copy.

## Local utilities

### Strict JSON parsing

`strict_json.loads` rejects duplicate object keys and non-finite JSON numbers instead of silently accepting ambiguous input:

```python
from strict_json import loads

value = loads('{"name":"example","value":1.5}')
```

Invalid input raises `ValueError` (or the JSON decoder's error for other malformed JSON).

### SVG charts

`chart_renderer.render_chart` writes a self-contained SVG and returns its `Path`:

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

The supported `chart_type` values are `bar`, `pie`, and `line`. Bar charts allow up to 100 categories; pie charts allow 1–12 categories with a positive total; line charts require 2–20 points and strictly increasing numeric `x_values`. Empty `values` returns `None`; invalid sizes, values, or chart types raise `ValueError`. Generated charts and other local output are ignored by `.gitignore`.

## Tests

This clean copy contains no test files or test directory. Running `python3 -m unittest discover` finds 0 tests and exits with status 5; it is not a passing automated test suite. No test result is claimed for the application.

## Common errors

- `ModuleNotFoundError` for `fastapi` or `uvicorn`: install `requirements.txt` in the active virtual environment.
- `Address already in use`: choose another port with `PORT`.
- `invalid literal for int()` for `PORT`: set `PORT` to a numeric port.
- A missing `static/index.html`: restore the static asset from the clean copy; the root route depends on it.
- `duplicate JSON key` or `non-finite JSON number`: correct the input before passing it to `strict_json.loads`.
- `Invalid chart size`, `Invalid chart values`, or a chart-type-specific `ValueError`: check the labels, values, and constraints described above.

## License and third-party notices

The project license is **Apache License 2.0**; see `LICENSE` for the complete terms and conditions.

FastAPI is distributed under the MIT license and Uvicorn under the BSD 3-Clause license. These third-party packages, including their transitive dependencies, retain their own licenses and notices. Their license texts are supplied with the installed packages rather than vendored in this repository; review the installed package metadata and license files before redistributing the application or its dependencies.

## Limitations

This is a minimal local example, not a production-ready service. It has no user accounts, authorization, database migrations, background jobs, external AI provider, or automated tests in this clean copy. Chart output is local SVG only; font availability affects rendering, and generated files should be kept out of source control unless intentionally published.
