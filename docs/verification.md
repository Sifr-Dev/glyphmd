# Verification

## Gates

CI runs all five commands on every push to `main` and on every pull request.

```sh
cargo fmt --all -- --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked --all-targets
cargo test --locked --release --all-targets
RUSTDOCFLAGS="-D warnings" cargo doc --locked --no-deps
```

## Tests

25 tests: 14 unit tests in `src/main.rs` and 11 process-level tests in
`tests/cli.rs`. The unit tests cover block parsing (headings and rules, verbatim
fences, list collection, paragraph soft wrapping), inline styling, links,
escape handling with multibyte characters, and two robustness properties:

- `multibyte_utf8_survives_inline` and `invalid_utf8_is_lossily_replaced` check
  that UTF-8 is never split mid-character and that invalid bytes are replaced
  rather than fatal.
- `inline_never_panics_on_arbitrary_char_boundaries` walks arbitrary char
  boundaries through the inline scanner.

The CLI tests in `tests/cli.rs` spawn the built binary and cover `--help` and
`--version`, invalid arguments exiting 2 without output, `-` reading stdin,
a closed stdout exiting without a panic, escapes across multibyte text,
stripped markdown syntax after an escape, invalid UTF-8 being rendered lossily,
and truncated multibyte sequences not panicking.

Local run:

```console
$ cargo test --locked --all-targets
running 14 tests
test result: ok. 14 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
running 11 tests
test result: ok. 11 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out
```

The release profile run repeats the same 25 tests.
