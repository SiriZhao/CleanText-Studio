#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod skill_export;

use serde::Serialize;
use serde_json::{json, Value};
use std::collections::HashMap;
use std::path::PathBuf;
use std::sync::{Arc, Mutex as SyncMutex};
use std::time::Duration;
use tauri::{ipc::Channel, AppHandle, DragDropEvent, Emitter, Manager, State, WindowEvent};
use tauri_plugin_dialog::DialogExt;
use tauri_plugin_shell::{
    process::{CommandChild, CommandEvent},
    ShellExt,
};
use tokio::sync::Mutex;
use url::Url;

const PROTOCOL_VERSION: u64 = 1;
const MAX_FRAME_BYTES: usize = 20 * 1024 * 1024;
const REQUEST_TIMEOUT: Duration = Duration::from_secs(90);
const MAX_APPROVED_DOCUMENTS: usize = 100;
const EXTERNAL_HOSTS: [&str; 5] = [
    "github.com",
    "sirizhao.github.io",
    "ko-fi.com",
    "buymeacoffee.com",
    "www.buymeacoffee.com",
];

type SidecarChild = Arc<Mutex<Option<CommandChild>>>;

#[derive(Default)]
struct RequestCancellation {
    request_id: String,
    cancelled: bool,
    child: Option<SidecarChild>,
}

struct SidecarProcess {
    events: tokio::sync::mpsc::Receiver<CommandEvent>,
    child: SidecarChild,
    stdout_buffer: Vec<u8>,
}

struct EngineState {
    app: AppHandle,
    process: Mutex<Option<SidecarProcess>>,
    intelligence_process: Mutex<Option<SidecarProcess>>,
    running: Mutex<HashMap<String, Arc<Mutex<RequestCancellation>>>>,
    approved_documents: SyncMutex<HashMap<String, PathBuf>>,
}

#[derive(Clone, Serialize)]
#[serde(rename_all = "camelCase")]
struct DocumentSelection {
    id: String,
    name: String,
}

fn supported_document(path: &std::path::Path) -> bool {
    path.extension()
        .and_then(|value| value.to_str())
        .is_some_and(|extension| {
            matches!(
                extension.to_ascii_lowercase().as_str(),
                "md" | "markdown" | "txt" | "docx" | "doc"
            )
        })
}

fn approve_documents(
    selections: impl IntoIterator<Item = PathBuf>,
    state: &EngineState,
) -> Vec<DocumentSelection> {
    let mut approved = state
        .approved_documents
        .lock()
        .expect("document selection lock");
    let mut added = Vec::new();
    for path in selections
        .into_iter()
        .filter(|path| supported_document(path))
    {
        if approved.len() >= MAX_APPROVED_DOCUMENTS {
            break;
        }
        let Some(name) = path
            .file_name()
            .map(|name| name.to_string_lossy().into_owned())
        else {
            continue;
        };
        let id = uuid::Uuid::new_v4().to_string();
        approved.insert(id.clone(), path);
        added.push(DocumentSelection { id, name });
    }
    added
}

fn emit_document_drop(app: &AppHandle, paths: &[PathBuf]) {
    let selections = approve_documents(paths.iter().cloned(), &app.state::<EngineState>());
    let _ = app.emit_to("main", "cleantext-document-drop", selections);
}

#[tauri::command]
fn desktop_package_target() -> Value {
    let directory = std::env::current_exe()
        .ok()
        .and_then(|path| path.parent().map(std::path::Path::to_path_buf));
    let has_marker = |name: &str| {
        directory
            .as_ref()
            .is_some_and(|path| path.join(name).is_file())
    };
    let kind = if has_marker("cleantext-installed") {
        "installer"
    } else {
        "unknown"
    };
    json!({ "os": std::env::consts::OS, "arch": std::env::consts::ARCH, "installKind": kind })
}

