⚙️ Install (only once)
pip install requests jsbeautifier

▶️ Usage
Basic:
python jscollector.py -i JS_URIs.txt -o result.txt
Safer (less blocking):
python jscollector.py -i JS_URIs.txt -o result.txt -t 2
With cookies (important for auth JS):
python jscollector.py -i JS_URIs.txt -o result.txt --cookies "sessionid=abc123; token=xyz"

🧠 Why this will work better
Mimics real browser → fewer 403s
Retries blocked requests
Handles failures gracefully
Works fully on Windows (Python 3.12)
No external tool dependency
