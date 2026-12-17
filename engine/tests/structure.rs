use cts_structure::{pipe_row, scan, Kind, Limit};
#[test]
fn protected_cells_and_unicode() {
    let text = "📎\r\n| 型 | x | code |\r\n|-|-|-|\r\n| a\\|b | $|x_i|+\\|v\\|$ | ``a|b`` |";
    let t = scan(text).unwrap().pop().unwrap();
    assert_eq!((t.start, t.end), (1, 4));
    assert_eq!(t.rows[2], ["a|b", r"$|x_i|+\|v\|$", "``a|b``"]);
    assert_eq!(pipe_row("｜ع｜日｜｜").unwrap(), ["ع", "日", ""]);
    assert_eq!(pipe_row("A|B\\|").unwrap(), ["A", "B|"]);
}
#[test]
fn recovery_requires_evidence() {
    let text =
        "~~~md\n|a|b|\n|-|-|\n~~~\n|a|b|\n|1|2|\n|3|4|\n\nx\ty\t\n1\t2\t\n\nx  y\n1  2\n3  4";
    let ts = scan(text).unwrap();
    assert_eq!(ts.len(), 3);
    assert!(ts[0].recovered);
    assert_eq!(ts[1].rows[1], ["1", "2", ""]);
    assert_eq!(ts[2].kind, Kind::Aligned);
    assert!(scan("a | b\nc | d\ne | f\n\nA.  B.\nC.  D.\nE.  F.")
        .unwrap()
        .is_empty());
}
#[test]
fn limits_and_lossless_ragged_rows() {
    assert_eq!(scan(&"|x".repeat(1025)).unwrap_err(), Limit::Columns);
    let t = scan("|a|b|\n|-|-|\n|1|2|3|").unwrap().pop().unwrap();
    assert_eq!(t.rows[2], ["1", "2", "3"]);
}
#[test]
fn arbitrary_unicode_delimiters_never_panic() {
    let alphabet: Vec<_> = "|\\`$~\t()｜中🦀a`\n ".chars().collect();
    let mut seed = 19u32;
    for _ in 0..4000 {
        let text: String = (0..120)
            .map(|_| {
                seed = seed.wrapping_mul(1664525).wrapping_add(1013904223);
                alphabet[(seed >> 16) as usize % alphabet.len()]
            })
            .collect();
        for table in scan(&text).unwrap() {
            assert_eq!(table.end - table.start, table.rows.len());
            assert!(table.rows.len() >= 2);
        }
    }
}

#[test]
fn duplicate_dividers_and_currency_keep_their_boundaries() {
    let ts = scan("|a|b|\n|-|-|\n|-|-|\n|x|y|").unwrap();
    assert_eq!(ts.len(), 1);
    assert_eq!(ts[0].rows.len(), 4);
    assert_eq!(pipe_row("|$10|$20|").unwrap(), ["$10", "$20"]);
    assert_eq!(pipe_row("|a|$2 | x$|").unwrap(), ["a", "$2 | x$"]);
    let ticks = "`".repeat(32768);
    let line = format!("|{ticks}x{ticks}{ticks}|tail|");
    assert_eq!(pipe_row(&line).unwrap().last().unwrap(), "tail");
}

#[test]
fn tsv_blank_row_keeps_ownership_and_indented_code_is_not_aligned() {
    let t = scan("a\tb\n1\t2\n\t\n3\t4").unwrap();
    assert_eq!(t[0].rows.len(), 4);
    assert_eq!(t[0].rows[2], ["", ""]);
    assert!(scan("    x  y\n    a  b\n    b  c").unwrap().is_empty());
}

#[test]
fn alignment_requires_evidence_beyond_a_doubled_space() {
    assert!(
        scan("This is  one thought\nThat is  a second\nHere is  a third")
            .unwrap()
            .is_empty()
    );
    assert_eq!(
        scan("Full name  Score\nA. Li  12\nB. Fan  9")
            .unwrap()
            .len(),
        1
    );
}
