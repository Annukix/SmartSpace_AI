from pathlib import Path
from .utils import model_paths, human_size

def ai_available() -> bool:
    return bool(model_paths())

def summarize_scan(result) -> str:
    duplicate_recoverable = sum(sum(x.size for x in group[1:]) for group in result.duplicates)
    temp_recoverable = sum(x.size for x in result.temp_files)
    large_top = result.largest_files[:10]

    lines = [
        f"Scan root: {result.root}",
        f"Files: {result.file_count}",
        f"Folders: {result.folder_count}",
        f"Total indexed size: {human_size(result.total_size)}",
        f"Potential duplicate recovery: {human_size(duplicate_recoverable)}",
        f"Temporary files found: {len(result.temp_files)} ({human_size(temp_recoverable)})",
        f"Empty folders found: {len(result.empty_folders)}",
        "Top large files:",
    ]
    for item in large_top:
        lines.append(f"- {item.path} ({human_size(item.size)})")
    return "\n".join(lines)

def get_ai_response(prompt: str, scan_context: str = "") -> str:
    paths = model_paths()
    if not paths:
        return "AI model is not installed. Run download_model.py or reinstall with 'Install AI features' enabled."

    try:
        from llama_cpp import Llama
    except Exception as exc:
        return f"AI engine is not available. Install llama-cpp-python. Details: {exc}"

    model_path = str(paths[0])
    try:
        llm = Llama(model_path=model_path, n_ctx=2048, n_threads=4, verbose=False)
        full_prompt = (
            "You are SmartSpace AI, a local disk cleanup assistant. "
            "Give safe advice. Never recommend deleting Windows system files. "
            "Prefer moving files to review or recycle bin.\n\n"
            f"SCAN CONTEXT:\n{scan_context}\n\n"
            f"USER QUESTION:\n{prompt}\n\n"
            "ANSWER:"
        )
        out = llm(full_prompt, max_tokens=350, temperature=0.2, stop=["USER QUESTION:"])
        return out["choices"][0]["text"].strip()
    except Exception as exc:
        return f"AI failed to run: {exc}"
