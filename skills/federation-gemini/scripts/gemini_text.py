"""One explicitly authorized, bounded Gemini request. Never reads repo files."""
import argparse
import os
import sys


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--allow-cloud', action='store_true', required=True)
    p.add_argument('--model', required=True)
    args = p.parse_args()
    key = os.environ.get('GEMINI_API_KEY')
    if not key:
        p.error('Set GEMINI_API_KEY in the process environment')
    prompt = sys.stdin.read(16001)
    if not prompt.strip() or len(prompt) > 16000:
        p.error('Provide 1–16000 characters of approved text on stdin')
    from google import genai
    from google.genai import types
    try:
        with genai.Client(api_key=key, http_options=types.HttpOptions(timeout=30000,
                          retry_options=types.HttpRetryOptions(attempts=1))) as client:
            result = client.models.generate_content(model=args.model, contents=prompt,
                       config=types.GenerateContentConfig(max_output_tokens=512))
            if not result.text:
                raise RuntimeError('No text returned')
            print(result.text)
    except Exception as exc:
        print(f'Gemini request failed: {type(exc).__name__}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
