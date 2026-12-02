.PHONY: serve serve-port clean validate validate-blog validate-newsletter test-blog test-newsletter-email help default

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

validate: validate-blog validate-newsletter
	@echo "All blog and newsletter validation checks passed."

validate-blog:
	@echo "Validating blog catalogue and article files..."
	python3 scripts/validate_blog.py

test-blog:
	@echo "Running blog governance and security tests..."
	python3 -m unittest discover -s tests -p 'test_*.py' -v

test-newsletter-email:
	@echo "Running offline BSBA email-sender safety tests..."
	python3 -m unittest discover -s tests/newsletter -p 'test_*.py' -v

validate-newsletter:
	@echo "Validating newsletter archive..."
	python3 scripts/validate_newsletter.py

help:
	@echo "Blog Development Makefile"
	@echo ""
	@echo "Available targets:"
	@echo "  make serve               - Start local server on port 8000"
	@echo "  make serve-port PORT=..  - Start local server on a custom port"
	@echo "  make validate            - Validate blog content and newsletter archive"
	@echo "  make validate-blog       - Validate article catalogue and files"
	@echo "  make test-blog           - Run blog governance/security tests"
	@echo "  make validate-newsletter - Validate newsletter manifest, issue files, and sitemap"
	@echo "  make clean               - Remove Python cache files and .DS_Store files"
	@echo "  make help                - Show this help message"
