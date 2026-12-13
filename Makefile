# Aariful — convenience commands.  Run `make help` for the list.
.PHONY: help setup up down logs ps report backup update proxy fetch-books users secscan ddns live eye

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

live:    ## EagleEye: setup + go LIVE in one command
	./scripts/eagleeye.sh launch

eye:     ## EagleEye: show the TRUE live state
	./scripts/eagleeye.sh status

setup:   ## First-time setup + safety checks
	./scripts/setup.sh

up:      ## Start the server (SFTP + web UI)
	docker compose up -d

down:    ## Stop the server
	docker compose down

proxy:   ## Start with HTTPS reverse proxy (needs DOMAIN in .env)
	docker compose --profile proxy up -d

ddns:    ## Update dynamic DNS so your domain tracks this server's IP
	./scripts/ddns-update.sh

logs:    ## Follow container logs
	docker compose logs -f

ps:      ## Show container status
	docker compose ps

report:  ## Generate a health report now
	./scripts/health-report.sh manual

backup:  ## Back up data (local + optional cloud)
	./scripts/backup.sh

update:  ## Backup, pull latest images, restart
	./scripts/update.sh

fetch-books: ## Seed the library with public-domain classics
	./scripts/fetch-openaccess.sh gutenberg-top

users:   ## Create admin + read-only guest (ADMIN_PASS=.. GUEST_PASS=.. make users)
	./scripts/init-users.sh

secscan: ## Scan logs for failed logins / auth abuse (emails if over threshold)
	./scripts/security-monitor.sh 24h
