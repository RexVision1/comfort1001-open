# Comfort1001 Utilities

A small Python utility collection for strict JSON parsing and SVG chart generation. The included modules use only the Python standard library and do not require credentials or external services.

## Installation

Python 3.11 or newer is required. No third-party packages are needed for the included modules.

```sh
python3 -m venv .venv
source .venv/bin/activate
```

On Windows, activate the environment with `.venv\Scripts\activate` instead.

## Usage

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

The chart is written to the `output` directory. Generated charts and other local output should remain untracked.
