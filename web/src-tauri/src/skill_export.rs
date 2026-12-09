use serde::Deserialize;
use std::collections::{HashMap, HashSet};
use std::fs::{self, OpenOptions};
use std::io::{self, Write};
use std::path::{Path, PathBuf};
use tauri::AppHandle;
use tauri_plugin_dialog::DialogExt;

const MAX_EXPORT_BYTES: usize = 20 * 1024 * 1024;
const RESOURCE_DIRS: [&str; 3] = ["references", "assets", "scripts"];

#[derive(Deserialize)]
#[serde(untagged)]
pub enum SkillContent {
    Text(String),
    Bytes(Vec<u8>),
}

impl SkillContent {
    fn bytes(&self) -> &[u8] {
        match self {
            Self::Text(text) => text.as_bytes(),
            Self::Bytes(data) => data,
        }
    }
}

fn valid_resource_name(name: &str) -> bool {
    let mut chars = name.bytes();
    chars.next().is_some_and(|c| c.is_ascii_alphanumeric())
        && chars.all(|c| c.is_ascii_alphanumeric() || matches!(c, b'.' | b'_' | b'-'))
        && name.len() <= 120
        && !name.ends_with('.')
        && !matches!(
            name.split('.')
                .next()
                .unwrap_or_default()
                .to_ascii_uppercase()
                .as_str(),
            "CON"
                | "PRN"
                | "AUX"
                | "NUL"
                | "COM1"
                | "COM2"
                | "COM3"
                | "COM4"
                | "COM5"
                | "COM6"
                | "COM7"
                | "COM8"
                | "COM9"
                | "LPT1"
                | "LPT2"
                | "LPT3"
                | "LPT4"
                | "LPT5"
                | "LPT6"
                | "LPT7"
                | "LPT8"
                | "LPT9"
        )
}

fn validate(name: &str, files: &HashMap<String, SkillContent>) -> Result<(), &'static str> {
    if name.len() > 64
        || !valid_resource_name(name)
        || name.split('-').any(|part| {
            part.is_empty()
                || !part
                    .bytes()
                    .all(|c| c.is_ascii_lowercase() || c.is_ascii_digit())
        })
        || !matches!(files.get("SKILL.md"), Some(SkillContent::Text(_)))
        || files.len() > 100
    {
        return Err("invalid_skill");
    }
    let mut paths = HashSet::new();
    let mut size = 0usize;
    for (path, content) in files {
        size = size.saturating_add(content.bytes().len());
        if !paths.insert(path.to_ascii_lowercase()) || size > MAX_EXPORT_BYTES {
            return Err("invalid_skill");
        }
        if path == "SKILL.md" {
            continue;
        }
        let (directory, resource) = path.split_once('/').ok_or("invalid_skill")?;
        if !RESOURCE_DIRS.contains(&directory) || !valid_resource_name(resource) {
            return Err("invalid_skill");
        }
    }
    Ok(())
}

fn write_skill(
    parent: &Path,
    name: &str,
    files: &HashMap<String, SkillContent>,
) -> Result<(), &'static str> {
    validate(name, files)?;
    let destination = parent.join(name);
    fs::create_dir(&destination).map_err(|error| {
        if error.kind() == io::ErrorKind::AlreadyExists {
            "export_exists"
        } else {
            "file_access"
        }
    })?;
    let mut created_dirs = Vec::<PathBuf>::new();
    let mut created_files = Vec::<PathBuf>::new();
    let result = (|| -> io::Result<()> {
        for (key, content) in files {
            if let Some((directory, _)) = key.split_once('/') {
                let path = destination.join(directory);
                if !created_dirs.contains(&path) {
                    fs::create_dir(&path)?;
                    created_dirs.push(path);
                }
            }
            let path = destination.join(key);
            let mut file = OpenOptions::new()
                .write(true)
                .create_new(true)
                .open(&path)?;
            created_files.push(path);
            file.write_all(content.bytes())?;
        }
        Ok(())
    })();
    if result.is_err() {
        for path in created_files {
            let _ = fs::remove_file(path);
        }
        for path in created_dirs {
            let _ = fs::remove_dir(path);
        }
        let _ = fs::remove_dir(destination);
        return Err("file_access");
    }
    Ok(())
}

#[tauri::command]
pub async fn export_skill_directory(
    name: String,
    files: HashMap<String, SkillContent>,
    label: String,
    app: AppHandle,
) -> Result<bool, String> {
    validate(&name, &files).map_err(str::to_string)?;
    let Some(selection) = app.dialog().file().set_title(label).blocking_pick_folder() else {
        return Ok(false);
    };
    let path = selection
        .into_path()
        .map_err(|_| "file_access".to_string())?;
    write_skill(&path, &name, &files).map_err(str::to_string)?;
    Ok(true)
}

#[cfg(test)]
mod tests {
    use super::{validate, write_skill, SkillContent};
    use std::{collections::HashMap, fs};

    #[test]
    fn skill_export_creates_new_files_and_refuses_overwrite() {
        let root = std::env::temp_dir().join(uuid::Uuid::new_v4().to_string());
        fs::create_dir(&root).unwrap();
        let files = HashMap::from([
            (
                "SKILL.md".into(),
                SkillContent::Text("# Instruction".into()),
            ),
            (
                "references/fixture.md".into(),
                SkillContent::Text("original".into()),
            ),
            (
                "assets/fixture.bin".into(),
                SkillContent::Bytes(vec![0, 255, 1]),
            ),
        ]);
        assert_eq!(write_skill(&root, "demo-skill", &files), Ok(()));
        assert_eq!(
            write_skill(&root, "demo-skill", &files),
            Err("export_exists")
        );
        let exported = root.join("demo-skill");
        assert_eq!(
            fs::read_to_string(exported.join("references/fixture.md")).unwrap(),
            "original"
        );
        assert_eq!(
            fs::read(exported.join("assets/fixture.bin")).unwrap(),
            [0, 255, 1]
        );
        fs::remove_file(exported.join("assets/fixture.bin")).unwrap();
        fs::remove_dir(exported.join("assets")).unwrap();
        fs::remove_file(exported.join("references/fixture.md")).unwrap();
        fs::remove_file(exported.join("SKILL.md")).unwrap();
        fs::remove_dir(exported.join("references")).unwrap();
        fs::remove_dir(exported).unwrap();
        fs::remove_dir(root).unwrap();
    }

    #[test]
    fn skill_export_rejects_relative_paths_and_duplicate_resources() {
        for extra in [
            "scripts/../file",
            "assets/CON.txt",
            "scripts/path:name",
            "/absolute.txt",
        ] {
            let files = HashMap::from([
                ("SKILL.md".into(), SkillContent::Text("body".into())),
                (extra.into(), SkillContent::Text("extra".into())),
            ]);
            assert_eq!(validate("demo", &files), Err("invalid_skill"));
        }
        let duplicate = HashMap::from([
            ("SKILL.md".into(), SkillContent::Text("body".into())),
            (
                "assets/Report.txt".into(),
                SkillContent::Text("first".into()),
            ),
            (
                "assets/report.txt".into(),
                SkillContent::Text("second".into()),
            ),
        ]);
        assert_eq!(validate("demo", &duplicate), Err("invalid_skill"));
    }
}
