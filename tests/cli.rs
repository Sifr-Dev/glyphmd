use std::io::Write;
use std::process::{Command, Stdio};

fn run(args: &[&str], input: &[u8]) -> std::process::Output {
    let mut child = Command::new(env!("CARGO_BIN_EXE_sifr-md"))
        .args(args)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    if let Err(error) = child.stdin.take().unwrap().write_all(input) {
        assert_eq!(
            error.kind(),
            std::io::ErrorKind::BrokenPipe,
            "stdin write failed: {error}"
        );
    }
    child.wait_with_output().unwrap()
}

#[test]
fn help_and_version_are_cli_operations() {
    let help = run(&["--help"], b"");
    assert!(help.status.success());
    assert!(String::from_utf8_lossy(&help.stdout).contains("usage: sifr-md"));
    let version = run(&["--version"], b"");
    assert!(version.status.success());
    assert_eq!(version.stdout, b"sifr-md 0.1.0\n");
}

#[test]
fn invalid_arguments_fail_without_rendering() {
    for args in [vec!["--unknown"], vec!["one", "two"]] {
        let output = run(&args, b"# not rendered\n");
        assert_eq!(output.status.code(), Some(2));
        assert!(output.stdout.is_empty());
        assert!(String::from_utf8_lossy(&output.stderr).contains("usage: sifr-md"));
    }
}

#[test]
fn dash_reads_stdin() {
    let output = run(&["-"], b"plain\n");
    assert!(output.status.success());
    assert_eq!(output.stdout, b"plain\x1b[0m\x1b[0m\n");
}

#[cfg(unix)]
#[test]
fn closed_stdout_is_not_a_panic() {
    use std::os::unix::io::FromRawFd;
    let mut descriptors = [0; 2];
    unsafe { assert_eq!(libc_pipe(descriptors.as_mut_ptr()), 0) };
    let (read_fd, write_fd) = (descriptors[0], descriptors[1]);
    unsafe { libc_close(read_fd) };
    let mut child = Command::new(env!("CARGO_BIN_EXE_sifr-md"))
        .stdin(Stdio::piped())
        .stdout(unsafe { Stdio::from_raw_fd(write_fd) })
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    child.stdin.take().unwrap().write_all(b"plain\n").unwrap();
    let output = child.wait_with_output().unwrap();
    assert_eq!(output.status.code(), Some(0));
}

/// Regression: `\` before a multibyte char panicked at src/main.rs:238
/// ("start byte index N is not a char boundary"). The escaped char must be
/// emitted literally, whole, with no panic and exit code 0.
#[test]
fn escaping_multibyte_characters_renders_literally() {
    for (input, expected_char) in [
        ("\\é\n", "\u{e9}"),     // 2-byte
        ("\\—\n", "\u{2014}"),   // 3-byte
        ("\\🙂\n", "\u{1F642}"), // 4-byte
    ] {
        let output = run(&["-"], input.as_bytes());
        assert_eq!(
            output.status.code(),
            Some(0),
            "input {input:?} panicked; stderr: {}",
            String::from_utf8_lossy(&output.stderr)
        );
        assert!(!String::from_utf8_lossy(&output.stderr).contains("panicked"));
        assert_eq!(
            output.stdout,
            format!("{expected_char}\x1b[0m\x1b[0m\n").as_bytes(),
            "input {input:?}"
        );
    }
}

#[test]
fn escapes_inside_mixed_multibyte_text_are_unicode_safe() {
    let output = run(&["-"], "صفر \\🙂 é \\— fin\n".as_bytes());
    assert_eq!(output.status.code(), Some(0));
    assert_eq!(output.stdout, "صفر 🙂 é — fin\x1b[0m\x1b[0m\n".as_bytes());
}