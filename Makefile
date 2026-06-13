.PHONY: setup data db analysis all clean

setup:
	python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt

data:
	. .venv/bin/activate && python src/download_data.py --with-properties

db:
	. .venv/bin/activate && python src/build_db.py

analysis:
	. .venv/bin/activate && python src/run_analysis.py

all: data db analysis

clean:
	rm -f data/*.duckdb
	rm -rf outputs/tables outputs/figures
