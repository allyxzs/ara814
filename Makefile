# ARA 814 — Tipografia Criativa
.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara814 demo

grafico:
	./bin/ara814 grafico assets/grafico.svg

serve:
	./bin/ara814 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara814 grafico /tmp/grafico-814.svg
	diff assets/grafico.svg /tmp/grafico-814.svg

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
