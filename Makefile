.PHONY: serve serve-port clean validate validate-newsletter help default

default: help

serve:
	@echo "Starting blog server at http://localhost:8000/"
	@echo "Press Ctrl+C to stop the server"
	python3 -m http.server 8000 --directory .

serve-port:
	@if [ -z "$(PORT)" ]; then echo "Usage: make serve-port PORT=8080"; exit 1; fi
	@echo "Starting local server at http://localhost:$(PORT)/"
	python3 -m http.server $(PORT) --directory .

clean:
	@echo "Cleaning cache files..."
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete
	find . -name ".DS_Store" -delete
	@echo "Done!"

validate: validate-newsletter
	@echo "Validating blogData.json..."
	python3 -m json.tool data/blogData.json > /dev/null && echo "✓ blogData.json is valid"

validate-newsletter:
	@echo "Validating newsletter archive..."
	python3 scripts/validate_newsletter.py

help:
	@echo "Blog Development Makefile"
	@echo ""
	@echo "Available targets:"
	@echo "  make serve               - Start local server on port 8000"
	@echo "  make serve-port PORT=..  - Start local server on a custom port"
	@echo "  make validate            - Validate blog metadata and newsletter archive"
	@echo "  make validate-newsletter - Validate newsletter manifest, issue files, and sitemap"
	@echo "  make clean               - Remove Python cache files and .DS_Store files"
	@echo "  make help                - Show this help message"
