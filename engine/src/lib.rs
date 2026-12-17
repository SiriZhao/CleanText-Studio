//! CTS structure ABI 1. Line ranges are zero-based and half-open.
//! No filesystem, network, global scratch buffers or platform-specific parsers.
use serde::Serialize;
use std::borrow::Cow;

mod ffi;

pub const MAX_BYTES: usize = 20 * 1024 * 1024;
const MAX_COLUMNS: usize = 1024;
const MAX_CELLS: usize = 250_000;

type Row<'a> = Vec<Cow<'a, str>>;

#[derive(Debug, Serialize, Copy, Clone, PartialEq, Eq)]
#[serde(rename_all = "lowercase")]
pub enum Kind {
    Markdown,
    Tsv,
    Aligned,
}

#[derive(Debug, Serialize)]
pub struct Table<'a> {
    pub start: usize,
    pub end: usize,
    pub kind: Kind,
    pub recovered: bool,
    pub rows: Vec<Row<'a>>,
}

#[derive(Debug, PartialEq)]
pub enum Limit {
    Bytes,
    Columns,
    Cells,
}

fn push<'a>(cells: &mut Row<'a>, cell: &'a str) -> Result<(), Limit> {
    if cells.len() == MAX_COLUMNS {
        return Err(Limit::Columns);
    }
    cells.push(Cow::Borrowed(cell.trim()));
    Ok(())
}

// Only a paired delimiter shields pipes. A literal price or broken code
// span cannot hide the remainder of the row.
fn close(text: &str, delimiter: &str) -> Option<usize> {
    let mut skip = false;
    for (i, c) in text.char_indices() {
        if skip {
            skip = false;
            continue;
        }
        if delimiter.starts_with('`') && i > 0 && text.as_bytes()[i - 1] == b'`' {
            continue;
        }
        if text[i..].starts_with(delimiter) {
            if delimiter.starts_with('`') {
                let bytes = text.as_bytes();
                if bytes.get(i + delimiter.len()) == Some(&b'`') {
                    continue;
                }
            }
            return Some(i + delimiter.len());
        }
        skip = c == '\\';
    }
    None
}

pub fn pipe_row(value: &str) -> Result<Row<'_>, Limit> {
    let s = value.trim();
    let mut cells = Vec::new();
    let mut begin = 0;
    let mut i = 0;
    let mut escapes = Vec::new();
    let mut shield_budget = s.len().saturating_mul(4);
    while i < s.len() {
        let tail = &s[i..];
        let c = tail.chars().next().unwrap();
        let width = c.len_utf8();
        if c == '|' || c == '｜' {
            if i > 0 {
                push(&mut cells, &s[begin..i])?;
                if !escapes.is_empty() {
                    let mut cell = String::new();
                    for offset in escapes.drain(..) {
                        cell.push_str(&s[begin..offset]);
                        begin = offset + 1;
                    }
                    cell.push_str(&s[begin..i]);
                    *cells.last_mut().unwrap() = Cow::Owned(cell.trim().to_owned());
                }
            }
            i += width;
            begin = i;
            continue;
        }
        let pair = match c {
            '`' => {
                let n = tail.bytes().take_while(|b| *b == b'`').count();
                Some((n, &tail[..n]))
            }
            '$' if tail.starts_with("$$") => Some((2, "$$")),
            '$' => Some((1, "$")),
            '\\' if tail.starts_with(r"\(") => Some((2, r"\)")),
            '\\' if tail.starts_with(r"\[") => Some((2, r"\]")),
            '\\' => {
                if tail.starts_with(r"\|") {
                    escapes.push(i);
                }
                i += 1 + tail[1..].chars().next().map_or(0, char::len_utf8);
                continue;
            }
            _ => None,
        };
        if let Some((n, end)) = pair {
            i += n;
            if shield_budget >= s.len() - i {
                if let Some(offset) = close(&s[i..], end) {
                    // Two prices separated by a table boundary aren't math.
                    let body = &s[i..i + offset - end.len()];
                    if end != "$"
                        || !(body.trim_start().starts_with(char::is_numeric)
                            && body.contains(['|', '｜'])
                            && s[i + offset..].starts_with(char::is_numeric))
                    {
                        i += offset;
                    }
                } else {
                    shield_budget -= s.len() - i;
                }
            }
        } else {
            i += width;
        }
    }
    if begin < s.len() || cells.is_empty() {
        push(&mut cells, &s[begin..])?;
        if !escapes.is_empty() {
            let mut cell = String::new();
            for offset in escapes {
                cell.push_str(&s[begin..offset]);
                begin = offset + 1;
            }
            cell.push_str(&s[begin..]);
            *cells.last_mut().unwrap() = Cow::Owned(cell.trim().to_owned());
        }
    }
    Ok(cells)
}

fn separator(row: &Row<'_>) -> bool {
    row.iter().all(|cell| {
        let compact = cell.replace(' ', "");
        let dashes = compact.strip_prefix(':').unwrap_or(&compact);
        let dashes = dashes.strip_suffix(':').unwrap_or(dashes);
        !dashes.is_empty() && dashes.bytes().all(|b| b == b'-')
    })
}

