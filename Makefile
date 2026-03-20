.PHONY: test test-cov build up down cli clean

# Optional extra pytest arguments, e.g.:
#   make test ARGS="tests/decoders/test_can_response.py"
#   make test ARGS="-k test_decoder"
ARGS ?= tests/

build:
	docker compose build

up: build
	docker compose up -d dev

down:
	docker compose down

test:
	@docker compose exec dev pytest -v $(ARGS) 2>/dev/null || \
		(echo "Dev container is not running. Start it with: make up" && exit 1)

cli:
	@docker compose exec dev bash 2>/dev/null || \
		(echo "Dev container is not running. Start it with: make up" && exit 1)

test-cov:
	@docker compose exec dev pytest --cov=src/py_nissan_leaf_obd_ble --cov-report=term-missing $(ARGS) 2>/dev/null || \
		(echo "Dev container is not running. Start it with: make up" && exit 1)

clean:
	docker compose down --rmi local
