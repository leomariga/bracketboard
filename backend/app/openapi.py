"""Print the OpenAPI schema as JSON. Used by `make api` to generate the frontend client."""

import json

from app.main import app

if __name__ == "__main__":
    print(json.dumps(app.openapi(), indent=2))