fn validate_request(request: &Value, allow_file_operations: bool) -> Result<String, String> {
    let protocol = request
        .get("protocolVersion")
        .and_then(Value::as_u64)
        .ok_or_else(|| "invalid_request: protocolVersion is required.".to_string())?;
    if protocol != PROTOCOL_VERSION {
        return Err("unsupported_protocol: Unsupported protocol version.".to_string());
    }
    let request_id = request
        .get("requestId")
        .and_then(Value::as_str)
        .filter(|value| !value.is_empty())
        .map(str::to_string)
        .ok_or_else(|| "invalid_request: requestId is required.".to_string())?;
    let operation = request
        .get("operation")
        .and_then(Value::as_str)
        .ok_or_else(|| "invalid_request: operation is required.".to_string())?;
    let allowed = matches!(
        operation,
        "health"
            | "clean"
            | "convert"
            | "legacyPreferences"
            | "intelligence.catalog"
            | "intelligence.data"
            | "intelligence.network"
            | "intelligence.providers"
            | "intelligence.legacyTemplates"
            | "intelligence.providerSave"
            | "intelligence.providerRemove"
            | "intelligence.providerTest"
            | "intelligence.download"
            | "intelligence.verify"
            | "intelligence.load"
            | "intelligence.unload"
            | "intelligence.remove"
            | "intelligence.generate"
            | "intelligence.tokenize"
    ) || (allow_file_operations
        && matches!(
            operation,
            "import" | "export" | "intelligence.modelDirectory"
        ));
    if !allowed {
        return Err(
            "unsupported_operation: This operation is not available to the WebView.".to_string(),
        );
    }
    Ok(request_id)
}

async fn start_sidecar(app: &AppHandle, intelligence: bool) -> Result<SidecarProcess, String> {
    let command = app
        .shell()
        .sidecar("cleantext-engine")
        .map_err(|error| format!("engine_start: Could not resolve the local engine: {error}"))?
        .kill_on_drop(true);
    let command = if intelligence {
        command.arg("--intelligence")
    } else {
        command
    };
    let (events, child) = command
        .spawn()
        .map_err(|error| format!("engine_start: Could not start the local engine: {error}"))?;
    Ok(SidecarProcess {
        events,
        child: Arc::new(Mutex::new(Some(child))),
        stdout_buffer: Vec::new(),
    })
}

async fn write_frame(child: &SidecarChild, frame: &Value) -> Result<(), String> {
    let mut bytes =
        serde_json::to_vec(frame).map_err(|error| format!("engine_request: {error}"))?;
    bytes.push(b'\n');
    if bytes.len() > MAX_FRAME_BYTES {
        return Err("resource_limit: Request exceeds the 20 MiB limit.".to_string());
    }
    let mut child = child.lock().await;
    child
        .as_mut()
        .ok_or_else(|| "engine_exit: The local engine stopped unexpectedly.".to_string())?
        .write(&bytes)
        .map_err(|error| format!("engine_write: {error}"))
}

async fn read_result(
    process: &mut SidecarProcess,
    request_id: &str,
    progress: Option<&Channel<Value>>,
    timeout: Duration,
) -> Result<Value, String> {
    let deadline = tokio::time::Instant::now() + timeout;
    loop {
        let event = tokio::time::timeout_at(deadline, process.events.recv())
            .await
            .map_err(|_| "engine_timeout: The local engine timed out.".to_string())?
            .ok_or_else(|| "engine_exit: The local engine stopped unexpectedly.".to_string())?;
        match event {
            CommandEvent::Stdout(bytes) => {
                process.stdout_buffer.extend(bytes);
                if process.stdout_buffer.len() > MAX_FRAME_BYTES {
                    return Err(
                        "resource_limit: Engine response exceeds the 20 MiB limit.".to_string()
                    );
                }
                while let Some(end) = process.stdout_buffer.iter().position(|byte| *byte == b'\n') {
                    let line: Vec<u8> = process.stdout_buffer.drain(..=end).collect();
                    let mut frame: Value =
                        serde_json::from_slice(&line[..line.len() - 1]).map_err(|_| {
                            "engine_protocol: The local engine returned invalid JSON.".to_string()
                        })?;
                    if frame.get("requestId").and_then(Value::as_str) != Some(request_id) {
                        continue;
                    }
                    if matches!(
                        frame.get("event").and_then(Value::as_str),
                        Some("progress" | "delta")
                    ) {
                        if let Some(channel) = progress {
                            let _ = channel.send(frame);
                        }
                        continue;
                    }
                    if frame.get("ok").and_then(Value::as_bool) == Some(true) {
                        return frame.get_mut("result").map(Value::take).ok_or_else(|| {
                            "engine_protocol: The local engine returned an empty result."
                                .to_string()
                        });
                    }
                    let error = frame
                        .get("error")
                        .and_then(Value::as_object)
                        .and_then(|value| value.get("message"))
                        .and_then(Value::as_str)
                        .unwrap_or("The local engine rejected the request.");
                    let code = frame
                        .get("error")
                        .and_then(Value::as_object)
                        .and_then(|value| value.get("code"))
                        .and_then(Value::as_str)
                        .unwrap_or("engine_failure");
                    return Err(format!("{code}: {error}"));
                }
            }
            CommandEvent::Stderr(_) => {}
            CommandEvent::Error(message) => return Err(format!("engine_error: {message}")),
            CommandEvent::Terminated(_) => {
                return Err("engine_exit: The local engine stopped unexpectedly.".to_string())
            }
            _ => {}
        }
    }
}

