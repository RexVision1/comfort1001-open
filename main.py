"""Run the generic Comfort1001 application locally."""
import os

import uvicorn

from app import app


def main():
    uvicorn.run(
        app,
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "8000")),
    )


if __name__ == "__main__":
    main()
