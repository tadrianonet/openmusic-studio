PYTHON ?= /opt/homebrew/bin/python3.11
.PHONY: doctor test setup ui
doctor:
	$(PYTHON) scripts/doctor.py
test:
	PYTHONPATH=apps/api $(PYTHON) -m unittest discover -s tests -v
setup:
	bash scripts/setup.sh
ui:
	bash scripts/start_ui.sh
peace-rap:
	cd engines/acestep/upstream && HF_HUB_DISABLE_TELEMETRY=1 TOKENIZERS_PARALLELISM=false \
		$(HOME)/.local/bin/uv run python $(CURDIR)/scripts/generate_peace_rap.py
