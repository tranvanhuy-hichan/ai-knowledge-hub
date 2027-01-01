.PHONY: up down setup db migrate api worker web test rerank reindex dev
setup:
	python3 infra/setup_env.py
	uv sync --all-packages
	cd apps/web && npm install
	$(MAKE) migrate

db:
	docker compose up -d --wait db

migrate: db
	uv run alembic upgrade head

# everything for development in one terminal, restarting or refreshing as the code changes; Ctrl+C stops all
dev: migrate
	$(MAKE) -j4 api worker web rerank

api: db
	uv run uvicorn knowledgehub.app.main:create_app --factory --host 127.0.0.1 --port 8100 --reload --reload-dir apps/api/src

worker: db
	uv run watchfiles --filter python 'python -m knowledgehub.app.worker' apps/api/src

web:
	cd apps/web && npm run dev

# reranking model on the CPU: the GPU is left to the chat model
LLAMA_DIR ?= $(HOME)/Dev/services/llama-cpp
rerank:
	$(LLAMA_DIR)/llama-b13865/llama-server -m $(LLAMA_DIR)/models/qwen3-reranker-0.6b-q8_0.gguf \
		--rerank --host 127.0.0.1 --port 8110 -c 4096 -b 2048 -ub 2048 -t 8

# after changing KH_EMBEDDING_MODEL
reindex: db
	uv run python -m knowledgehub.app.reindex

# copy the files on disk into MinIO and switch to it (keys in .env first)
minio:
	uv run python infra/move_files_to_minio.py

test: db
	docker compose exec -T db psql -U knowledgehub -tc "select 1 from pg_database where datname='knowledgehub_test'" | grep -q 1 || docker compose exec -T db createdb -U knowledgehub knowledgehub_test
	uv run pytest -q
	uv run ruff check
	cd apps/web && npm run typecheck

up:
	python3 infra/setup_env.py
	docker compose --profile app up -d --build --wait

down:
	docker compose --profile app down