fn should_restart(error: &str) -> bool {
    [
        "engine_timeout:",
        "engine_exit:",
        "engine_error:",
        "engine_protocol:",
        "engine_write:",
        "resource_limit:",
    ]
    .iter()
    .any(|prefix| error.starts_with(prefix))
}

fn validate_external_url(value: &str) -> Result<Url, String> {
    let url = Url::parse(value).map_err(|_| "invalid_url: This link is not valid.".to_string())?;
    let host = url.host_str().unwrap_or_default();
    if url.scheme() != "https"
        || !EXTERNAL_HOSTS.contains(&host)
        || !url.username().is_empty()
        || url.password().is_some()
        || url.port().is_some()
    {
        return Err("invalid_url: This link is outside the approved HTTPS domains.".to_string());
    }
    Ok(url)
}

#[tauri::command]
fn open_external(url: String) -> Result<(), String> {
    let url = validate_external_url(&url)?;
    open::that(url.as_str())
        .map_err(|_| "external_open_failed: The link could not be opened.".to_string())
}

#[tauri::command]
async fn engine_request(
    request: Value,
    progress: Channel<Value>,
    state: State<'_, EngineState>,
) -> Result<Value, String> {
    engine_request_inner(request, &state, false, Some(&progress)).await
}

async fn engine_request_inner(
    request: Value,
    state: &EngineState,
    allow_file_operations: bool,
    progress: Option<&Channel<Value>>,
) -> Result<Value, String> {
    let request_id = validate_request(&request, allow_file_operations)?;
    if serde_json::to_vec(&request)
        .map_err(|error| error.to_string())?
        .len()
        > MAX_FRAME_BYTES
    {
        return Err("resource_limit: Request exceeds the 20 MiB limit.".to_string());
    }

    let cancellation_id = request
        .get("cancellationId")
        .and_then(Value::as_str)
        .map(str::to_string);
    let cancellation = cancellation_id.as_ref().map(|_| {
        Arc::new(Mutex::new(RequestCancellation {
            request_id: request_id.clone(),
            ..Default::default()
        }))
    });
    if let (Some(id), Some(state_entry)) = (&cancellation_id, &cancellation) {
        let mut running = state.running.lock().await;
        if running.contains_key(id) {
            return Err("invalid_request: Duplicate cancellation identifier.".to_string());
        }
        running.insert(id.clone(), Arc::clone(state_entry));
    }

    let result = async {
        let intelligence = request["operation"]
            .as_str()
            .is_some_and(|op| op.starts_with("intelligence."));
        let mut process_slot = if intelligence {
            state.intelligence_process.lock().await
        } else {
            state.process.lock().await
        };
        if let Some(entry) = &cancellation {
            if entry.lock().await.cancelled {
                return Err("cancelled: The queued request was cancelled.".to_string());
            }
        }
        if process_slot.is_none() {
            *process_slot = Some(start_sidecar(&state.app, intelligence).await?);
        }
        let process = process_slot
            .as_mut()
            .expect("the local sidecar was started");
        let result = async {
            if let Some(entry) = &cancellation {
                let mut entry = entry.lock().await;
                if entry.cancelled {
                    return Err("cancelled: The queued request was cancelled.".to_string());
                }
                write_frame(&process.child, &request).await?;
                entry.child = Some(Arc::clone(&process.child));
            } else {
                write_frame(&process.child, &request).await?;
            }
            let timeout = if intelligence {
                Duration::from_secs(630)
            } else {
                REQUEST_TIMEOUT
            };
            read_result(process, &request_id, progress, timeout).await
        }
        .await;
        if result.as_ref().is_err_and(|error| should_restart(error)) {
            process_slot.take();
        }
        result
    }
    .await;
    if let Some(id) = cancellation_id {
        state.running.lock().await.remove(&id);
    }
    result
}

