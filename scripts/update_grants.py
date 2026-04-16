#!/usr/bin/env python3
"""
Monthly grant database updater for Jnomics Media.

Calls Claude claude-sonnet-4-6 with web search enabled. Claude checks each
funder's current status and updates grants.json with any changes found.
Runs via GitHub Actions on the 1st of each month.
"""

import json
import os
import sys
from datetime import date

import anthropic


def update_grants():
    grants_path = os.path.join(os.path.dirname(__file__), '..', 'grants.json')

    with open(grants_path, 'r', encoding='utf-8') as f:
        current_grants = json.load(f)

    print(f"Loaded {len(current_grants)} grants from grants.json")

    client = anthropic.Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'])
    today = date.today().isoformat()

    system_prompt = """You are maintaining a curated grant database for Jnomics Media, a media
consultancy working with independent media outlets in Eastern Europe, the Caucasus, and Central Asia.

Your job: review the current grants database and update any outdated information.

Rules:
- Use web search to verify the current status of each funder's programs
- Update only fields that have genuinely changed or where you find better information
- Fields you may update: fd (funding range), dl (deadline), df (difficulty), desc, hl (highlights)
- Always set lastChecked to today's date for every grant
- Do NOT remove any grants unless you find clear evidence the program has permanently closed
- Do NOT add grants that aren't already in the database (that's a separate process)
- Return ONLY a valid JSON array — no markdown, no code blocks, no explanation
- The output must be parseable by json.loads()"""

    user_prompt = f"""Today is {today}. Here is the current grants database:

{json.dumps(current_grants, indent=2, ensure_ascii=False)}

For each of the {len(current_grants)} funders above:
1. Use web search to check their current grant programs and deadlines
2. Update any outdated information you find
3. Set "lastChecked" to "{today}" on every entry

Focus on: deadline changes, funding range changes, program suspensions or new openings,
and any significant new information worth noting in the highlights.

Return the complete updated JSON array only. Every grant must be present in the output."""

    print("Calling Claude API with web search…")

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=16000,
        system=system_prompt,
        tools=[{"type": "web_search_20250305", "name": "web_search"}],
        messages=[{"role": "user", "content": user_prompt}]
    )

    # Extract the text response (skip tool_use blocks)
    result_text = ""
    for block in response.content:
        if hasattr(block, 'type') and block.type == "text":
            result_text += block.text

    result_text = result_text.strip()

    # Strip markdown code fences if present
    if result_text.startswith("```"):
        lines = result_text.split('\n')
        result_text = '\n'.join(lines[1:-1] if lines[-1] == '```' else lines[1:])

    # Parse and validate
    try:
        updated_grants = json.loads(result_text)

        if not isinstance(updated_grants, list):
            raise ValueError(f"Expected list, got {type(updated_grants)}")

        if len(updated_grants) < len(current_grants) * 0.8:
            raise ValueError(
                f"Only {len(updated_grants)} grants returned — expected ~{len(current_grants)}. "
                "Keeping existing data to be safe."
            )

        # Write back
        with open(grants_path, 'w', encoding='utf-8') as f:
            json.dump(updated_grants, f, indent=2, ensure_ascii=False)
            f.write('\n')

        print(f"✓ Updated {len(updated_grants)} grants and saved to grants.json")

        # Print a brief diff summary
        changes = 0
        for new_g in updated_grants:
            old_g = next((g for g in current_grants if g.get('id') == new_g.get('id')), None)
            if old_g:
                changed_fields = [k for k in ['fd', 'dl', 'df', 'desc'] if old_g.get(k) != new_g.get(k)]
                if changed_fields:
                    print(f"  Updated [{new_g['name']}]: {', '.join(changed_fields)}")
                    changes += 1

        if changes == 0:
            print("  No field changes detected — database is up to date.")
        else:
            print(f"  {changes} grant(s) had updates.")

    except (json.JSONDecodeError, ValueError) as e:
        print(f"⚠ Error processing response: {e}")
        print("  Keeping existing grants.json unchanged.")
        # Exit with error so GitHub Actions marks the step as failed
        sys.exit(1)


if __name__ == "__main__":
    update_grants()
