#!/usr/bin/env python3
#
# Check that generated effect metadata is up to date.
#
# The generated files (effect_map.h, effects.js, midi_schema.h) are built from
# Effects/*.h by gen_effects.py.  If someone adds or changes an effect but
# forgets to regenerate, the bench and the web app will be out of sync with
# the source.  This check runs gen_effects.py to a temporary directory and
# compares the output with the checked-in generated files.
#
import os
import sys
import subprocess
import tempfile
import filecmp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EFFECTS_DIR = os.path.join(ROOT, "Effects")
GEN_DIR = os.path.join(HERE, "bench", "gen")
GEN_EFFECTS = os.path.join(ROOT, "scripts", "gen_effects.py")

GENERATED_FILES = [
    "effect_map.h",
    "effects.js",
    "midi_schema.h",
]

def main():
    if not os.path.exists(GEN_EFFECTS):
        print(f"check-effect-meta: {GEN_EFFECTS} not found")
        return 1

    if not os.path.exists(EFFECTS_DIR):
        print(f"check-effect-meta: {EFFECTS_DIR} not found")
        return 1

    if not os.path.exists(GEN_DIR):
        print(f"check-effect-meta: {GEN_DIR} not found - run 'make bench' first")
        return 1

    with tempfile.TemporaryDirectory() as tmpdir:
        out_h = os.path.join(tmpdir, "effect_map.h")
        out_js = os.path.join(tmpdir, "effects.js")
        out_md = os.path.join(tmpdir, "dummy_map.md")

        try:
            subprocess.run([
                sys.executable, GEN_EFFECTS,
                os.path.relpath(EFFECTS_DIR, ROOT),
                out_h, out_js, out_md
            ], check=True, cwd=ROOT, capture_output=True)
        except subprocess.CalledProcessError as e:
            print(f"check-effect-meta: gen_effects.py failed: {e.stderr.decode() if e.stderr else e}")
            return 1

        mismatched = []
        for fname in GENERATED_FILES:
            generated = os.path.join(tmpdir, fname)
            checked_in = os.path.join(GEN_DIR, fname)

            if not os.path.exists(checked_in):
                print(f"check-effect-meta: {checked_in} does not exist - run 'make bench' first")
                return 1

            if not filecmp.cmp(generated, checked_in, shallow=False):
                mismatched.append(fname)

    if mismatched:
        print("check-effect-meta: generated effect metadata is stale:")
        for fname in mismatched:
            print(f"  {fname} differs from regenerated version")
        print("\nRun 'make bench' to regenerate, or run:")
        print(f"  python3 scripts/gen_effects.py Effects/ \\")
        print(f"    Validation/bench/gen/effect_map.h \\")
        print(f"    Validation/bench/gen/effects.js \\")
        print(f"    Validation/bench/gen/dummy_map.md")
        return 1

    print("check-effect-meta: all generated effect metadata is up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())