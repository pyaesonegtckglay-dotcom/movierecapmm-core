#!/usr/bin/env python3
"""
Myanmar Movie Short Script Generator - CLI Interface
Usage: python cli.py "Train to Busan"
       python cli.py "Parasite" --summary "A poor family schemes to infiltrate a wealthy family"
"""
import asyncio
import argparse
import json
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.generator import generate_myanmar_script


def print_script(script: dict):
    """Pretty print the generated script."""
    print("\n" + "="*60)
    print(f"🎬  {script.get('movie_title', script.get('input_title', 'N/A'))}")
    print(f"⏱   Duration: ~{script.get('total_duration', 'N/A')} seconds")
    print("="*60)
    
    sections = script.get("sections", {})
    section_icons = {
        "hook": "🎣 HOOK",
        "setup": "🎬 SETUP", 
        "conflict": "⚔️  CONFLICT",
        "twist": "💥 TWIST",
        "cliffhanger": "🌀 CLIFFHANGER"
    }
    
    for key, label in section_icons.items():
        sec = sections.get(key, {})
        if sec:
            print(f"\n{label} ({sec.get('duration', '')})")
            print("-" * 40)
            print(sec.get("text", ""))
            if sec.get("style_note"):
                print(f"\n  🎙 Style: {sec.get('style_note', '')}")
    
    print("\n" + "="*60)
    
    if script.get("hashtags"):
        print("📌 Hashtags:", " ".join(script["hashtags"]))
    
    if script.get("viral_score"):
        print(f"🔥 Viral Score: {script['viral_score']}")
    
    print("="*60 + "\n")


async def main():
    parser = argparse.ArgumentParser(
        description="Myanmar Movie TikTok/Shorts Script Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py "Train to Busan"
  python cli.py "Parasite" --summary "A poor Korean family infiltrates a wealthy household"
  python cli.py "Avengers: Endgame" --json
        """
    )
    parser.add_argument("movie_title", help="Movie title to generate script for")
    parser.add_argument("--summary", "-s", help="Optional movie summary", default=None)
    parser.add_argument("--model", "-m", help="LLM model (default: gpt-5)", default="gpt-5")
    parser.add_argument("--json", "-j", action="store_true", help="Output raw JSON")
    
    args = parser.parse_args()
    
    print(f"\n⏳ Generating Myanmar script for: '{args.movie_title}'...")
    
    try:
        script = await generate_myanmar_script(
            movie_title=args.movie_title,
            movie_summary=args.summary,
            model=args.model
        )
        
        if args.json:
            print(json.dumps(script, ensure_ascii=False, indent=2))
        else:
            print_script(script)
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