#[tauri::command]
async fn select_model_directory(
    label: String,
    state: State<'_, EngineState>,
) -> Result<Value, String> {
    let Some(selection) = state
        .app
        .dialog()
        .file()
        .set_title(label)
        .blocking_pick_folder()
    else {
        return Ok(Value::Null);
    };
    let path = selection
        .into_path()
        .map_err(|_| "file_access: The selected directory is unavailable.".to_string())?;
    engine_request_inner(
        json!({
            "protocolVersion": PROTOCOL_VERSION,
            "requestId": format!("models-{}", uuid::Uuid::new_v4()),
            "operation": "intelligence.modelDirectory",
            "payload": { "path": path },
        }),
        &state,
        true,
        None,
    )
    .await
}

#[tauri::command]
async fn pick_documents(
    multiple: bool,
    filter_label: String,
    state: State<'_, EngineState>,
) -> Result<Vec<DocumentSelection>, String> {
    let dialog = state
        .app
        .dialog()
        .file()
        .add_filter(filter_label, &["md", "markdown", "txt", "docx", "doc"]);
    let files = if multiple {
        dialog.blocking_pick_files().unwrap_or_default()
    } else {
        dialog.blocking_pick_file().into_iter().collect()
    };
    Ok(approve_documents(
        files.into_iter().filter_map(|file| file.into_path().ok()),
        &state,
    ))
}

#[tauri::command]
fn release_document(id: String, state: State<'_, EngineState>) {
    state
        .approved_documents
        .lock()
        .expect("document selection lock")
        .remove(&id);
}

#[tauri::command]
async fn import_document(
    id: String,
    progress: Channel<Value>,
    state: State<'_, EngineState>,
) -> Result<Value, String> {
    let path = state
        .approved_documents
        .lock()
        .expect("document selection lock")
        .get(&id)
        .cloned()
        .ok_or_else(|| "file_access: Open or drop this file before importing it.".to_string())?;
    engine_request_inner(
        json!({
            "protocolVersion": PROTOCOL_VERSION,
            "requestId": format!("import-{}", uuid::Uuid::new_v4()),
            "operation": "import",
            "payload": { "path": path },
        }),
        &state,
        true,
        Some(&progress),
    )
    .await
}

#[tauri::command]
async fn export_document(
    text: String,
    format: String,
    state: State<'_, EngineState>,
) -> Result<Value, String> {
    let extension = match format.as_str() {
        "md" => "md",
        "txt" => "txt",
        "docx" => "docx",
        _ => return Err("invalid_format: Unsupported export format.".to_string()),
    };
    let selected = state
        .app
        .dialog()
        .file()
        .add_filter(extension.to_uppercase(), &[extension])
        .set_file_name(format!("cleantext-result.{extension}"))
        .blocking_save_file();
    let Some(file) = selected else {
        return Ok(Value::Null);
    };
    let path = file.into_path().map_err(|error| {
        format!("file_access: Could not access the selected destination: {error}")
    })?;
    engine_request_inner(
        json!({
            "protocolVersion": PROTOCOL_VERSION,
            "requestId": format!("export-{}", uuid::Uuid::new_v4()),
            "operation": "export",
            "payload": { "path": path, "format": format, "text": text },
        }),
        &state,
        true,
        None,
    )
    .await
    .map(|_| Value::Bool(true))
}

