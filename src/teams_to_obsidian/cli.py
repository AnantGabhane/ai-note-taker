import argparse
import os
import sys
from pathlib import Path

from openai import OpenAI

from .import_processor import ImportProcessor
from .ai_enrichment import AIEnricher


def main():
    parser = argparse.ArgumentParser(
        description="Teams to Obsidian - Import Teams chat exports into Obsidian vault"
    )
    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Import command
    import_parser = subparsers.add_parser("import", help="Import from Teams export file")
    import_parser.add_argument("file", help="Path to Teams export JSON file")
    import_parser.add_argument("--vault", required=True, help="Path to Obsidian vault")
    import_parser.add_argument("--db", default="teams_sync.db", help="Path to SQLite database")
    import_parser.add_argument("--enrich", action="store_true", help="Enable AI enrichment")
    import_parser.add_argument("--openai-key", help="OpenAI API key (or set OPENAI_API_KEY env var)")
    import_parser.add_argument("--model", default=None, help="OpenAI model to use")
    import_parser.add_argument("--workers", type=int, default=None, help="Concurrent message workers")

    # Stats command
    stats_parser = subparsers.add_parser("stats", help="Show sync statistics")
    stats_parser.add_argument("--db", default="teams_sync.db", help="Path to SQLite database")

    args = parser.parse_args()

    if args.command == "import":
        run_import(args)
    elif args.command == "stats":
        run_stats(args)
    else:
        parser.print_help()


def run_import(args):
    file_path = Path(args.file)
    if not file_path.exists():
        print(f"Error: File not found: {file_path}")
        sys.exit(1)

    vault_path = Path(args.vault)
    if not vault_path.exists():
        print(f"Creating vault directory: {vault_path}")
        vault_path.mkdir(parents=True, exist_ok=True)

    enricher = None
    if args.enrich:
        api_key = args.openai_key or os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("Error: --enrich requires --openai-key or OPENAI_API_KEY")
            sys.exit(1)

        model = args.model or os.getenv("OPENAI_MODEL") or "gpt-4"
        enricher = AIEnricher(OpenAI(api_key=api_key, timeout=60), model=model)

    workers = args.workers or int(os.getenv("TEAMS_IMPORT_WORKERS", "8" if args.enrich else "1"))
    processor = ImportProcessor(
        vault_path=str(vault_path),
        db_path=args.db,
        enricher=enricher,
        max_workers=workers,
        progress=True,
    )

    print(f"Importing from {file_path}...")
    count = processor.import_from_file(str(file_path))
    print(f"Imported {count} messages")

    if args.enrich:
        print("AI enrichment applied")


def run_stats(args):
    from .state_manager import StateManager

    db_path = args.db
    if not Path(db_path).exists():
        print(f"Error: Database not found: {db_path}")
        sys.exit(1)

    state = StateManager(db_path)
    state.initialize()

    pending = state.get_pending_messages()
    print(f"Pending messages: {len(pending)}")
    print(f"Database: {db_path}")


if __name__ == "__main__":
    main()
