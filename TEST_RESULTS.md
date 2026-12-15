# Test results — deny-everything

All runs real, executed 2026-12-15 (WIB) on the final `main.py`.

## Render runs

Three visual iterations were rendered and inspected as images
(V1 57,964 bytes → V2 56,306 bytes → V3 55,306 bytes; see
TRANSCRIPT.md for the critique/fix log), followed by a separate revision
session (first revision render 57,311 bytes, inspected and iterated;
final revision render below, also inspected as an image). Final run:

```
$ python3 main.py
wrote /output/entry.png: 1024x1024 PNG, 56604 bytes
```

## Gate verification (independent check script)

A separate script parsed the produced PNG directly (signature, IHDR,
chunk walk, IDAT inflate) rather than trusting the program's own printout:

```
IHDR: 1024x1024, bit_depth=8, color_type=2
size: 56604 bytes (limit 1048576, ok=True)
IDAT inflated: 3146752 bytes (expected 3146752)
imports: ['math', 'os', 'struct', 'zlib']
ALL CHECKS PASS
```

- Dimensions: **1024x1024** ✓
- File size: **56,604 bytes ≤ 1,048,576 (1 MiB)** ✓
- SHA-256 of final PNG: `7e03f48f873ec9196c691ab18e90d6f6126c79cc5ada56dc3899f703fb2de3be`
- Valid PNG: signature correct, IDAT inflates to exactly
  `1024 * (1 + 3*1024)` bytes of scanlines ✓
- Stdlib only: imports are `math`, `os`, `struct`, `zlib` (no PIL) ✓
- No text anywhere in the image (verified visually) ✓

## Fallback path

The same check script exercised the real `main()` with `/output` reported
absent, from a scratch working directory:

```
wrote output/entry.png: 1024x1024 PNG, 56604 bytes
fallback file: /tmp/deny-fallback/output/entry.png exists=True size=56604
```

So when `/output` does not exist, the program creates `./output/` and writes
`./output/entry.png`, byte-identical in size to the `/output` render.