fn classify(line: &str) -> Result<Option<(Kind, Row<'_>, bool)>, Limit> {
    let s = line.trim();
    if line.contains('\t') {
        let mut cells = vec![];
        for cell in line.trim_end_matches('\r').split('\t') {
            push(&mut cells, cell)?;
        }
        return Ok(Some((Kind::Tsv, cells, false)));
    }
    if s.contains(['|', '｜']) {
        let cells = pipe_row(s)?;
        if cells.len() >= 2 {
            return Ok(Some((
                Kind::Markdown,
                cells,
                s.starts_with(['|', '｜']) && s.ends_with(['|', '｜']),
            )));
        }
    }
    if s.contains("  ") && !line.starts_with("    ") {
        let mut cells = vec![];
        for cell in s.split("  ").filter(|c| !c.trim().is_empty()) {
            if cell.chars().count() > 48 {
                return Ok(None);
            }
            push(&mut cells, cell)?;
        }
        if cells.len() >= 2 {
            return Ok(Some((Kind::Aligned, cells, false)));
        }
    }
    Ok(None)
}

struct Candidate<'a> {
    table: Table<'a>,
    framed: bool,
    explicit: bool,
}

impl<'a> Candidate<'a> {
    fn finish(mut self, tables: &mut Vec<Table<'a>>) {
        let t = &mut self.table;
        let count = t.rows.len();
        let valid = match t.kind {
            Kind::Tsv => count >= 2,
            Kind::Aligned => {
                count >= 3
                    && (t
                        .rows
                        .iter()
                        .all(|r| r.iter().all(|c| c.split_whitespace().count() == 1))
                        || (0..t.rows[0].len())
                            .any(|i| t.rows[1..].iter().all(|r| r[i].parse::<f64>().is_ok())))
                    && t.rows.iter().all(|r| {
                        r.iter()
                            .all(|c| !c.ends_with(['.', '。', '!', '?', '！', '？']))
                    })
            }
            Kind::Markdown => {
                t.recovered = !self.explicit;
                if self.explicit {
                    count >= 2 && !separator(&t.rows[0]) && separator(&t.rows[1])
                } else {
                    count >= 3 && self.framed && !t.rows.iter().any(separator)
                }
            }
        };
        if valid {
            tables.push(self.table)
        }
    }
}

/// Single forward pass. Keep only the current run and accepted regions.
/// Ragged rows of a delimited table remain visible for loss diagnostics.
pub fn scan(text: &str) -> Result<Vec<Table<'_>>, Limit> {
    if text.len() > MAX_BYTES {
        return Err(Limit::Bytes);
    }
    let mut tables = vec![];
    let mut current: Option<Candidate<'_>> = None;
    let mut fence = None;
    let mut cells = 0;
    for (index, line) in text.split('\n').enumerate() {
        let s = line.trim();
        let mark = s.as_bytes().first().copied().unwrap_or_default();
        let code = fence.is_some();
        if matches!(mark, b'`' | b'~') {
            let n = s.bytes().take_while(|b| *b == mark).count();
            if let Some((ch, len)) = fence {
                if mark == ch && n >= len && n == s.len() {
                    fence = None;
                }
            } else if n >= 3 {
                fence = Some((mark, n));
            }
        }
        let row = if code || fence.is_some() {
            None
        } else {
            classify(line)?
        };
        let Some((kind, row, framed)) = row else {
            if let Some(c) = current.take() {
                c.finish(&mut tables)
            }
            continue;
        };
        cells += row.len();
        if cells > MAX_CELLS {
            return Err(Limit::Cells);
        }
        let divider = kind == Kind::Markdown && separator(&row);
        if let Some(c) = &mut current {
            let t = &mut c.table;
            if t.kind == kind && (t.rows[0].len() == row.len() || (c.explicit && framed)) {
                if divider && t.rows.len() > 1 && !separator(t.rows.last().unwrap()) {
                    // The previous row starts an adjacent table.
                    let header = t.rows.pop().unwrap();
                    t.end -= 1;
                    current.take().unwrap().finish(&mut tables);
                    current = Some(Candidate {
                        table: Table {
                            start: index - 1,
                            end: index + 1,
                            kind,
                            recovered: false,
                            rows: vec![header, row],
                        },
                        framed,
                        explicit: true,
                    });
                    continue;
                }
                c.explicit |= divider;
                c.framed &= framed;
                t.end += 1;
                t.rows.push(row);
                continue;
            }
        }
        if let Some(c) = current.take() {
            c.finish(&mut tables)
        }
        if !divider {
            current = Some(Candidate {
                table: Table {
                    start: index,
                    end: index + 1,
                    kind,
                    recovered: false,
                    rows: vec![row],
                },
                framed,
                explicit: false,
            });
        }
    }
    if let Some(c) = current {
        c.finish(&mut tables)
    }
    Ok(tables)
}
