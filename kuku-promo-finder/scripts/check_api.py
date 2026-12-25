"""
Quick API check before a real run.

  python check_api.py              # checks gemini
  python check_api.py groq         # checks another preset

It never prints your key.
"""
import os, sys, requests
import promo_finder.llm.client as llm_module
from promo_finder.llm.client import LLM, PRESETS, extract_json

NOT_CHAT = ("guard", "whisper", "tts", "orpheus", "embed", "safeguard", "distil", "playai", "vision-only")


def is_chat(name):
    return not any(w in name.lower() for w in NOT_CHAT)


def size_rank(name):
    """Prefer bigger models: pull the largest number followed by 'b' (e.g. 120b, 70b)."""
    import re
    sizes = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)b", name.lower())]
    return max(sizes) if sizes else 0


preset = sys.argv[1] if len(sys.argv) > 1 else "gemini"
style, base_url, default_model, key_env = PRESETS[preset]
if preset == "custom":
    base_url = os.environ.get("CUSTOM_BASE_URL", "").rstrip("/")
    if not base_url:
        sys.exit('Set the endpoint first:  $env:CUSTOM_BASE_URL = "https://api.example.com/v1"')

print(f"1. Code file in use : {llm_module.__file__}")
print(f"   Default model    : {default_model}")
override = os.environ.get("LLM_MODEL")
if override:
    print(f"   LLM_MODEL is set : {override}  (this overrides the default)")

key = os.environ.get(key_env, "").strip().strip('"').strip("'").strip()
if key_env and not key:
    sys.exit(f"\nFAIL: {key_env} is not set in this terminal.\n"
             f'Run:  $env:{key_env} = "your-key"   (one line), then try again.')
print(f"2. {key_env} is set ({len(key)} characters)")

# 3. Ask the provider which models this key can use
available = []
if style == "openai":
    try:
        r = requests.get(f"{base_url}/models", timeout=30,
                         headers={"authorization": f"Bearer {key}"} if key else {})
        if r.status_code == 200:
            available = [m.get("id", "").replace("models/", "") for m in r.json().get("data", [])]
            print(f"3. Your key can use {len(available)} models:")
            for m in sorted(available):
                print(f"     {m}{'' if is_chat(m) else '   (not a chat model)'}")
        elif r.status_code in (401, 403):
            sys.exit(f"\nFAIL: the provider rejected the key (HTTP {r.status_code}). "
                     f"Create a new key and set it again.")
        else:
            print(f"3. Could not list models (HTTP {r.status_code}); continuing")
    except requests.RequestException as e:
        sys.exit(f"\nFAIL: could not reach {base_url} ({type(e).__name__}). Check your internet.")

model = override or default_model
if available and model not in available:
    print(f"\nFAIL: '{model}' is not in your key's model list.")
    chat = sorted([m for m in available if is_chat(m)], key=size_rank, reverse=True)
    if chat:
        print("Usable chat models, best first:")
        for m in chat[:5]:
            print(f"     {m}")
        print(f'Run:  $env:LLM_MODEL = "{chat[0]}"   then run this checker again.')
    else:
        print("None of your models look like chat models. Try another provider.")
    sys.exit(1)

# 4. One tiny real call, bypassing the cache
print(f"4. Sending a test request to {preset}:{model} ...")
llm = LLM(preset, min_interval=0)
try:
    reply = llm._call_with_retries("Reply with JSON only.", 'Return exactly: {"ok": true}')
    data = extract_json(reply)
    assert data.get("ok") is True, reply
except Exception as e:
    sys.exit(f"\nFAIL: {e}")
print(f"   Reply: {reply.strip()[:80]}")
print(f"\nPASS: {preset}:{model} works. Now run:\n"
      f"  python run.py --input data/show1 --model {preset} --episodes 1-3")