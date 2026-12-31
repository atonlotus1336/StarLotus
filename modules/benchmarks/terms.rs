use std::io::{self, Read, Write};

fn level(line: &str) -> u8 {
    if line.contains(" coordinate ") || line.contains(" migration ") { return b'5'; }
    if line.contains(" debug ") || line.contains(" review ") { return b'4'; }
    if line.contains(" find ") || line.contains(" search ") { return b'3'; }
    if line.contains(" validate ") || line.contains(" test ") { return b'2'; }
    b'1'
}

fn main() -> io::Result<()> {
    let mut data = String::new();
    io::stdin().read_to_string(&mut data)?;
    let result: Vec<u8> = data.lines().map(level).collect();
    io::stdout().write_all(&result)
}
