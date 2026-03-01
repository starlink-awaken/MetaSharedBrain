#!/usr/bin/env python3
"""
Neural Link Context Injector
Captures context from various sources and normalizes it for prediction.
"""

import argparse
import json
import sys
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent.parent))


class InjectedContext:
    """Normalized context schema for all injection sources."""

    def __init__(
        self,
        source: str,
        content: str,
        context_type: str,
        metadata: dict[str, Any] | None = None,
    ):
        self.id = str(uuid.uuid4())
        self.source = source
        self.content = content
        self.type = context_type
        self.metadata = metadata or {}
        self.timestamp = datetime.utcnow().isoformat()

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "source": self.source,
            "type": self.type,
            "content": self.content,
            "metadata": {
                **self.metadata,
                "timestamp": self.timestamp,
                "length": len(self.content),
            },
        }


class ContextInjector:
    """Main injector class for capturing context from various sources."""

    def __init__(self, output_dir: str | None = None):
        """Initialize injector.

        Args:
            output_dir: Directory to store injected contexts. Defaults to neural-link root.
        """
        self.base_dir = Path(__file__).parent
        self.output_dir = Path(output_dir) if output_dir else self.base_dir / "contexts"
        self.output_dir.mkdir(exist_ok=True)

    def inject_file(self, file_path: str) -> InjectedContext:
        """Inject context from a file.

        Args:
            file_path: Path to file to read

        Returns:
            InjectedContext object
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        with open(path, encoding="utf-8") as f:
            content = f.read()

        ext = path.suffix.lower()
        type_map = {
            ".py": "code",
            ".js": "code",
            ".ts": "code",
            ".md": "text",
            ".txt": "text",
            ".json": "text",
        }
        context_type = type_map.get(ext, "text")

        language = None
        if context_type == "code":
            lang_map = {".py": "python", ".js": "javascript", ".ts": "typescript"}
            language = lang_map.get(ext)

        context = InjectedContext(
            source="file",
            content=content,
            context_type=context_type,
            metadata={"path": str(path), "language": language},
        )

        return context

    def inject_manual(self, content: str, context_type: str = "text") -> InjectedContext:
        """Inject context manually provided by user.

        Args:
            content: Text content to inject
            context_type: Type of content ("text", "code", "error", "url")

        Returns:
            InjectedContext object
        """
        return InjectedContext(
            source="manual",
            content=content,
            context_type=context_type,
        )

    def inject_error(self, error_text: str) -> InjectedContext:
        """Inject error message for debugging.

        Args:
            error_text: Error message or traceback

        Returns:
            InjectedContext object with type="error"
        """
        return InjectedContext(
            source="manual",
            content=error_text,
            context_type="error",
        )

    def save_context(self, context: InjectedContext) -> str:
        """Save context to file for processing.

        Args:
            context: InjectedContext object

        Returns:
            Path to saved file
        """
        filename = f"context_{context.id[:8]}.json"
        filepath = self.output_dir / filename

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(context.to_dict(), f, indent=2, ensure_ascii=False)

        return str(filepath)

    def inject_and_save(self, source_type: str, **kwargs) -> tuple[InjectedContext, str]:
        """Inject context and save to file in one operation.

        Args:
            source_type: Type of source ("file", "manual", "error")
            **kwargs: Arguments for specific injector methods

        Returns:
            Tuple of (InjectedContext, filepath)
        """
        injectors = {
            "file": lambda: self.inject_file(kwargs["file_path"]),
            "manual": lambda: self.inject_manual(kwargs["content"], kwargs.get("type", "text")),
            "error": lambda: self.inject_error(kwargs["error_text"]),
        }

        if source_type not in injectors:
            raise ValueError(f"Unknown source type: {source_type}")

        context = injectors[source_type]()
        filepath = self.save_context(context)

        return context, filepath


class FileWatcher:
    """Simple file watcher (future implementation).

    This is a placeholder for v2 file watching functionality.
    Will use watchdog library for actual implementation.
    """

    def __init__(self, injector: ContextInjector):
        self.injector = injector
        self.watching = False

    def watch_directory(self, directory: str, pattern: str = "*"):
        """Watch directory for file changes (future implementation).

        Args:
            directory: Directory to watch
            pattern: Glob pattern to match files
        """
        print(f"[FileWatcher] Not yet implemented. Would watch: {directory}/{pattern}")
        print("[FileWatcher] Will require 'watchdog' library for v2 implementation")

    def start(self):
        """Start watching (future)."""
        self.watching = True
        print("[FileWatcher] Started (stub)")

    def stop(self):
        """Stop watching (future)."""
        self.watching = False
        print("[FileWatcher] Stopped (stub)")


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Neural Link Context Injector - Capture context for intent prediction"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    file_parser = subparsers.add_parser("file", help="Inject context from a file")
    file_parser.add_argument("file_path", help="Path to file to inject")

    manual_parser = subparsers.add_parser("manual", help="Inject manual text")
    manual_parser.add_argument("content", help="Text content to inject")
    manual_parser.add_argument(
        "--type",
        choices=["text", "code", "error", "url"],
        default="text",
        help="Type of content (default: text)",
    )

    error_parser = subparsers.add_parser("error", help="Inject error message")
    error_parser.add_argument("error_text", help="Error message or traceback")

    watch_parser = subparsers.add_parser("watch", help="Watch files for changes (v2)")
    watch_parser.add_argument("directory", help="Directory to watch")
    watch_parser.add_argument("--pattern", default="*.md", help="File pattern (default: *.md)")

    subparsers.add_parser("list", help="List recent injected contexts")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    injector = ContextInjector()

    if args.command == "file":
        try:
            context, filepath = injector.inject_and_save("file", file_path=args.file_path)
            print(f"✓ Injected file: {args.file_path}")
            print(f"  Type: {context.type}")
            print(f"  Size: {len(context.content)} chars")
            print(f"  Saved: {filepath}")
            print(f"  ID: {context.id[:8]}")
        except Exception as e:
            print(f"✗ Error: {e}", file=sys.stderr)
            sys.exit(1)

    elif args.command == "manual":
        try:
            context, filepath = injector.inject_and_save(
                "manual", content=args.content, type=args.type
            )
            print("✓ Injected manual content")
            print(f"  Type: {context.type}")
            print(f"  Size: {len(context.content)} chars")
            print(f"  Saved: {filepath}")
            print(f"  ID: {context.id[:8]}")
        except Exception as e:
            print(f"✗ Error: {e}", file=sys.stderr)
            sys.exit(1)

    elif args.command == "error":
        try:
            context, filepath = injector.inject_and_save("error", error_text=args.error_text)
            print("✓ Injected error")
            print(f"  Size: {len(context.content)} chars")
            print(f"  Saved: {filepath}")
            print(f"  ID: {context.id[:8]}")
            print(f"  Hint: Run 'python predictor.py {context.id}' to predict intent")
        except Exception as e:
            print(f"✗ Error: {e}", file=sys.stderr)
            sys.exit(1)

    elif args.command == "watch":
        watcher = FileWatcher(injector)
        watcher.watch_directory(args.directory, args.pattern)
        print("ℹ File watching not yet implemented in v1")

    elif args.command == "list":
        contexts_dir = injector.output_dir
        if not contexts_dir.exists():
            print("No injected contexts yet")
            return

        contexts = sorted(contexts_dir.glob("context_*.json"), reverse=True)[:10]
        print(f"Recent contexts ({len(contexts)}):")
        for ctx_file in contexts:
            with open(ctx_file) as f:
                ctx = json.load(f)
            print(f"  • {ctx['id'][:8]} [{ctx['type']}] {ctx['source']}")
            print(f"    {ctx['content'][:50]}...")
            print(f"    {ctx['metadata']['timestamp']}")


if __name__ == "__main__":
    main()
