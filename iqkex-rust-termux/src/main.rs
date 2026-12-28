use serde_json::{json, Value};
use std::io::{self, Write};
use std::process::Command;
use std::time::Duration;
use std::{env, fs};

const RULES: &str = include_str!("rules.md");

fn ask(prompt: &str) -> Option<String> {
    print!("{prompt}");
    io::stdout().flush().ok()?;
    let mut line = String::new();
    if io::stdin().read_line(&mut line).ok()? == 0 {
        return None;
    }
    Some(line.trim().to_string())
}

fn cut(mut text: String) -> String {
    if text.len() > 20_000 {
        let mut end = 20_000;
        while !text.is_char_boundary(end) {
            end -= 1;
        }
        text.truncate(end);
        text.push_str("\n[output cut]");
    }
    text
}

fn tool(name: &str, args: &Value, plan: bool) -> String {
    let get = |k: &str| args[k].as_str().unwrap_or("");
    if name == "read_file" {
        return match fs::read_to_string(get("path")) {
            Ok(t) => cut(t),
            Err(e) => format!("error: {e}"),
        };
    }
    if plan {
        return "refused: Plan mode changes nothing".into();
    }
    let what = if name == "run" { get("command") } else { get("path") };
    if ask(&format!("\nAllow {name}: {what} ? [y/N] ")).as_deref() != Some("y") {
        return "refused by the user".into();
    }
    match name {
        "write_file" => match fs::write(get("path"), get("content")) {
            Ok(()) => "written".into(),
            Err(e) => format!("error: {e}"),
        },
        "run" => {
            let (shell, flag) = if cfg!(windows) { ("powershell", "-Command") } else { ("sh", "-c") };
            match Command::new(shell).arg(flag).arg(get("command")).output() {
                Ok(o) => cut(format!("{}\n{}{}", o.status, String::from_utf8_lossy(&o.stdout), String::from_utf8_lossy(&o.stderr))),
                Err(e) => format!("error: {e}"),
            }
        }
        _ => "unknown tool".into(),
    }
}

fn tools() -> Value {
    let f = |name: &str, fields: &[&str]| {
        let props: serde_json::Map<String, Value> = fields.iter().map(|k| (k.to_string(), json!({"type": "string"}))).collect();
        json!({"type": "function", "function": {"name": name, "parameters": {"type": "object", "properties": props, "required": fields}}})
    };
    json!([f("read_file", &["path"]), f("write_file", &["path", "content"]), f("run", &["command"])])
}

fn main() {
    let var = |k: &str| env::var(k).unwrap_or_default();
    let (base, key, model) = (var("IQKEX_BASE_URL"), var("IQKEX_API_KEY"), var("IQKEX_MODEL"));
    if base.is_empty() || model.is_empty() {
        eprintln!("Set IQKEX_BASE_URL (for example https://host/v1), IQKEX_MODEL and IQKEX_API_KEY");
        std::process::exit(1);
    }
    let url = format!("{}/chat/completions", base.trim_end_matches('/'));
    let http = ureq::AgentBuilder::new().timeout(Duration::from_secs(300)).build();
    let mut messages = vec![json!({"role": "system", "content": RULES})];
    let mut plan = false;
    println!("IQKEx (Rust). /plan /build /new /exit");
    while let Some(line) = ask(if plan { "\nPlan> " } else { "\nBuild> " }) {
        match line.as_str() {
            "" => continue,
            "/exit" => break,
            "/plan" => { plan = true; continue; }
            "/build" => { plan = false; continue; }
            "/new" => { messages.truncate(1); continue; }
            _ => {}
        }
        let mode = if plan { "[Plan mode: give a plan, change nothing]\n" } else { "" };
        messages.push(json!({"role": "user", "content": format!("{mode}{line}")}));
        for _ in 0..40 {
            let mut request = http.post(&url);
            if !key.is_empty() {
                request = request.set("Authorization", &format!("Bearer {key}"));
            }
            let reply: Value = match request.send_json(json!({"model": model, "messages": messages, "tools": tools()})) {
                Ok(r) => r.into_json().unwrap_or_default(),
                Err(ureq::Error::Status(code, r)) => { eprintln!("HTTP {code}: {}", r.into_string().unwrap_or_default()); break; }
                Err(e) => { eprintln!("{e}"); break; }
            };
            let message = reply["choices"][0]["message"].clone();
            if message.is_null() {
                eprintln!("Unexpected reply: {reply}");
                break;
            }
            if let Some(text) = message["content"].as_str() {
                println!("\n{text}");
            }
            let calls = message["tool_calls"].as_array().cloned().unwrap_or_default();
            messages.push(message);
            if calls.is_empty() {
                break;
            }
            for call in calls {
                let args = serde_json::from_str(call["function"]["arguments"].as_str().unwrap_or("{}")).unwrap_or_default();
                let result = tool(call["function"]["name"].as_str().unwrap_or(""), &args, plan);
                messages.push(json!({"role": "tool", "tool_call_id": call["id"], "content": result}));
            }
        }
    }
}