#[tauri::command]
async fn cancel_request(
    cancellation_id: String,
    state: State<'_, EngineState>,
) -> Result<bool, String> {
    let Some(entry) = state.running.lock().await.get(&cancellation_id).cloned() else {
        return Ok(false);
    };
    let mut entry = entry.lock().await;
    entry.cancelled = true;
    let Some(child) = &entry.child else {
        return Ok(true);
    };
    write_frame(
        child,
        &json!({
            "protocolVersion": PROTOCOL_VERSION,
            "requestId": format!("cancel-{}", uuid::Uuid::new_v4()),
            "operation": "cancel",
            "payload": {"requestId": entry.request_id},
        }),
    )
    .await
    .map(|()| true)
}

/// wry always supplies its own default browser arguments, which makes WebView2
/// ignore WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS. The verification scripts need a
/// debugging endpoint, so when a port is requested through the environment the
/// main window is created with those arguments appended to the same defaults
/// wry would otherwise use. Without the environment variable the window keeps
/// the default arguments and exposes no debugging endpoint.
const WEBVIEW_DEFAULT_BROWSER_ARGS: &str =
    "--disable-features=msWebOOUI,msPdfOOUI,msSmartScreenProtection";

fn requested_e2e_browser_args() -> Option<String> {
    if let Ok(port) = std::env::var("CLEANTEXT_E2E_CDP_PORT") {
        if let Ok(port) = port.trim().parse::<std::num::NonZeroU16>() {
            return Some(format!(
                "--remote-debugging-address=127.0.0.1 --remote-debugging-port={port}"
            ));
        }
    }
    let args = std::env::var("WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS").ok()?;
    if args.contains("--remote-debugging-port=") {
        Some(args)
    } else {
        None
    }
}

fn create_main_window(app: &mut tauri::App) -> tauri::Result<()> {
    let mut builder =
        tauri::WebviewWindowBuilder::new(app, "main", tauri::WebviewUrl::App("index.html".into()))
            .title("CleanText Studio")
            .inner_size(1260.0, 820.0)
            .min_inner_size(360.0, 560.0)
            .center();
    if let Some(extra_args) = requested_e2e_browser_args() {
        builder = builder.additional_browser_args(&format!(
            "{WEBVIEW_DEFAULT_BROWSER_ARGS} {extra_args}"
        ));
    }
    builder.build()?;
    Ok(())
}

fn main() {
    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_clipboard_manager::init())
        .setup(|app| {
            app.manage(EngineState {
                app: app.handle().clone(),
                process: Mutex::new(None),
                intelligence_process: Mutex::new(None),
                running: Mutex::new(HashMap::new()),
                approved_documents: SyncMutex::new(HashMap::new()),
            });
            create_main_window(app)?;
            Ok(())
        })
        .on_window_event(|window, event| {
            if window.label() == "main" {
                if let WindowEvent::DragDrop(DragDropEvent::Drop { paths, .. }) = event {
                    emit_document_drop(window.app_handle(), paths);
                }
            }
        })
        .invoke_handler(tauri::generate_handler![
            engine_request,
            cancel_request,
            select_model_directory,
            desktop_package_target,
            pick_documents,
            release_document,
            import_document,
            export_document,
            skill_export::export_skill_directory,
            open_external
        ])
        .run(tauri::generate_context!())
        .expect("failed to run CleanText Studio");
}

#[cfg(test)]
mod tests {
    use super::{validate_external_url, validate_request};
    use serde_json::json;

    #[test]
    fn webview_can_only_request_engine_operations() {
        for operation in ["health", "clean", "convert"] {
            assert!(validate_request(
                &json!({
                    "protocolVersion": 1,
                    "requestId": "test",
                    "operation": operation,
                }),
                false,
            )
            .is_ok());
        }
    }

    #[test]
    fn file_operations_require_the_native_dialog_boundary() {
        for operation in ["import", "export"] {
            let request = json!({
                "protocolVersion": 1,
                "requestId": "test",
                "operation": operation,
            });
            assert!(validate_request(&request, false).is_err());
            assert!(validate_request(&request, true).is_ok());
        }
    }

    #[test]
    fn external_links_require_https_and_an_approved_host() {
        assert!(validate_external_url("https://github.com/SiriZhao/CleanText-Studio").is_ok());
        assert!(validate_external_url("http://github.com/SiriZhao/CleanText-Studio").is_err());
        assert!(validate_external_url("https://example.com").is_err());
    }
}
